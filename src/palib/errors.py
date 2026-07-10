"""Exception types raised by PALib."""

from __future__ import annotations

from typing import Any


class APIError(Exception):
    """Base error for Portfolio Adviser API failures."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        detail: Any = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.detail = detail


class AuthenticationError(APIError):
    """401 / invalid or missing API key."""


class NotFoundError(APIError):
    """404 — e.g. unknown ticker."""


class RateLimitError(APIError):
    """429 — too many requests."""


class ValidationError(APIError):
    """422 — invalid request parameters."""
