"""Shared pytest fixtures for the CMS backend test suite."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.constants import Environment
from app.main import create_app


@pytest.fixture
def test_settings() -> Settings:
    """Provide isolated settings for tests."""
    return Settings(
        app_name="CMS API Test",
        environment=Environment.TEST,
        debug=True,
        log_level="WARNING",
    )


@pytest.fixture
def app(test_settings: Settings) -> FastAPI:
    """Create a fresh FastAPI application instance per test."""
    return create_app(settings=test_settings)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """Provide a synchronous TestClient with lifespan hooks active."""
    with TestClient(app) as test_client:
        yield test_client
