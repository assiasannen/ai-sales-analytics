"""Factory for AI providers."""

from __future__ import annotations

from ai.config import AIConfigurationError, get_ai_settings
from ai.providers.base import AIProvider
from ai.providers.gemini_provider import GeminiProvider
from ai.providers.grok_provider import GrokProvider


def get_ai_provider(provider_name: str | None = None) -> AIProvider:
    """Return an AI provider based on configuration or an explicit name."""
    settings = get_ai_settings()
    provider = (provider_name or settings.ai_provider).strip().lower()

    if provider == "gemini":
        return GeminiProvider(settings=settings)

    if provider == "grok":
        return GrokProvider(settings=settings)

    raise AIConfigurationError(
        f"Unsupported AI provider: {provider}. Supported providers are: gemini, grok."
    )
