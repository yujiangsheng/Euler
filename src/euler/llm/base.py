from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class ChatMessage:
    role: str
    content: str


@dataclass
class LLMResponse:
    text: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_ms: int = 0


class LLMProvider(Protocol):
    def health_check(self) -> tuple[bool, str]:
        ...

    def list_models(self) -> list[str]:
        ...

    def ensure_model_available(self, model: str) -> tuple[bool, str]:
        ...

    def generate(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float = 0.2,
        json_mode: bool = False,
    ) -> LLMResponse:
        ...

