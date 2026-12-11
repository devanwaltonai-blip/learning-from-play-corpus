"""Stage 2b - fetch bodies of Reddit posts that search returned without text.

The search endpoint fills body text only for the top-ranked results of each
query. Posts returned without a body are fetched individually when their title
refers to games and uses learning vocabulary together with history / mythology
vocabulary or a tracked game. Capped and ranked; see logs/post_body_selection.json.
"""
from __future__ import annotations

import glob
import json
import os

from common import LOGS, RAW, Monid
from lexicon import DOMAIN_RE, GAME_WORD_RE, LEARN_RE, games_mentioned, is_learning_prompt
import importlib.util
import pathlib

_spec = importlib.util.spec_from_file_location("c1", pathlib.Path(__file__).with_name("01_collect_search.py"))
c1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c1)

OUT = RAW / "post_bodies"
OUT.mkdir(parents=True, exist_ok=True)
CAP = 1000

posts = {}
for f in glob.glob(str(RAW / "search" / "reddit_posts" / "*.json")):
    for p in (json.loads(open(f, encoding="utf-8").read()).get("output") or {}).get("rows") or []:
        x = posts.setdefault(p["id"], dict(p))
        if p.get("text") and not x.get("text"):
            x["text"] = p["text"]

sel = []
for p in posts.values():
    if p.get("text"):
        continue
    t = p.get("title") or ""
    tracked = games_mentioned(t)
    if (tracked or GAME_WORD_RE.search(t)) and LEARN_RE.search(t) and (DOMAIN_RE.search(t) or tracked):
        p["_prompt"] = is_learning_prompt(t)
        sel.append(p)
sel.sort(key=lambda p: (not p["_prompt"], -(p.get("comments") or 0)))
n_eligible = len(sel)
sel = sel[:CAP]
(LOGS / "post_body_selection.json").write_text(json.dumps({"n_posts_without_body": sum(1 for p in posts.values() if not p.get("text")),
                                                           "n_eligible": n_eligible, "n_selected": len(sel)}), encoding="utf-8")
print("posts without body:", sum(1 for p in posts.values() if not p.get("text")), "| eligible:", n_eligible, "| fetching:", len(sel))
m = Monid()


def fn(p):
    f = OUT / f"{p['id']}.json"
    if f.exists():
        return True
    url = p.get("url") or p.get("link")
    for _ in range(2):
        r = m.run("anyapi", "/reddit.post", {"url": url}, max_cost=0.01)
        if r.get("_http") == 200 and r.get("output") is not None:
            d = (r["output"] or {}).get("data") or {}
            f.write_text(json.dumps({"id": p["id"], "found": bool(r["output"].get("found")), "body": d.get("body") or "", "domain": d.get("domain"),
                                     "retrieved_at": c1.now(), "cost_usd": c1.cost_of(r)}, ensure_ascii=False), encoding="utf-8")
            return True
    return False


c1.pool(fn, sel, workers=int(os.environ.get("BODY_WORKERS", 16)), label="post_bodies")
print("balance:", m.balance().get("balance"))
