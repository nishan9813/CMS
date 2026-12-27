"""Business logic and use-case orchestration for this domain."""

from __future__ import annotations

from app.modules._template.repository import TemplateRepository


class TemplateService:
    """Service layer containing domain rules (never imports FastAPI HTTP types)."""

    def __init__(self, repository: TemplateRepository) -> None:
        self._repository = repository
