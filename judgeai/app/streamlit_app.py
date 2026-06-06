from __future__ import annotations

import streamlit as st
from pydantic import ValidationError

from app.core.evaluator import evaluate_responses
from app.core.openai_client import ConfigurationError, OpenAIJudgeClient, OpenAIRequestError
from app.core.report_builder import build_export_report
from app.core.scoring import JudgeOutputError
from app.models.settings import load_settings
from app.ui.export import render_exports
from app.ui.inputs import load_default_criteria, render_evaluation_form
from app.ui.results import render_result


st.set_page_config(page_title="JudgeAI", page_icon="J", layout="wide")


def main() -> None:
    st.title("JudgeAI")
    st.caption("Compare two responses with a structured LLM judge.")

    settings = load_settings()
    criteria = load_default_criteria()

    request = render_evaluation_form(settings, criteria)
    if request is not None:
        with st.spinner("Judging responses..."):
            try:
                client = OpenAIJudgeClient(settings.openai_api_key)
                result = evaluate_responses(request, client)
            except ConfigurationError as exc:
                st.error(f"Configuration error: {exc}")
            except OpenAIRequestError as exc:
                st.error(f"OpenAI request failed: {exc}")
            except (JudgeOutputError, ValidationError) as exc:
                st.error(f"Judge output validation failed: {exc}")
            else:
                st.session_state["latest_request"] = request
                st.session_state["latest_result"] = result

    latest_request = st.session_state.get("latest_request")
    latest_result = st.session_state.get("latest_result")
    if latest_request and latest_result:
        st.divider()
        render_result(latest_result)
        report = build_export_report(latest_request, latest_result)
        render_exports(report)


if __name__ == "__main__":
    main()
