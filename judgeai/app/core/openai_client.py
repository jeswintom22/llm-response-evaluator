from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from app.models.evaluation import EvaluationRequest, EvaluationResult


class ConfigurationError(RuntimeError):
    """Raised when required runtime configuration is missing or invalid."""


class OpenAIRequestError(RuntimeError):
    """Raised when the OpenAI API request fails."""


class JudgeOutputError(RuntimeError):
    """Raised when the OpenAI judge response cannot be parsed into the expected model."""


class OpenAIJudgeClient:
    def __init__(self, api_key: str | None):
        if not api_key:
            raise ConfigurationError("OPENAI_API_KEY is required")
        try:
            from openai import OpenAI, OpenAIError
        except ImportError as exc:
            raise ConfigurationError("The openai package is not installed") from exc

        self._client = OpenAI(api_key=api_key)
        self._openai_error = OpenAIError

    def evaluate(self, request: EvaluationRequest, prompt_template: str) -> EvaluationResult:
        payload = _build_payload(request)
        input_messages = [
            {"role": "system", "content": prompt_template},
            {"role": "user", "content": json.dumps(payload, indent=2)},
        ]

        try:
            response = self._client.responses.parse(
                model=request.model,
                input=input_messages,
                text_format=EvaluationResult,
                temperature=request.temperature,
                max_output_tokens=request.max_output_tokens,
            )
        except self._openai_error as exc:
            raise OpenAIRequestError(str(exc)) from exc

        try:
            parsed = _extract_parsed_response(response)
            return EvaluationResult.model_validate(parsed)
        except (AttributeError, TypeError, ValueError, ValidationError) as exc:
            raise JudgeOutputError("OpenAI judge returned malformed structured output") from exc


def load_prompt_template(path: Path) -> str:
    template = path.read_text(encoding="utf-8").strip()
    if not template:
        raise ConfigurationError("judge prompt template is empty")
    return template


def _build_payload(request: EvaluationRequest) -> dict[str, Any]:
    return {
        "prompt": request.prompt,
        "response_a": request.response_a,
        "response_b": request.response_b,
        "context": request.context,
        "criteria": [criterion.model_dump() for criterion in request.criteria],
        "instructions": [
            "Compare only Response A and Response B.",
            "Return exactly one score object for every criterion.",
            "Use only the configured score range for each criterion.",
            "The JSON response must match the provided schema.",
        ],
    }


def _extract_parsed_response(response: Any) -> Any:
    if getattr(response, "output_parsed", None) is not None:
        return response.output_parsed

    for output_item in getattr(response, "output", []) or []:
        for content_item in getattr(output_item, "content", []) or []:
            if getattr(content_item, "parsed", None) is not None:
                return content_item.parsed

    raise ValueError("response did not include parsed structured output")
