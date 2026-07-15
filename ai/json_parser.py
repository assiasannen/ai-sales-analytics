"""Helpers for parsing structured AI JSON responses."""

from __future__ import annotations

import json
import re
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from ai.config import AIResponseValidationError

ModelT = TypeVar("ModelT", bound=BaseModel)
CODE_FENCE_PATTERN = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE | re.MULTILINE)


def _strip_markdown_code_fence(text: str) -> str:
    """Remove surrounding markdown code fences if present."""
    return CODE_FENCE_PATTERN.sub("", text.strip()).strip()


def _extract_json_object(text: str) -> str:
    """Extract the first balanced JSON object from text."""
    start = text.find("{")
    if start == -1:
        raise AIResponseValidationError("AI response does not contain a JSON object.")
    depth = 0
    in_string = False
    escape = False
    for index, char in enumerate(text[start:], start=start):
        if escape:
            escape = False
            continue
        if char == "\\":
            escape = True
            continue
        if char == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start : index + 1]
    raise AIResponseValidationError("AI response contains an incomplete JSON object.")


def parse_structured_response(raw_text: str, schema_type: type[ModelT]) -> ModelT:
    """Parse and validate a provider response against a Pydantic schema."""
    if not raw_text or not raw_text.strip():
        raise AIResponseValidationError("AI response is empty.")
    candidates = [raw_text.strip(), _strip_markdown_code_fence(raw_text)]
    candidates.append(_extract_json_object(candidates[-1]))
    last_error: Exception | None = None
    for candidate in candidates:
        try:
            data = json.loads(candidate)
            return schema_type.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = exc
    raise AIResponseValidationError("AI response is not valid JSON for the requested schema.") from last_error
