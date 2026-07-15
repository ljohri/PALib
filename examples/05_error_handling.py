#!/usr/bin/env python3
"""Example: handling AuthenticationError, NotFoundError, ValidationError, etc."""

from __future__ import annotations

import os
import sys

from palib import (
    APIError,
    AuthenticationError,
    Client,
    NotFoundError,
    RateLimitError,
    ValidationError,
)


def main() -> int:
    if not (os.environ.get("PALIB_API_KEY") or os.environ.get("RR_API_KEY")):
        print("Set PALIB_API_KEY (or RR_API_KEY) before running this example.", file=sys.stderr)
        return 1

    # Client-side validation (no HTTP) — base_url must be origin only
    try:
        Client(base_url="https://api.thereasoningroom.com/api/market/eod/AAPL")
    except ValidationError as e:
        print(f"expected ValidationError for bad base_url: {e}")

    with Client() as client:
        # Empty symbol → ValidationError before the request
        try:
            client.get_eod("  ")
        except ValidationError as e:
            print(f"expected ValidationError for empty symbol: {e}")

        # Unknown ticker → NotFoundError (404) when the API rejects it
        try:
            client.get_eod("ZZZZNOPE")
        except NotFoundError as e:
            print(f"expected NotFoundError: status={e.status_code} detail={e.detail!r}")
        except AuthenticationError as e:
            print(f"auth failed: status={e.status_code} detail={e.detail!r}")
            return 1
        except RateLimitError as e:
            print(f"rate limited: {e}")
            return 1
        except APIError as e:
            print(f"other API error: status={e.status_code} detail={e.detail!r}")
            return 1

        # Happy path after error demos
        hist = client.get_eod("AAPL", days=1)
        print(f"ok: {hist.symbol} rows={hist.rows_returned}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
