from __future__ import annotations

from euler.knowledge_graph.store import SQLiteGraphStore
from euler.models import EpisodeRecord, ReflectionRecord, SkillCandidate


class MemoryManager:
    def __init__(self, store: SQLiteGraphStore):
        self.store = store

    def persist_episode(self, episode: EpisodeRecord) -> None:
        self.store.save_episode(episode)

    def persist_reflection(self, reflection: ReflectionRecord) -> None:
        self.store.save_reflection(reflection)

    def persist_skill(self, skill: SkillCandidate) -> None:
        self.store.save_skill(skill)

