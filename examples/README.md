# PALib examples

Runnable scripts for each public `Client` method. They hit the live API — set a key first.

## Setup

```bash
cd PALib
uv pip install -e ".[dev,pandas]"   # or: pip install -e ".[dev,pandas]"
export PALIB_API_KEY=rr_live_...    # required
# optional:
# export PALIB_BASE_URL=http://localhost:8000
```

## Scripts

| Script | API |
|--------|-----|
| [`01_list_universe.py`](01_list_universe.py) | `Client.list_universe` |
| [`02_iter_universe.py`](02_iter_universe.py) | `Client.iter_universe` |
| [`03_get_eod.py`](03_get_eod.py) | `Client.get_eod` |
| [`04_get_macro_snapshot.py`](04_get_macro_snapshot.py) | `Client.get_macro_snapshot` |
| [`05_error_handling.py`](05_error_handling.py) | error types |

Run from the PALib root:

```bash
python examples/01_list_universe.py
```

Full docs: [`docs/index.md`](../docs/index.md).
