from __future__ import annotations

from euler.models import ReasoningResult, ReflectionRecord, VerificationStatus


class ReflectionEngine:
    def reflect(self, query: str, result: ReasoningResult) -> ReflectionRecord:
        success = result.verification_status in {
            VerificationStatus.VERIFIED,
            VerificationStatus.PARTIALLY_VERIFIED,
        }

        if success:
            summary = "Reasoning completed with at least partial verification."
            failures: list[str] = []
            improvements = ["Capture this proof pattern as reusable skill."]
        else:
            summary = "Reasoning produced an answer but verification is incomplete."
            failures = ["The conclusion is not fully verified."]
            improvements = [
                "Try alternative strategy (induction/contradiction/case analysis).",
                "Collect stronger symbolic checks or formal proofs.",
            ]

        return ReflectionRecord(
            task_query=query,
            success=success,
            summary=summary,
            failures=failures,
            improvements=improvements,
        )

