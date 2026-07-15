# Client API

Reference for `palib.Client` — synchronous HTTP client for market data endpoints.

```python
from palib import Client
```

## Constructor

```python
Client(
    api_key: str | None = None,
    *,
    base_url: str | None = None,
    timeout: float = 30.0,
    transport: httpx.BaseTransport | None = None,
)
```

| Parameter | Description |
|-----------|-------------|
| `api_key` | API key. Falls back to `PALIB_API_KEY`, then `RR_API_KEY`. |
| `base_url` | API **origin** only (no path). Default: `https://api.thereasoningroom.com`. Override with `PALIB_BASE_URL`. |
| `timeout` | Request timeout in seconds. |
| `transport` | Optional `httpx` transport (used in tests with mocks). |

Raises:

- `AuthenticationError` — no API key provided
- `ValidationError` — malformed `base_url` (path, query, credentials, etc.)

Attribute after construction:

- `client.base_url` — normalized origin string

## Context manager

Prefer `with` so the underlying HTTP connection is closed:

```python
with Client() as client:
    page = client.list_universe(limit=10)
```

Or call `client.close()` explicitly.

---

## `list_universe`

Fetch one page of the ticker universe (keyset / cursor pagination).

**HTTP:** `GET /api/market/universe`

```python
Client.list_universe(
    *,
    active: bool = True,
    q: str | None = None,
    limit: int = 500,
    cursor: str | None = None,
) -> UniversePage
```

| Parameter | Description |
|-----------|-------------|
| `active` | When `True`, only active listings. |
| `q` | Optional search / filter string. |
| `limit` | Page size. |
| `cursor` | Opaque cursor from a previous page’s `next_cursor`. |

**Returns:** [`UniversePage`](models.md#universepage) — iterable of [`Ticker`](models.md#ticker).

```python
with Client() as client:
    page = client.list_universe(limit=100, q="AA")
    print(page.count, page.next_cursor)
    for t in page:
        print(t.ticker, t.market_cap_b)
```

Example script: [`examples/01_list_universe.py`](../../examples/01_list_universe.py).

---

## `iter_universe`

Walk the full universe by following `next_cursor` until exhausted.

**HTTP:** repeated `GET /api/market/universe`

```python
Client.iter_universe(
    *,
    active: bool = True,
    q: str | None = None,
    page_size: int = 500,
) -> Iterator[Ticker]
```

| Parameter | Description |
|-----------|-------------|
| `active` | Passed through to `list_universe`. |
| `q` | Passed through to `list_universe`. |
| `page_size` | `limit` for each page request. |

```python
with Client() as client:
    for t in client.iter_universe(active=True, page_size=200):
        print(t.ticker)
```

Example script: [`examples/02_iter_universe.py`](../../examples/02_iter_universe.py).

---

## `get_eod`

Fetch end-of-day history for a symbol.

**HTTP:** `GET /api/market/eod/{symbol}`

```python
Client.get_eod(
    symbol: str,
    *,
    date: str | None = None,
    days: int = 1,
    direction: Literal["back", "forward"] = "back",
) -> EodHistory
```

| Parameter | Description |
|-----------|-------------|
| `symbol` | Ticker (trimmed and uppercased). Empty → `ValidationError`. |
| `date` | Optional anchor date (`YYYY-MM-DD`). |
| `days` | Number of **trading rows**, not calendar days. |
| `direction` | `"back"` or `"forward"` from the anchor. Non-trading anchors snap backward when `direction="back"`. |

**Returns:** [`EodHistory`](models.md#eodhistory). Rows are dicts; use `hist.rows[i]["date"]` etc. Optional `hist.to_dataframe()` with `rr-palib[pandas]`.

`market_cap_b` on the response is the **latest** universe snapshot, not a historical value per row.

```python
with Client() as client:
    hist = client.get_eod("AAPL", days=20)
    print(hist.anchor_date, hist.market_cap_b)
    for row in hist.rows:
        print(row["date"], row.get("adj_close"))
```

Example script: [`examples/03_get_eod.py`](../../examples/03_get_eod.py).

---

## `get_macro_snapshot`

Latest macro metrics (10Y Treasury, VIX, gold, oil, Bitcoin).

**HTTP:** `GET /api/market/macro/snapshot`

```python
Client.get_macro_snapshot() -> MacroSnapshot
```

**Returns:** [`MacroSnapshot`](models.md#macrosnapshot) with a `metrics` dict of [`MacroMetric`](models.md#macrometric) values.

Typical metric keys include: `treasury_10y`, `vix`, `gold`, `oil`, `btc`.

```python
with Client() as client:
    snap = client.get_macro_snapshot()
    print(snap.as_of)
    print(snap.metrics["vix"].value, snap.metrics["btc"].stale)
```

Example script: [`examples/04_get_macro_snapshot.py`](../../examples/04_get_macro_snapshot.py).

---

## `close`

```python
Client.close() -> None
```

Closes the underlying `httpx.Client`. Called automatically from `__exit__`.
