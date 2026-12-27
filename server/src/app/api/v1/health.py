"""Liveness and readiness endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Request

from app.common.schemas import ApiResponse, BaseSchema

router = APIRouter(tags=["health"])


class HealthStatus(BaseSchema):
    """Health check payload."""

    status: str
    app: str
    version: str
    environment: str


@router.get(
    "/health",
    response_model=ApiResponse[HealthStatus],
    summary="Liveness check",
    openapi_extra={"security": []},
)
async def health_check(request: Request) -> ApiResponse[HealthStatus]:
    """Verify the service process is running."""
    settings = request.app.state.settings
    return ApiResponse(
        data=HealthStatus(
            status="ok",
            app=settings.app_name,
            version=settings.app_version,
            environment=settings.environment.value,
        )
    )


@router.get(
    "/ready",
    response_model=ApiResponse[dict[str, str]],
    summary="Readiness check",
    openapi_extra={"security": []},
)
async def readiness_check() -> ApiResponse[dict[str, str]]:
    """Verify external dependencies are ready to serve traffic."""
    # Add database/cache connectivity checks here once configured.
    return ApiResponse(data={"status": "ready"})
