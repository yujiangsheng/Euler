from __future__ import annotations

from uuid import uuid4

from euler.models import KnowledgeNode, KnowledgeType, ReasoningResult


class KnowledgeExtractor:
    def extract_from_reasoning(self, result: ReasoningResult) -> list[KnowledgeNode]:
        name = f"Result for: {result.query[:60]}"
        return [
            KnowledgeNode(
                id=f"kn-{uuid4().hex[:12]}",
                entity_type=KnowledgeType.PROPOSITION,
                name=name,
                description=result.answer,
                premises=result.assumptions,
                domain="problem_solving",
                source="reasoning_result",
                verification_status=result.verification_status,
                confidence=result.confidence,
                confidence_source="reasoning_engine",
            )
        ]

