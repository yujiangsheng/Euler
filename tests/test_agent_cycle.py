from euler.agent.core import EulerAgent
from euler.config import AppConfig
from euler.llm.mock_provider import MockProvider


def test_agent_phase1_cycle_persists_records(tmp_path) -> None:
    config = AppConfig(sqlite_path=tmp_path / "euler.db")
    agent = EulerAgent(config=config, llm_provider=MockProvider())

    episode = agent.run("x^2-5*x+6=0", mode="solve")
    assert episode.reasoning_result.answer
    stats = agent.store.stats()
    assert stats["knowledge_nodes"] >= 1
    assert stats["skills"] >= 1
    assert stats["episodes"] >= 1

