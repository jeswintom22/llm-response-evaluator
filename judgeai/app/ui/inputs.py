from __future__ import annotations

from pathlib import Path

import streamlit as st
import yaml
from pydantic import ValidationError

from app.models.evaluation import Criterion, EvaluationRequest
from app.models.settings import AppSettings


DEFAULT_RUBRIC_PATH = Path(__file__).resolve().parents[1] / "config" / "rubric.yaml"


def load_default_criteria(path: Path = DEFAULT_RUBRIC_PATH) -> list[Criterion]:
    raw_config = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    raw_criteria = raw_config.get("criteria", [])
    return [Criterion.model_validate(item) for item in raw_criteria]


def render_evaluation_form(settings: AppSettings, criteria: list[Criterion]) -> EvaluationRequest | None:
    with st.form("judgeai-evaluation-form"):
        prompt = st.text_area("Original prompt", height=130)
        context = st.text_area("Optional context or rubric notes", height=80)

        col_a, col_b = st.columns(2)
        with col_a:
            response_a = st.text_area("Response A", height=280)
        with col_b:
            response_b = st.text_area("Response B", height=280)

        model_col, token_col = st.columns([2, 1])
        with model_col:
            model = st.text_input("Judge model", value=settings.openai_model)
        with token_col:
            max_output_tokens = st.number_input(
                "Max output tokens",
                min_value=256,
                max_value=8000,
                value=settings.openai_max_output_tokens,
                step=128,
            )

        submitted = st.form_submit_button("Evaluate")

    if not submitted:
        return None

    try:
        return EvaluationRequest(
            prompt=prompt,
            response_a=response_a,
            response_b=response_b,
            context=context,
            criteria=criteria,
            model=model,
            temperature=settings.openai_temperature,
            max_output_tokens=int(max_output_tokens),
        )
    except ValidationError as exc:
        st.error(f"Input validation failed: {exc.errors()[0]['msg']}")
        return None
