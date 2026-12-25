from __future__ import annotations

from uuid import uuid4

from euler.models import ReasoningResult, ReflectionRecord, SkillCandidate, VerificationStatus


class SkillLearningEngine:
    def build_candidate(
        self,
        query: str,
        result: ReasoningResult,
        reflection: ReflectionRecord,
    ) -> SkillCandidate:
        verified = result.verification_status == VerificationStatus.VERIFIED
        pattern = (
            "equation_solving_with_sympy"
            if result.verification_details.get("method") == "sympy"
            else "llm_reasoning_general"
        )
        return SkillCandidate(
            id=f"skill-{uuid4().hex[:12]}",
            name=f"Skill for: {query[:40]}",
            description=reflection.summary,
            pattern=pattern,
            steps=[
                "Normalize the question.",
                "Retrieve relevant mathematical facts.",
                "Generate candidate reasoning.",
                "Verify with symbolic tools when possible.",
                "Reflect and persist results.",
            ],
            tool_requirements=["sympy"] if verified else [],
            success_rate=0.8 if verified else 0.4,
        )

