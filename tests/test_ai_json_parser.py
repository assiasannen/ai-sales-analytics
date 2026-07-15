from __future__ import annotations

import pytest

from ai.config import AIResponseValidationError
from ai.json_parser import parse_structured_response
from ai.schemas import BusinessInsightResponse


def test_parse_valid_json(business_json: str) -> None:
    result = parse_structured_response(business_json, BusinessInsightResponse)
    assert result.confidence == "high"


def test_parse_markdown_json(business_json: str) -> None:
    result = parse_structured_response(f"```json\n{business_json}\n```", BusinessInsightResponse)
    assert result.executive_summary


def test_parse_embedded_json(business_json: str) -> None:
    result = parse_structured_response(f"Here is JSON: {business_json}", BusinessInsightResponse)
    assert result.recommendations


def test_invalid_json_raises() -> None:
    with pytest.raises(AIResponseValidationError):
        parse_structured_response("not json", BusinessInsightResponse)


def test_missing_required_field_raises() -> None:
    with pytest.raises(AIResponseValidationError):
        parse_structured_response('{"confidence":"high"}', BusinessInsightResponse)
