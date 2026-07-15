"""Business summary service independent of provider implementation."""

from __future__ import annotations

import logging

from ai.json_parser import parse_structured_response
from ai.prompts import SYSTEM_PROMPT, build_business_summary_prompt
from ai.providers.base import AIProvider
from ai.providers.factory import get_ai_provider
from ai.schemas import BusinessInsightResponse

logger = logging.getLogger(__name__)


def generate_business_summary(
    metrics: dict,
    *,
    provider: AIProvider | None = None,
) -> BusinessInsightResponse:
    """Generate a structured executive summary from aggregate metrics."""
    if not metrics:
        raise ValueError("metrics cannot be empty.")
    active_provider = provider or get_ai_provider()
    prompt = build_business_summary_prompt(metrics)
    response = active_provider.generate(
        prompt,
        system_prompt=SYSTEM_PROMPT,
        response_schema=BusinessInsightResponse.model_json_schema(),
    )
    logger.info("Generated business summary using provider %s", response.provider)
    return parse_structured_response(response.text, BusinessInsightResponse)
