#!/usr/bin/env python3
"""Example: Client.list_universe — one page of the ticker universe."""

from __future__ import annotations

import os
import sys

from palib import Client


def main() -> int:
    if not (os.environ.get("PALIB_API_KEY") or os.environ.get("RR_API_KEY")):
        print("Set PALIB_API_KEY (or RR_API_KEY) before running this example.", file=sys.stderr)
        return 1

    with Client() as client:
        page = client.list_universe(limit=20, q="AA", active=True)
        print(f"count={page.count} next_cursor={page.next_cursor!r} as_of={page.as_of!r}")
        for t in page:
            print(f"  {t.ticker:8s}  market_cap_b={t.market_cap_b}  name={t.name!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
