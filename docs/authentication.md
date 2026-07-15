# Authentication

PALib uses a Bearer API key on every request.

## Obtaining a key

1. Sign in to the Portfolio Adviser web app.
2. Open **Settings → Developer**.
3. Create a key. Production keys look like `rr_live_…`.

Keep keys out of source control. Prefer environment variables.

## Passing the key

```python
from palib import Client

# 1. Explicit argument
client = Client(api_key="rr_live_...")

# 2. Environment (checked in order)
#    PALIB_API_KEY, then RR_API_KEY
client = Client()
```

If no key is available, construction raises `AuthenticationError` immediately (no network call).

## Request headers

The client sets:

| Header | Value |
|--------|-------|
| `Authorization` | `Bearer <api_key>` |
| `Accept` | `application/json` |
| `User-Agent` | `palib/<version>` |

## Auth failures

| HTTP status | Exception | Typical cause |
|-------------|-----------|---------------|
| 401 | `AuthenticationError` | Invalid or expired key |
| 403 | `AuthenticationError` | Missing scope or invite |

```python
from palib import Client, AuthenticationError

try:
    with Client(api_key="rr_live_bad") as client:
        client.list_universe(limit=1)
except AuthenticationError as e:
    print(e.status_code, e.detail)
```

Also see [Errors](api/errors.md) and [`examples/05_error_handling.py`](../examples/05_error_handling.py).
