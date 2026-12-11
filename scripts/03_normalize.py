"""Stage 3 - normalize every raw record into one item schema, de-duplicate, and
apply the lexical pre-screen.

Outputs
  data/interim/items_all.jsonl        every unique item (with native author ids; never released)
  data/interim/candidates.jsonl       items that pass the pre-screen and go to model screening
  logs/flow_counts.json               counts for the selection-flow diagram
"""
from __future__ import annotations

import glob
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone

from common import INTERIM, LOGS, RAW, write_jsonl
from rawshape import tt_videos
from lexicon import GAME_WORD_RE, games_mentioned, is_learning_prompt, lexical_hit

MIN_CHARS = 25
BOT_AUTHORS = {"automoderator", "[deleted]", "none", ""}
REL_RE = re.compile(r"(\d+)\s+(second|minute|hour|day|week|month|year)s?\s+ago", re.I)


def load(pattern):
    for f in glob.glob(str(RAW / pattern)):
        try:
            yield json.loads(open(f, encoding="utf-8").read())
        except Exception:
            continue


def iso(s):
    """Return (iso_utc, precision)."""
    if not s:
        return None, None
    s = str(s)
    try:
        if re.match(r"^\w{3} \w{3} \d", s):  # X: 'Wed Mar 11 20:20:44 +0000 2026'
            d = datetime.strptime(s, "%a %b %d %H:%M:%S %z %Y")
            return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "second"
        d = datetime.fromisoformat(s.replace("Z", "+00:00").replace("+0000", "+00:00"))
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        prec = "day" if (d.hour, d.minute, d.second) == (0, 0, 0) else "second"
        return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), prec
    except Exception:
        return None, None


def rel_to_iso(rel, retrieved_at):
    m = REL_RE.search(rel or "")
    if not m:
        return None, None
    n, unit = int(m.group(1)), m.group(2).lower()
    base = datetime.fromisoformat((retrieved_at or "2026-12-10T00:00:00Z").replace("Z", "+00:00"))
    if unit == "year":
        return f"{base.year - n}-01-01T00:00:00Z", "approx_year"
    if unit == "month":
        y, mo = base.year, base.month - n
        while mo <= 0:
            mo += 12
            y -= 1
        return f"{y}-{mo:02d}-01T00:00:00Z", "approx_month"
    return base.strftime("%Y-%m-%dT00:00:00Z"), "approx_month"


def clean(t):
    t = unicodedata.normalize("NFC", t or "")
    t = t.replace("\r\n", "\n").replace("\r", "\n")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def text_key(t):
    return hashlib.sha1(re.sub(r"\W+", " ", (t or "").lower()).strip().encode("utf-8")).hexdigest()


items: dict[str, dict] = {}
prov = defaultdict(set)


def add(uid, rec, source):
    prov[uid].add(source)
    if uid in items:
        old = items[uid]
        for k, v in rec.items():
            if old.get(k) in (None, "", []) and v not in (None, "", []):
                old[k] = v
        return
    items[uid] = rec


def base(platform, item_type, native_id, **kw):
    r = {"uid": f"{platform}:{item_type}:{native_id}", "platform": platform, "item_type": item_type, "native_id": str(native_id),
         "parent_native_id": None, "thread_native_id": None, "url": None, "author_native": None, "created_at": None,
         "created_precision": None, "title": None, "text": "", "context_title": None, "context_excerpt": None,
         "community": None, "depth": None, "score": None, "n_replies": None, "views": None, "lang": None,
         "thread_is_learning_prompt": False, "retrieved_at": None}
    r.update(kw)
    r["text"] = clean(r["text"])
    return r


# ------------------------------------------------------------------- reddit
post_meta = {}
for rec in load("search/reddit_posts/*.json"):
    for p in (rec.get("output") or {}).get("rows") or []:
        ca, cp = iso(p.get("created"))
        url = p.get("url") or p.get("link")
        post_meta.setdefault(p["id"], {"title": p.get("title"), "text": p.get("text"), "subreddit": p.get("subreddit")})
        if p.get("text") and not post_meta[p["id"]].get("text"):
            post_meta[p["id"]]["text"] = p["text"]
        add(f"reddit:post:{p['id']}", base("reddit", "post", p["id"], thread_native_id=p["id"], url=url, author_native=p.get("author"),
            created_at=ca, created_precision=cp, title=clean(p.get("title")), text=p.get("text") or "", community=p.get("subreddit"),
            depth=0, score=p.get("score"), n_replies=p.get("comments"), retrieved_at=rec.get("retrieved_at"),
            thread_is_learning_prompt=is_learning_prompt(p.get("title") or "")), "reddit_post_search")

# bodies fetched individually for posts that search returned without text (stage 2b)
for rec in load("post_bodies/*.json"):
    uid = f"reddit:post:{rec['id']}"
    if uid in items and rec.get("body") and not items[uid]["text"]:
        items[uid]["text"] = clean(rec["body"])
        prov[uid].add("reddit_post_body_fetch")
        if rec["id"] in post_meta and not post_meta[rec["id"]].get("text"):
            post_meta[rec["id"]]["text"] = rec["body"]

for rec in load("search/reddit_comment_search/*.json"):
    for c in (rec.get("output") or {}).get("comments") or []:
        cid = (c.get("id") or "").replace("t1_", "")
        post = c.get("post") or {}
        pid = (c.get("post_id") or post.get("id") or "").replace("t3_", "")
        ca, cp = iso(c.get("created_at_iso"))
        sub = (c.get("subreddit") or {}).get("name")
        post_meta.setdefault(pid, {"title": post.get("title"), "text": None, "subreddit": sub})
        add(f"reddit:comment:{cid}", base("reddit", "comment", cid, parent_native_id=(c.get("parent_comment_id") or "").replace("t1_", "") or pid,
            thread_native_id=pid, url=c.get("url"), author_native=c.get("author"), created_at=ca, created_precision=cp,
            text=c.get("body") or "", context_title=clean(post.get("title")), community=sub,
            depth=1 if c.get("is_reply_to_comment") else 0, score=c.get("votes"), retrieved_at=rec.get("retrieved_at"),
            thread_is_learning_prompt=is_learning_prompt(post.get("title") or "")), "reddit_comment_search")

for rec in load("threads/reddit/*.json"):
    p = rec["post"]
    pid = p["id"]
    meta = post_meta.get(pid) or {"title": p.get("title"), "text": p.get("text"), "subreddit": p.get("subreddit")}
    prompt = is_learning_prompt(meta.get("title") or "")
    for c in rec.get("comments") or []:
        ca, cp = iso(c.get("created"))
        add(f"reddit:comment:{c['id']}", base("reddit", "comment", c["id"], parent_native_id=c.get("parent"), thread_native_id=pid,
            url=c.get("url"), author_native=c.get("author"), created_at=ca, created_precision=cp, text=c.get("text") or "",
            context_title=clean(meta.get("title")), context_excerpt=clean(meta.get("text") or "")[:400] or None,
            community=meta.get("subreddit") or p.get("subreddit"), depth=c.get("depth"), score=c.get("score"),
            retrieved_at=rec.get("retrieved_at"), thread_is_learning_prompt=prompt), "reddit_thread_harvest")

# fill context for comment-search comments
for it in items.values():
    if it["platform"] == "reddit" and it["item_type"] == "comment":
        meta = post_meta.get(it["thread_native_id"]) or {}
        it["context_title"] = it["context_title"] or clean(meta.get("title"))
        if not it["context_excerpt"] and meta.get("text"):
            it["context_excerpt"] = clean(meta["text"])[:400]

# ------------------------------------------------------------------ youtube
for rec in load("threads/youtube/*.json"):
    v = rec["video"]
    prompt = is_learning_prompt(v.get("title") or "")
    for c in rec.get("comments") or []:
        cid = c.get("comment_id") or c.get("id")
        if not cid:
            continue
        if c.get("_src") == "sft":
            ca, cp = iso(c.get("postedAt"))
            cp = "approx_year" if cp else None  # the free endpoint rounds relative dates
            author = c.get("author")
        elif c.get("_src") == "crawl4ai":
            ca, cp = iso(c.get("published_date")) if c.get("published_date") else rel_to_iso(c.get("published"), rec.get("retrieved_at"))
            a = c.get("author")
            author = (a.get("channel_id") or a.get("id") or a.get("handle") or a.get("name")) if isinstance(a, dict) else a
        else:
            ca, cp = rel_to_iso(c.get("publishedTime"), rec.get("retrieved_at"))
            author = c.get("authorId") or c.get("author")
        add(f"youtube:comment:{cid}", base("youtube", "comment", cid, parent_native_id=v["id"], thread_native_id=v["id"],
            url=f"https://www.youtube.com/watch?v={v['id']}&lc={cid}", author_native=str(author or "").lstrip("@"),
            created_at=ca, created_precision=cp, text=c.get("text") or "", context_title=clean(v.get("title")),
            context_excerpt=clean(v.get("text") or "")[:300] or None, community=v.get("channel") if isinstance(v.get("channel"), str) else (v.get("channel") or {}).get("name"),
            depth=0, score=c.get("likes"), n_replies=c.get("replies"), retrieved_at=rec.get("retrieved_at"),
            thread_is_learning_prompt=prompt), "youtube_comment_harvest")

# ------------------------------------------------------------------- tiktok
for rec in load("search/tiktok_search/*.json"):
    for v in tt_videos(rec):
        ca, cp = iso(v.get("posted"))
        add(f"tiktok:video_caption:{v['id']}", base("tiktok", "video_caption", v["id"], thread_native_id=v["id"], url=v.get("url"),
            author_native=v.get("author"), created_at=ca, created_precision=cp, text=v.get("text") or "", depth=0, score=v.get("likes"),
            n_replies=v.get("comments"), views=v.get("views"), lang=v.get("lang"), retrieved_at=rec.get("retrieved_at")), "tiktok_search")

for rec in load("threads/tiktok/*.json"):
    v = rec["video"]
    prompt = is_learning_prompt(v.get("text") or "")
    for c in rec.get("comments") or []:
        u = c.get("user") if isinstance(c.get("user"), dict) else {}
        author = c.get("authorUserId") or u.get("uid") or u.get("unique_id") or c.get("authorUsername") or c.get("author")
        if isinstance(author, dict):
            author = author.get("handle") or author.get("uniqueId") or author.get("id")
        created = c.get("create_time") or c.get("createdAt") or c.get("createTime") or c.get("postedAt")
        cid = c.get("id") or c.get("cid")
        if not cid:  # trimmed responses omit the comment id: build a stable one
            cid = "s" + hashlib.sha1(f"{v['id']}|{author}|{created}|{c.get('text')}".encode("utf-8")).hexdigest()[:16]
        if isinstance(created, (int, float)):
            created = datetime.fromtimestamp(created, tz=timezone.utc).isoformat()
        ca, cp = iso(created)
        add(f"tiktok:comment:{cid}", base("tiktok", "comment", cid, parent_native_id=v["id"], thread_native_id=v["id"], url=v.get("url"),
            author_native=str(author or ""), created_at=ca, created_precision=cp, text=c.get("text") or "",
            context_title=clean(v.get("text") or "")[:300], community=None, depth=0,
            score=c.get("digg_count") if c.get("digg_count") is not None else (c.get("likes") or c.get("likeCount")),
            n_replies=c.get("reply_comment_total") if c.get("reply_comment_total") is not None else (c.get("replies") or c.get("replyCount")),
            lang=c.get("comment_language") or c.get("language"), retrieved_at=rec.get("retrieved_at"),
            thread_is_learning_prompt=prompt), "tiktok_comment_harvest")

# ------------------------------------------------------------------------ x
for rec in load("search/x_search/*.json"):
    for t in (rec.get("output") or {}).get("tweets") or []:
        if t.get("isRetweet") or t.get("retweeted_tweet"):
            continue
        ca, cp = iso(t.get("createdAt"))
        a = t.get("author") or {}
        q = t.get("quoted_tweet") or {}
        add(f"x:tweet:{t['id']}", base("x", "tweet", t["id"], parent_native_id=t.get("inReplyToId"), thread_native_id=t.get("conversationId"),
            url=t.get("url"), author_native=a.get("id") or a.get("userName"), created_at=ca, created_precision=cp, text=t.get("text") or "",
            context_excerpt=clean(q.get("text") or "")[:300] or None, depth=1 if t.get("isReply") else 0, score=t.get("likeCount"),
            n_replies=t.get("replyCount"), views=t.get("viewCount"), lang=t.get("lang"), retrieved_at=rec.get("retrieved_at")), "x_search")

# -------------------------------------------------------- filter + pre-screen
flow = Counter()
flow["retrieved_unique_items"] = len(items)
by_platform = Counter(i["platform"] for i in items.values())
seen_text = {}
all_rows, cands = [], []
for uid, it in items.items():
    it["sources"] = sorted(prov[uid])
    full = (it["title"] + "\n" if it["title"] else "") + it["text"]
    it["n_chars"] = len(it["text"])
    reason = None
    if it["text"] in ("[deleted]", "[removed]", "[ Removed by Reddit ]") or (not it["text"] and not it["title"]):
        reason = "deleted_or_empty"
    elif str(it["author_native"] or "").lower() in BOT_AUTHORS and it["platform"] == "reddit" and str(it["author_native"] or "").lower() == "automoderator":
        reason = "bot"
    elif len(full) < MIN_CHARS:
        reason = "too_short"
    elif it["lang"] not in (None, "", "en", "und", "qme", "zxx") and it["platform"] == "x":
        reason = "non_english_tag"
    else:
        k = (it["platform"], text_key(full))
        if k in seen_text:
            reason = "duplicate_text"
            items[seen_text[k]]["n_duplicates"] = items[seen_text[k]].get("n_duplicates", 0) + 1
        else:
            seen_text[k] = uid
    it["prescreen_exclusion"] = reason
    it["games_lexical"] = games_mentioned(full + " " + (it["context_title"] or ""))
    lex = lexical_hit(full)
    ctx_ok = it["thread_is_learning_prompt"] and (it["depth"] in (0, None)) and len(it["text"]) >= 40
    # a comment in a learning-prompt thread is a candidate when it is a direct answer; elsewhere it must
    # itself contain learning + domain vocabulary (the game may be named only in the thread title)
    it["prescreen_basis"] = "lexical" if lex else ("prompt_thread_answer" if ctx_ok else None)
    # the item or its thread / video title must refer to games at all
    ctx = full + " " + (it["context_title"] or "") + " " + (it["context_excerpt"] or "")
    game_signal = bool(it["games_lexical"] or GAME_WORD_RE.search(ctx))
    it["is_candidate"] = reason is None and it["prescreen_basis"] is not None and game_signal
    if reason:
        flow[f"excluded_{reason}"] += 1
    elif it["prescreen_basis"] is None:
        flow["excluded_no_lexical_signal"] += 1
    elif not game_signal:
        flow["excluded_no_game_reference"] += 1
    else:
        flow["candidates_to_model_screen"] += 1
        cands.append(it)
    all_rows.append(it)

write_jsonl(INTERIM / "items_all.jsonl", all_rows)
write_jsonl(INTERIM / "candidates.jsonl", cands)
summary = {"flow": dict(flow), "retrieved_by_platform": dict(by_platform),
           "candidates_by_platform": dict(Counter(c["platform"] for c in cands)),
           "candidates_by_type": dict(Counter(c["platform"] + ":" + c["item_type"] for c in cands)),
           "candidates_by_basis": dict(Counter(c["prescreen_basis"] for c in cands)),
           "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
(LOGS / "flow_counts.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
