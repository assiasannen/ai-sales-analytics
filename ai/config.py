"""AI provider configuration."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from etl.config import get_project_root


class AIProviderError(Exception):
    """Base class for AI provider errors."""


class AIConfigurationError(AIProviderError):
    """Raised when AI configuration is invalid."""


class AIAuthenticationError(AIProviderError):
    """Raised when AI authentication fails."""


class AIRequestError(AIProviderError):
    """Raised when an AI request fails."""


class AIResponseValidationError(AIProviderError):
    """Raised when an AI response cannot be validated."""


class AISettings(BaseSettings):
    """Typed settings shared by all AI providers."""

    model_config = SettingsConfigDict(
        env_file=get_project_root() / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    ai_provider: str = Field(default="gemini", validation_alias="AI_PROVIDER")
    ai_enabled: bool = Field(default=True, validation_alias="AI_ENABLED")
    gemini_api_key: str | None = Field(default=None, validation_alias="GEMINI_API_KEY")
    gemini_model: str | None = Field(default=None, validation_alias="GEMINI_MODEL")
    gemini_api_version: str | None = Field(default=None, validation_alias="GEMINI_API_VERSION")
    xai_api_key: str | None = Field(default=None, validation_alias="XAI_API_KEY")
    grok_model: str | None = Field(default=None, validation_alias="GROK_MODEL")
    xai_base_url: str = Field(default="https://api.x.ai/v1", validation_alias="XAI_BASE_URL")
    ai_temperature: float = Field(default=0.2, validation_alias="AI_TEMPERATURE")
    ai_max_output_tokens: int = Field(default=1500, validation_alias="AI_MAX_OUTPUT_TOKENS")
    ai_timeout_seconds: float = Field(default=45.0, validation_alias="AI_TIMEOUT_SECONDS")
    ai_max_retries: int = Field(default=3, validation_alias="AI_MAX_RETRIES")
    ai_structured_output: bool = Field(default=True, validation_alias="AI_STRUCTURED_OUTPUT")

    @field_validator("ai_provider")
    @classmethod
    def validate_provider(cls, value: str) -> str:
        """Validate configured provider name."""
        provider = value.strip().lower()
        if provider not in {"gemini", "grok"}:
            raise AIConfigurationError(
                f"Unsupported AI provider: {provider}. Supported providers are: gemini, grok."
            )
        return provider

    @field_validator("ai_temperature")
    @classmethod
    def validate_temperature(cls, value: float) -> float:
        """Validate temperature range."""
        if not 0 <= value <= 2:
            raise AIConfigurationError("AI_TEMPERATURE must be between 0 and 2.")
        return value

    @field_validator("ai_timeout_seconds")
    @classmethod
    def validate_timeout(cls, value: float) -> float:
        """Validate timeout."""
        if value <= 0:
            raise AIConfigurationError("AI_TIMEOUT_SECONDS must be positive.")
        return value

    @field_validator("ai_max_retries")
    @classmethod
    def validate_retries(cls, value: int) -> int:
        """Validate retry count."""
        if not 0 <= value <= 10:
            raise AIConfigurationError("AI_MAX_RETRIES must be between 0 and 10.")
        return value

    def validate_for_provider(self, provider_name: str | None = None) -> None:
        """Validate secrets and model names for one provider."""
        provider = (provider_name or self.ai_provider).strip().lower()
        if not self.ai_enabled:
            raise AIConfigurationError("AI features are disabled with AI_ENABLED=false.")
        if provider == "gemini":
            if not self.gemini_api_key:
                raise AIConfigurationError("GEMINI_API_KEY is required when AI_PROVIDER=gemini.")
            if not self.gemini_model:
                raise AIConfigurationError("GEMINI_MODEL is required when AI_PROVIDER=gemini.")
            return
        if provider == "grok":
            if not self.xai_api_key:
                raise AIConfigurationError("XAI_API_KEY is required when AI_PROVIDER=grok.")
            if not self.grok_model:
                raise AIConfigurationError("GROK_MODEL is required when AI_PROVIDER=grok.")
            return
        raise AIConfigurationError(
            f"Unsupported AI provider: {provider}. Supported providers are: gemini, grok."
        )

    @property
    def project_root(self) -> Path:
        """Project root path."""
        return get_project_root()


@lru_cache
def get_ai_settings() -> AISettings:
    """Return cached AI settings."""
    return AISettings()
