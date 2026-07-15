"""AI insight routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ai.business_summary import generate_business_summary
from ai.dashboard_assistant import answer_dashboard_question
from ai.recommendation_engine import generate_recommendations
from ai.schemas import (
    BusinessInsightResponse,
    DashboardAnswerResponse,
    DashboardQuestionRequest,
    MetricsRequest,
    RecommendationRequest,
)

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])


@router.post("/business-summary", response_model=BusinessInsightResponse)
def business_summary(request: MetricsRequest) -> BusinessInsightResponse:
    """Generate an AI business summary from supplied KPIs."""
    try:
        return generate_business_summary(request.metrics)
    except Exception as exc:  # noqa: BLE001 - surfaced as API error.
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/dashboard-question", response_model=DashboardAnswerResponse)
def dashboard_question(request: DashboardQuestionRequest) -> DashboardAnswerResponse:
    """Answer a dashboard question from supplied context."""
    try:
        return answer_dashboard_question(request.question, request.dashboard_context)
    except Exception as exc:  # noqa: BLE001 - surfaced as API error.
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/recommendations", response_model=BusinessInsightResponse)
def recommendations(request: RecommendationRequest) -> BusinessInsightResponse:
    """Generate recommendations from supplied analytics context."""
    try:
        return generate_recommendations(request.analytics_context)
    except Exception as exc:  # noqa: BLE001 - surfaced as API error.
        raise HTTPException(status_code=400, detail=str(exc)) from exc
