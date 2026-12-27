"""Shared Pydantic schemas and response envelopes."""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class BaseSchema(BaseModel):
    """Base schema with shared Pydantic configuration."""

    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
        populate_by_name=True,
    )


class ErrorDetail(BaseModel):
    """Machine- and human-readable error payload."""

    code: str
    message: str
    details: Any = None


class ErrorResponse(BaseModel):
    """Standardized error envelope returned by all exception handlers."""

    success: bool = False
    error: ErrorDetail
    request_id: str | None = None


class ApiResponse(BaseModel, Generic[T]):
    """Standardized success envelope for API endpoints."""

    success: bool = True
    data: T
    message: str | None = None


class PaginationParams(BaseModel):
    """Validated pagination query parameters."""

    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class PaginationMeta(BaseModel):
    """Pagination metadata returned alongside paged results."""

    page: int
    page_size: int
    total: int
    total_pages: int


class PaginatedResponse(BaseModel, Generic[T]):
    """Standardized paginated list response."""

    success: bool = True
    data: list[T]
    meta: PaginationMeta
