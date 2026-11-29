from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from .config import Settings


class ProviderError(RuntimeError):
    pass


class ModelClient:
    """Small standard-library HTTP client for user-owned model endpoints."""

    def __init__(self, settings: Settings):
        self.settings = settings

    def generate(self, system: str, user: str) -> str:
        provider = self.settings.provider
        if provider in {"openai", "openai-compatible"}:
            return self._openai_compatible(system, user)
        if provider == "anthropic":
            return self._anthropic(system, user)
        if provider == "gemini":
            return self._gemini(system, user)
        if provider == "ollama":
            return self._ollama(system, user)
        raise ProviderError(f"Provider {provider!r} is not implemented.")

    def _post(self, url: str, body: dict[str, Any], headers: dict[str, str]) -> dict[str, Any]:
        payload = json.dumps(body).encode("utf-8")
        request = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json", **headers}, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=self.settings.timeout_seconds) as response:
                data = response.read(15_000_000)
            return json.loads(data.decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read(3000).decode("utf-8", errors="replace")
            raise ProviderError(f"Provider returned HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise ProviderError(f"Could not complete model request: {exc}") from exc

    def _openai_compatible(self, system: str, user: str) -> str:
        headers = {}
        if self.settings.api_key:
            headers["Authorization"] = f"Bearer {self.settings.api_key}"
        data = self._post(
            f"{self.settings.base_url}/chat/completions",
            {"model": self.settings.model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "temperature": 0.2},
            headers,
        )
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError("OpenAI-compatible endpoint returned an unexpected response shape.") from exc

    def _anthropic(self, system: str, user: str) -> str:
        data = self._post(
            f"{self.settings.base_url}/v1/messages",
            {"model": self.settings.model, "max_tokens": 4096, "system": system, "messages": [{"role": "user", "content": user}]},
            {"x-api-key": self.settings.api_key or "", "anthropic-version": "2023-06-01"},
        )
        try:
            return "\n".join(block["text"] for block in data["content"] if block.get("type") == "text")
        except (KeyError, TypeError) as exc:
            raise ProviderError("Anthropic endpoint returned an unexpected response shape.") from exc

    def _gemini(self, system: str, user: str) -> str:
        url = f"{self.settings.base_url}/models/{self.settings.model}:generateContent"
        data = self._post(
            url,
            {"systemInstruction": {"parts": [{"text": system}]}, "contents": [{"role": "user", "parts": [{"text": user}]}], "generationConfig": {"temperature": 0.2, "maxOutputTokens": 4096}},
            {"x-goog-api-key": self.settings.api_key or ""},
        )
        try:
            return "\n".join(part["text"] for part in data["candidates"][0]["content"]["parts"] if "text" in part)
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError("Gemini endpoint returned an unexpected response shape.") from exc

    def _ollama(self, system: str, user: str) -> str:
        # Local Ollama needs no key. ollama.com cloud access accepts an API key.
        headers = {"Authorization": f"Bearer {self.settings.api_key}"} if self.settings.api_key else {}
        url = f"{self.settings.base_url}/api/chat"
        data = self._post(url, {"model": self.settings.model, "stream": False, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}, headers)
        try:
            return data["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise ProviderError("Ollama endpoint returned an unexpected response shape.") from exc
