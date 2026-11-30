import main
from fastapi.testclient import TestClient


client = TestClient(main.app)


def test_health():
    response = client.get("/healthz")
    assert response.status_code == 200


def test_readiness():
    response = client.get("/readyz")
    assert response.status_code == 200


def test_orders_success(monkeypatch):
    monkeypatch.setattr(main, "ERROR_RATE", 0)
    monkeypatch.setattr(main, "LATENCY_MS", 0)

    response = client.get("/orders")

    assert response.status_code == 200
    assert len(response.json()["orders"]) == 2


def test_orders_failure(monkeypatch):
    monkeypatch.setattr(main, "ERROR_RATE", 1)
    monkeypatch.setattr(main, "LATENCY_MS", 0)

    response = client.get("/orders")

    assert response.status_code == 503


def test_metrics():
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "http_requests_total" in response.text