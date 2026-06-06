from __future__ import annotations

import streamlit as st

from app.core.report_builder import report_to_json, report_to_markdown
from app.models.report import ExportReport


def render_exports(report: ExportReport) -> None:
    json_report = report_to_json(report)
    markdown_report = report_to_markdown(report)

    json_col, markdown_col = st.columns(2)
    with json_col:
        st.download_button(
            "Download JSON",
            data=json_report,
            file_name="judgeai-report.json",
            mime="application/json",
        )
    with markdown_col:
        st.download_button(
            "Download Markdown",
            data=markdown_report,
            file_name="judgeai-report.md",
            mime="text/markdown",
        )
