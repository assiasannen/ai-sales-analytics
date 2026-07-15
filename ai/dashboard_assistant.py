"""Dashboard assistant service."""

from __future__ import annotations

import logging

from ai.json_parser import parse_structured_response
from ai.prompts import (
    MAX_CONTEXT_CHARS,
    SYSTEM_PROMPT,
    build_dashboard_question_prompt,
    context_to_json,
)
from ai.providers.base import AIProvider
from ai.providers.factory import get_ai_provider
from ai.schemas import DashboardAnswerResponse

logger = logging.getLogger(__name__)


def answer_dashboard_question(
    question: str,
    dashboard_context: dict,
    *,
    provider: AIProvider | None = None,
) -> DashboardAnswerResponse:
    """Answer a BI dashboard question from approved aggregate context."""
    if not question.strip():
        raise ValueError("question cannot be empty.")
    if not dashboard_context:
        raise ValueError("dashboard_context cannot be empty.")
    context_to_json(dashboard_context, max_chars=MAX_CONTEXT_CHARS)
    active_provider = provider or get_ai_provider()
    prompt = build_dashboard_question_prompt(question, dashboard_context)
    response = active_provider.generate(
        prompt,
        system_prompt=SYSTEM_PROMPT,
        response_schema=DashboardAnswerResponse.model_json_schema(),
    )
    logger.info("Answered dashboard question using provider %s", response.provider)
    return parse_structured_response(response.text, DashboardAnswerResponse)
