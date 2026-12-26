"""Shared terminal presentation for board rows and the next task."""
from __future__ import annotations

import re
import shutil
from datetime import datetime

from . import console as con, lifecycle, render
from .board import Item


def format_next(item: Item, resume: dict[str, str]) -> str:
    """Render the selected task and its restart cues for either board contract."""
    rank = "#" + str(item.queue) if item.queue is not None else "unranked"
    action = resume["next_action"] or "Open the note and record one concrete Next: action."
    lines = [f"  {con.bold(item.item_id)} [{rank}] — {item.title}",
             f"  {con.dim('next')} {action}"]
    if item.waiting_label:
        lines.append(f"  {con.dim('waiting on')} {item.waiting_label}")
    for label, key in (("stop when", "stop_when"), ("resume context", "resume_context")):
        if resume[key]:
            lines.append(f"  {con.dim(label)} {resume[key]}")
    lines.append(f"  {con.dim('note')} {con.show_path(item.path)}")
    if item.branch:
        lines.append(f"  {con.dim('branch')} {item.branch}")
    return "\n".join(lines)


HEADERS = ("#", "ID", "Item", "Area", "Status")
#: #, ID, Area and Status have fixed widths; Item takes the rest of the line.
FIXED = (2, 12, None, 12, 12)
#: Item's width at a 100-column terminal, and the least it is given while the
#: terminal has room; it shrinks toward ITEM_FLOOR only on narrower terminals.
ITEM_MIN = 52
ITEM_FLOOR = 8
GAP = "  "


#: Last-resort floors for a terminal too narrow for the fixed columns.
FLOORS = (2, 4, ITEM_FLOOR, 6, 6)


def _widths(available: int, first_width: int = 2) -> list[int]:
    fixed_columns = (first_width, *FIXED[1:])
    fixed = 2 + sum(w for w in fixed_columns if w) + len(GAP) * (len(fixed_columns) - 1)
    widths = [max(ITEM_FLOOR, available - fixed) if w is None else w for w in fixed_columns]
    # Below Item's floor, the fixed columns give way too, Area first.
    for index in (3, 4, 1):
        over = 2 + sum(widths) + len(GAP) * (len(widths) - 1) - available
        widths[index] -= min(max(0, over), widths[index] - FLOORS[index])
    return widths


def _wrap(value: str, width: int, *, hard: bool = False) -> list[str]:
    value = " ".join(value.split())
    if not value:
        return [""]
    if hard:
        return [value[index:index + width] for index in range(0, len(value), width)]
    lines: list[str] = []
    line = ""
    # A hyphenated word may break after its hyphens, so "raw-climate" wraps as
    # "raw-" / "climate" rather than mid-letter.
    tokens = [(piece, index > 0)
              for word in value.split()
              for index, piece in enumerate(re.findall(r"[^-]+-*|-+", word))]
    for word, joined in tokens:
        gap = "" if joined else " "
        if line and len(line) + len(gap) + len(word) > width:
            lines.append(line)
            line = ""
        while len(word) > width:
            if line:
                lines.append(line)
                line = ""
            lines.append(word[:width])
            word = word[width:]
        line = f"{line}{gap}{word}" if line else word
    if line:
        lines.append(line)
    return lines


def title(repo: str, updated: datetime | None) -> str:
    """The table heading: ``TODO · <repo>``, then ``updated <YYYY-MM-DD HH:MM>`` below."""
    heading = f"TODO · {repo}"
    if updated is not None:
        heading += f"\nupdated {updated:%Y-%m-%d %H:%M}"
    return heading


def format_items(items: list[Item], *, terminal_columns: int | None = None,
                 heading: str = "TODO", view: str = "work") -> str:
    """Render a responsive text table without changing the board's JSON view."""
    columns = terminal_columns or shutil.get_terminal_size((100, 24)).columns
    widths = _widths(columns, first_width=10 if view in {"closed", "all"} else 2)
    headers = (("Closed", "ID", "Item", "Outcome", "Area") if view == "closed" else
               ("Status", "ID", "Item", "Outcome", "Area") if view == "all" else HEADERS)
    first, *rest = heading.split("\n")
    lines = [con.bold(first), *(con.dim(line) for line in rest)]
    if rest:
        lines.append("")
    if not items:
        empty = "No open items" if view == "work" else "No items in this view"
        return "\n".join([*lines, f"  {con.dim(empty)}"])

    def join(cells: list[str]) -> str:
        return "  " + GAP.join(cells)

    # Item never runs wider than its longest title, so short boards leave no
    # dead space between Item and Area.
    rows = [render._row(item, base=None) for item in items]
    if view in {"closed", "all"}:
        rows = [[lifecycle.local_day(item.meta["closed_at"]) if view == "closed" else item.status_label,
                 item.item_id, render._item_label(item),
                 "Done" if item.meta.get("outcome") == "shipped" else str(item.meta.get("outcome") or ""),
                 render._area_label(item.area)] for item in items]
    # Work shows whose move is next under the title, where it has the widest column.
    waiting = [item.waiting_label if view == "work" else "" for item in items]
    longest = max(len(" ".join(text.split())) for text in (*(row[2] for row in rows), *waiting))
    widths[2] = min(widths[2], max(len(headers[2]), longest))

    header = join([name.ljust(width) for name, width in zip(headers, widths)])
    lines.extend([con.dim(header), con.dim("  " + "─" * (len(header) - 2))])
    for item, values, label in zip(items, rows, waiting):
        cells = [_wrap(value, width, hard=index < 2)
                 for index, (value, width) in enumerate(zip(values, widths))]
        title_lines = len(cells[2])
        if label:
            cells[2] += _wrap(label, widths[2])
        for line_index in range(max(map(len, cells))):
            parts = []
            for index, (cell, width) in enumerate(zip(cells, widths)):
                value = (cell[line_index] if line_index < len(cell) else "").ljust(width)
                if index == 1:
                    value = con.cyan(value)
                elif index == 2 and line_index >= title_lines:
                    value = con.yellow(value) if item.waiting_on == "owner" else con.dim(value)
                elif index == 3:
                    value = con.dim(value)
                elif index == (0 if view == "all" else 4) and view != "closed":
                    value = (con.green(value) if item.status == "active"
                             else con.yellow(value) if item.status == "blocked"
                             else con.dim(value))
                parts.append(value)
            lines.append(join(parts))
    return "\n".join(lines)
