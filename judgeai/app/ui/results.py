from __future__ import annotations

import streamlit as st

from app.models.evaluation import EvaluationResult, Winner
from app.ui.charts import build_radar_chart


def render_result(result: EvaluationResult) -> None:
    winner_label = "Tie" if result.winner is Winner.TIE else f"Response {result.winner.value}"
    st.subheader(f"Winner: {winner_label}")

    score_a, score_b, confidence = st.columns(3)
    score_a.metric("Response A", result.total_score_a)
    score_b.metric("Response B", result.total_score_b)
    confidence.metric("Confidence", result.confidence.value.title())

    st.plotly_chart(build_radar_chart(result.scores), use_container_width=True)

    st.markdown("### Summary")
    st.write(result.summary)

    st.markdown("### Criterion reasoning")
    for score in result.scores:
        with st.expander(score.criterion_name, expanded=True):
            st.write(score.reasoning)
            st.caption(f"A: {score.score_a} | B: {score.score_b}")

    col_a, col_b = st.columns(2)
    with col_a:
        _render_list("Strengths A", result.strengths_a)
        _render_list("Weaknesses A", result.weaknesses_a)
    with col_b:
        _render_list("Strengths B", result.strengths_b)
        _render_list("Weaknesses B", result.weaknesses_b)


def _render_list(title: str, items: list[str]) -> None:
    st.markdown(f"### {title}")
    if not items:
        st.caption("None noted")
        return
    for item in items:
        st.markdown(f"- {item}")
