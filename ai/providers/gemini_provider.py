"""Gemini provider using the official google-genai SDK."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from ai.config import (
    AIAuthenticationError,
    AIConfigurationError,
    AIRequestError,
    AISettings,
    get_ai_settings,
)
from ai.providers.base import AIProvider, AIResponse

logger = logging.getLogger(__name__)


class GeminiProvider(AIProvider):
    """AI provider backed by Gemini through google-genai."""

    provider_name = "gemini"

    def __init__(self, settings: AISettings | None = None, client: Any | None = None) -> None:
        self.settings = settings or get_ai_settings()
        self.settings.validate_for_provider(self.provider_name)
        self.model = self.settings.gemini_model or ""
        self._client = client

    @property
    def client(self) -> Any:
        """Create the SDK client lazily."""
        if self._client is None:
            try:
                from google import genai
            except ImportError as exc:
                raise AIConfigurationError("google-genai is required for GeminiProvider.") from exc
            self._client = genai.Client(api_key=self.settings.gemini_api_key)
        return self._client

    def _build_config(
        self,
        *,
        system_prompt: str | None,
        temperature: float | None,
        max_output_tokens: int | None,
        response_schema: dict[str, Any] | None,
    ) -> dict[str, Any]:
        config: dict[str, Any] = {
            "temperature": self.settings.ai_temperature if temperature is None else temperature,
            "max_output_tokens": max_output_tokens or self.settings.ai_max_output_tokens,
        }
        if system_prompt:
            config["system_instruction"] = system_prompt
        if response_schema and self.settings.ai_structured_output:
            config["response_mime_type"] = "application/json"
            config["response_schema"] = response_schema
        return config

    @staticmethod
    def _extract_text(response: Any) -> str:
        text = getattr(response, "text", None)
        if text:
            return str(text)
        candidates = getattr(response, "candidates", None) or []
        for candidate in candidates:
            content = getattr(candidate, "content", None)
            parts = getattr(content, "parts", None) or []
            for part in parts:
                part_text = getattr(part, "text", None)
                if part_text:
                    return str(part_text)
        return ""

    @staticmethod
    def _extract_usage(response: Any) -> tuple[int | None, int | None, dict[str, Any]]:
        usage = getattr(response, "usage_metadata", None)
        if usage is None:
            return None, None, {}
        metadata = {"total_token_count": getattr(usage, "total_token_count", None)}
        return (
            getattr(usage, "prompt_token_count", None),
            getattr(usage, "candidates_token_count", None),
            metadata,
        )

    def _generate_once(
        self,
        prompt: str,
        *,
        system_prompt: str | None,
        temperature: float | None,
        max_output_tokens: int | None,
        response_schema: dict[str, Any] | None,
    ) -> AIResponse:
        if not prompt.strip():
            raise AIRequestError("Prompt cannot be empty.")
        config = self._build_config(
            system_prompt=system_prompt,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            response_schema=response_schema,
        )
        start = time.perf_counter()
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config,
            )
        except PermissionError as exc:
            raise AIAuthenticationError("Gemini authentication failed.") from exc
        except TimeoutError as exc:
            raise AIRequestError("Gemini request timed out.") from exc
        except Exception as exc:  # noqa: BLE001 - SDK exceptions vary by version.
            message = str(exc).lower()
            if "api key" in message or "auth" in message or "permission" in message:
                raise AIAuthenticationError("Gemini authentication failed.") from exc
            raise AIRequestError(f"Gemini request failed: {exc.__class__.__name__}") from exc
        latency_ms = (time.perf_counter() - start) * 1000
        text = self._extract_text(response)
        input_tokens, output_tokens, metadata = self._extract_usage(response)
        return AIResponse(
            text=text,
            provider=self.provider_name,
            model=self.model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms,
            raw_metadata=metadata,
        )

    def generate(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_output_tokens: int | None = None,
        response_schema: dict[str, Any] | None = None,
    ) -> AIResponse:
        """Generate a response with limited retries for transient SDK errors."""

        @retry(
            stop=stop_after_attempt(self.settings.ai_max_retries + 1),
            wait=wait_exponential(multiplier=1, min=1, max=8),
            retry=retry_if_exception_type(AIRequestError),
            reraise=True,
        )
        def call() -> AIResponse:
            return self._generate_once(
                prompt,
                system_prompt=system_prompt,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
                response_schema=response_schema,
            )

        return call()

    async def generate_async(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_output_tokens: int | None = None,
        response_schema: dict[str, Any] | None = None,
    ) -> AIResponse:
        """Run synchronous SDK generation in a worker thread."""
        return await asyncio.to_thread(
            self.generate,
            prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            response_schema=response_schema,
        )
