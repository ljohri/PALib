"""Typed response models for market API payloads."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterator


@dataclass(frozen=True)
class Ticker:
    """One universe listing row."""

    ticker: str
    name: str | None = None
    source: str | None = None
    active: bool = True
    first_eod_date: str | None = None
    last_eod_date: str | None = None
    market_cap_b: float | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Ticker:
        return cls(
            ticker=str(data["ticker"]),
            name=data.get("name"),
            source=data.get("source"),
            active=bool(data.get("active", True)),
            first_eod_date=data.get("first_eod_date"),
            last_eod_date=data.get("last_eod_date"),
            market_cap_b=_optional_float(data.get("market_cap_b")),
        )


@dataclass
class UniversePage:
    """One page of `GET /api/market/universe`."""

    tickers: list[Ticker]
    count: int
    next_cursor: str | None = None
    as_of: str | None = None
    columns: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> UniversePage:
        return cls(
            tickers=[Ticker.from_dict(t) for t in data.get("tickers") or []],
            count=int(data.get("count") or 0),
            next_cursor=data.get("next_cursor"),
            as_of=data.get("as_of"),
            columns=list(data.get("columns") or []),
        )

    def __iter__(self) -> Iterator[Ticker]:
        return iter(self.tickers)


@dataclass
class EodHistory:
    """`GET /api/market/eod/{symbol}` response.

    ``market_cap_b`` is the **latest** universe snapshot (not historical per row).
    """

    symbol: str
    rows: list[dict[str, Any]]
    columns: list[str]
    anchor_date: str | None = None
    days_requested: int = 0
    rows_returned: int = 0
    market_cap_b: float | None = None
    market_cap_note: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EodHistory:
        return cls(
            symbol=str(data.get("symbol") or ""),
            rows=list(data.get("rows") or []),
            columns=list(data.get("columns") or []),
            anchor_date=data.get("anchor_date"),
            days_requested=int(data.get("days_requested") or 0),
            rows_returned=int(data.get("rows_returned") or 0),
            market_cap_b=_optional_float(data.get("market_cap_b")),
            market_cap_note=data.get("market_cap_note"),
        )

    def to_dataframe(self):  # type: ignore[no-untyped-def]
        """Return rows as a pandas DataFrame (requires ``palib[pandas]``)."""
        try:
            import pandas as pd
        except ImportError as exc:
            raise ImportError(
                "pandas is required for to_dataframe(); install with: pip install palib[pandas]"
            ) from exc
        return pd.DataFrame(self.rows, columns=self.columns or None)


@dataclass(frozen=True)
class MacroMetric:
    """One metric inside a macro snapshot."""

    value: float | None
    change_pct: float | None = None
    source: str | None = None
    stale: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> MacroMetric:
        if not data:
            return cls(value=None, stale=True)
        return cls(
            value=_optional_float(data.get("value")),
            change_pct=_optional_float(data.get("change_pct")),
            source=data.get("source"),
            stale=bool(data.get("stale", False)),
        )


@dataclass
class MacroSnapshot:
    """`GET /api/market/macro/snapshot` response."""

    as_of: str | None
    metrics: dict[str, MacroMetric]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MacroSnapshot:
        raw_metrics = data.get("metrics") or {}
        metrics = {
            key: MacroMetric.from_dict(val if isinstance(val, dict) else None)
            for key, val in raw_metrics.items()
        }
        return cls(as_of=data.get("as_of"), metrics=metrics)


def _optional_float(value: Any) -> float | None:
    if value is None:
        return None
    return float(value)
