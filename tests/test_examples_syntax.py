"""Smoke-check that example scripts are valid Python (no live API calls)."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"


def _example_scripts() -> list[Path]:
    return sorted(EXAMPLES_DIR.glob("*.py"))


def test_examples_directory_exists() -> None:
    assert EXAMPLES_DIR.is_dir(), f"missing examples dir: {EXAMPLES_DIR}"


def test_expected_example_scripts_present() -> None:
    names = {p.name for p in _example_scripts()}
    expected = {
        "01_list_universe.py",
        "02_iter_universe.py",
        "03_get_eod.py",
        "04_get_macro_snapshot.py",
        "05_error_handling.py",
    }
    assert expected <= names


@pytest.mark.parametrize("path", _example_scripts(), ids=lambda p: p.name)
def test_example_compiles(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    compile(tree, str(path), "exec")
