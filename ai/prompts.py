"""Reusable prompt templates and context sanitization."""

from __future__ import annotations

import json
import re
from typing import Any

SYSTEM_PROMPT = """You are a senior business analyst.

Use only the metrics, aggregates and evidence supplied in the context.

Do not invent missing values.

Do not present hypotheses as confirmed facts.

Clearly distinguish:
- observed facts;
- plausible explanations;
- recommendations;
- limitations.

Return valid JSON matching the requested schema.
"""

SENSITIVE_KEY_PATTERN = re.compile(
    r"(password|secret|token|api[_-]?key|authorization|email|phone|customer_id)",
    re.IGNORECASE,
)
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_PATTERN = re.compile(r"(?<!\d)(?:\+?\d[\d .()-]{7,}\d)(?!\d)")
MAX_CONTEXT_CHARS = 12_000


def sanitize_context_for_ai(context: dict[str, Any]) -> dict[str, Any]:
    """Remove sensitive keys and mask obvious PII in nested context data."""

    def sanitize(value: Any) -> Any:
        if isinstance(value, dict):
            cleaned: dict[str, Any] = {}
            for key, item in value.items():
                if SENSITIVE_KEY_PATTERN.search(str(key)):
                    cleaned[str(key)] = "[REDACTED]"
                else:
                    cleaned[str(key)] = sanitize(item)
            return cleaned
        if isinstance(value, list):
            return [sanitize(item) for item in value[:100]]
        if isinstance(value, str):
            masked = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", value)
            return PHONE_PATTERN.sub("[REDACTED_PHONE]", masked)
        return value

    return sanitize(context)


def context_to_json(context: dict[str, Any], *, max_chars: int = MAX_CONTEXT_CHARS) -> str:
    """Serialize sanitized context with a hard size guard."""
    sanitized = sanitize_context_for_ai(context)
    serialized = json.dumps(sanitized, ensure_ascii=True, default=str, indent=2)
    if len(serialized) > max_chars:
        raise ValueError(f"AI context is too large: {len(serialized)} characters, max is {max_chars}.")
    return serialized


def build_business_summary_prompt(metrics: dict[str, Any]) -> str:
    """Build a business summary prompt from aggregate metrics only."""
    return f"Provide an executive business summary for this context:\n{context_to_json(metrics)}"


def build_dashboard_question_prompt(question: str, dashboard_context: dict[str, Any]) -> str:
    """Build a dashboard assistant prompt from approved dashboard context."""
    return (
        "Answer the dashboard question using only the supplied context.\n"
        f"Question: {question}\n"
        f"Context:\n{context_to_json(dashboard_context)}"
    )


def build_recommendation_prompt(analytics_context: dict[str, Any]) -> str:
    """Build a recommendation prompt from analytics context."""
    return (
        "Generate prioritized, actionable recommendations using only this context.\n"
        f"Context:\n{context_to_json(analytics_context)}"
    )
