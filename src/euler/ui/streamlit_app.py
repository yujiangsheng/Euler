from __future__ import annotations

import json
import os
from typing import Optional

import streamlit as st

from euler.cli.app import build_runtime
from euler.evaluation.engine import EvaluationEngine


def _read_runtime_options() -> tuple[str, bool, Optional[str]]:
    config_path = os.environ.get("EULER_WEB_CONFIG_PATH", "configs/default.yaml")
    use_mock = os.environ.get("EULER_WEB_USE_MOCK", "false").lower() == "true"
    model = os.environ.get("EULER_WEB_MODEL")
    return config_path, use_mock, model


@st.cache_resource
def _load_runtime(config_path: str, use_mock: bool, model: Optional[str]):
    return build_runtime(config_path=config_path, use_mock=use_mock, model=model)


def main() -> None:
    st.set_page_config(page_title="Euler", page_icon="∑", layout="wide")
    st.title("Euler 数学智能体")

    config_path, use_mock, model = _read_runtime_options()
    cfg, agent, provider = _load_runtime(config_path, use_mock, model)

    ok, health_msg = provider.health_check()
    model_ok, model_msg = provider.ensure_model_available(cfg.ollama.model)

    with st.sidebar:
        st.header("运行状态")
        st.write(f"配置文件: `{config_path}`")
        st.write(f"use_mock: `{use_mock}`")
        st.write(f"模型: `{cfg.ollama.model}`")
        st.write(f"LLM 连通性: {'✅' if ok else '❌'}")
        st.caption(health_msg)
        st.write(f"模型可用性: {'✅' if model_ok else '❌'}")
        st.caption(model_msg)
        st.write(f"数据库: `{cfg.sqlite_path}`")

    tab_workspace, tab_knowledge, tab_skills, tab_stats = st.tabs(
        ["数学工作台", "知识图谱", "技能库", "评估与统计"]
    )

    with tab_workspace:
        mode = st.selectbox("模式", options=["solve", "prove", "chat"], index=0)
        question = st.text_area("输入数学问题", height=120, placeholder="例如：x^2-5*x+6=0")
        run_clicked = st.button("运行", type="primary")

        if run_clicked:
            if not question.strip():
                st.warning("请输入问题。")
            elif (not use_mock) and (not model_ok):
                st.error(f"当前模型不可用：{model_msg}")
            else:
                episode = agent.run(question.strip(), mode=mode)
                result = episode.reasoning_result
                reflection = episode.reflection

                st.subheader("结果")
                st.write(result.answer)
                st.markdown(f"**验证状态**: `{result.verification_status}`")
                st.markdown(f"**置信度**: `{result.confidence:.2f}`")
                if result.proof_sketch:
                    st.markdown("**证明草图**")
                    st.write(result.proof_sketch)
                if result.assumptions:
                    st.markdown("**假设**")
                    for item in result.assumptions:
                        st.write(f"- {item}")

                if result.steps:
                    st.markdown("**推理过程**")
                    st.dataframe(
                        [{"title": step.title, "content": step.content} for step in result.steps],
                        use_container_width=True,
                        hide_index=True,
                    )

                st.markdown("**验证详情**")
                st.json(result.verification_details)

                st.markdown("**反思**")
                st.write(reflection.summary)
                if reflection.failures:
                    st.write("失败点:")
                    for item in reflection.failures:
                        st.write(f"- {item}")
                if reflection.improvements:
                    st.write("改进建议:")
                    for item in reflection.improvements:
                        st.write(f"- {item}")

    with tab_knowledge:
        query = st.text_input("检索知识", placeholder="输入关键词")
        limit = st.slider("返回条数", min_value=1, max_value=30, value=10)
        do_search = st.button("搜索知识")

        if do_search:
            if query.strip():
                items = agent.store.search_knowledge(query=query.strip(), limit=limit)
            else:
                items = agent.store.list_knowledge(limit=limit)
            st.write(f"命中 {len(items)} 条")
            for item in items:
                with st.expander(f"{item.name} ({item.entity_type})"):
                    st.write(item.description)
                    st.markdown(f"验证状态: `{item.verification_status}`")
                    st.markdown(f"领域: `{item.domain}`")
                    st.markdown(f"来源: `{item.source}`")

    with tab_skills:
        skills = agent.store.list_skills(limit=100)
        st.write(f"技能数量: {len(skills)}")
        if not skills:
            st.info("暂无技能，请先在工作台运行任务。")
        else:
            st.dataframe(
                [
                    {
                        "id": item.id,
                        "name": item.name,
                        "pattern": item.pattern,
                        "success_rate": item.success_rate,
                    }
                    for item in skills
                ],
                use_container_width=True,
                hide_index=True,
            )

    with tab_stats:
        stats = agent.store.stats()
        report = EvaluationEngine(agent.store).evaluate_phase1()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Knowledge Nodes", stats["knowledge_nodes"])
        col2.metric("Verified Nodes", stats["verified_knowledge_nodes"])
        col3.metric("Skills", stats["skills"])
        col4.metric("Episodes", stats["episodes"])

        st.markdown("**Phase 1 Evaluation**")
        st.code(json.dumps(report, ensure_ascii=False, indent=2), language="json")

        latest_reflection = agent.store.latest_reflection()
        st.markdown("**Latest Reflection**")
        if latest_reflection is None:
            st.write("No reflections yet.")
        else:
            st.write(latest_reflection.summary)
            for item in latest_reflection.improvements:
                st.write(f"- {item}")


if __name__ == "__main__":
    main()

