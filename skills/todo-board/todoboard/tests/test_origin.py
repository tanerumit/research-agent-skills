"""Tests for the optional ``origin`` field (SKILL.md "Origin").

``origin`` names the bundle, phase or milestone an item came out of. Its
load-bearing property is that it is **opt-in**: a board that never sets it must
render exactly the bytes it rendered before the field existed, because every
consuming project shares one CLI. That absence is asserted directly rather than
inferred from a green board.
"""
from __future__ import annotations

import json
from pathlib import Path

from todoboard import board, render
from todoboard.cli import main

from .conftest import header_of, row_for, write_note
from .test_watch_items import write_watch


def write_watch_with_origin(tasks: Path, stem: str, *, origin: str) -> Path:
    note = write_watch(tasks, stem)
    text = note.read_text(encoding="utf-8")
    note.write_text(text.replace("\n---\n", f"\norigin: {origin}\n---\n", 1),
                    encoding="utf-8")
    return note


# ---------------------------------------------------------------------------
# The field
# ---------------------------------------------------------------------------

def test_origin_reads_the_frontmatter_field(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1, extra="origin: R10\n")
    assert board.load_items(tasks)[0].origin == "R10"


def test_origin_is_empty_when_the_field_is_absent(board_repo: Path):
    """Blank means "no owning bundle" — never "not filled in yet"."""
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1)
    assert board.load_items(tasks)[0].origin == ""


def test_render_note_omits_the_line_when_blank():
    text = board.render_note("t1", "T", effort=1, area="dev", queue=1,
                             created="2026-08-07", updated="2026-08-07")
    assert "origin:" not in text


def test_render_note_places_origin_after_area():
    text = board.render_note("t1", "T", effort=1, area="dev", queue=1,
                             created="2026-08-07", updated="2026-08-07", origin="R10")
    assert "area: dev\norigin: R10\nqueue: 1\n" in text


def test_render_watch_note_carries_origin_too():
    """Both types carry it: a watch trigger is read against the same backlog."""
    blank = board.render_watch_note("t1", "T", area="upstream",
                                    created="2026-08-07", updated="2026-08-07")
    tagged = board.render_watch_note("t1", "T", area="upstream", origin="R7",
                                     created="2026-08-07", updated="2026-08-07")
    assert "origin:" not in blank
    assert "area: upstream\norigin: R7\ncreated:" in tagged


# ---------------------------------------------------------------------------
# The opt-in column
# ---------------------------------------------------------------------------

def test_render_omits_the_column_when_no_item_declares_one(board_repo: Path):
    """The compatibility property: an unadopting board diffs by zero bytes."""
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1)
    text = render.render(tasks, board_repo / "dev" / "TODO.md")
    assert header_of(text) == render._COLUMNS
    assert "Origin" not in text


def test_render_adds_the_column_when_some_item_declares_one(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1, extra="origin: R10\n")
    write_note(tasks, "t2608071001-b", queue=2)
    text = render.render(tasks, board_repo / "dev" / "TODO.md")
    assert header_of(text) == render._ORIGIN_COLUMNS
    assert row_for(text, "t2608071000-a.md") == [
        "[t2608071000](tasks/t2608071000-a.md)", "t2608071000-a", "dev", "R10", "1", "backlog"]
    # An item with no origin keeps an empty cell rather than a placeholder.
    assert row_for(text, "t2608071001-b.md") == [
        "[t2608071001](tasks/t2608071001-b.md)", "t2608071001-b", "dev", "", "2", "backlog"]


def test_the_two_tables_decide_the_column_independently(board_repo: Path):
    """A column of empty cells is noise, so each table asks only its own rows."""
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1)
    write_watch_with_origin(tasks, "t2608071001-watched", origin="R7")
    text = render.render(tasks, board_repo / "dev" / "TODO.md")
    open_table, watching = text.split("## Watching")
    assert "Origin" not in open_table
    assert header_of(text, "## Watching") == render._WATCH_ORIGIN_COLUMNS
    watch_row = [c.strip() for c in watching.splitlines()[-1].split("|")[1:-1]]
    assert watch_row[-2:] == ["R7", "upstream ships a fix"]


def test_render_stays_idempotent_with_origins(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    todo = board_repo / "dev" / "TODO.md"
    write_note(tasks, "t2608071000-a", queue=1, extra="origin: R10\n")
    write_watch_with_origin(tasks, "t2608071001-watched", origin="R7")
    assert render.render(tasks, todo) == render.render(tasks, todo)


# ---------------------------------------------------------------------------
# The CLI surface
# ---------------------------------------------------------------------------

def test_add_writes_the_origin_field(board_repo: Path, capsys):
    assert main(["--root", str(board_repo), "add", "A thing", "--origin", "R10"]) == 0
    capsys.readouterr()
    note = next((board_repo / "dev" / "tasks").glob("t*.md"))
    assert "origin: R10\n" in note.read_text(encoding="utf-8")


def test_list_filters_by_origin(board_repo: Path, capsys):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1, extra="origin: R10\n")
    write_note(tasks, "t2608071001-b", queue=2, extra="origin: R7\n")
    assert main(["--root", str(board_repo), "list", "--origin", "R7", "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert [r["id"] for r in rows] == ["t2608071001"]
    assert rows[0]["origin"] == "R7"
