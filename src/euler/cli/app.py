from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Optional, Tuple, Union

import typer

from euler.agent.core import EulerAgent
from euler.config import AppConfig, load_config
from euler.evaluation.engine import EvaluationEngine
from euler.llm.mock_provider import MockProvider
from euler.llm.ollama_provider import OllamaProvider

app = typer.Typer(help="Euler mathematical agent CLI")


def build_runtime(
    config_path: str = "configs/default.yaml",
    use_mock: bool = False,
    model: Optional[str] = None,
) -> Tuple[AppConfig, EulerAgent, Union[OllamaProvider, MockProvider]]:
    config = load_config(config_path)
    if model:
        config.ollama.model = model
    provider = MockProvider() if use_mock else OllamaProvider(config.ollama)
    return config, EulerAgent(config=config, llm_provider=provider), provider


def ensure_runtime_model(
    cfg: AppConfig, provider: Union[OllamaProvider, MockProvider], use_mock: bool
) -> None:
    if use_mock:
        return
    model_ok, model_msg = provider.ensure_model_available(cfg.ollama.model)
    if not model_ok:
        raise typer.BadParameter(f"{model_msg} Use --model to select an installed model.")


def build_streamlit_launch_command(
    *,
    config_path: str,
    use_mock: bool,
    model: Optional[str],
    port: int,
) -> tuple[list[str], dict[str, str]]:
    app_path = Path(__file__).resolve().parent.parent / "ui" / "streamlit_app.py"
    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_path),
        "--server.port",
        str(port),
        "--server.headless",
        "true",
    ]
    env = {
        "EULER_WEB_CONFIG_PATH": config_path,
        "EULER_WEB_USE_MOCK": "true" if use_mock else "false",
    }
    if model:
        env["EULER_WEB_MODEL"] = model
    return command, env


@app.command()
def doctor(
    config: str = typer.Option("configs/default.yaml"),
    use_mock: bool = typer.Option(False),
    model: Optional[str] = typer.Option(None),
) -> None:
    cfg, agent, provider = build_runtime(config, use_mock, model)
    ok, health_msg = provider.health_check()
    typer.echo(f"llm_health: {ok} ({health_msg})")

    model_ok, model_msg = provider.ensure_model_available(cfg.ollama.model)
    typer.echo(f"model_check: {model_ok} ({model_msg})")
    typer.echo(f"sqlite_path: {cfg.sqlite_path}")
    typer.echo(json.dumps(agent.store.stats(), ensure_ascii=False))


@app.command()
def solve(
    question: str,
    config: str = typer.Option("configs/default.yaml"),
    use_mock: bool = typer.Option(False),
    model: Optional[str] = typer.Option(None),
) -> None:
    cfg, agent, provider = build_runtime(config, use_mock, model)
    ensure_runtime_model(cfg, provider, use_mock)
    episode = agent.run(question, mode="solve")
    typer.echo(episode.reasoning_result.answer)
    typer.echo(f"verification={episode.reasoning_result.verification_status}")


@app.command()
def prove(
    statement: str,
    config: str = typer.Option("configs/default.yaml"),
    use_mock: bool = typer.Option(False),
    model: Optional[str] = typer.Option(None),
) -> None:
    cfg, agent, provider = build_runtime(config, use_mock, model)
    ensure_runtime_model(cfg, provider, use_mock)
    episode = agent.run(statement, mode="prove")
    typer.echo(episode.reasoning_result.answer)
    typer.echo(f"verification={episode.reasoning_result.verification_status}")


@app.command()
def chat(
    config: str = typer.Option("configs/default.yaml"),
    use_mock: bool = typer.Option(False),
    model: Optional[str] = typer.Option(None),
) -> None:
    cfg, agent, provider = build_runtime(config, use_mock, model)
    ensure_runtime_model(cfg, provider, use_mock)
    typer.echo("Euler chat mode. 输入 exit 结束。")
    while True:
        question = input("you> ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        episode = agent.run(question, mode="chat")
        print(f"euler> {episode.reasoning_result.answer}")


@app.command()
def learn(
    path: Path,
    config: str = typer.Option("configs/default.yaml"),
    use_mock: bool = typer.Option(False),
    model: Optional[str] = typer.Option(None),
) -> None:
    cfg, agent, provider = build_runtime(config, use_mock, model)
    ensure_runtime_model(cfg, provider, use_mock)
    if not path.exists():
        raise typer.BadParameter(f"Path not found: {path}")
    files = [p for p in path.rglob("*") if p.is_file()]
    for file in files[:20]:
        content = file.read_text(encoding="utf-8", errors="ignore")[:800]
        agent.run(f"从文档学习数学知识: {file.name}\n{content}", mode="learn")
    typer.echo(f"learned_files={min(len(files), 20)}")


@app.command()
def search(query: str, config: str = typer.Option("configs/default.yaml"), use_mock: bool = typer.Option(False)) -> None:
    _, agent, _ = build_runtime(config, use_mock)
    items = agent.store.search_knowledge(query=query, limit=10)
    for item in items:
        typer.echo(f"{item.id} [{item.entity_type}] {item.name}")
        typer.echo(f"  {item.description[:120]}")


@app.command()
def graph(config: str = typer.Option("configs/default.yaml"), use_mock: bool = typer.Option(False)) -> None:
    _, agent, _ = build_runtime(config, use_mock)
    typer.echo(json.dumps(agent.store.stats(), ensure_ascii=False))


skills_app = typer.Typer(help="Skill operations")
app.add_typer(skills_app, name="skills")


@skills_app.command("list")
def skills_list(
    config: str = typer.Option("configs/default.yaml"), use_mock: bool = typer.Option(False)
) -> None:
    _, agent, _ = build_runtime(config, use_mock)
    skills = agent.store.list_skills()
    for skill in skills:
        typer.echo(f"{skill.id} | {skill.pattern} | score={skill.success_rate}")


@skills_app.command("test")
def skills_test(
    config: str = typer.Option("configs/default.yaml"), use_mock: bool = typer.Option(False)
) -> None:
    _, agent, _ = build_runtime(config, use_mock)
    skills = agent.store.list_skills()
    typer.echo(f"skills_count={len(skills)}")
    typer.echo("phase1 placeholder: evaluate by historical success_rate.")


@app.command()
def reflect(config: str = typer.Option("configs/default.yaml"), use_mock: bool = typer.Option(False)) -> None:
    _, agent, _ = build_runtime(config, use_mock)
    latest = agent.store.latest_reflection()
    if latest is None:
        typer.echo("No reflections yet.")
        return
    typer.echo(latest.summary)
    for item in latest.improvements:
        typer.echo(f"- {item}")


@app.command()
def evaluate(config: str = typer.Option("configs/default.yaml"), use_mock: bool = typer.Option(False)) -> None:
    _, agent, _ = build_runtime(config, use_mock)
    report = EvaluationEngine(agent.store).evaluate_phase1()
    typer.echo(json.dumps(report, ensure_ascii=False))


@app.command()
def stats(config: str = typer.Option("configs/default.yaml"), use_mock: bool = typer.Option(False)) -> None:
    _, agent, _ = build_runtime(config, use_mock)
    typer.echo(json.dumps(agent.store.stats(), ensure_ascii=False))


@app.command()
def web(
    config: str = typer.Option("configs/default.yaml"),
    use_mock: bool = typer.Option(False),
    model: Optional[str] = typer.Option(None),
    port: int = typer.Option(8501),
) -> None:
    command, extra_env = build_streamlit_launch_command(
        config_path=config,
        use_mock=use_mock,
        model=model,
        port=port,
    )
    env = dict(os.environ)
    env.update(extra_env)
    try:
        subprocess.run(command, env=env, check=True)
    except FileNotFoundError as exc:
        raise typer.BadParameter("Python executable not found for launching Streamlit.") from exc
    except subprocess.CalledProcessError as exc:
        raise typer.Exit(code=exc.returncode) from exc


if __name__ == "__main__":
    app()

