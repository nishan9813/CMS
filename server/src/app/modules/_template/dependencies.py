"""Domain-specific FastAPI dependency factories."""

from __future__ import annotations

from app.modules._template.service import TemplateService


def get_template_service() -> TemplateService:
    """Construct and return the domain service with wired dependencies."""
    raise NotImplementedError("Wire a concrete repository implementation for your domain.")
