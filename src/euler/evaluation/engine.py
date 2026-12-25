from __future__ import annotations

from euler.knowledge_graph.store import SQLiteGraphStore


class EvaluationEngine:
    def __init__(self, store: SQLiteGraphStore):
        self.store = store

    def evaluate_phase1(self) -> dict[str, float]:
        stats = self.store.stats()
        total = stats["knowledge_nodes"] or 1
        verified_ratio = stats["verified_knowledge_nodes"] / total
        return {
            "knowledge_nodes": float(stats["knowledge_nodes"]),
            "verified_ratio": round(verified_ratio, 3),
            "skills": float(stats["skills"]),
            "episodes": float(stats["episodes"]),
        }

