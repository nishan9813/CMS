"""Pydantic request and response DTOs for this domain."""

from __future__ import annotations

from app.common.schemas import BaseSchema


class TemplateCreate(BaseSchema):
    """Input schema for creating a resource."""


class TemplateUpdate(BaseSchema):
    """Input schema for updating a resource."""


class TemplateResponse(BaseSchema):
    """Output schema returned by API endpoints."""
