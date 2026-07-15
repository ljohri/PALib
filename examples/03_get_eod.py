#!/usr/bin/env python3
"""Example: Client.get_eod — end-of-day history for a symbol."""

from __future__ import annotations

import os
import sys

from palib import Client


def main() -> int:
    if not (os.environ.get("PALIB_API_KEY") or os.environ.get("RR_API_KEY")):
        print("Set PALIB_API_KEY (or RR_API_KEY) before running this example.", file=sys.stderr)
        return 1

    symbol = (sys.argv[1] if len(sys.argv) > 1 else "AAPL").strip().upper()

    with Client() as client:
        hist = client.get_eod(symbol, days=10, direction="back")
        print(
            f"symbol={hist.symbol}  anchor_date={hist.anchor_date}  "
            f"rows={hist.rows_returned}  market_cap_b={hist.market_cap_b}"
        )
        if hist.market_cap_note:
            print(f"note: {hist.market_cap_note}")
        for row in hist.rows:
            # Rows are dicts — use keys, not attributes.
            print(f"  {row.get('date')}  adj_close={row.get('adj_close')}  close={row.get('close')}")

        # Optional pandas (requires: pip install rr-palib[pandas])
        try:
            df = hist.to_dataframe()
            print("\nDataFrame head:")
            print(df.head())
        except ImportError as exc:
            print(f"\n(skipping to_dataframe: {exc})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
