from __future__ import annotations

from pydantic import ValidationError

from app.models.evaluation import EvaluationRequest, EvaluationResult, Winner


class JudgeOutputError(ValueError):
    """Raised when judge output is structurally valid but violates the rubric contract."""


def _criterion_by_name(request: EvaluationRequest) -> dict[str, tuple[str, int, int, float]]:
    return {
        criterion.name.casefold(): (
            criterion.name,
            criterion.min_score,
            criterion.max_score,
            criterion.weight,
        )
        for criterion in request.criteria
    }


def compute_weighted_totals(request: EvaluationRequest, result: EvaluationResult) -> tuple[float, float]:
    criteria = _criterion_by_name(request)
    seen: set[str] = set()
    total_a = 0.0
    total_b = 0.0

    for score in result.scores:
        key = score.criterion_name.casefold()
        if key not in criteria:
            raise JudgeOutputError(f"unknown criterion in judge output: {score.criterion_name}")
        canonical_name, min_score, max_score, weight = criteria[key]
        if score.score_a < min_score or score.score_a > max_score:
            raise JudgeOutputError(f"score_a for {canonical_name} is outside the configured range")
        if score.score_b < min_score or score.score_b > max_score:
            raise JudgeOutputError(f"score_b for {canonical_name} is outside the configured range")
        if key in seen:
            raise JudgeOutputError(f"duplicate criterion in judge output: {score.criterion_name}")

        seen.add(key)
        total_a += score.score_a * weight
        total_b += score.score_b * weight

    missing = set(criteria) - seen
    if missing:
        missing_names = ", ".join(criteria[key][0] for key in sorted(missing))
        raise JudgeOutputError(f"judge output omitted criteria: {missing_names}")

    return round(total_a, 2), round(total_b, 2)


def select_winner(total_score_a: float, total_score_b: float) -> Winner:
    if total_score_a > total_score_b:
        return Winner.A
    if total_score_b > total_score_a:
        return Winner.B
    return Winner.TIE


def finalize_evaluation_result(request: EvaluationRequest, result: EvaluationResult) -> EvaluationResult:
    try:
        total_a, total_b = compute_weighted_totals(request, result)
    except ValidationError as exc:
        raise JudgeOutputError(str(exc)) from exc

    return result.model_copy(
        update={
            "total_score_a": total_a,
            "total_score_b": total_b,
            "winner": select_winner(total_a, total_b),
        }
    )
