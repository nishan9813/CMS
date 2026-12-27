"""Tests for responsive Swagger UI and OpenAPI BearerAuth configuration."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.constants import Environment
from app.core.swagger import BEARER_SCHEME_NAME
from app.main import create_app


def test_swagger_ui_is_responsive_and_auto_authorizes(client: TestClient) -> None:
    response = client.get("/docs")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    body = response.text
    assert 'name="viewport"' in body
    assert '"persistAuthorization": true' in body
    assert "preauthorizeApiKey" in body
    assert "/auth/login" in body
    assert "@media (max-width: 768px)" in body


def test_openapi_defines_bearer_auth_and_public_health_routes(client: TestClient) -> None:
    response = client.get("/api/v1/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert BEARER_SCHEME_NAME in schema["components"]["securitySchemes"]
    assert schema["security"] == [{BEARER_SCHEME_NAME: []}]
    assert schema["paths"]["/api/v1/health"]["get"]["security"] == []
    assert schema["paths"]["/api/v1/ready"]["get"]["security"] == []


def test_swagger_ui_disabled_in_production() -> None:
    prod_settings = Settings(environment=Environment.PRODUCTION, log_level="WARNING")
    prod_app = create_app(settings=prod_settings)

    with TestClient(prod_app) as prod_client:
        response = prod_client.get("/docs")

    assert response.status_code == 404
    assert response.json()["success"] is False
