"""Stage 1 - keyword search on each platform.

Usage: python scripts/01_collect_search.py [reddit_posts|reddit_comments|youtube|tiktok|x] ...

Every query is cached at data/raw/search/<source>/<sha1>.json, so re-running
resumes rather than re-paying. A manifest row is appended per executed query to
logs/query_manifest.jsonl (source, query, n results, cost, timestamp).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from common import RAW, LOGS, Monid, TwitterIO, append_jsonl, log_event
import config as C

SEARCH = RAW / "search"


def qhash(*parts) -> str:
    return hashlib.sha1("|".join(map(str, parts)).encode("utf-8")).hexdigest()[:16]


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def cost_of(run: dict) -> float:
    rc = (run.get("billing") or {}).get("reportedCost")
    if isinstance(rc, dict) and rc.get("value") is not None:
        v = float(rc["value"])
        return v / 1e6 if rc.get("unit") == "MICRO_DOLLAR" else v
    c = run.get("cost")
    if isinstance(c, dict):
        v = c.get("value")
        if v is None and isinstance(c.get("amount"), dict):
            v = c["amount"].get("value")
        try:
            return float(v or 0)
        except Exception:
            return 0.0
    return 0.0


def run_cached(m: Monid, source: str, qid: str, meta: dict, provider: str, endpoint: str, inp: dict,
               max_cost: float = 0.01) -> dict | None:
    d = SEARCH / source
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{qid}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    r = None
    for attempt in range(3):
        try:
            r = m.run(provider, endpoint, inp, max_cost=max_cost)
        except Exception as ex:  # network
            r = {"status": "EXC", "message": str(ex)[:200], "_http": 0}
        if r.get("status") == "COMPLETED" and r.get("_http") == 200 and r.get("output") is not None:
            break
        if r.get("_http") in (400, 402, 404):
            break
        time.sleep(3 * (attempt + 1))
    ok = r.get("status") == "COMPLETED" and r.get("_http") == 200 and r.get("output") is not None
    rec = {"qid": qid, "source": source, "meta": meta, "provider": provider, "endpoint": endpoint, "input": inp,
           "retrieved_at": now(), "ok": ok, "http": r.get("_http"), "status": r.get("status"),
           "cost_usd": cost_of(r), "run_id": r.get("runId"), "output": r.get("output") if ok else None,
           "error": None if ok else str(r.get("message"))[:300]}
    if ok:
        f.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
    append_jsonl(LOGS / "query_manifest.jsonl", [{k: rec[k] for k in ("qid", "source", "meta", "provider", "endpoint", "retrieved_at", "ok", "http", "cost_usd", "error")}])
    return rec if ok else None


def pool(fn, jobs, workers=6, label=""):
    done = ok = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(fn, j) for j in jobs]
        for fu in as_completed(futs):
            done += 1
            try:
                if fu.result():
                    ok += 1
            except Exception as e:
                log_event("job_exception", label=label, err=str(e)[:200])
            if done % 25 == 0 or done == len(jobs):
                print(f"[{label}] {done}/{len(jobs)} ok={ok}", flush=True)
    return ok


# ----------------------------------------------------------------- job lists
def reddit_post_jobs():
    jobs = []
    for key, name, aliases, cat, cultures, topics in C.game_aliases(2):
        for g in aliases:
            for tpl in C.REDDIT_POST_TEMPLATES:
                ts = topics[:2] if "{t}" in tpl else [""]
                for t in ts:
                    q = tpl.format(g=g, t=t).strip()
                    jobs.append({"query": q, "game": key, "kind": "game_template", "subreddit": "", "sort": "relevance"})
    for q in C.GENERIC_REDDIT_POST_QUERIES:
        for sort in ("relevance", "top", "comments"):
            jobs.append({"query": q, "game": None, "kind": "generic", "subreddit": "", "sort": sort})
    for q, sub in C.SUBREDDIT_QUERIES:
        for sort in ("relevance", "top"):
            jobs.append({"query": q, "game": None, "kind": "subreddit", "subreddit": sub, "sort": sort})
    seen, out = set(), []
    for j in jobs:
        k = (j["query"].lower(), j["subreddit"].lower(), j["sort"])
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def reddit_comment_jobs():
    jobs = []
    for key, name, aliases, cat, cultures, topics in C.game_aliases(1):
        g = aliases[0]
        for tpl in C.REDDIT_COMMENT_TEMPLATES:
            q = tpl.format(g=g, t=topics[0])
            jobs.append({"query": q, "game": key, "kind": "game_template"})
    for q in C.GENERIC_REDDIT_COMMENT_QUERIES:
        jobs.append({"query": q, "game": None, "kind": "generic"})
    return jobs


def youtube_jobs():
    jobs = []
    for key, name, aliases, cat, cultures, topics in C.game_aliases(1):
        g = aliases[0]
        for tpl in C.YOUTUBE_TEMPLATES:
            if "mythology" in tpl and "myth" not in cat:
                continue
            jobs.append({"query": tpl.format(g=g), "game": key, "kind": "game_template"})
    for q in C.GENERIC_YOUTUBE_QUERIES:
        jobs.append({"query": q, "game": None, "kind": "generic"})
    return jobs


def tiktok_jobs():
    jobs = []
    for key, name, aliases, cat, cultures, topics in C.game_aliases(1):
        g = aliases[0]
        for tpl in C.TIKTOK_TEMPLATES:
            jobs.append({"query": tpl.format(g=g, t=topics[0]), "game": key, "kind": "game_template"})
    for q in C.GENERIC_TIKTOK_QUERIES:
        jobs.append({"query": q, "game": None, "kind": "generic"})
    return jobs


def x_jobs():
    jobs = []
    for key, name, aliases, cat, cultures, topics in C.game_aliases(2):
        for g in aliases:
            q = C.X_TEMPLATE.format(g=g)
            if len(q) <= 512:
                jobs.append({"query": q, "game": key, "kind": "game_template"})
    for q in C.GENERIC_X_QUERIES:
        jobs.append({"query": q, "game": None, "kind": "generic"})
    return jobs


# ------------------------------------------------------------------- runners
def do_reddit_posts(m):
    def fn(j):
        inp = {"query": j["query"], "limit": 100, "details": True, "sort": j["sort"], "t": "all"}
        if j["subreddit"]:
            inp["subreddit"] = j["subreddit"]
        return run_cached(m, "reddit_posts", qhash("rp", j["query"], j["subreddit"], j["sort"]), j, "crawl4ai", "/reddit/search", inp)
    jobs = reddit_post_jobs()
    if os.environ.get("REVERSE"):
        jobs = jobs[::-1]
    print("reddit post queries:", len(jobs))
    pool(fn, jobs, workers=6, label="reddit_posts")


def do_reddit_comments(m):
    def fn(j):
        inp = {"queryParams": {"query": j["query"], "filter": "comments", "sort": "relevance", "timeframe": "all", "trim": True}}
        return run_cached(m, "reddit_comment_search", qhash("rc", j["query"]), j, "scrapecreators", "/reddit/search", inp)
    jobs = reddit_comment_jobs()
    print("reddit comment queries:", len(jobs))
    pool(fn, jobs, workers=5, label="reddit_comments")


def do_youtube(m):
    # litescrape: 20 results per call. (The free sft endpoint is capped at 50 calls/hour, so it is not used at scale.)
    def fn(j):
        return run_cached(m, "youtube_search", qhash("yt2", j["query"]), j, "litescrape", "/youtube/search",
                          {"queryParams": {"q": j["query"], "type": "video"}})
    jobs = youtube_jobs()
    print("youtube queries:", len(jobs))
    pool(fn, jobs, workers=6, label="youtube")


def do_tiktok(m):
    # anyapi: ~18 results per page, two pages per query
    def fn(j):
        r1 = run_cached(m, "tiktok_search", qhash("tt2", j["query"], 1), {**j, "page": 1}, "anyapi", "/tiktok.search_keyword", {"query": j["query"]})
        cur = ((r1 or {}).get("output") or {}).get("data", {}) or {}
        if cur.get("nextCursor"):
            run_cached(m, "tiktok_search", qhash("tt2", j["query"], 2), {**j, "page": 2}, "anyapi", "/tiktok.search_keyword",
                       {"query": j["query"], "cursor": cur["nextCursor"]})
        return bool(r1)
    jobs = tiktok_jobs()
    print("tiktok queries:", len(jobs))
    pool(fn, jobs, workers=6, label="tiktok")


def do_x(_m=None, pages_top=3, pages_latest=2):
    t = TwitterIO()
    d = SEARCH / "x_search"
    d.mkdir(parents=True, exist_ok=True)
    jobs = x_jobs()
    print("x queries:", len(jobs))
    total = 0
    for i, j in enumerate(jobs):
        for qtype, pages in (("Top", pages_top), ("Latest", pages_latest)):
            qid = qhash("x", j["query"], qtype)
            f = d / f"{qid}.json"
            if f.exists():
                continue
            try:
                tweets = list(t.search(j["query"], qtype, max_pages=pages))
            except RuntimeError as e:
                print("STOP:", e)
                return
            rec = {"qid": qid, "source": "x_search", "meta": {**j, "queryType": qtype}, "provider": "twitterapi.io",
                   "endpoint": "/twitter/tweet/advanced_search", "retrieved_at": now(), "ok": True,
                   "cost_usd": round(max(len(tweets), 1) * 15 / 100000, 6), "output": {"tweets": tweets}}
            f.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
            append_jsonl(LOGS / "query_manifest.jsonl", [{"qid": qid, "source": "x_search", "meta": rec["meta"], "provider": "twitterapi.io",
                                                         "endpoint": rec["endpoint"], "retrieved_at": rec["retrieved_at"], "ok": True,
                                                         "http": 200, "cost_usd": rec["cost_usd"], "n": len(tweets), "error": None}])
            total += len(tweets)
        if (i + 1) % 10 == 0:
            print(f"[x] {i+1}/{len(jobs)} tweets={total}", flush=True)
    print("[x] done tweets=", total)


def do_x_deep(_m=None, pages_top=10, pages_latest=8):
    """Second pass: second-wave precision queries, and deeper paging for first-pass queries that hit the page cap."""
    t = TwitterIO()
    d = SEARCH / "x_search"
    jobs = [{"query": q, "game": None, "kind": "generic_wave2"} for q in C.GENERIC_X_QUERIES_2 if len(q) <= 512]
    for j in x_jobs():
        for qtype, cap in (("Top", 55), ("Latest", 38)):
            f = d / f"{qhash('x', j['query'], qtype)}.json"
            if f.exists() and len(json.loads(f.read_text(encoding='utf-8'))["output"]["tweets"]) >= cap:
                jobs.append({**j, "kind": j["kind"] + "_deep", "only": qtype})
    print("x deep jobs:", len(jobs))
    total = 0
    for i, j in enumerate(jobs):
        for qtype, pages in (("Top", pages_top), ("Latest", pages_latest)):
            if j.get("only") and j["only"] != qtype:
                continue
            qid = qhash("x_deep", j["query"], qtype)
            f = d / f"{qid}.json"
            if f.exists():
                continue
            try:
                tweets = list(t.search(j["query"], qtype, max_pages=pages))
            except RuntimeError as e:
                print("STOP:", e)
                return
            rec = {"qid": qid, "source": "x_search", "meta": {**j, "queryType": qtype, "max_pages": pages}, "provider": "twitterapi.io",
                   "endpoint": "/twitter/tweet/advanced_search", "retrieved_at": now(), "ok": True,
                   "cost_usd": round(max(len(tweets), 1) * 15 / 100000, 6), "output": {"tweets": tweets}}
            f.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
            total += len(tweets)
        if (i + 1) % 10 == 0:
            print(f"[x_deep] {i+1}/{len(jobs)} tweets={total}", flush=True)
    print("[x_deep] done tweets=", total)


if __name__ == "__main__":
    which = sys.argv[1:] or ["reddit_posts", "reddit_comments", "youtube", "tiktok", "x"]
    m = Monid()
    for w in which:
        {"reddit_posts": do_reddit_posts, "reddit_comments": do_reddit_comments, "youtube": do_youtube,
         "tiktok": do_tiktok, "x": do_x, "x_deep": do_x_deep}[w](m)
    print("balance:", m.balance().get("balance"))
