from __future__ import annotations

from uuid import uuid4

from euler.config import AppConfig
from euler.ingestion.extractor import KnowledgeExtractor
from euler.knowledge_graph.store import SQLiteGraphStore
from euler.llm.base import LLMProvider
from euler.memory.manager import MemoryManager
from euler.models import EpisodeRecord
from euler.planning.task_planner import TaskPlanner
from euler.reasoning.engine import ReasoningEngine
from euler.reflection.engine import ReflectionEngine
from euler.retrieval.engine import HybridRetrievalEngine
from euler.skills.learning import SkillLearningEngine
from euler.tools.sympy_tool import SymPyTool
from euler.verification.engine import VerificationEngine


class EulerAgent:
    def __init__(self, config: AppConfig, llm_provider: LLMProvider):
        self.config = config
        self.store = SQLiteGraphStore(config.sqlite_path)
        retrieval = HybridRetrievalEngine(self.store)
        verification = VerificationEngine(SymPyTool())
        self.reasoning = ReasoningEngine(llm_provider, retrieval, verification)
        self.reflector = ReflectionEngine()
        self.skill_learner = SkillLearningEngine()
        self.extractor = KnowledgeExtractor()
        self.memory = MemoryManager(self.store)
        self.planner = TaskPlanner()

    def run(self, query: str, mode: str | None = None) -> EpisodeRecord:
        selected_mode = self.planner.select_mode(query, mode)
        reasoning = self.reasoning.solve(query, mode=selected_mode)
        reflection = self.reflector.reflect(query=query, result=reasoning)
        skill = self.skill_learner.build_candidate(query, reasoning, reflection)

        for node in self.extractor.extract_from_reasoning(reasoning):
            self.store.upsert_knowledge(node)
        self.memory.persist_reflection(reflection)
        self.memory.persist_skill(skill)

        episode = EpisodeRecord(
            id=f"ep-{uuid4().hex[:12]}",
            mode=selected_mode,
            query=query,
            reasoning_result=reasoning,
            reflection=reflection,
        )
        self.memory.persist_episode(episode)
        return episode

