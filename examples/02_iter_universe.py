#!/usr/bin/env python3
"""Example: Client.iter_universe — walk pages via cursor pagination."""

from __future__ import annotations

import os
import sys

from palib import Client


def main() -> int:
    if not (os.environ.get("PALIB_API_KEY") or os.environ.get("RR_API_KEY")):
        print("Set PALIB_API_KEY (or RR_API_KEY) before running this example.", file=sys.stderr)
        return 1

    max_tickers = 50  # keep the demo short
    with Client() as client:
        n = 0
        for t in client.iter_universe(active=True, q="A", page_size=25):
            print(t.ticker, t.market_cap_b)
            n += 1
            if n >= max_tickers:
                print(f"(stopped after {max_tickers} tickers)")
                break
        else:
            print(f"fetched {n} tickers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
