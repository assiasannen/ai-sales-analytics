"""API request and response models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health endpoint response."""

    status: str
    service: str


class AnalyticsSummaryResponse(BaseModel):
    """Placeholder analytics response before a dataset is selected."""

    status: str
    message: str
    metrics: dict[str, Any] = Field(default_factory=dict)
