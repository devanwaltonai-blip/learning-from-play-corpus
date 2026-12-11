"""Stage 4c - a fourth, independent judgement from a decision model (TypeSafe Jev).

Jev does not write text: for each question it returns a typed answer with probabilities.
Every item the three coders coded gets two questions, answered independently of each other
and of every other coder:

  include   yes/no  -> probability that the item meets the inclusion criterion
  evidence  choice  -> one of the five evidence types, with a probability for each

These judgements are released as extra columns (jev_p_include, jev_evidence_type, ...) so that
users can rank or threshold items by an independent, graded confidence. They change no code.
Their only effect on selection is the narrow combined-dissent rule in scripts/05_assemble.py.

Usage: python scripts/jev_judge.py [--limit N] [--sample N]

Rows are appended to data/interim/llm/jev_<model>.jsonl, one per item; the stage is resumable.
Text is scrubbed of URLs, handles and e-mail addresses before it is sent (scripts/deid.py).
"""
from __future__ import annotations

import importlib.util
import pathlib
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

from common import ENV, INTERIM, LOGS, append_jsonl
import codebook as CB
from deid import scrub

_spec = importlib.util.spec_from_file_location("c4", pathlib.Path(__file__).with_name("04_code_llm.py"))
c4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c4)

MODEL = "jev-1.14.0"  # pinned version (the jev-latest alias moves)
URL = "https://api.typesafe.ai/v1/systemone"
OUT = INTERIM / "llm" / f"jev_{MODEL}.jsonl"
_lock = threading.Lock()

RULES = ("The thread or video title is context only and never counts as the author's own statement. A real-world referent is required: "
         "Star Wars, Warhammer, Tolkien or a game's invented lore is not history, mythology or culture. Knowing how to play (tactics, units, "
         "builds, mechanics) is not learning about history. Jokes and hyperbole that still make a personal claim count.")
QUESTIONS = {
    "include": {
        "type": "noul",
        "instructions": ("Does the text of this social-media item contain a FIRST-HAND account (the author's own experience, or a specific person they "
                         "directly observed, such as their child, sibling, friend or students) that links PLAYING A VIDEO GAME to real-world history, "
                         "mythology, religion, folklore or culture - through learning, interest, follow-up exploration, formal education, later learning, "
                         "a changed perspective, a grounded judgement about the game's accuracy, a misconception, or an explicit report of NOT learning? " + RULES),
        "criteria": {"true": "The item itself contains such a first-hand account.",
                     "false": "It does not: for example a recommendation or general opinion with no own experience, fictional lore only, gameplay knowledge only, "
                              "learning from a book, film or class with no link to a game, a question, an advertisement, or off-topic text."},
    },
    "evidence": {
        "type": "choice",
        "instructions": "Which single type of evidence does the text of this item contain? Decide what the item text itself supports. If two types apply, choose the one listed first. " + RULES,
        "criteria": dict(CB.EVIDENCE),
    },
}


def state_of(it):
    kind = {"post": "post", "comment": "comment", "video_caption": "video caption", "tweet": "post"}[it["item_type"]]
    st = {"platform": f"{it['platform']} {kind}"}
    if it.get("community"):
        st["community"] = it["community"]
    if it.get("context_title"):
        st["thread_or_video_title_context_only"] = scrub(it["context_title"])[:300]
    if it.get("context_excerpt"):
        st["thread_opening_context_only"] = scrub(it["context_excerpt"])[:300]
    body = scrub((it["title"] + "\n" if it.get("title") else "") + (it.get("text") or ""))
    st["item_text"] = body[:3000] + (" [...truncated]" if len(body) > 3000 else "")
    return st


def judge(it):
    last = None
    for attempt in range(6):
        try:
            r = requests.post(URL, headers={"Authorization": "Bearer " + ENV["TYPESAFE_API_KEY"]},
                              json={"model": MODEL, "state": state_of(it), "questions": QUESTIONS}, timeout=60)
        except requests.RequestException as e:
            last = f"connection: {e}"
            time.sleep(min(30, 2 ** attempt))
            continue
        if r.status_code == 200:
            d = r.json()
            a = d["answers"]
            with _lock:
                append_jsonl(LOGS / "llm_usage.jsonl", [{"stage": "jev_judge", "provider": "typesafe", "model": d.get("model", MODEL),
                                                         "in": d["usage"]["input_tokens"], "cached_in": 0, "out": d["usage"]["output_tokens"]}])
            ev = a["evidence"]
            return {"uid": it["uid"], "h": c4.text_hash(it), "model": d.get("model", MODEL), "p_include": round(a["include"]["noul"], 4),
                    "ev": ev["choice"], "ev_conf": round(ev["confidence"], 4), "ev_probs": {k: round(v, 4) for k, v in ev["probabilities"].items()}}
        last = f"{r.status_code} {r.text[:200]}"
        if r.status_code in (429, 529) or r.status_code >= 500:  # rate limit / overload: wait and retry
            time.sleep(float(r.headers.get("retry-after") or min(30, 2 ** attempt)))
            continue
        break  # 400 / 401 / 422: retrying will not help
    with _lock:
        append_jsonl(LOGS / "llm_errors.jsonl", [{"stage": "jev_judge", "model": MODEL, "uids": [it["uid"]], "error": str(last)[:300]}])
    return None


if __name__ == "__main__":
    items, _ = c4.coding_set()
    done = c4.done_uids(OUT) if OUT.exists() else set()
    todo = [it for it in items if it["uid"] not in done]
    if "--sample" in sys.argv:
        todo = random.Random(c4.SEED).sample(todo, min(int(sys.argv[sys.argv.index("--sample") + 1]), len(todo)))
    if "--limit" in sys.argv:
        todo = todo[:int(sys.argv[sys.argv.index("--limit") + 1])]
    print(f"jev: {len(todo)} items to judge with {MODEL}", flush=True)
    n = ok = 0
    with ThreadPoolExecutor(max_workers=12) as ex:
        for fu in as_completed([ex.submit(judge, it) for it in todo]):
            n += 1
            row = fu.result()
            if row:
                ok += 1
                with _lock:
                    append_jsonl(OUT, [row])
            if n % 500 == 0 or n == len(todo):
                print(f"[jev] {n}/{len(todo)} ok={ok}", flush=True)
