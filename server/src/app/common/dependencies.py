"""Reusable FastAPI dependencies shared across modules."""

from __future__ import annotations

from fastapi import Query

from app.common.schemas import PaginationParams


def get_pagination_params(
    page: int = Query(default=1, ge=1, description="1-based page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
) -> PaginationParams:
    """Parse and validate standard pagination query parameters."""
    return PaginationParams(page=page, page_size=page_size)
