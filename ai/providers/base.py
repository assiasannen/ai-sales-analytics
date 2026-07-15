"""Common AI provider interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from ai.config import (
    AIAuthenticationError,
    AIConfigurationError,
    AIProviderError,
    AIRequestError,
    AIResponseValidationError,
)


@dataclass(slots=True)
class AIResponse:
    """Normalized response from an AI provider."""

    text: str
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    finish_reason: str | None = None
    latency_ms: float | None = None
    raw_metadata: dict[str, Any] | None = None


class AIProvider(ABC):
    """Abstract AI provider interface used by business services."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_output_tokens: int | None = None,
        response_schema: dict[str, Any] | None = None,
    ) -> AIResponse:
        """Generate a response synchronously."""
        raise NotImplementedError

    @abstractmethod
    async def generate_async(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_output_tokens: int | None = None,
        response_schema: dict[str, Any] | None = None,
    ) -> AIResponse:
        """Generate a response asynchronously."""
        raise NotImplementedError


__all__ = [
    "AIAuthenticationError",
    "AIConfigurationError",
    "AIProvider",
    "AIProviderError",
    "AIRequestError",
    "AIResponse",
    "AIResponseValidationError",
]
