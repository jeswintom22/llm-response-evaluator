from __future__ import annotations

from pathlib import Path

from app.core.openai_client import OpenAIJudgeClient, load_prompt_template
from app.core.scoring import finalize_evaluation_result
from app.models.evaluation import EvaluationRequest, EvaluationResult


DEFAULT_PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "judge_prompt.md"


def evaluate_responses(
    request: EvaluationRequest,
    client: OpenAIJudgeClient,
    prompt_path: Path = DEFAULT_PROMPT_PATH,
) -> EvaluationResult:
    prompt_template = load_prompt_template(prompt_path)
    raw_result = client.evaluate(request, prompt_template)
    return finalize_evaluation_result(request, raw_result)
