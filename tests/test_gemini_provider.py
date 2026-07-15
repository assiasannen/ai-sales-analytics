from __future__ import annotations

from types import SimpleNamespace

import pytest

from ai.config import AIConfigurationError, AISettings
from ai.providers.gemini_provider import GeminiProvider


class FakeModels:
    def generate_content(self, **kwargs):
        return SimpleNamespace(
            text='{"executive_summary":"ok","confidence":"high"}',
            usage_metadata=SimpleNamespace(prompt_token_count=3, candidates_token_count=5),
        )


class FakeClient:
    models = FakeModels()


def make_settings() -> AISettings:
    return AISettings(
        AI_PROVIDER="gemini",
        GEMINI_API_KEY="key",
        GEMINI_MODEL="model",
        AI_MAX_RETRIES=0,
    )


def test_gemini_response_valid() -> None:
    provider = GeminiProvider(settings=make_settings(), client=FakeClient())
    response = provider.generate("hello")
    assert response.provider == "gemini"
    assert response.output_tokens == 5


def test_missing_gemini_model_raises() -> None:
    settings = AISettings(AI_PROVIDER="gemini", GEMINI_API_KEY="key", GEMINI_MODEL=None)
    with pytest.raises(AIConfigurationError):
        GeminiProvider(settings=settings, client=FakeClient())
