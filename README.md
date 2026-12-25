# Euler (Phase 1)

Euler 是一个本地优先的数学智能体最小可行系统，实现了 Phase 1 闭环：

**Solve → Verify → Reflect → Learn → Persist**

## 功能范围（Phase 1）

- Ollama 模型连通性与模型可用性检查
- 数学问答/求解（LLM）
- SymPy 符号验证（可匹配问题）
- SQLite 持久化知识图谱、反思记录、技能候选和任务情景
- 基础反思机制
- 基础技能经验库
- Typer 命令行入口
- Streamlit 本地 Web 前端
- 自动化测试（核心流程）

## 快速开始

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 配置

默认配置在 [configs/default.yaml](/Users/jiangshengyu/Documents/program/python/Euler/configs/default.yaml)。

可通过环境变量覆盖（示例）：

```bash
export EULER_OLLAMA__BASE_URL="http://localhost:11434"
export EULER_OLLAMA__MODEL="qwen3.8:27b"
```

### 常用命令

```bash
euler doctor
euler solve "x^2-5*x+6=0"
euler prove "证明 1+2+...+n = n(n+1)/2"
euler search "equation"
euler skills list
euler reflect
euler evaluate
euler stats
euler web --use-mock
```

可用 `--use-mock` 跳过真实 Ollama 调用（便于离线测试）：

```bash
euler solve "simplify (x**2-1)/(x-1)" --use-mock
```

## 项目结构

核心代码位于 [src/euler/](/Users/jiangshengyu/Documents/program/python/Euler/src/euler)。

- [src/euler/agent/core.py](/Users/jiangshengyu/Documents/program/python/Euler/src/euler/agent/core.py): 主闭环编排
- [src/euler/reasoning/engine.py](/Users/jiangshengyu/Documents/program/python/Euler/src/euler/reasoning/engine.py): 推理与验证调用
- [src/euler/knowledge_graph/store.py](/Users/jiangshengyu/Documents/program/python/Euler/src/euler/knowledge_graph/store.py): SQLite 图谱/记忆存储
- [src/euler/cli/app.py](/Users/jiangshengyu/Documents/program/python/Euler/src/euler/cli/app.py): CLI

## 测试

```bash
pytest
```

## Web 前端

运行：

```bash
euler web
```

离线调试：

```bash
euler web --use-mock
```

默认地址：`http://localhost:8501`

## 已知限制（Phase 1）

- 形式化证明（Lean/Mathlib）尚未接入。
- 检索目前以 SQLite FTS + LIKE 为主，未集成向量检索。
- SymPy 验证覆盖的是部分可解析问题，不适用于所有自然语言命题。

详见 [docs/known_limitations.md](/Users/jiangshengyu/Documents/program/python/Euler/docs/known_limitations.md) 与 [docs/roadmap.md](/Users/jiangshengyu/Documents/program/python/Euler/docs/roadmap.md)。

