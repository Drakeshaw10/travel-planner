"""The only network code in the data build: fetch once, save, reuse.

Why cache every response on disk:
- Re-running the build (after changing a rule or an override) costs no API
  quota and gives exactly the same inputs, so the output only changes because
  the rules changed. That makes the build reproducible and reviewable.
- `offline=True` refuses to touch the network at all, so a run can be
  guaranteed free.

API keys are never part of the cache file name or contents.
"""

import hashlib
import json
import time
from pathlib import Path
from urllib.parse import urlencode

import httpx

# Wikimedia asks every client to identify itself with a contact point.
USER_AGENT = "MoodyTripPlanner-databuild/0.1 (+https://github.com/Drakeshaw10/travel-planner)"
SECRET_PARAMS = {"apiKey", "api_key", "key"}


class OfflineMiss(RuntimeError):
    """Raised in offline mode when a response isn't in the cache yet."""


class CachedHttp:
    def __init__(self, cache_dir: Path, *, offline: bool = False, min_interval: float = 0.3,
                 client: httpx.Client | None = None):
        self.cache_dir = cache_dir
        self.offline = offline
        self.min_interval = min_interval  # seconds between real requests: be polite
        self.client = client or httpx.Client(timeout=60, follow_redirects=True,
                                             headers={"User-Agent": USER_AGENT})
        self.requests_made = 0
        self._last = 0.0

    def _path(self, url: str, params: dict | None, suffix: str) -> Path:
        public = {k: v for k, v in (params or {}).items() if k not in SECRET_PARAMS}
        key = url + "?" + urlencode(sorted(public.items()))
        return self.cache_dir / f"{hashlib.sha256(key.encode()).hexdigest()[:24]}{suffix}"

    def _fetch(self, url: str, params: dict | None, pace: float | None = None) -> httpx.Response:
        if self.offline:
            raise OfflineMiss(f"not cached (offline run): {url}")
        # `pace` lets one source ask for more spacing than the default.
        wait = max(self.min_interval, pace or 0) - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        response = self.client.get(url, params=params)
        self._last = time.monotonic()
        self.requests_made += 1
        response.raise_for_status()
        return response

    def get_json(self, url: str, params: dict | None = None, pace: float | None = None):
        path = self._path(url, params, ".json")
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        data = self._fetch(url, params, pace).json()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")
        return data

    def get_text(self, url: str, params: dict | None = None) -> str:
        path = self._path(url, params, ".txt")
        if path.exists():
            return path.read_text(encoding="utf-8")
        text = self._fetch(url, params).text
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return text
