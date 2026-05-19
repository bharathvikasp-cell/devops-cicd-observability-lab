from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint_returns_healthy():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert "X-Process-Time-Ms" in response.headers


def test_metrics_endpoint_exposes_prometheus_text():
    client.get("/work?units=2")
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "app_uptime_seconds" in response.text
    assert "app_requests_total" in response.text
