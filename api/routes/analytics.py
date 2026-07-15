"""Analytics placeholder routes."""

from __future__ import annotations

from fastapi import APIRouter

from api.schemas import AnalyticsSummaryResponse

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummaryResponse)
def analytics_summary() -> AnalyticsSummaryResponse:
    """Return a placeholder until warehouse views exist."""
    return AnalyticsSummaryResponse(
        status="pending_dataset",
        message="Add a dataset and configure SQL transformations before analytics are available.",
        metrics={},
    )
