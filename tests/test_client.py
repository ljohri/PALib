"""Unit tests for PALib (mocked HTTP)."""

from __future__ import annotations

import httpx
import pytest
import respx

from palib import AuthenticationError, Client, NotFoundError, RateLimitError
from palib.errors import APIError, ValidationError


BASE = "https://api.thereasoningroom.com"


@pytest.fixture
def client() -> Client:
    return Client(api_key="rr_live_testkey", base_url=BASE)


def test_requires_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PALIB_API_KEY", raising=False)
    monkeypatch.delenv("RR_API_KEY", raising=False)
    with pytest.raises(AuthenticationError):
        Client(api_key=None)


def test_rejects_base_url_with_endpoint_path() -> None:
    with pytest.raises(ValidationError, match="Malformed base_url"):
        Client(
            api_key="rr_live_testkey",
            base_url=f"{BASE}/api/market/eod/AAPL",
        )


def test_rejects_base_url_with_query() -> None:
    with pytest.raises(ValidationError, match="query/fragment"):
        Client(api_key="rr_live_testkey", base_url=f"{BASE}?x=1")


def test_rejects_base_url_with_credentials() -> None:
    with pytest.raises(ValidationError, match="credentials"):
        Client(api_key="rr_live_testkey", base_url="https://user:pass@api.thereasoningroom.com")


def test_accepts_base_url_with_trailing_slash() -> None:
    client = Client(api_key="rr_live_testkey", base_url=f"{BASE}/")
    assert client.base_url == BASE
    client.close()


@respx.mock
def test_list_universe(client: Client) -> None:
    respx.get(f"{BASE}/api/market/universe").mock(
        return_value=httpx.Response(
            200,
            json={
                "as_of": None,
                "count": 1,
                "next_cursor": None,
                "columns": ["ticker", "market_cap_b"],
                "tickers": [
                    {
                        "ticker": "AAPL",
                        "name": "Apple Inc",
                        "active": True,
                        "market_cap_b": 3200.5,
                    }
                ],
            },
        )
    )
    page = client.list_universe(limit=10)
    assert page.count == 1
    assert page.tickers[0].ticker == "AAPL"
    assert page.tickers[0].market_cap_b == 3200.5


@respx.mock
def test_iter_universe_paginates(client: Client) -> None:
    route = respx.get(f"{BASE}/api/market/universe")
    route.side_effect = [
        httpx.Response(
            200,
            json={
                "count": 1,
                "next_cursor": "AAPL",
                "tickers": [{"ticker": "AAPL", "active": True}],
            },
        ),
        httpx.Response(
            200,
            json={
                "count": 1,
                "next_cursor": None,
                "tickers": [{"ticker": "MSFT", "active": True}],
            },
        ),
    ]
    tickers = [t.ticker for t in client.iter_universe(page_size=1)]
    assert tickers == ["AAPL", "MSFT"]
    assert route.call_count == 2


@respx.mock
def test_get_eod(client: Client) -> None:
    respx.get(f"{BASE}/api/market/eod/AAPL").mock(
        return_value=httpx.Response(
            200,
            json={
                "symbol": "AAPL",
                "anchor_date": "2026-07-08",
                "days_requested": 2,
                "rows_returned": 2,
                "market_cap_b": 3200.5,
                "market_cap_note": "Latest universe snapshot",
                "columns": ["symbol", "date", "adj_close"],
                "rows": [
                    {"symbol": "AAPL", "date": "2026-07-08", "adj_close": 210.0},
                    {"symbol": "AAPL", "date": "2026-07-07", "adj_close": 209.0},
                ],
            },
        )
    )
    hist = client.get_eod("aapl", days=2)
    assert hist.symbol == "AAPL"
    assert hist.rows_returned == 2
    assert hist.market_cap_b == 3200.5


@respx.mock
def test_get_macro_snapshot(client: Client) -> None:
    respx.get(f"{BASE}/api/market/macro/snapshot").mock(
        return_value=httpx.Response(
            200,
            json={
                "as_of": "2026-07-14T12:00:00+00:00",
                "metrics": {
                    "treasury_10y": {
                        "value": 4.62,
                        "change_pct": 0.09,
                        "source": "fred",
                    },
                    "vix": {"value": 17.16, "change_pct": 8.85, "source": "fmp"},
                    "gold": {"value": 4028.0, "change_pct": 0.01, "source": "fmp"},
                    "oil": {"value": 79.69, "change_pct": -0.57, "source": "fmp"},
                    "btc": {
                        "value": 61976.74,
                        "change_pct": -2.34,
                        "source": "tiingo",
                        "stale": True,
                    },
                },
            },
        )
    )
    snap = client.get_macro_snapshot()
    assert snap.as_of == "2026-07-14T12:00:00+00:00"
    assert snap.metrics["vix"].value == 17.16
    assert snap.metrics["btc"].stale is True
    assert snap.metrics["treasury_10y"].source == "fred"


@respx.mock
def test_unknown_ticker(client: Client) -> None:
    respx.get(f"{BASE}/api/market/eod/ZZZZ").mock(
        return_value=httpx.Response(404, json={"detail": {"error": "unknown_ticker"}})
    )
    with pytest.raises(NotFoundError) as exc:
        client.get_eod("ZZZZ")
    assert exc.value.status_code == 404


@respx.mock
def test_auth_error(client: Client) -> None:
    respx.get(f"{BASE}/api/market/universe").mock(
        return_value=httpx.Response(401, json={"detail": "Invalid or expired API key"})
    )
    with pytest.raises(AuthenticationError):
        client.list_universe()


@respx.mock
def test_forbidden_error(client: Client) -> None:
    respx.get(f"{BASE}/api/market/universe").mock(
        return_value=httpx.Response(403, json={"detail": "Forbidden"})
    )
    with pytest.raises(AuthenticationError) as exc:
        client.list_universe()
    assert exc.value.status_code == 403


@respx.mock
def test_validation_http_422(client: Client) -> None:
    respx.get(f"{BASE}/api/market/eod/AAPL").mock(
        return_value=httpx.Response(422, json={"detail": [{"msg": "invalid days"}]})
    )
    with pytest.raises(ValidationError) as exc:
        client.get_eod("AAPL", days=0)
    assert exc.value.status_code == 422


@respx.mock
def test_rate_limit_error(client: Client) -> None:
    respx.get(f"{BASE}/api/market/universe").mock(
        return_value=httpx.Response(429, json={"detail": "Rate limited"})
    )
    with pytest.raises(RateLimitError) as exc:
        client.list_universe()
    assert exc.value.status_code == 429


@respx.mock
def test_server_error(client: Client) -> None:
    respx.get(f"{BASE}/api/market/universe").mock(
        return_value=httpx.Response(500, json={"detail": "internal"})
    )
    with pytest.raises(APIError) as exc:
        client.list_universe()
    assert exc.value.status_code == 500


def test_empty_symbol(client: Client) -> None:
    with pytest.raises(ValidationError):
        client.get_eod("  ")
