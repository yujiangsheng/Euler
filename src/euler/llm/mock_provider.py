from __future__ import annotations

import json
import re

import sympy as sp

from euler.llm.base import ChatMessage, LLMProvider, LLMResponse


class MockProvider(LLMProvider):
    def __init__(self, response_text: str | None = None):
        self._response_text = response_text

    def health_check(self) -> tuple[bool, str]:
        return True, "mock provider ok"

    def list_models(self) -> list[str]:
        return ["mock-model"]

    def ensure_model_available(self, model: str) -> tuple[bool, str]:
        return True, f"{model} available in mock"

    def generate(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float = 0.2,
        json_mode: bool = False,
    ) -> LLMResponse:
        if self._response_text is not None:
            return LLMResponse(text=self._response_text, latency_ms=5)

        query = messages[-1].content
        answer = self._build_answer(query)
        payload = {
            "answer": answer,
            "proof_sketch": "Use direct algebraic transformation.",
            "assumptions": ["All variables are real numbers."],
            "confidence": 0.8 if answer != "Unable to solve in mock mode." else 0.4,
        }
        text = json.dumps(payload, ensure_ascii=False) if json_mode else payload["answer"]
        return LLMResponse(text=text, latency_ms=5)

    def _build_answer(self, prompt: str) -> str:
        question_match = re.search(r"question=(.+)", prompt)
        question = question_match.group(1).strip() if question_match else prompt
        if "=" not in question:
            return f"Mock answer for: {question[:80]}"
        lhs_raw, rhs_raw = question.split("=", 1)
        x = sp.Symbol("x")
        try:
            eq = sp.Eq(sp.sympify(lhs_raw.replace("^", "**")), sp.sympify(rhs_raw.replace("^", "**")))
            solutions = sp.solve(eq, x)
            if not solutions:
                return "No real solution."
            joined = " or ".join(f"x={sp.simplify(s)}" for s in solutions)
            return joined
        except Exception:  # noqa: BLE001
            return "Unable to solve in mock mode."

