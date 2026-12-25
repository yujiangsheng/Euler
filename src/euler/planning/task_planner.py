from __future__ import annotations


class TaskPlanner:
    def select_mode(self, query: str, explicit_mode: str | None = None) -> str:
        if explicit_mode:
            return explicit_mode
        text = query.lower()
        if "prove" in text or "证明" in query:
            return "prove"
        return "solve"

