from app.core.report_builder import build_export_report, report_to_json, report_to_markdown
from app.models.evaluation import Confidence, Criterion, CriterionScore, EvaluationRequest, EvaluationResult, Winner


def test_report_exports_include_core_fields() -> None:
    request = EvaluationRequest(
        prompt="Prompt",
        response_a="Response A",
        response_b="Response B",
        criteria=[Criterion(name="Accuracy", description="Correctness")],
    )
    result = EvaluationResult(
        scores=[CriterionScore(criterion_name="Accuracy", score_a=5, score_b=3, reasoning="A is more correct")],
        summary="A is better overall",
        strengths_a=["Accurate"],
        strengths_b=["Concise"],
        weaknesses_a=[],
        weaknesses_b=["Missed facts"],
        total_score_a=5,
        total_score_b=3,
        winner=Winner.A,
        confidence=Confidence.HIGH,
    )

    report = build_export_report(request, result)
    json_report = report_to_json(report)
    markdown_report = report_to_markdown(report)

    assert "Prompt" in json_report
    assert "Response A" in markdown_report
    assert "Response B" in markdown_report
    assert "Winner: Response A" in markdown_report
    assert "A is more correct" in markdown_report
