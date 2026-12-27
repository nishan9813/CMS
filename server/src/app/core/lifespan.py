"""Application lifespan hooks for startup and shutdown resources."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage startup and shutdown lifecycle for shared resources."""
    settings = app.state.settings
    logger.info(
        "Starting %s v%s (env=%s)",
        settings.app_name,
        settings.app_version,
        settings.environment.value,
    )
    # Initialize shared clients/pools here (database, cache, HTTP client)

    try:
        yield
    finally:
        # Gracefully close shared clients/pools here
        logger.info("Shutting down %s", settings.app_name)
