import pytest
from pydantic import ValidationError

from app.models.evaluation import Criterion, EvaluationRequest


def test_request_rejects_blank_prompt() -> None:
    with pytest.raises(ValidationError):
        EvaluationRequest(
            prompt=" ",
            response_a="A",
            response_b="B",
            criteria=[Criterion(name="Accuracy", description="Correctness")],
        )


def test_criterion_rejects_invalid_score_range() -> None:
    with pytest.raises(ValidationError):
        Criterion(name="Accuracy", description="Correctness", min_score=5, max_score=5)


def test_request_rejects_duplicate_criteria() -> None:
    with pytest.raises(ValidationError):
        EvaluationRequest(
            prompt="Prompt",
            response_a="A",
            response_b="B",
            criteria=[
                Criterion(name="Accuracy", description="Correctness"),
                Criterion(name="accuracy", description="Duplicate"),
            ],
        )
