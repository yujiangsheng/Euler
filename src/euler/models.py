from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


class VerificationStatus(str, Enum):
    UNVERIFIED = "unverified"
    PARTIALLY_VERIFIED = "partially_verified"
    VERIFIED = "verified"


class ReasoningStep(BaseModel):
    title: str
    content: str


class ReasoningResult(BaseModel):
    query: str
    answer: str
    proof_sketch: str = ""
    assumptions: list[str] = Field(default_factory=list)
    steps: list[ReasoningStep] = Field(default_factory=list)
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    verification_details: dict[str, Any] = Field(default_factory=dict)
    used_knowledge_ids: list[str] = Field(default_factory=list)
    confidence: float = 0.3
    created_at: datetime = Field(default_factory=utc_now)


class KnowledgeType(str, Enum):
    DEFINITION = "Definition"
    PROPOSITION = "Proposition"
    THEOREM = "Theorem"
    PROOF = "Proof"
    FORMULA = "Formula"
    PROBLEM = "Problem"
    SOLUTION = "Solution"
    EXAMPLE = "Example"
    COUNTEREXAMPLE = "Counterexample"
    MATHEMATICAL_SKILL = "MathematicalSkill"


class KnowledgeNode(BaseModel):
    id: str
    entity_type: KnowledgeType
    name: str
    description: str
    latex: str | None = None
    logic_expression: str | None = None
    lean_expression: str | None = None
    premises: list[str] = Field(default_factory=list)
    domain: str = "general_mathematics"
    related_entities: list[str] = Field(default_factory=list)
    source: str = "agent_generated"
    version: int = 1
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    confidence: float = 0.3
    confidence_source: str = "llm_estimate"
    dependencies: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class ReflectionRecord(BaseModel):
    task_query: str
    success: bool
    summary: str
    failures: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)


class SkillCandidate(BaseModel):
    id: str
    name: str
    description: str
    pattern: str
    steps: list[str]
    tool_requirements: list[str] = Field(default_factory=list)
    success_rate: float = 0.5
    created_at: datetime = Field(default_factory=utc_now)


class EpisodeRecord(BaseModel):
    id: str
    mode: str
    query: str
    reasoning_result: ReasoningResult
    reflection: ReflectionRecord
    created_at: datetime = Field(default_factory=utc_now)

