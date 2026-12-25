from __future__ import annotations

import json

from euler.llm.base import ChatMessage, LLMProvider
from euler.models import ReasoningResult, ReasoningStep, VerificationStatus
from euler.retrieval.engine import HybridRetrievalEngine
from euler.verification.engine import VerificationEngine


class ReasoningEngine:
    def __init__(
        self,
        llm: LLMProvider,
        retrieval: HybridRetrievalEngine,
        verification: VerificationEngine,
    ):
        self._llm = llm
        self._retrieval = retrieval
        self._verification = verification

    def solve(self, query: str, mode: str = "solve") -> ReasoningResult:
        retrieved = self._retrieval.retrieve(query, limit=5)
        knowledge_context = "\n".join(
            [f"- [{item.id}] {item.name}: {item.description}" for item in retrieved]
        )

        system_prompt = (
            "You are Euler, a careful mathematician. "
            "Return JSON with keys: answer, proof_sketch, assumptions, confidence. "
            "Mark uncertain results explicitly."
        )
        user_prompt = (
            f"mode={mode}\n"
            f"question={query}\n"
            f"retrieved_knowledge=\n{knowledge_context if knowledge_context else '(none)'}"
        )
        response = self._llm.generate(
            [ChatMessage(role="system", content=system_prompt), ChatMessage(role="user", content=user_prompt)],
            temperature=0.2,
            json_mode=True,
        )
        parsed = self._parse_json_response(response.text)
        answer = parsed.get("answer", response.text)

        verification = self._verification.verify_with_sympy(query=query, answer=answer)
        if verification["success"]:
            status = VerificationStatus.VERIFIED
            confidence = max(0.7, float(parsed.get("confidence", 0.7)))
        else:
            status = VerificationStatus.UNVERIFIED
            confidence = min(0.6, float(parsed.get("confidence", 0.4)))

        steps = [
            ReasoningStep(title="Retrieve Knowledge", content=f"Retrieved {len(retrieved)} nodes."),
            ReasoningStep(title="Generate Candidate Reasoning", content="LLM produced structured answer."),
            ReasoningStep(title="Symbolic Verification", content=verification["message"]),
        ]

        return ReasoningResult(
            query=query,
            answer=answer,
            proof_sketch=parsed.get("proof_sketch", ""),
            assumptions=self._normalize_list(parsed.get("assumptions", [])),
            steps=steps,
            verification_status=status,
            verification_details=verification,
            used_knowledge_ids=[item.id for item in retrieved],
            confidence=confidence,
        )

    def _parse_json_response(self, text: str) -> dict:
        try:
            payload = json.loads(text)
            if isinstance(payload, dict):
                return payload
        except json.JSONDecodeError:
            pass
        return {}

    def _normalize_list(self, value: object) -> list[str]:
        if isinstance(value, list):
            return [str(item) for item in value]
        if isinstance(value, str):
            cleaned = value.strip()
            return [cleaned] if cleaned else []
        return []

