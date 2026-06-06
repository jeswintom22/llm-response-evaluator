from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openai_api_key: str | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4.1-mini", validation_alias="OPENAI_MODEL")
    openai_temperature: float = Field(default=0.0, validation_alias="OPENAI_TEMPERATURE", ge=0.0, le=2.0)
    openai_max_output_tokens: int = Field(
        default=1800,
        validation_alias="OPENAI_MAX_OUTPUT_TOKENS",
        ge=256,
        le=8000,
    )


def load_settings() -> AppSettings:
    return AppSettings()
