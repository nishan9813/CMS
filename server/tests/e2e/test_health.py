"""Smoke tests for health, middleware, and error envelope contracts."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.constants import REQUEST_ID_HEADER


def test_health_check_returns_ok_and_request_id(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert REQUEST_ID_HEADER in response.headers
    body = response.json()
    assert body["success"] is True
    assert body["data"]["status"] == "ok"


def test_health_check_preserves_incoming_request_id(client: TestClient) -> None:
    response = client.get("/api/v1/health", headers={REQUEST_ID_HEADER: "test-req-123"})

    assert response.status_code == 200
    assert response.headers[REQUEST_ID_HEADER] == "test-req-123"


def test_readiness_check_returns_ready(client: TestClient) -> None:
    response = client.get("/api/v1/ready")

    assert response.status_code == 200
    assert response.json() == {"success": True, "data": {"status": "ready"}, "message": None}


def test_not_found_uses_unified_error_envelope(client: TestClient) -> None:
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "HTTP_404"
    assert body["request_id"] == response.headers[REQUEST_ID_HEADER]
