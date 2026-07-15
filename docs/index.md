# PALib documentation

Python client for **The Reasoning Room** Portfolio Adviser market data API.

Package name on PyPI: **`rr-palib`**. Import name: **`palib`**.

## Quick start

```bash
pip install rr-palib
export PALIB_API_KEY=rr_live_...
```

```python
from palib import Client

with Client() as client:
    page = client.list_universe(limit=10, q="AA")
    for t in page:
        print(t.ticker, t.market_cap_b)
```

## Contents

| Guide | Description |
|-------|-------------|
| [Getting started](getting-started.md) | Install, env vars, `base_url` rules |
| [Authentication](authentication.md) | API keys, headers, 401/403 |
| [Client API](api/client.md) | `Client` and every public method |
| [Models](api/models.md) | `Ticker`, `UniversePage`, `EodHistory`, macro types |
| [Errors](api/errors.md) | Exception hierarchy and status mapping |

Runnable scripts live in [`examples/`](../examples/).

## Public exports

```python
from palib import (
    Client,
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ValidationError,
    Ticker,
    UniversePage,
    EodHistory,
    MacroMetric,
    MacroSnapshot,
)
```

## Related

- Live API: `https://api.thereasoningroom.com`
- Source: [github.com/ljohri/PALib](https://github.com/ljohri/PALib)
