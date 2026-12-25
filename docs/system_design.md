# Euler Phase 1 系统设计

## 架构目标

实现本地优先、可持久化、可测试的数学智能体闭环：

1. Solve：推理求解
2. Verify：符号验证
3. Reflect：结果反思
4. Learn：技能抽取
5. Persist：知识/技能/情景持久化

## 模块与职责

- `llm`: 统一 Provider 接口，默认 `OllamaProvider`。
- `reasoning`: 问题规范化、检索上下文拼接、结构化推理。
- `verification`: SymPy 校验封装。
- `knowledge_graph`: SQLite 图谱与 FTS 检索。
- `reflection`: 成败分析与改进建议。
- `skills`: 从推理与反思中抽取候选技能。
- `memory`: 任务情景、反思、技能持久化。
- `agent`: 闭环编排。
- `cli`: 诊断、求解、证明、搜索、评估等入口。

## 数据模型

关键模型位于 [src/euler/models.py](/Users/jiangshengyu/Documents/program/python/Euler/src/euler/models.py)：

- `ReasoningResult`
- `KnowledgeNode`
- `ReflectionRecord`
- `SkillCandidate`
- `EpisodeRecord`
- `VerificationStatus`

## 持久化设计

数据库由 [src/euler/knowledge_graph/store.py](/Users/jiangshengyu/Documents/program/python/Euler/src/euler/knowledge_graph/store.py) 初始化：

- `knowledge_nodes`
- `knowledge_edges`
- `knowledge_fts`（FTS5）
- `episodes`
- `reflections`
- `skills`

## 可扩展点

- `LLMProvider` 接口支持替换为其他本地/远程模型。
- 图存储后端可升级为 Neo4j 等（保持 store 接口）。
- `verification` 模块可插入 Lean 验证器。
- `retrieval` 可新增向量检索并做混合召回。

