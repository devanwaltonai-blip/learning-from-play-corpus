"""Shared helpers: .env loading, Monid client, TwitterAPI.io client, JSONL IO.

No secrets are written to disk or logs by this module.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path
from typing import Any, Iterable, Iterator

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
INTERIM = DATA / "interim"
RELEASE = ROOT / "release"
LOGS = ROOT / "logs"
for _d in (RAW, INTERIM, RELEASE, LOGS):
    _d.mkdir(parents=True, exist_ok=True)


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    p = ROOT / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    for k, v in env.items():
        os.environ.setdefault(k, v)
    return env


ENV = load_env()


# ----------------------------------------------------------------- JSONL IO
def read_jsonl(path: Path, skip_bad: bool = False) -> Iterator[dict]:
    """skip_bad=True is for append-only logs written by several threads, where a line can be torn."""
    if not Path(path).exists():
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                if not skip_bad:
                    raise


def append_jsonl(path: Path, rows: Iterable[dict]) -> int:
    n = 0
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n


def write_jsonl(path: Path, rows: Iterable[dict]) -> int:
    n = 0
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n


def log_event(name: str, **fields: Any) -> None:
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "event": name, **fields}
    append_jsonl(LOGS / "collection_log.jsonl", [rec])


# ------------------------------------------------------------------- Monid
class Monid:
    BASE = "https://api.monid.ai"

    def __init__(self) -> None:
        key = ENV.get("MONID_API_KEY") or os.environ.get("MONID_API_KEY")
        if not key:
            raise RuntimeError("MONID_API_KEY missing from .env")
        self.s = requests.Session()
        self.s.headers.update({"Authorization": f"Bearer {key}", "Content-Type": "application/json"})

    def _req(self, method: str, path: str, **kw) -> requests.Response:
        for attempt in range(6):
            r = self.s.request(method, self.BASE + path, timeout=kw.pop("timeout", 330), **kw)
            if r.status_code == 429:
                time.sleep(float(r.headers.get("Retry-After", 2 ** attempt)))
                continue
            if r.status_code in (500, 502, 503, 504) and attempt < 3 and method == "GET":
                time.sleep(2 ** attempt)
                continue
            return r
        return r

    def balance(self) -> dict:
        return self._req("GET", "/v1/wallet/balance").json()

    def discover(self, q: str, limit: int = 10) -> dict:
        return self._req("POST", "/v1/discover/endpoints", json={"q": q, "limit": limit}).json()

    def inspect(self, provider: str, endpoint: str) -> dict:
        return self._req("POST", "/v1/inspect", json={"provider": provider, "endpoint": endpoint}).json()

    def run(self, provider: str, endpoint: str, input: dict, max_cost: float | None = None,
            wait: bool = True, poll_s: float = float(os.environ.get("MONID_POLL_S", 8.0)), timeout_s: float = 900.0, tag: str | None = None) -> dict:
        body: dict[str, Any] = {"provider": provider, "endpoint": endpoint, "input": input}
        if max_cost is not None:
            body["maxCost"] = max_cost
        if tag:
            body["tag"] = tag
        r = self._req("POST", "/v1/run", json=body, headers={"idempotency-key": str(uuid.uuid4())})
        try:
            data = r.json()
        except Exception:
            data = {"status": "HTTP_ERROR", "http": r.status_code, "text": r.text[:500]}
        data["_http"] = r.status_code
        if r.status_code == 202 and wait:
            run_id = data.get("runId")
            t0 = time.time()
            while time.time() - t0 < timeout_s:
                time.sleep(poll_s)
                g = self._req("GET", f"/v1/runs/{run_id}")
                try:
                    data = g.json()
                except Exception:
                    continue
                data["_http"] = g.status_code
                if data.get("status") in ("COMPLETED", "FAILED", "TIMED_OUT", "STOPPED", "BLOCKED"):
                    break
        return data


# ----------------------------------------------------------- TwitterAPI.io
class TwitterIO:
    BASE = "https://api.twitterapi.io"

    def __init__(self) -> None:
        key = ENV.get("TWITTERAPI_IO_KEY") or os.environ.get("TWITTERAPI_IO_KEY")
        if not key:
            raise RuntimeError("TWITTERAPI_IO_KEY missing from .env")
        self.s = requests.Session()
        self.s.headers.update({"x-api-key": key})
        self.min_interval = 0.25
        self._last = 0.0

    def get(self, path: str, params: dict) -> requests.Response:
        retries = 0
        while True:
            dt = time.time() - self._last
            if dt < self.min_interval:
                time.sleep(self.min_interval - dt)
            self._last = time.time()
            r = self.s.get(self.BASE + path, params=params, timeout=45)
            if r.status_code == 429:
                # free-tier keys are limited to 1 request / 5 s
                self.min_interval = max(self.min_interval, 5.2)
                time.sleep(5.5)
                retries += 1
                if retries > 8:
                    return r
                continue
            if r.status_code in (500, 502, 503) and retries < 5:
                retries += 1
                time.sleep(min(60, 5 * 2 ** (retries - 1)))
                continue
            return r

    def search(self, query: str, query_type: str = "Latest", max_pages: int = 5) -> Iterator[dict]:
        params = {"query": query, "queryType": query_type}
        for _ in range(max_pages):
            r = self.get("/twitter/tweet/advanced_search", params)
            if r.status_code == 402:
                raise RuntimeError("TwitterAPI.io credits exhausted (402)")
            if r.status_code != 200:
                log_event("twitter_error", status=r.status_code, query=query, body=r.text[:300])
                return
            data = r.json()
            tweets = data.get("tweets") or []
            yield from tweets
            if not data.get("has_next_page") or not data.get("next_cursor") or not tweets:
                return
            params["cursor"] = data["next_cursor"]
