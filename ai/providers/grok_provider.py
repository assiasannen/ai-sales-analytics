"""Grok provider using xAI's HTTP API with httpx."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from ai.config import AIAuthenticationError, AIRequestError, AISettings, get_ai_settings
from ai.providers.base import AIProvider, AIResponse

logger = logging.getLogger(__name__)


class GrokProvider(AIProvider):
    """AI provider backed by xAI Grok chat completions."""

    provider_name = "grok"

    def __init__(self, settings: AISettings | None = None, client: httpx.Client | None = None) -> None:
        self.settings = settings or get_ai_settings()
        self.settings.validate_for_provider(self.provider_name)
        self.model = self.settings.grok_model or ""
        self.base_url = self.settings.xai_base_url.rstrip("/")
        self.endpoint_url = f"{self.base_url}/chat/completions"
        self._client = client

    @property
    def client(self) -> httpx.Client:
        """Create the HTTP client lazily."""
        if self._client is None:
            self._client = httpx.Client(timeout=self.settings.ai_timeout_seconds)
        return self._client

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.settings.xai_api_key}",
            "Content-Type": "application/json",
        }

    def _payload(
        self,
        prompt: str,
        *,
        system_prompt: str | None,
        temperature: float | None,
        max_output_tokens: int | None,
        response_schema: dict[str, Any] | None,
    ) -> dict[str, Any]:
        messages: list[dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": self.settings.ai_temperature if temperature is None else temperature,
            "max_tokens": max_output_tokens or self.settings.ai_max_output_tokens,
        }
        if response_schema and self.settings.ai_structured_output:
            payload["response_format"] = {"type": "json_object"}
        return payload

    @staticmethod
    def _response_to_ai_response(
        data: dict[str, Any], *, provider: str, model: str, latency_ms: float
    ) -> AIResponse:
        choices = data.get("choices") or []
        text = ""
        finish_reason = None
        if choices:
            first = choices[0]
            finish_reason = first.get("finish_reason")
            message = first.get("message") or {}
            text = str(message.get("content") or "")
        usage = data.get("usage") or {}
        return AIResponse(
            text=text,
            provider=provider,
            model=model,
            input_tokens=usage.get("prompt_tokens"),
            output_tokens=usage.get("completion_tokens"),
            finish_reason=finish_reason,
            latency_ms=latency_ms,
            raw_metadata={"id": data.get("id"), "object": data.get("object")},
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
        payload = self._payload(
            prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            response_schema=response_schema,
        )
        start = time.perf_counter()
        try:
            response = self.client.post(self.endpoint_url, headers=self._headers(), json=payload)
        except httpx.TimeoutException as exc:
            raise AIRequestError("Grok request timed out.") from exc
        except httpx.HTTPError as exc:
            raise AIRequestError(f"Grok request failed: {exc.__class__.__name__}") from exc
        latency_ms = (time.perf_counter() - start) * 1000

        if response.status_code in {401, 403}:
            raise AIAuthenticationError("Grok authentication failed.")
        if response.status_code == 429:
            raise AIRequestError("Grok rate limit exceeded.")
        if response.status_code >= 500:
            raise AIRequestError(f"Grok server error: HTTP {response.status_code}.")
        if response.status_code >= 400:
            raise AIRequestError(f"Grok request failed: HTTP {response.status_code}.")
        try:
            data = response.json()
        except ValueError as exc:
            raise AIRequestError("Grok response was not valid JSON.") from exc
        return self._response_to_ai_response(
            data,
            provider=self.provider_name,
            model=self.model,
            latency_ms=latency_ms,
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
        """Generate a response with limited retries for transient HTTP errors."""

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
        """Run synchronous HTTP generation in a worker thread."""
        return await asyncio.to_thread(
            self.generate,
            prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            response_schema=response_schema,
        )
