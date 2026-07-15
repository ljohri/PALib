"""PALib — Python client for The Reasoning Room Portfolio Adviser API."""

from .client import Client
from .errors import (
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)
from .models import EodHistory, MacroMetric, MacroSnapshot, Ticker, UniversePage

__all__ = [
    "APIError",
    "AuthenticationError",
    "Client",
    "EodHistory",
    "MacroMetric",
    "MacroSnapshot",
    "NotFoundError",
    "RateLimitError",
    "Ticker",
    "UniversePage",
    "ValidationError",
]

__version__ = "0.2.0"
