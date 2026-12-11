"""Readers that hide differences between provider response shapes."""
from __future__ import annotations

import re
from datetime import datetime, timezone


def _int(s):
    if isinstance(s, (int, float)):
        return int(s)
    m = re.search(r"[\d,.]+", str(s or ""))
    if not m:
        return None
    try:
        return int(float(m.group(0).replace(",", "")))
    except ValueError:
        return None


def yt_videos(rec):
    """Yield normalised video dicts from a cached YouTube search record."""
    out = rec.get("output") or {}
    for v in out.get("videos") or []:  # sft free endpoint
        yield {"id": v["id"], "title": v.get("title"), "text": v.get("text"), "channel": (v.get("channel") or {}).get("name"),
               "views": v.get("views"), "comments": v.get("comments"), "posted": v.get("postedAt")}
    for v in out.get("video_results") or []:  # litescrape
        if not v.get("video_id"):
            continue
        yield {"id": v["video_id"], "title": v.get("title"), "text": v.get("description"), "channel": (v.get("channel") or {}).get("name"),
               "views": _int(v.get("views")), "comments": None, "posted": v.get("published_date")}


def tt_videos(rec):
    """Yield normalised video dicts from a cached TikTok search record."""
    out = rec.get("output") or {}
    for v in out.get("videos") or []:  # sft free endpoint
        yield {"id": str(v["id"]), "url": v.get("url"), "author": (v.get("author") or {}).get("handle"), "text": v.get("text"),
               "likes": v.get("likes"), "comments": v.get("comments"), "views": v.get("views"), "posted": v.get("postedAt"), "lang": None}
    for v in (out.get("data") or {}).get("videos") or []:  # anyapi
        ts = v.get("createdUtc")
        posted = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if isinstance(ts, (int, float)) else None
        url = (v.get("url") or "").split("?")[0] or None
        yield {"id": str(v["id"]), "url": url, "author": v.get("authorUserId") or v.get("author"), "text": v.get("caption"),
               "likes": v.get("likes"), "comments": v.get("comments"), "views": v.get("views"), "posted": posted, "lang": v.get("captionLanguage")}
