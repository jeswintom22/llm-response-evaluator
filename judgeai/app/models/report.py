from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field

from app.models.evaluation import EvaluationRequest, EvaluationResult


class ExportReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    request: EvaluationRequest
    result: EvaluationResult
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    judge_model: str
    app_version: str = "0.1.0"
