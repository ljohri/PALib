"""Unit tests for palib.models."""

from __future__ import annotations

import pytest

from palib.models import EodHistory, MacroMetric, MacroSnapshot, Ticker, UniversePage


def test_ticker_from_dict_minimal() -> None:
    t = Ticker.from_dict({"ticker": "AAPL"})
    assert t.ticker == "AAPL"
    assert t.name is None
    assert t.active is True
    assert t.market_cap_b is None


def test_ticker_from_dict_full() -> None:
    t = Ticker.from_dict(
        {
            "ticker": "MSFT",
            "name": "Microsoft",
            "source": "fmp",
            "active": False,
            "first_eod_date": "1986-03-13",
            "last_eod_date": "2026-07-14",
            "market_cap_b": 3100.25,
        }
    )
    assert t.ticker == "MSFT"
    assert t.name == "Microsoft"
    assert t.source == "fmp"
    assert t.active is False
    assert t.first_eod_date == "1986-03-13"
    assert t.last_eod_date == "2026-07-14"
    assert t.market_cap_b == 3100.25


def test_universe_page_from_dict_and_iter() -> None:
    page = UniversePage.from_dict(
        {
            "count": 2,
            "next_cursor": "MSFT",
            "as_of": "2026-07-14",
            "columns": ["ticker", "name"],
            "tickers": [
                {"ticker": "AAPL", "active": True},
                {"ticker": "MSFT", "name": "Microsoft"},
            ],
        }
    )
    assert page.count == 2
    assert page.next_cursor == "MSFT"
    assert page.as_of == "2026-07-14"
    assert page.columns == ["ticker", "name"]
    assert [t.ticker for t in page] == ["AAPL", "MSFT"]


def test_universe_page_empty_tickers() -> None:
    page = UniversePage.from_dict({"count": 0})
    assert page.tickers == []
    assert page.count == 0
    assert page.next_cursor is None
    assert list(page) == []


def test_eod_history_from_dict() -> None:
    hist = EodHistory.from_dict(
        {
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
        }
    )
    assert hist.symbol == "AAPL"
    assert hist.rows_returned == 2
    assert hist.rows[0]["date"] == "2026-07-08"
    assert hist.market_cap_b == 3200.5
    assert hist.market_cap_note == "Latest universe snapshot"


def test_eod_history_from_dict_defaults() -> None:
    hist = EodHistory.from_dict({})
    assert hist.symbol == ""
    assert hist.rows == []
    assert hist.columns == []
    assert hist.days_requested == 0
    assert hist.rows_returned == 0


def test_eod_to_dataframe_requires_pandas() -> None:
    hist = EodHistory.from_dict(
        {
            "symbol": "AAPL",
            "columns": ["date", "adj_close"],
            "rows": [{"date": "2026-07-08", "adj_close": 210.0}],
        }
    )
    try:
        import pandas  # noqa: F401
    except ImportError:
        with pytest.raises(ImportError, match="pandas is required"):
            hist.to_dataframe()
    else:
        df = hist.to_dataframe()
        assert list(df.columns) == ["date", "adj_close"]
        assert len(df) == 1


def test_macro_metric_from_none_is_stale() -> None:
    m = MacroMetric.from_dict(None)
    assert m.value is None
    assert m.stale is True
    assert m.change_pct is None
    assert m.source is None


def test_macro_metric_from_dict() -> None:
    m = MacroMetric.from_dict(
        {"value": 17.16, "change_pct": 8.85, "source": "fmp", "stale": False}
    )
    assert m.value == 17.16
    assert m.change_pct == 8.85
    assert m.source == "fmp"
    assert m.stale is False


def test_macro_snapshot_from_dict() -> None:
    snap = MacroSnapshot.from_dict(
        {
            "as_of": "2026-07-14T12:00:00+00:00",
            "metrics": {
                "vix": {"value": 17.16, "source": "fmp"},
                "btc": None,
            },
        }
    )
    assert snap.as_of == "2026-07-14T12:00:00+00:00"
    assert snap.metrics["vix"].value == 17.16
    assert snap.metrics["btc"].stale is True


def test_macro_snapshot_empty_metrics() -> None:
    snap = MacroSnapshot.from_dict({})
    assert snap.as_of is None
    assert snap.metrics == {}
