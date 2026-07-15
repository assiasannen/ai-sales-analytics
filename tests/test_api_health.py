from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app


def test_health_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analytics_summary_placeholder() -> None:
    client = TestClient(app)
    response = client.get("/api/v1/analytics/summary")
    assert response.status_code == 200
    assert response.json()["status"] == "pending_dataset"
