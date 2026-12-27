"""Data access layer (repository contract) for this domain."""

from __future__ import annotations

from typing import Protocol


class TemplateRepository(Protocol):
    """Repository interface isolating database queries from business logic."""
