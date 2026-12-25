from __future__ import annotations

import time
from typing import Any

import httpx

from euler.config import OllamaConfig
from euler.llm.base import ChatMessage, LLMProvider, LLMResponse


class OllamaProvider(LLMProvider):
    def __init__(self, config: OllamaConfig):
        self._config = config
        self._client = httpx.Client(
            base_url=config.base_url.rstrip("/"),
            timeout=config.timeout_seconds,
        )

    def health_check(self) -> tuple[bool, str]:
        try:
            response = self._client.get("/api/tags")
            response.raise_for_status()
            return True, "Ollama service is reachable."
        except Exception as exc:  # noqa: BLE001
            return False, f"Ollama unavailable: {exc}"

    def list_models(self) -> list[str]:
        response = self._client.get("/api/tags")
        response.raise_for_status()
        payload = response.json()
        models = payload.get("models", [])
        return [model.get("name", "") for model in models if model.get("name")]

    def ensure_model_available(self, model: str) -> tuple[bool, str]:
        try:
            models = self.list_models()
        except Exception as exc:  # noqa: BLE001
            return False, f"Failed to query model list: {exc}"
        if model in models:
            return True, f"Model '{model}' is available."
        model_text = ", ".join(models) if models else "(no models)"
        return (
            False,
            f"Model '{model}' not found. Installed models: {model_text}.",
        )

    def generate(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float = 0.2,
        json_mode: bool = False,
    ) -> LLMResponse:
        body: dict[str, Any] = {
            "model": self._config.model,
            "messages": [
                {"role": message.role, "content": message.content} for message in messages
            ],
            "options": {"temperature": temperature},
            "stream": False,
        }
        if json_mode:
            body["format"] = "json"

        start = time.perf_counter()
        response = self._client.post("/api/chat", json=body)
        latency_ms = int((time.perf_counter() - start) * 1000)
        response.raise_for_status()
        payload = response.json()

        message = payload.get("message", {})
        content = message.get("content", "")
        prompt_tokens = int(payload.get("prompt_eval_count", 0))
        completion_tokens = int(payload.get("eval_count", 0))

        return LLMResponse(
            text=content,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            latency_ms=latency_ms,
        )

