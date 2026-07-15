# Getting started

## Install

From PyPI:

```bash
pip install rr-palib
# optional DataFrame helper
pip install rr-palib[pandas]
```

From a clone (editable):

```bash
git clone git@github.com:ljohri/PALib.git
cd PALib
uv pip install -e ".[dev,pandas]"
```

Import remains `palib` regardless of the distribution name `rr-palib`.

## Environment variables

| Variable | Purpose |
|----------|---------|
| `PALIB_API_KEY` | Preferred API key (`rr_live_…` or `rr_test_…`) |
| `RR_API_KEY` | Fallback if `PALIB_API_KEY` is unset |
| `PALIB_BASE_URL` | API origin override (default: production) |

Create a key in the Portfolio Adviser web app: **Settings → Developer**.

```python
from palib import Client

# Explicit key
client = Client(api_key="rr_live_...")

# Or from env (PALIB_API_KEY / RR_API_KEY)
client = Client()
```

See [Authentication](authentication.md) for details.

## Base URL rules

Default origin: `https://api.thereasoningroom.com`.

For local API:

```bash
export PALIB_BASE_URL=http://localhost:8000
```

or:

```python
Client(api_key="...", base_url="http://localhost:8000")
```

**`base_url` must be an origin only** — scheme + host (and optional port). Do **not** include endpoint paths such as `/api/market/eod/AAPL`. Paths belong on method calls (`get_eod`, `list_universe`, …).

Valid:

- `https://api.thereasoningroom.com`
- `https://api.thereasoningroom.com/` (trailing slash is stripped)
- `http://localhost:8000`

Invalid (raises `ValidationError` before any HTTP call):

- `https://api.thereasoningroom.com/api/market/eod/AAPL`
- URLs with query strings, fragments, or embedded credentials

Passing a path-bearing URL used to produce doubled request URLs and confusing `401` responses. The client now rejects those up front.

## Minimal example

```python
from palib import Client

with Client() as client:
    hist = client.get_eod("AAPL", days=5)
    print(hist.symbol, hist.anchor_date, len(hist.rows))
```

More scripts: [`examples/`](../examples/). Full method reference: [Client API](api/client.md).

## Next steps

1. [Authentication](authentication.md)
2. [Client API](api/client.md)
3. [Models](api/models.md) and [Errors](api/errors.md)
