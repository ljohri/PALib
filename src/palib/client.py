"""HTTP client for Portfolio Adviser market data API."""

from __future__ import annotations

import os
from collections.abc import Iterator
from typing import Any, Literal

import httpx

from .errors import (
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)
from .models import EodHistory, MacroSnapshot, Ticker, UniversePage

DEFAULT_BASE_URL = "https://api.thereasoningroom.com"
Direction = Literal["back", "forward"]


def _normalize_base_url(base_url: str) -> str:
    """Return an API origin (scheme + host[+port]); reject path-bearing URLs.

    Endpoint paths like ``/api/market/eod/AAPL`` belong on method calls, not
    ``base_url``. Passing them produces doubled URLs and confusing 401s.
    """
    raw = base_url.strip()
    if not raw:
        raise ValidationError("Malformed base_url: empty string")

    try:
        parsed = httpx.URL(raw)
    except Exception as exc:
        raise ValidationError(f"Malformed base_url: {raw!r}") from exc

    if parsed.scheme not in ("http", "https"):
        raise ValidationError(
            f"Malformed base_url: expected http(s) origin, got {raw!r}"
        )
    if not parsed.host:
        raise ValidationError(f"Malformed base_url: missing host in {raw!r}")
    if parsed.username or parsed.password:
        raise ValidationError(
            f"Malformed base_url: credentials are not allowed in {raw!r}"
        )
    if parsed.query or parsed.fragment:
        raise ValidationError(
            "Malformed base_url: query/fragment not allowed — "
            "pass only the API origin "
            f"(e.g. {DEFAULT_BASE_URL!r}), got {raw!r}"
        )

    path = parsed.path or ""
    if path not in ("", "/"):
        raise ValidationError(
            "Malformed base_url: path not allowed — pass only the API origin "
            f"(e.g. {DEFAULT_BASE_URL!r}), not an endpoint path. Got {raw!r}"
        )

    # Rebuild so trailing slash / odd parsing never leaks into request joins.
    port = parsed.port
    if port is None:
        return f"{parsed.scheme}://{parsed.host}"
    return f"{parsed.scheme}://{parsed.host}:{port}"


class Client:
    """Synchronous client authenticated with a ``rr_live_`` API key.

    Parameters
    ----------
    api_key:
        User API key from Settings → Developer. Falls back to ``PALIB_API_KEY``
        or ``RR_API_KEY`` environment variables when omitted.
    base_url:
        API origin only (scheme + host[+port], no path). Defaults to
        production; use ``http://localhost:8000`` for local. Override with
        ``PALIB_BASE_URL``.
    timeout:
        Request timeout in seconds.
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str | None = None,
        timeout: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        key = (
            api_key
            or os.environ.get("PALIB_API_KEY")
            or os.environ.get("RR_API_KEY")
            or ""
        ).strip()
        if not key:
            raise AuthenticationError(
                "API key required — pass api_key= or set PALIB_API_KEY / RR_API_KEY"
            )
        if not key.startswith("rr_live_") and not key.startswith("rr_test_"):
            # Allow non-prefixed keys for future formats, but warn via message on 401.
            pass

        origin = _normalize_base_url(
            base_url
            or os.environ.get("PALIB_BASE_URL")
            or DEFAULT_BASE_URL
        )

        self.base_url = origin
        self._client = httpx.Client(
            base_url=origin,
            headers={
                "Authorization": f"Bearer {key}",
                "Accept": "application/json",
                "User-Agent": "palib/0.2.0",
            },
            timeout=timeout,
            transport=transport,
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> Client:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # ── universe ──────────────────────────────────────────────────────────

    def list_universe(
        self,
        *,
        active: bool = True,
        q: str | None = None,
        limit: int = 500,
        cursor: str | None = None,
    ) -> UniversePage:
        """Fetch one page of the ticker universe (keyset pagination)."""
        params: dict[str, Any] = {"active": active, "limit": limit}
        if q:
            params["q"] = q
        if cursor:
            params["cursor"] = cursor
        data = self._request("GET", "/api/market/universe", params=params)
        return UniversePage.from_dict(data)

    def iter_universe(
        self,
        *,
        active: bool = True,
        q: str | None = None,
        page_size: int = 500,
    ) -> Iterator[Ticker]:
        """Walk the full universe via cursor pagination."""
        cursor: str | None = None
        while True:
            page = self.list_universe(
                active=active, q=q, limit=page_size, cursor=cursor
            )
            yield from page.tickers
            if not page.next_cursor:
                break
            cursor = page.next_cursor

    # ── EOD ───────────────────────────────────────────────────────────────

    def get_eod(
        self,
        symbol: str,
        *,
        date: str | None = None,
        days: int = 1,
        direction: Direction = "back",
    ) -> EodHistory:
        """Fetch EOD history for ``symbol``.

        ``days`` counts **trading rows**, not calendar days. Non-trading
        ``date`` anchors snap backward when ``direction='back'``.
        """
        sym = symbol.strip().upper()
        if not sym:
            raise ValidationError("symbol is required")
        params: dict[str, Any] = {"days": days, "direction": direction}
        if date:
            params["date"] = date
        data = self._request("GET", f"/api/market/eod/{sym}", params=params)
        return EodHistory.from_dict(data)

    # ── macro snapshot ────────────────────────────────────────────────────

    def get_macro_snapshot(self) -> MacroSnapshot:
        """Latest macro metrics (10Y Treasury, VIX, gold, oil, Bitcoin)."""
        data = self._request("GET", "/api/market/macro/snapshot")
        return MacroSnapshot.from_dict(data)

    # ── HTTP ──────────────────────────────────────────────────────────────

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        try:
            response = self._client.request(method, path, params=params)
        except httpx.RequestError as exc:
            raise APIError(f"Request failed: {exc}") from exc

        if response.status_code == 401:
            raise AuthenticationError(
                "Invalid or expired API key",
                status_code=401,
                detail=_detail(response),
            )
        if response.status_code == 403:
            raise AuthenticationError(
                "Forbidden — missing scope or invite",
                status_code=403,
                detail=_detail(response),
            )
        if response.status_code == 404:
            raise NotFoundError(
                "Not found",
                status_code=404,
                detail=_detail(response),
            )
        if response.status_code == 422:
            raise ValidationError(
                "Invalid request",
                status_code=422,
                detail=_detail(response),
            )
        if response.status_code == 429:
            raise RateLimitError(
                "Rate limited",
                status_code=429,
                detail=_detail(response),
            )
        if response.status_code == 501:
            raise APIError(
                "Not implemented",
                status_code=501,
                detail=_detail(response),
            )
        if response.status_code >= 400:
            raise APIError(
                f"HTTP {response.status_code}",
                status_code=response.status_code,
                detail=_detail(response),
            )

        try:
            payload = response.json()
        except ValueError as exc:
            raise APIError("Response was not JSON") from exc
        if not isinstance(payload, dict):
            raise APIError("Unexpected response shape")
        return payload


def _detail(response: httpx.Response) -> Any:
    try:
        body = response.json()
        if isinstance(body, dict) and "detail" in body:
            return body["detail"]
        return body
    except ValueError:
        return response.text
