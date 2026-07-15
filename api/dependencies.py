"""FastAPI dependencies."""

from __future__ import annotations

from ai.providers.base import AIProvider
from ai.providers.factory import get_ai_provider


def get_provider_dependency() -> AIProvider:
    """Provide the configured AI provider for routes that need it."""
    return get_ai_provider()
