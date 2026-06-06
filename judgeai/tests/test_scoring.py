import pytest

from app.core.scoring import JudgeOutputError, finalize_evaluation_result, select_winner
from app.models.evaluation import Confidence, Criterion, CriterionScore, EvaluationRequest, EvaluationResult, Winner


def _request() -> EvaluationRequest:
    return EvaluationRequest(
        prompt="Prompt",
        response_a="A",
        response_b="B",
        criteria=[
            Criterion(name="Accuracy", description="Correctness", weight=2),
            Criterion(name="Clarity", description="Clarity"),
        ],
    )


def _result(score_a: tuple[int, int], score_b: tuple[int, int]) -> EvaluationResult:
    return EvaluationResult(
        scores=[
            CriterionScore(criterion_name="Accuracy", score_a=score_a[0], score_b=score_b[0], reasoning="Accuracy reason"),
            CriterionScore(criterion_name="Clarity", score_a=score_a[1], score_b=score_b[1], reasoning="Clarity reason"),
        ],
        summary="Summary",
        strengths_a=["Strong A"],
        strengths_b=["Strong B"],
        weaknesses_a=[],
        weaknesses_b=[],
        total_score_a=0,
        total_score_b=0,
        winner=Winner.TIE,
        confidence=Confidence.HIGH,
    )


def test_select_winner() -> None:
    assert select_winner(10, 8) is Winner.A
    assert select_winner(8, 10) is Winner.B
    assert select_winner(10, 10) is Winner.TIE


def test_finalize_result_computes_weighted_totals_and_winner() -> None:
    finalized = finalize_evaluation_result(_request(), _result((5, 4), (3, 5)))

    assert finalized.total_score_a == 14
    assert finalized.total_score_b == 11
    assert finalized.winner is Winner.A


def test_finalize_result_rejects_out_of_range_score() -> None:
    result = _result((6, 4), (3, 5))

    with pytest.raises(JudgeOutputError):
        finalize_evaluation_result(_request(), result)


def test_finalize_result_rejects_missing_criterion() -> None:
    result = _result((5, 4), (3, 5))
    result.scores = result.scores[:1]

    with pytest.raises(JudgeOutputError):
        finalize_evaluation_result(_request(), result)
