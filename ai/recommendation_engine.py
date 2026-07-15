"""AI recommendation service."""

from __future__ import annotations

import logging

from ai.json_parser import parse_structured_response
from ai.prompts import SYSTEM_PROMPT, build_recommendation_prompt
from ai.providers.base import AIProvider
from ai.providers.factory import get_ai_provider
from ai.schemas import BusinessInsightResponse

logger = logging.getLogger(__name__)


def generate_recommendations(
    analytics_context: dict,
    *,
    provider: AIProvider | None = None,
) -> BusinessInsightResponse:
    """Generate prioritized recommendations from supplied analytics context."""
    if not analytics_context:
        raise ValueError("analytics_context cannot be empty.")
    active_provider = provider or get_ai_provider()
    prompt = build_recommendation_prompt(analytics_context)
    response = active_provider.generate(
        prompt,
        system_prompt=SYSTEM_PROMPT,
        response_schema=BusinessInsightResponse.model_json_schema(),
    )
    logger.info("Generated recommendations using provider %s", response.provider)
    return parse_structured_response(response.text, BusinessInsightResponse)
