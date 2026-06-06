from __future__ import annotations

from app.models.evaluation import EvaluationRequest, EvaluationResult, Winner
from app.models.report import ExportReport


def build_export_report(request: EvaluationRequest, result: EvaluationResult) -> ExportReport:
    return ExportReport(
        request=request,
        result=result,
        judge_model=request.model,
    )


def report_to_json(report: ExportReport) -> str:
    return report.model_dump_json(indent=2)


def report_to_markdown(report: ExportReport) -> str:
    request = report.request
    result = report.result
    winner = "Tie" if result.winner is Winner.TIE else f"Response {result.winner.value}"

    lines = [
        "# JudgeAI Evaluation Report",
        "",
        f"- Created: {report.created_at.isoformat()}",
        f"- Judge model: {report.judge_model}",
        f"- Winner: {winner}",
        f"- Confidence: {result.confidence.value}",
        f"- Total score A: {result.total_score_a}",
        f"- Total score B: {result.total_score_b}",
        "",
        "## Prompt",
        "",
        request.prompt,
        "",
    ]

    if request.context:
        lines.extend(["## Context", "", request.context, ""])

    lines.extend(
        [
            "## Response A",
            "",
            request.response_a,
            "",
            "## Response B",
            "",
            request.response_b,
            "",
            "## Summary",
            "",
            result.summary,
            "",
            "## Criterion Scores",
            "",
            "| Criterion | A | B | Reasoning |",
            "|---|---:|---:|---|",
        ]
    )

    for score in result.scores:
        reasoning = score.reasoning.replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {score.criterion_name} | {score.score_a} | {score.score_b} | {reasoning} |")

    lines.extend(["", "## Strengths and Weaknesses", ""])
    lines.extend(_list_section("Strengths A", result.strengths_a))
    lines.extend(_list_section("Weaknesses A", result.weaknesses_a))
    lines.extend(_list_section("Strengths B", result.strengths_b))
    lines.extend(_list_section("Weaknesses B", result.weaknesses_b))
    return "\n".join(lines).strip() + "\n"


def _list_section(title: str, items: list[str]) -> list[str]:
    lines = [f"### {title}", ""]
    if not items:
        lines.append("- None noted")
    else:
        lines.extend(f"- {item}" for item in items)
    lines.append("")
    return lines
