"""Domain-specific exceptions for this module."""

from __future__ import annotations

from app.core.exceptions import NotFoundError


class TemplateNotFoundError(NotFoundError):
    """Raised when the requested resource does not exist."""

    error_code = "TEMPLATE_NOT_FOUND"
