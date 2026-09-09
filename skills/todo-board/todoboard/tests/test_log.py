"""Tests for the LOG.md row helpers (todoboard.log)."""
from __future__ import annotations

import pytest

from todoboard import log

from .conftest import LOG_STUB


def test_build_row_basic():
    row = log.build_row("2026-07-21", "t260719a", "Design-review loop",
                        "agent-system")
    assert row == (
        "| 2026-07-21 | t260719a | Design-review loop | agent-system |"
    )


def test_build_row_empty_area_becomes_dash():
    row = log.build_row("2026-07-21", "t1", "Chore", "")
    assert row.endswith("| — |")


def test_build_row_escapes_pipes():
    row = log.build_row("2026-07-21", "t1", "a | b", "x|y")
    assert r"a \| b" in row
    assert r"x\|y" in row
    assert row.count("|") - row.count(r"\|") == 5  # 4 cells → 5 unescaped bars


@pytest.mark.parametrize("outcome", ["dropped", "superseded"])
def test_build_row_marks_exceptional_outcome_in_item(outcome):
    row = log.build_row("2026-07-21", "t1", "Old plan", "dev", outcome=outcome)
    assert f"Old plan [{outcome}]" in row


def test_build_row_omits_default_shipped_outcome():
    row = log.build_row("2026-07-21", "t1", "Shipped work", "dev")
    assert "shipped" not in row


def test_insert_row_goes_directly_under_divider():
    out = log.insert_row(LOG_STUB, "| ROW-A |")
    lines = out.splitlines()
    divider = next(i for i, ln in enumerate(lines)
                   if ln.strip().startswith("|") and "--" in ln)
    assert lines[divider + 1] == "| ROW-A |"


def test_insert_row_matches_existing_column_padding():
    existing = (
        "# LOG\n\n"
        "| Closed     | ID           | Item                 | Area         |\n"
        "| ---------- | ------------ | -------------------- | ------------ |\n"
    )
    row = log.build_row("2026-07-28", "t1", "Short item", "dev")
    out = log.insert_row(existing, row)
    assert (
        "| 2026-07-28 | t1           | Short item           | dev          |"
        in out
    )


def test_insert_row_is_newest_first():
    once = log.insert_row(LOG_STUB, "| OLD |")
    twice = log.insert_row(once, "| NEW |")
    lines = twice.splitlines()
    assert lines.index("| NEW |") < lines.index("| OLD |")


def test_insert_row_preserves_trailing_newline():
    assert log.insert_row(LOG_STUB, "| R |").endswith("\n")


def test_insert_row_raises_without_divider():
    with pytest.raises(ValueError):
        log.insert_row("# LOG\n\nno table here\n", "| R |")
