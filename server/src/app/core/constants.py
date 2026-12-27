"""Application-wide constants and enums."""

from __future__ import annotations

from enum import Enum

REQUEST_ID_HEADER = "X-Request-ID"


class Environment(str, Enum):
    """Supported runtime environments."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TEST = "test"
