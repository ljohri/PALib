#!/usr/bin/env python3
"""Example: Client.get_macro_snapshot — latest macro metrics."""

from __future__ import annotations

import os
import sys

from palib import Client


def main() -> int:
    if not (os.environ.get("PALIB_API_KEY") or os.environ.get("RR_API_KEY")):
        print("Set PALIB_API_KEY (or RR_API_KEY) before running this example.", file=sys.stderr)
        return 1

    with Client() as client:
        snap = client.get_macro_snapshot()
        print(f"as_of={snap.as_of}")
        for key, metric in sorted(snap.metrics.items()):
            print(
                f"  {key:16s}  value={metric.value!s:>12}  "
                f"change_pct={metric.change_pct!s:>8}  "
                f"source={metric.source!r}  stale={metric.stale}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
