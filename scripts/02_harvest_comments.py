"""Stage 2 - harvest comment threads under the posts / videos found in stage 1.

Usage: python scripts/02_harvest_comments.py [reddit|youtube|tiktok] ...

Selection rules (recorded in logs/harvest_selection.json):
  reddit  - threads whose title+body pass the lexical screen or whose title is a
            learning prompt, >= 3 comments, ranked by (prompt first, n comments).
  youtube - videos whose title mentions a tracked game or history/mythology and
            games; page 1 of top comments for all, deeper pages for productive ones.
  tiktok  - videos with >= 5 comments whose caption passes the same test.
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys
import time

from common import RAW, LOGS, Monid, append_jsonl
from lexicon import DOMAIN_RE, GAME_WORD_RE, LEARN_RE, QUESTION_PROMPT_RE, STRICT_DOMAIN_RE, games_mentioned, is_generic_learning_prompt, is_learning_prompt, lexical_hit
from rawshape import tt_videos, yt_videos
import importlib.util
import pathlib

_spec = importlib.util.spec_from_file_location("c1", pathlib.Path(__file__).with_name("01_collect_search.py"))
c1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c1)

THREADS = RAW / "threads"
MAX_REDDIT_THREADS = 1300
MAX_GENERIC_PROMPT_THREADS = 60
MAX_YT_VIDEOS = 1100
YT_LIMIT = 100             # top comments per video
YT_LIMIT_PROMPT = 300      # ... for videos whose title is a learning prompt
MAX_TT_VIDEOS = 300


def load_search(source):
    for f in glob.glob(str(RAW / "search" / source / "*.json")):
        yield json.loads(open(f, encoding="utf-8").read())


def cached(source, key):
    f = THREADS / source / f"{key}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def save(source, key, rec):
    d = THREADS / source
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{key}.json").write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")


def run_once(m, provider, endpoint, inp, max_cost=0.01, tries=3):
    r = {}
    for a in range(tries):
        try:
            r = m.run(provider, endpoint, inp, max_cost=max_cost)
        except Exception as ex:
            r = {"status": "EXC", "message": str(ex)[:200], "_http": 0}
        if r.get("status") == "COMPLETED" and r.get("_http") == 200 and r.get("output") is not None:
            return r, True
        if r.get("_http") in (400, 402, 404):
            break
        time.sleep(2 * (a + 1))
    return r, False


def manifest(source, key, ok, cost, n, endpoint, err=None):
    append_jsonl(LOGS / "harvest_manifest.jsonl", [{"source": source, "key": key, "ok": ok, "cost_usd": cost, "n": n,
                                                   "endpoint": endpoint, "retrieved_at": c1.now(), "error": err}])


# ---------------------------------------------------------------------- reddit
def select_reddit():
    posts = {}
    for rec in load_search("reddit_posts"):
        for r in (rec.get("output") or {}).get("rows") or []:
            p = posts.setdefault(r["id"], dict(r, n_queries=0))
            p["n_queries"] += 1
            if r.get("text") and not p.get("text"):
                p["text"] = r["text"]
    for f in glob.glob(str(RAW / "post_bodies" / "*.json")):  # bodies fetched in stage 2b
        b = json.loads(open(f, encoding="utf-8").read())
        if b.get("body") and b["id"] in posts and not posts[b["id"]].get("text"):
            posts[b["id"]]["text"] = b["body"]
    for rec in load_search("reddit_comment_search"):
        for c in (rec.get("output") or {}).get("comments") or []:
            post = c.get("post") or {}
            pid = (post.get("id") or "").replace("t3_", "")
            if pid and pid not in posts:
                posts[pid] = {"id": pid, "title": post.get("title"), "text": None, "comments": post.get("num_comments") or 0,
                              "url": post.get("url"), "subreddit": (c.get("subreddit") or {}).get("name"), "score": post.get("votes"),
                              "created": post.get("created_at_iso"), "n_queries": 1, "via_comment_search": True}
    sel = []
    for p in posts.values():
        title, body = p.get("title") or "", p.get("text") or ""
        full = title + "\n" + body
        ncom = p.get("comments") or 0
        if ncom < 3:
            continue
        head = title + "\n" + body[:600]
        tracked_title = bool(games_mentioned(title))
        game_ref = bool(games_mentioned(head) or GAME_WORD_RE.search(head))
        prompt = is_learning_prompt(title)
        hit = lexical_hit(head) and game_ref
        generic = (not prompt) and bool(QUESTION_PROMPT_RE.search(title)) and bool(re.search(r"video ?games?|\bgames?\b|gaming", title, re.I))
        # tier 1: history / mythology learning prompts; tier 2: posts that are themselves accounts;
        # tier 3: large generic "what did games teach you" question threads (only lexical matches are kept later)
        tier = 1 if prompt else (2 if hit else (3 if generic and ncom >= 150 else None))
        if tier is None:
            continue
        p["is_prompt"], p["lex_hit"], p["tier"] = prompt, hit, tier
        # title relevance: tracked game + learning word + strict domain word in the title
        p["title_score"] = int(tracked_title) + int(bool(LEARN_RE.search(title))) + int(bool(STRICT_DOMAIN_RE.search(title)))
        sel.append(p)
    sel.sort(key=lambda p: (p["tier"], -p["title_score"], -min(p.get("comments") or 0, 3000)))
    t3 = [p for p in sel if p["tier"] == 3][:MAX_GENERIC_PROMPT_THREADS]
    sel = [p for p in sel if p["tier"] < 3][:MAX_REDDIT_THREADS - len(t3)] + t3
    return posts, sel


def do_reddit(m):
    posts, sel = select_reddit()
    print(f"reddit: {len(posts)} unique posts, {len(sel)} threads selected; by tier: {sorted(__import__('collections').Counter(p['tier'] for p in sel).items())}")
    (LOGS / "harvest_selection_reddit.json").write_text(json.dumps(
        {"n_posts": len(posts), "n_selected": len(sel), "selected": [{k: p.get(k) for k in ("id", "title", "subreddit", "comments", "tier", "is_prompt", "lex_hit")} for p in sel]},
        ensure_ascii=False), encoding="utf-8")

    def fn(p):
        if cached("reddit", p["id"]):
            return True
        url = p.get("url") or p.get("link") or f"https://www.reddit.com/comments/{p['id']}/"
        rows, cost, cursor = [], 0.0, None
        pages = 3 if (p["tier"] == 1 and (p.get("comments") or 0) > 500) else 1
        for _ in range(pages):
            inp = {"url": url, "limit": 500, "sort": "top"}
            if cursor:
                inp["cursor"] = cursor
            r, ok = run_once(m, "crawl4ai", "/reddit/post-comments", inp)
            if not ok:
                if not rows:
                    manifest("reddit", p["id"], False, 0, 0, "crawl4ai/reddit/post-comments", str(r.get("message"))[:200])
                    return False
                break
            out = r["output"]
            cost += c1.cost_of(r)
            rows += out.get("rows") or []
            cursor = out.get("next_cursor") or (out.get("data") or {}).get("next_cursor")
            if not cursor:
                break
        save("reddit", p["id"], {"post": p, "comments": rows, "retrieved_at": c1.now(), "cost_usd": cost})
        manifest("reddit", p["id"], True, cost, len(rows), "crawl4ai/reddit/post-comments")
        return True

    if os.environ.get("REVERSE"):
        sel = sel[::-1]
    c1.pool(fn, sel, workers=8, label="reddit_threads")


# --------------------------------------------------------------------- youtube
def select_youtube():
    vids = {}
    for rec in load_search("youtube_search"):
        for v in yt_videos(rec):
            x = vids.setdefault(v["id"], dict(v, n_queries=0, queries=[]))
            x["n_queries"] += 1
            x["queries"].append(rec["meta"]["query"])
    sel = []
    for v in vids.values():
        t = (v.get("title") or "") + " " + (v.get("text") or "")
        topical = bool(DOMAIN_RE.search(t)) and bool(games_mentioned(t) or GAME_WORD_RE.search(t))
        popular = (v.get("comments") or 0) >= 20 or (v.get("comments") is None and (v.get("views") or 0) >= 5000)
        if topical and popular:
            v["is_prompt"] = is_learning_prompt(v.get("title") or "")
            sel.append(v)
    sel.sort(key=lambda v: (not v["is_prompt"], -(v.get("n_queries") or 0), -(v.get("views") or 0)))
    return vids, sel[:MAX_YT_VIDEOS]


def do_youtube(m):
    vids, sel = select_youtube()
    print(f"youtube: {len(vids)} unique videos, {len(sel)} selected")
    (LOGS / "harvest_selection_youtube.json").write_text(json.dumps(
        {"n_videos": len(vids), "n_selected": len(sel), "selected": [{k: v.get(k) for k in ("id", "title", "comments", "views", "is_prompt")} for v in sel]},
        ensure_ascii=False), encoding="utf-8")

    def fn(v):
        if cached("youtube", v["id"]):
            return True
        # top comments, ranked by YouTube; more for videos whose title is itself a learning prompt
        limit = YT_LIMIT_PROMPT if v.get("is_prompt") else YT_LIMIT
        src = "crawl4ai/youtube/comments"
        r, ok = run_once(m, "crawl4ai", "/youtube/comments", {"video": v["id"], "limit": limit, "timeout": 110}, tries=2)
        if not ok:
            manifest("youtube", v["id"], False, 0, 0, src, str(r.get("message"))[:200])
            return False
        comments = [dict(c, _src="crawl4ai") for c in (r["output"].get("rows") or [])]
        save("youtube", v["id"], {"video": v, "comments": comments, "retrieved_at": c1.now(), "cost_usd": c1.cost_of(r)})
        manifest("youtube", v["id"], True, c1.cost_of(r), len(comments), src)
        return True

    c1.pool(fn, sel, workers=10, label="youtube_comments")


# ---------------------------------------------------------------------- tiktok
def select_tiktok():
    vids = {}
    for rec in load_search("tiktok_search"):
        for v in tt_videos(rec):
            x = vids.setdefault(v["id"], dict(v, n_queries=0, queries=[]))
            x["n_queries"] += 1
            x["queries"].append(rec["meta"]["query"])
    sel = []
    for v in vids.values():
        t = v.get("text") or ""
        topical = bool(DOMAIN_RE.search(t)) and bool(games_mentioned(t) or GAME_WORD_RE.search(t))
        if topical and (v.get("comments") or 0) >= 5 and v.get("url"):
            sel.append(v)
    sel.sort(key=lambda v: (-(v.get("n_queries") or 0), -(v.get("comments") or 0)))
    return vids, sel[:MAX_TT_VIDEOS]


def do_tiktok(m):
    vids, sel = select_tiktok()
    print(f"tiktok: {len(vids)} unique videos, {len(sel)} selected")
    (LOGS / "harvest_selection_tiktok.json").write_text(json.dumps(
        {"n_videos": len(vids), "n_selected": len(sel), "selected": [{k: v.get(k) for k in ("id", "text", "comments", "views")} for v in sel]},
        ensure_ascii=False), encoding="utf-8")

    def fn(v):
        if cached("tiktok", v["id"]):
            return True
        # scrapecreators answers synchronously (the cheaper anyapi route became asynchronous and ~70 s per call)
        src = "scrapecreators/tiktok/video-comments"
        r, ok = run_once(m, "scrapecreators", "/tiktok/video-comments", {"queryParams": {"url": v["url"], "trim": True}}, tries=2)
        if not ok or not isinstance(r["output"].get("comments"), list):
            manifest("tiktok", v["id"], False, 0, 0, src, str(r.get("message"))[:200])
            return False
        comments = [dict(c, _src="scrapecreators") for c in r["output"]["comments"]]
        save("tiktok", v["id"], {"video": v, "comments": comments, "retrieved_at": c1.now(), "cost_usd": c1.cost_of(r)})
        manifest("tiktok", v["id"], True, c1.cost_of(r), len(comments), src)
        return True

    c1.pool(fn, sel, workers=8, label="tiktok_comments")


if __name__ == "__main__":
    which = sys.argv[1:] or ["reddit", "youtube", "tiktok"]
    m = Monid()
    for w in which:
        {"reddit": do_reddit, "youtube": do_youtube, "tiktok": do_tiktok}[w](m)
    print("balance:", m.balance().get("balance"))
