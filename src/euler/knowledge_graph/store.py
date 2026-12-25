from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from euler.models import EpisodeRecord, KnowledgeNode, ReflectionRecord, SkillCandidate


class SQLiteGraphStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                PRAGMA foreign_keys = ON;
                CREATE TABLE IF NOT EXISTS knowledge_nodes (
                    id TEXT PRIMARY KEY,
                    entity_type TEXT NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL,
                    latex TEXT,
                    logic_expression TEXT,
                    lean_expression TEXT,
                    premises TEXT NOT NULL,
                    domain TEXT NOT NULL,
                    related_entities TEXT NOT NULL,
                    source TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    verification_status TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    confidence_source TEXT NOT NULL,
                    dependencies TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_fts USING fts5(
                    id UNINDEXED,
                    name,
                    description,
                    domain
                );
                CREATE TABLE IF NOT EXISTS knowledge_edges (
                    src_id TEXT NOT NULL,
                    relation TEXT NOT NULL,
                    dst_id TEXT NOT NULL,
                    UNIQUE(src_id, relation, dst_id)
                );
                CREATE TABLE IF NOT EXISTS episodes (
                    id TEXT PRIMARY KEY,
                    mode TEXT NOT NULL,
                    query TEXT NOT NULL,
                    reasoning_result_json TEXT NOT NULL,
                    reflection_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS reflections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_query TEXT NOT NULL,
                    success INTEGER NOT NULL,
                    summary TEXT NOT NULL,
                    failures TEXT NOT NULL,
                    improvements TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS skills (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL,
                    pattern TEXT NOT NULL,
                    steps TEXT NOT NULL,
                    tool_requirements TEXT NOT NULL,
                    success_rate REAL NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def upsert_knowledge(self, node: KnowledgeNode) -> None:
        payload = node.model_dump()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO knowledge_nodes(
                    id, entity_type, name, description, latex, logic_expression, lean_expression,
                    premises, domain, related_entities, source, version, verification_status,
                    confidence, confidence_source, dependencies, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    entity_type = excluded.entity_type,
                    name = excluded.name,
                    description = excluded.description,
                    latex = excluded.latex,
                    logic_expression = excluded.logic_expression,
                    lean_expression = excluded.lean_expression,
                    premises = excluded.premises,
                    domain = excluded.domain,
                    related_entities = excluded.related_entities,
                    source = excluded.source,
                    version = excluded.version,
                    verification_status = excluded.verification_status,
                    confidence = excluded.confidence,
                    confidence_source = excluded.confidence_source,
                    dependencies = excluded.dependencies,
                    updated_at = excluded.updated_at
                """,
                (
                    payload["id"],
                    payload["entity_type"],
                    payload["name"],
                    payload["description"],
                    payload["latex"],
                    payload["logic_expression"],
                    payload["lean_expression"],
                    json.dumps(payload["premises"], ensure_ascii=False),
                    payload["domain"],
                    json.dumps(payload["related_entities"], ensure_ascii=False),
                    payload["source"],
                    payload["version"],
                    payload["verification_status"],
                    payload["confidence"],
                    payload["confidence_source"],
                    json.dumps(payload["dependencies"], ensure_ascii=False),
                    payload["created_at"].isoformat(),
                    payload["updated_at"].isoformat(),
                ),
            )
            conn.execute(
                "DELETE FROM knowledge_fts WHERE id = ?",
                (payload["id"],),
            )
            conn.execute(
                "INSERT INTO knowledge_fts(id, name, description, domain) VALUES (?, ?, ?, ?)",
                (payload["id"], payload["name"], payload["description"], payload["domain"]),
            )

    def search_knowledge(self, query: str, limit: int = 5) -> list[KnowledgeNode]:
        with self._connect() as conn:
            try:
                rows = conn.execute(
                    """
                    SELECT n.*
                    FROM knowledge_fts f
                    JOIN knowledge_nodes n ON n.id = f.id
                    WHERE knowledge_fts MATCH ?
                    LIMIT ?
                    """,
                    (query, limit),
                ).fetchall()
            except sqlite3.OperationalError:
                rows = []
            if not rows:
                rows = conn.execute(
                    """
                    SELECT *
                    FROM knowledge_nodes
                    WHERE name LIKE ? OR description LIKE ?
                    ORDER BY updated_at DESC
                    LIMIT ?
                    """,
                    (f"%{query}%", f"%{query}%", limit),
                ).fetchall()
        return [self._row_to_knowledge(row) for row in rows]

    def list_knowledge(self, limit: int = 20) -> list[KnowledgeNode]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM knowledge_nodes ORDER BY updated_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [self._row_to_knowledge(row) for row in rows]

    def add_edge(self, src_id: str, relation: str, dst_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO knowledge_edges(src_id, relation, dst_id) VALUES (?, ?, ?)",
                (src_id, relation, dst_id),
            )

    def save_reflection(self, reflection: ReflectionRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO reflections(task_query, success, summary, failures, improvements, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    reflection.task_query,
                    int(reflection.success),
                    reflection.summary,
                    json.dumps(reflection.failures, ensure_ascii=False),
                    json.dumps(reflection.improvements, ensure_ascii=False),
                    reflection.created_at.isoformat(),
                ),
            )

    def save_skill(self, skill: SkillCandidate) -> None:
        payload = skill.model_dump()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO skills(
                    id, name, description, pattern, steps, tool_requirements, success_rate, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["id"],
                    payload["name"],
                    payload["description"],
                    payload["pattern"],
                    json.dumps(payload["steps"], ensure_ascii=False),
                    json.dumps(payload["tool_requirements"], ensure_ascii=False),
                    payload["success_rate"],
                    payload["created_at"].isoformat(),
                ),
            )

    def list_skills(self, limit: int = 50) -> list[SkillCandidate]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM skills ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        skills: list[SkillCandidate] = []
        for row in rows:
            skills.append(
                SkillCandidate(
                    id=row["id"],
                    name=row["name"],
                    description=row["description"],
                    pattern=row["pattern"],
                    steps=json.loads(row["steps"]),
                    tool_requirements=json.loads(row["tool_requirements"]),
                    success_rate=row["success_rate"],
                    created_at=row["created_at"],
                )
            )
        return skills

    def save_episode(self, episode: EpisodeRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO episodes(
                    id, mode, query, reasoning_result_json, reflection_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    episode.id,
                    episode.mode,
                    episode.query,
                    episode.reasoning_result.model_dump_json(),
                    episode.reflection.model_dump_json(),
                    episode.created_at.isoformat(),
                ),
            )

    def latest_reflection(self) -> ReflectionRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM reflections ORDER BY id DESC LIMIT 1"
            ).fetchone()
        if row is None:
            return None
        return ReflectionRecord(
            task_query=row["task_query"],
            success=bool(row["success"]),
            summary=row["summary"],
            failures=json.loads(row["failures"]),
            improvements=json.loads(row["improvements"]),
            created_at=row["created_at"],
        )

    def stats(self) -> dict[str, int]:
        with self._connect() as conn:
            node_count = conn.execute("SELECT COUNT(*) FROM knowledge_nodes").fetchone()[0]
            verified_count = conn.execute(
                "SELECT COUNT(*) FROM knowledge_nodes WHERE verification_status = 'verified'"
            ).fetchone()[0]
            skill_count = conn.execute("SELECT COUNT(*) FROM skills").fetchone()[0]
            episode_count = conn.execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
        return {
            "knowledge_nodes": node_count,
            "verified_knowledge_nodes": verified_count,
            "skills": skill_count,
            "episodes": episode_count,
        }

    def _row_to_knowledge(self, row: sqlite3.Row) -> KnowledgeNode:
        return KnowledgeNode(
            id=row["id"],
            entity_type=row["entity_type"],
            name=row["name"],
            description=row["description"],
            latex=row["latex"],
            logic_expression=row["logic_expression"],
            lean_expression=row["lean_expression"],
            premises=json.loads(row["premises"]),
            domain=row["domain"],
            related_entities=json.loads(row["related_entities"]),
            source=row["source"],
            version=row["version"],
            verification_status=row["verification_status"],
            confidence=row["confidence"],
            confidence_source=row["confidence_source"],
            dependencies=json.loads(row["dependencies"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

