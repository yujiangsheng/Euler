from euler.knowledge_graph.store import SQLiteGraphStore
from euler.models import KnowledgeNode, KnowledgeType, VerificationStatus


def test_store_upsert_and_search(tmp_path) -> None:
    db_path = tmp_path / "euler.db"
    store = SQLiteGraphStore(db_path)
    node = KnowledgeNode(
        id="kn-1",
        entity_type=KnowledgeType.THEOREM,
        name="Quadratic formula",
        description="Solutions of ax^2+bx+c=0 are ...",
        verification_status=VerificationStatus.VERIFIED,
    )
    store.upsert_knowledge(node)

    items = store.search_knowledge("Quadratic")
    assert len(items) == 1
    assert items[0].name == "Quadratic formula"

