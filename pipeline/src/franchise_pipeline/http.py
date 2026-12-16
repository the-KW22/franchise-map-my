"""The one HTTP client every fetcher uses: identifying User-Agent, at most 1 request/s per host,
retries with backoff, and every response saved to raw/<run_id>/<brand>.json for replay."""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlsplit

import httpx

from .config import USER_AGENT

RETRY_STATUS = {429, 500, 502, 503, 504}
MAX_BODY_SAVED = 2_000_000  # characters per saved response; bigger bodies are cut in the raw file


class PoliteClient:
    def __init__(
        self,
        run_id: str | int,
        raw_dir: Path | None,
        *,
        min_interval: float = 1.0,
        retries: int = 3,
        backoff: float = 2.0,
        timeout: float = 60.0,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.run_id = str(run_id)
        self.raw_dir = raw_dir
        self.min_interval = min_interval
        self.retries = retries
        self.backoff = backoff
        self._sleep = sleep
        self._clock = clock
        self._last: dict[str, float] = {}
        self._brand: str | None = None
        self._saved: list[dict] = []
        self._client = httpx.Client(
            headers={"User-Agent": USER_AGENT, "Accept": "*/*"},
            timeout=timeout,
            follow_redirects=True,
            transport=transport,
        )

    # --- per-brand raw capture -------------------------------------------------------------
    def begin_brand(self, brand_id: str) -> None:
        self._brand = brand_id
        self._saved = []

    def save_raw(self) -> Path | None:
        if not self.raw_dir or not self._brand:
            return None
        folder = self.raw_dir / self.run_id
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{self._brand}.json"
        path.write_text(json.dumps(self._saved, ensure_ascii=False, indent=1), encoding="utf-8")
        return path

    # --- requests ------------------------------------------------------------------------
    def _wait_turn(self, host: str) -> None:
        last = self._last.get(host)
        if last is not None:
            gap = self.min_interval - (self._clock() - last)
            if gap > 0:
                self._sleep(gap)
        self._last[host] = self._clock()

    def request(self, method: str, url: str, **kwargs) -> httpx.Response:
        host = urlsplit(url).netloc
        for attempt in range(self.retries + 1):
            self._wait_turn(host)
            try:
                resp = self._client.request(method, url, **kwargs)
            except httpx.TransportError:
                if attempt == self.retries:
                    raise
                self._sleep(self.backoff ** (attempt + 1))
                continue
            if resp.status_code in RETRY_STATUS and attempt < self.retries:
                self._sleep(self._retry_delay(resp, attempt))
                continue
            resp.raise_for_status()  # 4xx/final 5xx: fail loudly; never work around a block
            self._record(method, url, resp)
            return resp
        raise AssertionError("unreachable")

    def _retry_delay(self, resp: httpx.Response, attempt: int) -> float:
        after = resp.headers.get("Retry-After", "")
        if after.isdigit():
            return min(float(after), 120.0)
        return self.backoff ** (attempt + 1)

    def note(self, method: str, url: str, status: int, body: str) -> None:
        """Add a response the fetcher built itself (e.g. a file read out of a zip) to the raw file."""
        if self._brand is not None:
            self._saved.append({"method": method, "url": url, "status": status, "body": body})

    def _record(self, method: str, url: str, resp: httpx.Response) -> None:
        if self._brand is None or self.raw_dir is None:
            return
        ctype = resp.headers.get("content-type", "")
        if "json" in ctype or "text" in ctype or "html" in ctype or "xml" in ctype:
            body = resp.text[:MAX_BODY_SAVED]
        else:
            body = f"<{len(resp.content)} bytes of {ctype or 'unknown'}>"
        self._saved.append({"method": method, "url": url, "status": resp.status_code, "body": body})

    def get(self, url: str, **kwargs) -> httpx.Response:
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs) -> httpx.Response:
        return self.request("POST", url, **kwargs)

    def get_range(self, url: str, start: int, end: int) -> bytes:
        """Fetch bytes start..end (inclusive) without saving the body to the raw file.

        A server that answers 200 instead of 206 is sending the whole file, so the body is never
        read. That answer is retried like a 5xx (same pace, same backoff) and then fails with the
        range and status named. Nothing is done to get around it."""
        host = urlsplit(url).netloc
        wanted = f"bytes={start}-{end}"
        for attempt in range(self.retries + 1):
            self._wait_turn(host)
            with self._client.stream("GET", url, headers={"Range": wanted}) as resp:
                if resp.status_code == 206:
                    return resp.read()
                if resp.status_code in RETRY_STATUS | {200} and attempt < self.retries:
                    self._sleep(self._retry_delay(resp, attempt))
                    continue
                resp.raise_for_status()
                raise RuntimeError(
                    f"{url} ignored the Range header ({wanted}, status {resp.status_code})"
                )
        raise AssertionError("unreachable")

    def close(self) -> None:
        self._client.close()
