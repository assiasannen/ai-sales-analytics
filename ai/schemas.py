"""Pydantic response and request schemas for AI features."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class BusinessInsightResponse(BaseModel):
    """Structured business insight returned by an AI provider."""

    executive_summary: str
    key_findings: list[str] = Field(default_factory=list)
    anomalies: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    confidence: Literal["low", "medium", "high"]
    assumptions: list[str] = Field(default_factory=list)


class DashboardAnswerResponse(BaseModel):
    """Structured answer for a dashboard question."""

    answer: str
    evidence: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    confidence: Literal["low", "medium", "high"]


class MetricsRequest(BaseModel):
    """Request containing sanitized metrics and aggregations."""

    metrics: dict[str, Any] = Field(default_factory=dict)


class DashboardQuestionRequest(BaseModel):
    """Request for dashboard Q&A."""

    question: str
    dashboard_context: dict[str, Any] = Field(default_factory=dict)


class RecommendationRequest(BaseModel):
    """Request for AI recommendations."""

    analytics_context: dict[str, Any] = Field(default_factory=dict)
