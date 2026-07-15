from __future__ import annotations

import pytest

from ai.config import AIConfigurationError
from ai.providers.factory import get_ai_provider
from ai.providers.gemini_provider import GeminiProvider
from ai.providers.grok_provider import GrokProvider


def test_select_gemini(monkeypatch) -> None:
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")
    provider = get_ai_provider()
    assert isinstance(provider, GeminiProvider)


def test_select_grok(monkeypatch) -> None:
    monkeypatch.setenv("AI_PROVIDER", "grok")
    monkeypatch.setenv("XAI_API_KEY", "test-key")
    monkeypatch.setenv("GROK_MODEL", "test-model")
    provider = get_ai_provider()
    assert isinstance(provider, GrokProvider)


def test_invalid_provider(monkeypatch) -> None:
    monkeypatch.setenv("AI_PROVIDER", "bad")
    with pytest.raises(AIConfigurationError):
        get_ai_provider()


def test_missing_gemini_key(monkeypatch) -> None:
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_MODEL", "test-model")
    with pytest.raises(AIConfigurationError):
        get_ai_provider()


def test_missing_grok_model(monkeypatch) -> None:
    monkeypatch.setenv("AI_PROVIDER", "grok")
    monkeypatch.setenv("XAI_API_KEY", "test-key")
    monkeypatch.delenv("GROK_MODEL", raising=False)
    with pytest.raises(AIConfigurationError):
        get_ai_provider()
