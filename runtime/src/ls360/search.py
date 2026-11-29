from __future__ import annotations

import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request


class SearchError(RuntimeError):
    pass


class BraveSearch:
    """Optional BYO-key web grounding through Brave's LLM Context API."""

    ENDPOINT = "https://api.search.brave.com/res/v1/llm/context"

    def __init__(self, api_key: str | None, timeout: int = 30):
        self.api_key = api_key
        self.timeout = timeout
        self._rate_lock = threading.Lock()
        self._last_request_at = 0.0

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    def search(self, query: str, country: str = "in") -> str:
        if not self.api_key:
            raise SearchError("Web search is not configured. Set LS360_BRAVE_API_KEY with your own Brave Search API key, or disable web research.")
        if not query.strip() or len(query) > 600:
            raise SearchError("Search query must contain 1 to 600 characters.")
        params = urllib.parse.urlencode({"q": query, "country": country, "search_lang": "en", "count": 8, "maximum_number_of_tokens": 4096, "context_threshold_mode": "balanced", "enable_source_metadata": "true"})
        request = urllib.request.Request(f"{self.ENDPOINT}?{params}", headers={"X-Subscription-Token": self.api_key, "Accept": "application/json"})
        # Brave documents a one-request-per-second sliding-window limit.
        # Serialize parallel specialist searches so they do not spend the
        # user's separate search quota on avoidable 429 responses.
        with self._rate_lock:
            wait_seconds = 1.0 - (time.monotonic() - self._last_request_at)
            if wait_seconds > 0:
                time.sleep(wait_seconds)
            self._last_request_at = time.monotonic()
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read(8_000_000).decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read(2000).decode("utf-8", errors="replace")
            raise SearchError(f"Brave Search returned HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise SearchError(f"Web search failed: {exc}") from exc
        grounding = payload.get("grounding", {}).get("generic", [])
        sources = payload.get("sources", {})
        results = []
        for item in grounding:
            url = item.get("url", "")
            meta = sources.get(url, {})
            date = (meta.get("age") or [None, None])[1]
            snippets = "\n".join(str(s) for s in item.get("snippets", []))
            results.append(f"TITLE: {item.get('title', meta.get('title', 'Untitled'))}\nURL: {url}\nDATE: {date or 'Unknown'}\nCONTENT:\n{snippets}")
        return "\n\n---\n\n".join(results) if results else "No relevant web sources were returned."
