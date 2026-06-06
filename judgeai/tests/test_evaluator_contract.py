from pathlib import Path

import pytest

from app.core.evaluator import evaluate_responses
from app.core.scoring import JudgeOutputError
from app.models.evaluation import Confidence, Criterion, CriterionScore, EvaluationRequest, EvaluationResult, Winner


class FakeClient:
    def __init__(self, result: EvaluationResult):
        self.result = result
        self.seen_prompt_template: str | None = None

    def evaluate(self, request: EvaluationRequest, prompt_template: str) -> EvaluationResult:
        self.seen_prompt_template = prompt_template
        return self.result


def _request() -> EvaluationRequest:
    return EvaluationRequest(
        prompt="Prompt",
        response_a="A",
        response_b="B",
        criteria=[Criterion(name="Accuracy", description="Correctness")],
    )


def test_evaluator_validates_and_finalizes_client_result(tmp_path: Path) -> None:
    prompt_path = tmp_path / "judge_prompt.md"
    prompt_path.write_text("Judge carefully.", encoding="utf-8")
    client = FakeClient(
        EvaluationResult(
            scores=[CriterionScore(criterion_name="Accuracy", score_a=2, score_b=5, reasoning="B is stronger")],
            summary="B wins",
            strengths_a=[],
            strengths_b=["Better"],
            weaknesses_a=["Thin"],
            weaknesses_b=[],
            total_score_a=999,
            total_score_b=0,
            winner=Winner.A,
            confidence=Confidence.MEDIUM,
        )
    )

    result = evaluate_responses(_request(), client, prompt_path)

    assert client.seen_prompt_template == "Judge carefully."
    assert result.total_score_a == 2
    assert result.total_score_b == 5
    assert result.winner is Winner.B


def test_evaluator_rejects_malformed_judge_contract(tmp_path: Path) -> None:
    prompt_path = tmp_path / "judge_prompt.md"
    prompt_path.write_text("Judge carefully.", encoding="utf-8")
    client = FakeClient(
        EvaluationResult(
            scores=[CriterionScore(criterion_name="Wrong", score_a=2, score_b=5, reasoning="Unknown criterion")],
            summary="B wins",
            strengths_a=[],
            strengths_b=[],
            weaknesses_a=[],
            weaknesses_b=[],
            total_score_a=2,
            total_score_b=5,
            winner=Winner.B,
            confidence=Confidence.LOW,
        )
    )

    with pytest.raises(JudgeOutputError):
        evaluate_responses(_request(), client, prompt_path)
