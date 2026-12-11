"""Stage 4 - model-assisted screening and coding.

  screen      one low-cost model, high-recall instructions, 10 items per call
  code        coders A and B (different model families), 5 items per call, on every
              screened-in item plus a random audit sample of screened-out items.
              Coder C (a third model family) codes the same items in scripts/claude_coder.py.
              Inclusion = at least two of the three independent coders.
  verify      precision check on every included item: verifiers V1 and V2 classify the type
              of evidence here, V3 in scripts/claude_coder.py; items that at least two of the
              three judge not supported are removed
  adjudicate  LEGACY (superseded by coder C): a single model coded the items on which A and B
              disagreed. Its decisions are kept as a fallback for items coder C could not code.

Usage: python scripts/04_code_llm.py screen|code|verify [--limit N]   (verify also takes --standin)

Results are appended to data/interim/llm/<stage>_<coder>.jsonl (one row per item),
so every stage is resumable. Token usage is appended to logs/llm_usage.jsonl.
Text is scrubbed of URLs, handles and e-mail addresses before it is sent to a model.
"""
from __future__ import annotations

import glob
import hashlib
import json
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from common import ENV, INTERIM, LOGS, append_jsonl, read_jsonl
import codebook as CB
from deid import scrub

LLM = INTERIM / "llm"
LLM.mkdir(parents=True, exist_ok=True)

SCREEN_MODEL = ("openai", "gpt-5.4-nano")
CODER_A = ("openai", "gpt-5.4-mini")
CODER_B = ("gemini", "gemini-3.5-flash-lite")
CODER_C = ("anthropic", "claude-opus-5-5")  # called from scripts/claude_coder.py
ADJUDICATOR = ("openai", "gpt-5.5")  # legacy fallback only
AUDIT_N = 300
SEED = 20261210

_lock = threading.Lock()
_oc = _gc = None


def openai_client():
    global _oc
    if _oc is None:
        from openai import OpenAI
        _oc = OpenAI(api_key=ENV["OPENAI_API_KEY"], max_retries=4, timeout=120)
    return _oc


def gemini_client():
    global _gc
    if _gc is None:
        from google import genai
        _gc = genai.Client(api_key=ENV["GEMINI_API_KEY"])
    return _gc


def call(model_spec, system, user, schema, stage):
    provider, model = model_spec
    last = None
    for attempt in range(5):
        try:
            if provider == "openai":
                kw = {}
                if model.startswith("gpt-5.5"):
                    kw["reasoning_effort"] = "low"
                r = openai_client().chat.completions.create(
                    model=model, messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                    response_format={"type": "json_schema", "json_schema": {"name": "out", "schema": schema, "strict": True}}, **kw)
                txt = r.choices[0].message.content
                u = r.usage
                cached = getattr(getattr(u, "prompt_tokens_details", None), "cached_tokens", 0) or 0
                usage = {"in": u.prompt_tokens, "cached_in": cached, "out": u.completion_tokens}
            else:
                from google.genai import types
                r = gemini_client().models.generate_content(
                    model=model, contents=user,
                    config=types.GenerateContentConfig(system_instruction=system, response_mime_type="application/json",
                                                       response_json_schema=schema, temperature=0))
                txt = r.text
                um = r.usage_metadata
                usage = {"in": um.prompt_token_count or 0, "cached_in": um.cached_content_token_count or 0,
                         "out": (um.candidates_token_count or 0) + (um.thoughts_token_count or 0)}
            data = json.loads(txt)
            with _lock:
                append_jsonl(LOGS / "llm_usage.jsonl", [{"stage": stage, "provider": provider, "model": model, **usage}])
            return data
        except Exception as e:  # rate limits, transient errors, malformed JSON
            last = e
            time.sleep(min(60, 3 * 2 ** attempt))
    append_jsonl(LOGS / "llm_errors.jsonl", [{"stage": stage, "model": model, "error": str(last)[:300]}])
    return None


def render(it, idx, max_chars):
    kind = {"post": "post", "comment": "comment", "video_caption": "video caption", "tweet": "post"}[it["item_type"]]
    lines = [f"### ITEM {idx}", f"platform: {it['platform']} {kind}" + (f" | community: {it['community']}" if it.get("community") else "")]
    if it.get("context_title"):
        lines.append(f"thread_or_video_title: {scrub(it['context_title'])[:300]}")
    if it.get("context_excerpt"):
        lines.append(f"thread_excerpt: {scrub(it['context_excerpt'])[:300]}")
    body = (it["title"] + "\n" if it.get("title") else "") + (it.get("text") or "")
    body = scrub(body)
    if len(body) > max_chars:
        body = body[:max_chars] + " [...truncated]"
    lines.append('text: """' + body + '"""')
    return "\n".join(lines)


def text_hash(it):
    return hashlib.sha1(((it.get("title") or "") + "\n" + (it.get("text") or "")).encode("utf-8")).hexdigest()[:10]


_cur_hash = None
_body_fetched = None


def valid_rows(path):
    """uid -> latest cached row that was produced from the item's CURRENT text.

    A Reddit post can gain its body after it was first screened on its title; decisions made on the
    old text are ignored (and so redone)."""
    global _cur_hash, _body_fetched
    if _cur_hash is None:
        _cur_hash = {it["uid"]: text_hash(it) for it in read_jsonl(INTERIM / "candidates.jsonl")}
        _body_fetched = set()
        for f in glob.glob(str(INTERIM.parent / "raw" / "post_bodies" / "*.json")):
            b = json.loads(open(f, encoding="utf-8").read())
            if b.get("body"):
                _body_fetched.add(f"reddit:post:{b['id']}")
    out = {}
    for r in read_jsonl(path):
        u = r["uid"]
        if u not in _cur_hash:
            continue
        ok = (r["h"] == _cur_hash[u]) if "h" in r else (u not in _body_fetched)
        if ok:
            out[u] = r
        else:
            out.pop(u, None)
    return out


def done_uids(path):
    return set(valid_rows(path))


def run_batches(items, batch_size, worker, label, workers=12):
    batches = [items[i:i + batch_size] for i in range(0, len(items), batch_size)]
    n = ok = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(worker, b) for b in batches]
        for fu in as_completed(futs):
            n += 1
            try:
                ok += bool(fu.result())
            except Exception as e:
                append_jsonl(LOGS / "llm_errors.jsonl", [{"stage": label, "error": str(e)[:300]}])
            if n % 50 == 0 or n == len(batches):
                print(f"[{label}] batches {n}/{len(batches)} ok={ok}", flush=True)


# --------------------------------------------------------------------- screen
def stage_screen(limit=None):
    out = LLM / f"screen_{SCREEN_MODEL[1]}.jsonl"
    done = done_uids(out)
    items = [it for it in read_jsonl(INTERIM / "candidates.jsonl") if it["uid"] not in done]
    if limit:
        items = items[:limit]
    print("to screen:", len(items))

    def worker(batch):
        user = "\n\n".join(render(it, i + 1, 1200) for i, it in enumerate(batch))
        data = call(SCREEN_MODEL, CB.SCREEN_PROMPT, user, CB.SCREEN_SCHEMA, "screen")
        if not data:
            return False
        dec = {r["i"]: r["d"] for r in data.get("r", [])}
        rows = [{"uid": it["uid"], "h": text_hash(it), "d": dec.get(i + 1, "U"), "model": SCREEN_MODEL[1]} for i, it in enumerate(batch)]
        with _lock:
            append_jsonl(out, rows)
        return True

    run_batches(items, 10, worker, "screen", workers=16)


# ----------------------------------------------------------------------- code
def coding_set():
    screen = {u: r["d"] for u, r in valid_rows(LLM / f"screen_{SCREEN_MODEL[1]}.jsonl").items()}
    cands = list(read_jsonl(INTERIM / "candidates.jsonl"))
    keep = [it for it in cands if screen.get(it["uid"]) in ("Y", "U")]
    rejected = sorted((it for it in cands if screen.get(it["uid"]) == "N"), key=lambda x: x["uid"])
    rnd = random.Random(SEED)
    audit = rnd.sample(rejected, min(AUDIT_N, len(rejected)))
    audit_uids = {it["uid"] for it in audit}
    (LLM / "audit_sample_uids.json").write_text(json.dumps(sorted(audit_uids)), encoding="utf-8")
    return keep + audit, audit_uids


def code_with(model_spec, items, with_text, stage, out, workers=12):
    system = CB.coding_prompt(with_text)
    schema = CB.coding_schema(with_text)

    def worker(batch):
        user = "\n\n".join(render(it, i + 1, 3000) for i, it in enumerate(batch))
        data = call(model_spec, system, user, schema, stage)
        if not data:
            return False
        by_i = {r.get("i"): r for r in data.get("items", [])}
        rows = []
        for i, it in enumerate(batch):
            r = by_i.get(i + 1)
            if r is None:
                continue
            r = dict(r)
            r.pop("i", None)
            rows.append({"uid": it["uid"], "h": text_hash(it), "model": model_spec[1], "code": r})
        with _lock:
            append_jsonl(out, rows)
        return True

    run_batches(items, 5, worker, stage, workers=workers)


def stage_code(limit=None):
    if "--no-audit" in sys.argv:  # early partial runs: screened-in items only, no audit sample yet
        screen = {u: r["d"] for u, r in valid_rows(LLM / f"screen_{SCREEN_MODEL[1]}.jsonl").items()}
        items, audit = [it for it in read_jsonl(INTERIM / "candidates.jsonl") if screen.get(it["uid"]) in ("Y", "U")], set()
    else:
        items, audit = coding_set()
    if "--platform" in sys.argv:
        plat = sys.argv[sys.argv.index("--platform") + 1]
        items = [it for it in items if it["platform"] == plat]
    print("coding set:", len(items), "(incl. audit sample", len(audit), ")")
    for tag, spec, with_text in (("A", CODER_A, True), ("B", CODER_B, False)):
        out = LLM / f"code_{tag}_{spec[1]}.jsonl"
        for attempt in range(2):  # second pass picks up items dropped by failed batches
            done = done_uids(out)
            todo = [it for it in items if it["uid"] not in done]
            if limit:
                todo = todo[:limit]
            print(f"coder {tag} ({spec[1]}): {len(todo)} to code")
            if not todo:
                break
            code_with(spec, todo, with_text, f"code_{tag}", out)


def stage_adjudicate(limit=None):
    a = {u: r["code"] for u, r in valid_rows(LLM / f"code_A_{CODER_A[1]}.jsonl").items()}
    b = {u: r["code"] for u, r in valid_rows(LLM / f"code_B_{CODER_B[1]}.jsonl").items()}
    disagree = {u for u in a if u in b and a[u]["include"] != b[u]["include"]}
    out = LLM / f"code_ADJ_{ADJUDICATOR[1]}.jsonl"
    done = done_uids(out)
    items = [it for it in read_jsonl(INTERIM / "candidates.jsonl") if it["uid"] in disagree and it["uid"] not in done]
    if limit:
        items = items[:limit]
    print("inclusion disagreements:", len(disagree), "| to adjudicate:", len(items))
    code_with(ADJUDICATOR, items, False, "code_ADJ", out, workers=8)


# --------------------------------------------------------------------- verify
VERIFIERS = (("V1", CODER_A), ("V2", CODER_B))
VERIFIER_3 = ("V3", CODER_C)  # run from scripts/claude_coder.py
VERIFIER_STANDIN = ("VADJ", ADJUDICATOR)  # used only for items a verifier above could not judge


def final_inclusion(a, b, c, adj=None):
    """Inclusion rule: at least two of the three independent coders.

    Where coder C has no decision for an item, the two-coder rule applies: A and B agree, or the
    legacy adjudicator decides. Returns (include, basis); (None, None) if A or B is missing."""
    if a is None or b is None:
        return None, None
    if c is not None:
        n = a["include"] + b["include"] + c["include"]
        return n >= 2, ("three_coders_agree" if n in (0, 3) else "two_of_three_coders")
    if a["include"] == b["include"]:
        return a["include"], "two_coders_agree_third_missing"
    if adj is not None:
        return adj["include"], "legacy_adjudicator_third_missing"
    return False, "disputed_unresolved"


def load_codes():
    return tuple({u: r["code"] for u, r in valid_rows(LLM / f"code_{tag}_{spec[1]}.jsonl").items()}
                 for tag, spec in (("A", CODER_A), ("B", CODER_B), ("C", CODER_C), ("ADJ", ADJUDICATOR)))


def included_uids():
    a, b, c, adj = load_codes()
    return {u for u in a if final_inclusion(a[u], b.get(u), c.get(u), adj.get(u))[0]}


def verify_with(tag, spec, items, workers=12):
    out = LLM / f"verify_{tag}_{spec[1]}.jsonl"
    done = done_uids(out)
    todo = [it for it in items if it["uid"] not in done]
    print(f"verifier {tag} ({spec[1]}): {len(todo)} to verify")

    def worker(batch):
        user = "\n\n".join(render(it, i + 1, 3000) for i, it in enumerate(batch))
        data = call(spec, CB.VERIFY_PROMPT, user, CB.VERIFY_SCHEMA, f"verify_{tag}")
        if not data:
            return False
        dec = {r["i"]: r["ev"] for r in data.get("r", [])}
        rows = [{"uid": it["uid"], "h": text_hash(it), "model": spec[1], "ev": dec[i + 1]} for i, it in enumerate(batch) if (i + 1) in dec]
        with _lock:
            append_jsonl(out, rows)
        return True

    if todo:
        run_batches(todo, 8, worker, f"verify_{tag}", workers=workers)
    return {u: r["ev"] for u, r in valid_rows(out).items()}


def stage_verify(limit=None):
    """Precision check on every included item by verifiers V1 and V2 (V3 runs in claude_coder.py)."""
    inc = included_uids()
    items = [it for it in read_jsonl(INTERIM / "candidates.jsonl") if it["uid"] in inc]
    if limit:
        items = items[:limit]
    v = {}
    for tag, spec in VERIFIERS:
        for attempt in range(1 if "--standin" in sys.argv else 2):
            v[tag] = verify_with(tag, spec, items)
            if all(it["uid"] in v[tag] for it in items):
                break
    differ = [it for it in items if it["uid"] in v["V1"] and it["uid"] in v["V2"] and v["V1"][it["uid"]] != v["V2"][it["uid"]]]
    print("verified:", len(items), "| V1 and V2 differ:", len(differ))
    # items one of the two verifiers could not judge (for example the provider refused the calls) go to the stand-in
    gap = [it for it in items if it["uid"] not in v["V1"] or it["uid"] not in v["V2"]]
    if gap and "--standin" in sys.argv:
        verify_with(VERIFIER_STANDIN[0], VERIFIER_STANDIN[1], gap, workers=8)
    elif gap:
        print(len(gap), "items lack V1 or V2; rerun later, or pass --standin to use", VERIFIER_STANDIN[1][1])


if __name__ == "__main__":
    stage = sys.argv[1]
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    {"screen": stage_screen, "code": stage_code, "adjudicate": stage_adjudicate, "verify": stage_verify}[stage](limit)
