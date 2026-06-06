from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, PositiveFloat, field_validator, model_validator


class Winner(str, Enum):
    A = "A"
    B = "B"
    TIE = "Tie"


class Confidence(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Criterion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    weight: PositiveFloat = 1.0
    min_score: int = 1
    max_score: int = 5

    @field_validator("name", "description")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("value must not be blank")
        return stripped

    @model_validator(mode="after")
    def validate_score_range(self) -> "Criterion":
        if self.max_score <= self.min_score:
            raise ValueError("max_score must be greater than min_score")
        return self


class CriterionScore(BaseModel):
    model_config = ConfigDict(extra="forbid")

    criterion_name: str = Field(min_length=1)
    score_a: int
    score_b: int
    reasoning: str = Field(min_length=1)

    @field_validator("criterion_name", "reasoning")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("value must not be blank")
        return stripped


class EvaluationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prompt: str = Field(min_length=1)
    response_a: str = Field(min_length=1)
    response_b: str = Field(min_length=1)
    criteria: list[Criterion] = Field(min_length=1)
    context: str | None = None
    model: str = Field(default="gpt-4.1-mini", min_length=1)
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    max_output_tokens: int = Field(default=1800, ge=256, le=8000)

    @field_validator("prompt", "response_a", "response_b", "model")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("value must not be blank")
        return stripped

    @field_validator("context")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None

    @field_validator("criteria")
    @classmethod
    def criteria_names_must_be_unique(cls, value: list[Criterion]) -> list[Criterion]:
        names = [criterion.name.casefold() for criterion in value]
        if len(names) != len(set(names)):
            raise ValueError("criteria names must be unique")
        return value


class EvaluationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scores: list[CriterionScore] = Field(min_length=1)
    summary: str = Field(min_length=1)
    strengths_a: list[str] = Field(default_factory=list)
    strengths_b: list[str] = Field(default_factory=list)
    weaknesses_a: list[str] = Field(default_factory=list)
    weaknesses_b: list[str] = Field(default_factory=list)
    total_score_a: float = Field(ge=0)
    total_score_b: float = Field(ge=0)
    winner: Winner
    confidence: Confidence

    @field_validator("summary")
    @classmethod
    def strip_summary(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("summary must not be blank")
        return stripped

    @field_validator("strengths_a", "strengths_b", "weaknesses_a", "weaknesses_b")
    @classmethod
    def strip_string_lists(cls, value: list[str]) -> list[str]:
        return [item.strip() for item in value if item.strip()]
