from __future__ import annotations

import json
from collections.abc import Iterator

import pytest

from ai.config import get_ai_settings
from etl.config import get_settings


@pytest.fixture(autouse=True)
def clear_settings_cache() -> Iterator[None]:
    get_settings.cache_clear()
    get_ai_settings.cache_clear()
    yield
    get_settings.cache_clear()
    get_ai_settings.cache_clear()


@pytest.fixture
def business_json() -> str:
    return json.dumps(
        {
            "executive_summary": "Revenue increased based on supplied metrics.",
            "key_findings": ["Revenue up"],
            "anomalies": [],
            "recommendations": ["Monitor trend"],
            "risks": [],
            "confidence": "high",
            "assumptions": ["Metrics are complete"],
        }
    )
