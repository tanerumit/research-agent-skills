"""``dev/LOG.md`` ledger — row construction and insertion.

Pure helpers ported verbatim from the original close verb: they build one
escaped markdown table row for a closed item and insert it directly below the
ledger's divider (newest first). No filesystem or git side effects here.
"""
from __future__ import annotations

import re

_DIVIDER_RE = re.compile(r"^\s*\|[\s:\-|]+\|\s*$")
_CELL_SPLIT_RE = re.compile(r"(?<!\\)\|")


def _esc(value: str) -> str:
    """Make a value safe inside a markdown table cell."""
    return value.replace("|", r"\|").replace("\n", " ").strip()


def build_row(closed: str, item_id: str, item: str, area: str,
              outcome: str = "shipped") -> str:
    """Return the escaped markdown table row for a closed item."""
    if outcome != "shipped":
        item = f"{item} [{outcome}]"
    cells = [closed, item_id, item, area or "—"]
    return "| " + " | ".join(_esc(c) for c in cells) + " |"


def _cells(row: str) -> list[str]:
    """Return stripped Markdown cells, preserving escaped pipe characters."""
    parts = _CELL_SPLIT_RE.split(row.strip())
    if parts and parts[0] == "":
        parts = parts[1:]
    if parts and parts[-1] == "":
        parts = parts[:-1]
    return [part.strip() for part in parts]


def _align_like(row: str, divider: str) -> str:
    """Pad ``row`` to the divider's source widths when cell counts match."""
    cells = _cells(row)
    widths = [len(cell) for cell in _cells(divider)]
    if len(cells) != len(widths):
        return row
    return "| " + " | ".join(
        cell.ljust(width) for cell, width in zip(cells, widths, strict=True)
    ) + " |"


def insert_row(log_text: str, row: str) -> str:
    """Insert ``row`` directly below the table divider (newest first)."""
    lines = log_text.splitlines()
    for i, line in enumerate(lines):
        if _DIVIDER_RE.match(line) and "-" in line:
            lines.insert(i + 1, _align_like(row, line))
            return "\n".join(lines) + ("\n" if log_text.endswith("\n") else "")
    raise ValueError("no table divider found in LOG.md")
