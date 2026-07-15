from __future__ import annotations

import httpx
import pytest

from ai.config import AIAuthenticationError, AIRequestError, AISettings
from ai.providers.grok_provider import GrokProvider


def make_settings(status_retries: int = 0) -> AISettings:
    return AISettings(
        AI_PROVIDER="grok",
        XAI_API_KEY="key",
        GROK_MODEL="model",
        AI_MAX_RETRIES=status_retries,
        AI_TIMEOUT_SECONDS=1,
    )


def make_client(status_code: int) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        if status_code == 200:
            return httpx.Response(
                200,
                json={
                    "choices": [{"message": {"content": "{}"}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 1, "completion_tokens": 2},
                },
            )
        return httpx.Response(status_code, json={"error": "failure"})

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_grok_response_valid() -> None:
    provider = GrokProvider(settings=make_settings(), client=make_client(200))
    response = provider.generate("hello")
    assert response.provider == "grok"
    assert response.input_tokens == 1


def test_grok_http_401_no_retry() -> None:
    provider = GrokProvider(settings=make_settings(2), client=make_client(401))
    with pytest.raises(AIAuthenticationError):
        provider.generate("hello")


def test_grok_http_429_raises() -> None:
    provider = GrokProvider(settings=make_settings(), client=make_client(429))
    with pytest.raises(AIRequestError):
        provider.generate("hello")


def test_grok_http_500_raises() -> None:
    provider = GrokProvider(settings=make_settings(), client=make_client(500))
    with pytest.raises(AIRequestError):
        provider.generate("hello")
