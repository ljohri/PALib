# Errors

Exception types raised by PALib. All live in `palib.errors` and are re-exported from `palib`.

```python
from palib import (
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)
```

## Hierarchy

```text
APIError
├── AuthenticationError   # 401, 403; also missing API key at construct time
├── NotFoundError         # 404
├── RateLimitError        # 429
└── ValidationError       # 422; also bad client-side params / base_url
```

## `APIError`

Base class for Portfolio Adviser API failures.

| Attribute | Type | Description |
|-----------|------|-------------|
| `args[0]` / `str(e)` | `str` | Human-readable message |
| `status_code` | `int \| None` | HTTP status when applicable |
| `detail` | `Any` | Parsed `detail` from JSON body, or raw body/text |

Also raised for:

- Network / transport failures (`httpx.RequestError`)
- Non-JSON or unexpected response shapes
- Other 4xx/5xx not mapped to a subclass (including `501`)

## Status → exception map

| HTTP | Exception | Typical message |
|------|-----------|-----------------|
| (construct, no key) | `AuthenticationError` | API key required |
| (bad `base_url`) | `ValidationError` | Malformed base_url… |
| (empty `symbol`) | `ValidationError` | symbol is required |
| 401 | `AuthenticationError` | Invalid or expired API key |
| 403 | `AuthenticationError` | Forbidden — missing scope or invite |
| 404 | `NotFoundError` | Not found |
| 422 | `ValidationError` | Invalid request |
| 429 | `RateLimitError` | Rate limited |
| 501 | `APIError` | Not implemented |
| other ≥400 | `APIError` | `HTTP {status}` |

## Handling pattern

```python
from palib import (
    Client,
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)

try:
    with Client() as client:
        hist = client.get_eod("AAPL", days=5)
except AuthenticationError as e:
    print("auth", e.status_code, e.detail)
except NotFoundError as e:
    print("unknown ticker", e.detail)
except ValidationError as e:
    print("bad request", e)
except RateLimitError:
    print("slow down")
except APIError as e:
    print("other API failure", e.status_code, e)
```

Example script: [`examples/05_error_handling.py`](../../examples/05_error_handling.py).
