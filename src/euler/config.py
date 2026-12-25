from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class OllamaConfig(BaseModel):
    base_url: str = "http://localhost:11434"
    model: str = "qwen3.8:27b"
    embedding_model: str = "nomic-embed-text"
    temperature: float = 0.2
    timeout_seconds: int = 300


class AppConfig(BaseModel):
    data_dir: Path = Path("data")
    sqlite_path: Path = Path("data/knowledge/euler.db")
    ollama: OllamaConfig = Field(default_factory=OllamaConfig)
    max_steps: int = 8
    max_model_calls: int = 3
    max_task_seconds: int = 180


def _merge_dict(base: dict[str, Any], update: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in update.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _merge_dict(merged[key], value)
        else:
            merged[key] = value
    return merged


def _env_to_nested(prefix: str = "EULER_") -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in os.environ.items():
        if not key.startswith(prefix):
            continue
        path = key[len(prefix) :].lower().split("__")
        cursor = result
        for item in path[:-1]:
            cursor = cursor.setdefault(item, {})
        cursor[path[-1]] = value
    return result


def load_config(path: str | Path = "configs/default.yaml") -> AppConfig:
    config_path = Path(path)
    yaml_data: dict[str, Any] = {}
    if config_path.exists():
        with config_path.open("r", encoding="utf-8") as f:
            yaml_data = yaml.safe_load(f) or {}

    default_data = AppConfig().model_dump(mode="json")
    merged = _merge_dict(default_data, yaml_data)
    merged = _merge_dict(merged, _env_to_nested())
    return AppConfig.model_validate(merged)

