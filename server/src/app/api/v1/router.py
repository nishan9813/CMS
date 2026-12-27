"""API v1 router aggregation."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.health import router as health_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)

# Register domain module routers below, e.g.:
# from app.modules.auth.router import router as auth_router
# api_v1_router.include_router(auth_router, prefix="/auth", tags=["auth"])
