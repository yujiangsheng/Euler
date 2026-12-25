from __future__ import annotations

from euler.knowledge_graph.store import SQLiteGraphStore
from euler.models import KnowledgeNode


class HybridRetrievalEngine:
    def __init__(self, store: SQLiteGraphStore):
        self.store = store

    def retrieve(self, query: str, limit: int = 5) -> list[KnowledgeNode]:
        return self.store.search_knowledge(query=query, limit=limit)

