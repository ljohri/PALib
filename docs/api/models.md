# Models

Typed response models returned by [`Client`](client.md) methods. Defined in `palib.models`.

```python
from palib import Ticker, UniversePage, EodHistory, MacroMetric, MacroSnapshot
```

---

## `Ticker`

One universe listing row. Frozen dataclass.

| Field | Type | Description |
|-------|------|-------------|
| `ticker` | `str` | Symbol |
| `name` | `str \| None` | Company / instrument name |
| `source` | `str \| None` | Data source tag |
| `active` | `bool` | Listing active (default `True`) |
| `first_eod_date` | `str \| None` | Earliest EOD date available |
| `last_eod_date` | `str \| None` | Latest EOD date available |
| `market_cap_b` | `float \| None` | Market cap in billions (latest snapshot) |

```python
Ticker.from_dict(data: dict) -> Ticker
```

---

## `UniversePage`

One page of `GET /api/market/universe`.

| Field | Type | Description |
|-------|------|-------------|
| `tickers` | `list[Ticker]` | Page rows |
| `count` | `int` | Count for this page |
| `next_cursor` | `str \| None` | Cursor for the next page, or `None` if done |
| `as_of` | `str \| None` | Snapshot timestamp if provided |
| `columns` | `list[str]` | Column names from the API |

Iterable: `for t in page:` yields each `Ticker`.

```python
UniversePage.from_dict(data: dict) -> UniversePage
```

---

## `EodHistory`

Response from `GET /api/market/eod/{symbol}`.

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | Uppercased ticker |
| `rows` | `list[dict]` | EOD rows (dicts, not objects) |
| `columns` | `list[str]` | Column order for rows |
| `anchor_date` | `str \| None` | Effective anchor date |
| `days_requested` | `int` | `days` parameter echoed |
| `rows_returned` | `int` | Number of rows |
| `market_cap_b` | `float \| None` | **Latest** universe market cap (not historical per row) |
| `market_cap_note` | `str \| None` | Explanation of `market_cap_b` |

Access row fields as dict keys:

```python
for row in hist.rows:
    print(row["date"], row.get("adj_close"))
```

### `to_dataframe()`

```python
EodHistory.to_dataframe()  # -> pandas.DataFrame
```

Requires `pip install rr-palib[pandas]`. Raises `ImportError` with an install hint otherwise.

```python
EodHistory.from_dict(data: dict) -> EodHistory
```

---

## `MacroMetric`

One metric inside a macro snapshot. Frozen dataclass.

| Field | Type | Description |
|-------|------|-------------|
| `value` | `float \| None` | Latest value |
| `change_pct` | `float \| None` | Percent change |
| `source` | `str \| None` | Upstream source (e.g. `fred`, `fmp`) |
| `stale` | `bool` | `True` if data is missing or marked stale |

```python
MacroMetric.from_dict(data: dict | None) -> MacroMetric
```

If `data` is `None` or empty, returns `MacroMetric(value=None, stale=True)`.

---

## `MacroSnapshot`

Response from `GET /api/market/macro/snapshot`.

| Field | Type | Description |
|-------|------|-------------|
| `as_of` | `str \| None` | Snapshot timestamp |
| `metrics` | `dict[str, MacroMetric]` | Named metrics |

Common keys: `treasury_10y`, `vix`, `gold`, `oil`, `btc`.

```python
snap.metrics["vix"].value
snap.metrics["btc"].stale
```

```python
MacroSnapshot.from_dict(data: dict) -> MacroSnapshot
```
