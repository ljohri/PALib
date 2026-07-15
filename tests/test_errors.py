"""Unit tests for palib.errors."""

from __future__ import annotations

from palib.errors import (
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)


def test_api_error_attributes() -> None:
    err = APIError("boom", status_code=500, detail={"error": "x"})
    assert str(err) == "boom"
    assert err.status_code == 500
    assert err.detail == {"error": "x"}


def test_subclass_inheritance() -> None:
    assert issubclass(AuthenticationError, APIError)
    assert issubclass(NotFoundError, APIError)
    assert issubclass(RateLimitError, APIError)
    assert issubclass(ValidationError, APIError)


def test_authentication_error() -> None:
    err = AuthenticationError("bad key", status_code=401, detail="invalid")
    assert isinstance(err, APIError)
    assert err.status_code == 401
    assert err.detail == "invalid"


def test_not_found_error() -> None:
    err = NotFoundError("missing", status_code=404, detail={"error": "unknown_ticker"})
    assert err.status_code == 404
    assert err.detail == {"error": "unknown_ticker"}


def test_rate_limit_error() -> None:
    err = RateLimitError("slow down", status_code=429)
    assert err.status_code == 429
    assert err.detail is None


def test_validation_error() -> None:
    err = ValidationError("bad params", status_code=422, detail=[{"loc": "days"}])
    assert err.status_code == 422
    assert err.detail == [{"loc": "days"}]
