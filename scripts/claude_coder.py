"""Stage 4b - coder C and verifier V3: a third, independent model family (Anthropic Claude).

  code     codes every item coders A and B coded (same codebook prompt, same item rendering,
           5 items per request), blind to their decisions
  verify   classifies the type of evidence for every item included by the three-coder rule
           (same verification prompt as V1 and V2, 8 items per request)

Requests go through the Message Batches API by default (asynchronous, half price):

  python scripts/claude_coder.py code            submit whatever is still to do, wait, collect
  python scripts/claude_coder.py verify
  python scripts/claude_coder.py collect         collect batches submitted earlier
  python scripts/claude_coder.py code --direct [--limit N] [--unit 1]
                                                 synchronous calls: pilots, and retries of items
                                                 a batch request failed on

Rows are appended to data/interim/llm/code_C_<model>.jsonl and verify_V3_<model>.jsonl in the
same format as the other coders, so every stage is resumable. Text is scrubbed of URLs, handles
and e-mail addresses before it is sent (scripts/deid.py).
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

from common import ENV, INTERIM, LOGS, append_jsonl, read_jsonl
import codebook as CB

_spec = importlib.util.spec_from_file_location("c4", pathlib.Path(__file__).with_name("04_code_llm.py"))
c4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c4)

LLM = INTERIM / "llm"
MODEL = c4.CODER_C[1]
EFFORT = "low"  # thinking cannot be switched off on this model; effort sets its depth
MAX_TOKENS = 8000
MANIFEST = LLM / "claude_batches.jsonl"
_lock = threading.Lock()

STAGES = {
    "code": {"out": LLM / f"code_C_{MODEL}.jsonl", "unit": 5, "system": CB.coding_prompt(False), "schema": CB.coding_schema(False), "log": "code_C"},
    "verify": {"out": LLM / f"verify_V3_{MODEL}.jsonl", "unit": 8, "system": CB.VERIFY_PROMPT, "schema": CB.VERIFY_SCHEMA, "log": "verify_V3"},
}

_client = None


def client():
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=ENV["ANTHROPIC_API_KEY"], max_retries=4)
    return _client


def params(stage, user, ttl):
    st = STAGES[stage]
    cache = {"type": "ephemeral", "ttl": ttl} if ttl else {"type": "ephemeral"}
    return dict(
        model=MODEL, max_tokens=MAX_TOKENS,
        system=[{"type": "text", "text": st["system"], "cache_control": cache}],
        output_config={"effort": EFFORT, "format": {"type": "json_schema", "schema": st["schema"]}},
        messages=[{"role": "user", "content": user}],
    )


def log_usage(stage, msg, batch):
    u = msg.usage
    read, write = u.cache_read_input_tokens or 0, u.cache_creation_input_tokens or 0
    with _lock:
        append_jsonl(LOGS / "llm_usage.jsonl", [{
            "stage": STAGES[stage]["log"], "provider": "anthropic", "model": msg.model, "in": u.input_tokens + read + write,
            "cached_in": read, "cache_write": write, "out": u.output_tokens, "batch": batch}])


def log_error(stage, uids, why):
    with _lock:
        append_jsonl(LOGS / "llm_errors.jsonl", [{"stage": STAGES[stage]["log"], "model": MODEL, "n_items": len(uids), "uids": uids[:8], "error": str(why)[:300]}])


def rows_from(stage, msg, batch_items, via_batch):
    """Turn one response into result rows; returns [] (and logs why) if it cannot be used."""
    uids = [it["uid"] for it in batch_items]
    if msg.stop_reason != "end_turn":
        detail = getattr(msg, "stop_details", None)
        log_error(stage, uids, f"stop_reason={msg.stop_reason} {getattr(detail, 'category', '') or ''}")
        log_usage(stage, msg, via_batch)
        return []
    text = next((b.text for b in msg.content if b.type == "text"), "")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        log_error(stage, uids, f"bad json: {e}")
        return []
    log_usage(stage, msg, via_batch)
    rows = []
    if stage == "code":
        by_i = {r.get("i"): r for r in data.get("items", [])}
        for i, it in enumerate(batch_items):
            r = by_i.get(i + 1)
            if r is None:
                continue
            r = dict(r)
            r.pop("i", None)
            rows.append({"uid": it["uid"], "h": c4.text_hash(it), "model": msg.model, "code": r})
    else:
        dec = {r["i"]: r["ev"] for r in data.get("r", [])}
        rows = [{"uid": it["uid"], "h": c4.text_hash(it), "model": msg.model, "ev": dec[i + 1]} for i, it in enumerate(batch_items) if (i + 1) in dec]
    return rows


def render_unit(batch_items):
    return "\n\n".join(c4.render(it, i + 1, 3000) for i, it in enumerate(batch_items))


# ------------------------------------------------------------------- work sets
def manifest():
    return list(read_jsonl(MANIFEST)) if MANIFEST.exists() else []


def pending_batches():
    rows = manifest()
    collected = {r["batch_id"] for r in rows if r.get("event") == "collected"}
    return [r for r in rows if r.get("event") == "submitted" and r["batch_id"] not in collected]


def todo_items(stage):
    if stage == "code":
        items, _ = c4.coding_set()
    else:
        inc = c4.included_uids()
        items = [it for it in read_jsonl(INTERIM / "candidates.jsonl") if it["uid"] in inc]
    done = c4.done_uids(STAGES[stage]["out"])
    in_flight = {u for b in pending_batches() if b["stage"] == stage for us in b["units"].values() for u in us}
    return [it for it in items if it["uid"] not in done and it["uid"] not in in_flight]


def units_of(items, size):
    return [items[i:i + size] for i in range(0, len(items), size)]


# ---------------------------------------------------------------------- direct
def run_direct(stage, items, unit, workers=4, ttl=None):
    out = STAGES[stage]["out"]
    units = units_of(items, unit)
    n = ok = 0

    def work(batch_items):
        try:
            msg = client().messages.create(**params(stage, render_unit(batch_items), ttl))
        except anthropic.APIStatusError as e:
            log_error(stage, [it["uid"] for it in batch_items], f"{e.status_code} {e.message}")
            return 0
        except anthropic.APIConnectionError as e:
            log_error(stage, [it["uid"] for it in batch_items], f"connection: {e}")
            return 0
        rows = rows_from(stage, msg, batch_items, False)
        with _lock:
            append_jsonl(out, rows)
        return len(rows)

    with ThreadPoolExecutor(max_workers=workers) as ex:
        for fu in as_completed([ex.submit(work, u) for u in units]):
            n += 1
            ok += fu.result()
            if n % 25 == 0 or n == len(units):
                print(f"[{stage} direct] requests {n}/{len(units)} items coded={ok}", flush=True)


# ----------------------------------------------------------------------- batch
def submit(stage, items, chunk=10000):
    units = units_of(items, STAGES[stage]["unit"])
    stamp = time.strftime("%H%M%S")
    for c0 in range(0, len(units), chunk):
        part = units[c0:c0 + chunk]
        ids = {f"{stage}-{stamp}-{c0 + j:06d}": [it["uid"] for it in u] for j, u in enumerate(part)}
        reqs = [Request(custom_id=cid, params=MessageCreateParamsNonStreaming(**params(stage, render_unit(u), "1h")))
                for cid, u in zip(ids, part)]
        b = client().messages.batches.create(requests=reqs)
        append_jsonl(MANIFEST, [{"event": "submitted", "batch_id": b.id, "stage": stage, "units": ids, "submitted_at": time.strftime("%Y-%m-%dT%H:%M:%S")}])
        print(f"[{stage}] submitted batch {b.id}: {len(reqs)} requests, {sum(len(u) for u in part)} items", flush=True)


def collect(wait=True, poll=60):
    by_uid = None
    for b in pending_batches():
        stage, bid = b["stage"], b["batch_id"]
        while True:
            st = client().messages.batches.retrieve(bid)
            c = st.request_counts
            print(f"[{stage}] batch {bid}: {st.processing_status} processing={c.processing} succeeded={c.succeeded} errored={c.errored} expired={c.expired}", flush=True)
            if st.processing_status == "ended" or not wait:
                break
            time.sleep(poll)
        if st.processing_status != "ended":
            continue
        if by_uid is None:
            by_uid = {it["uid"]: it for it in read_jsonl(INTERIM / "candidates.jsonl")}
        n_rows = n_bad = 0
        for res in client().messages.batches.results(bid):
            uids = b["units"].get(res.custom_id, [])
            if res.result.type != "succeeded":
                err = getattr(getattr(res.result, "error", None), "error", None)
                log_error(stage, uids, f"batch {res.result.type}: {getattr(err, 'type', '')} {getattr(err, 'message', '')}")
                n_bad += 1
                continue
            rows = rows_from(stage, res.result.message, [by_uid[u] for u in uids], True)
            n_bad += not rows
            n_rows += len(rows)
            append_jsonl(STAGES[stage]["out"], rows)
        append_jsonl(MANIFEST, [{"event": "collected", "batch_id": bid, "stage": stage, "rows": n_rows, "failed_requests": n_bad}])
        print(f"[{stage}] collected batch {bid}: {n_rows} items, {n_bad} failed requests", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    if cmd == "collect":
        collect(wait="--no-wait" not in sys.argv)
    else:
        todo = todo_items(cmd)
        if limit:
            todo = todo[:limit]
        print(f"{cmd}: {len(todo)} items to do with {MODEL}", flush=True)
        if "--direct" in sys.argv:
            unit = int(sys.argv[sys.argv.index("--unit") + 1]) if "--unit" in sys.argv else STAGES[cmd]["unit"]
            run_direct(cmd, todo, unit)
        elif todo:
            # one synchronous request first writes the shared system prompt to the 1-hour cache,
            # so the batch requests read it instead of each paying to write it
            first = STAGES[cmd]["unit"]
            run_direct(cmd, todo[:first], first, workers=1, ttl="1h")
            if todo[first:]:
                submit(cmd, todo[first:])
            if "--no-wait" not in sys.argv:
                collect()
