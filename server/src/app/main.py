"""Application factory and ASGI entrypoint."""

from __future__ import annotations

from fastapi import FastAPI

from app.api.v1.router import api_v1_router
from app.core.config import Settings, get_settings
from app.core.exceptions import register_exception_handlers
from app.core.lifespan import lifespan
from app.core.logging import configure_logging
from app.core.swagger import configure_openapi, register_swagger_ui
from app.middleware.setup import register_middlewares


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    resolved_settings = settings or get_settings()
    configure_logging(level=resolved_settings.log_level, environment=resolved_settings.environment)

    app = FastAPI(
        title=resolved_settings.app_name,
        version=resolved_settings.app_version,
        debug=resolved_settings.debug,
        lifespan=lifespan,
        docs_url=None,
        redoc_url="/redoc" if resolved_settings.docs_enabled else None,
        openapi_url=f"{resolved_settings.api_v1_prefix}/openapi.json"
        if resolved_settings.docs_enabled
        else None,
    )

    app.state.settings = resolved_settings

    register_middlewares(app, resolved_settings)
    register_exception_handlers(app)
    app.include_router(api_v1_router, prefix=resolved_settings.api_v1_prefix)

    if resolved_settings.docs_enabled:
        configure_openapi(app)
        register_swagger_ui(app, resolved_settings)

    return app


app = create_app()
