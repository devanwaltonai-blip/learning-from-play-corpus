"""De-identification helpers.

Author handles are replaced by a keyed hash (HMAC-SHA256). The key lives in
.secrets/pseudonym_key.txt, is created on first use and must never be released:
without it the pseudonyms cannot be reversed or re-derived from public handles.
"""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets

from common import ROOT

_KEY_FILE = ROOT / ".secrets" / "pseudonym_key.txt"


def _key() -> bytes:
    if not _KEY_FILE.exists():
        _KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
        _KEY_FILE.write_text(secrets.token_hex(32), encoding="utf-8")
    return _KEY_FILE.read_text(encoding="utf-8").strip().encode()


def pseudonym(platform: str, author: str | None, prefix: str = "A") -> str | None:
    if not author or str(author).lower() in ("[deleted]", "none", ""):
        return None
    d = hmac.new(_key(), f"{platform}|{str(author).lower()}".encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{prefix}_{d[:12]}"


def item_pseudo_id(uid: str) -> str:
    d = hmac.new(_key(), uid.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"LFP_{d[:10]}"


URL_RE = re.compile(r"(https?://\S+|www\.\S+)", re.I)
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
REDDIT_USER_RE = re.compile(r"(?<![\w/])/?u/[A-Za-z0-9_-]{2,}")
HANDLE_RE = re.compile(r"(?<!\w)@[A-Za-z0-9_.]{2,}")
PHONE_RE = re.compile(r"(?<!\d)(\+?\d[\d\s().-]{8,}\d)(?!\d)")


def scrub(text: str | None) -> str:
    t = text or ""
    t = URL_RE.sub("[URL]", t)
    t = EMAIL_RE.sub("[EMAIL]", t)
    t = REDDIT_USER_RE.sub("[USER]", t)
    t = HANDLE_RE.sub("[USER]", t)
    t = PHONE_RE.sub(lambda m: "[PHONE]" if sum(ch.isdigit() for ch in m.group(0)) >= 9 else m.group(0), t)
    return t
