from euler.config import load_config


def test_load_config_with_env_override(monkeypatch, tmp_path) -> None:
    config_file = tmp_path / "cfg.yaml"
    config_file.write_text(
        "ollama:\n  model: model-from-yaml\nsqlite_path: data/knowledge/yaml.db\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("EULER_OLLAMA__MODEL", "model-from-env")
    cfg = load_config(config_file)
    assert cfg.ollama.model == "model-from-env"

