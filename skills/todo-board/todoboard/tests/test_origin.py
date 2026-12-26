"""Tests for the optional ``origin`` field (SKILL.md "Origin").

``origin`` names the bundle, phase or milestone an item came out of. Its
load-bearing property is that it is **opt-in**: a board that never sets it must
render exactly the bytes it rendered before the field existed, because every
consuming project shares one CLI. That absence is asserted directly rather than
inferred from a green board.
"""
# covers: skills/todo-board/todoboard/records.py
# covers: skills/todo-board/todoboard/render.py
from __future__ import annotations

import json
from pathlib import Path

from todoboard import board, records, render
from todoboard.cli import main

from .conftest import header_of, render_view, row_for, write_note


# ---------------------------------------------------------------------------
# The field
# ---------------------------------------------------------------------------

def test_origin_reads_the_frontmatter_field(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1, extra="origin: R10\n")
    assert records.load(tasks)[0].origin == "R10"


def test_origin_is_empty_when_the_field_is_absent(board_repo: Path):
    """Blank means "no owning bundle" — never "not filled in yet"."""
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1)
    assert records.load(tasks)[0].origin == ""


def test_render_note_omits_the_line_when_blank():
    text = board.render_note("t1", "T", area="dev", queue=1,
                             created="2026-08-07", updated="2026-08-07")
    assert "origin:" not in text


def test_render_note_places_origin_after_area():
    text = board.render_note("t1", "T", area="dev", queue=1,
                             created="2026-08-07", updated="2026-08-07", origin="R10")
    assert "area: dev\norigin: R10\nqueue: 1\n" in text


# ---------------------------------------------------------------------------
# Display keeps Area concise and leaves Origin in frontmatter
# ---------------------------------------------------------------------------

def test_render_uses_the_same_columns_when_origin_is_absent(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1)
    text = render_view(board_repo)
    assert header_of(text) == render._COLUMNS
    assert "Origin" not in text


def test_render_keeps_origin_out_of_the_area_display(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1, extra="origin: R10\n")
    write_note(tasks, "t2608071001-b", queue=2)
    text = render_view(board_repo)
    assert header_of(text) == render._COLUMNS
    assert row_for(text, "[t2608071000][]") == [
        "1", "[t2608071000][]", "t2608071000-a", "dev", "backlog"]
    assert row_for(text, "[t2608071001][]") == [
        "2", "[t2608071001][]", "t2608071001-b", "dev", "backlog"]
    assert "R10" not in text


def test_render_stays_idempotent_with_origins(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1, extra="origin: R10\n")
    write_note(tasks, "t2608071001-b", extra="origin: R7\n")
    assert render_view(board_repo) == render_view(board_repo)


# ---------------------------------------------------------------------------
# The CLI surface
# ---------------------------------------------------------------------------

def test_add_writes_the_origin_field(adopted_repo: Path, capsys):
    assert main(["--root", str(adopted_repo), "add", "A thing", "--origin", "R10"]) == 0
    capsys.readouterr()
    note = next((adopted_repo / "dev" / "tasks").glob("t*/t*.md"))
    assert "origin: R10\n" in note.read_text(encoding="utf-8")


def test_list_filters_by_origin(adopted_repo: Path, capsys):
    tasks = adopted_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1, extra="origin: R10\n")
    write_note(tasks, "t2608071001-b", queue=2, extra="origin: R7\n")
    assert main(["--root", str(adopted_repo), "list", "--origin", "R7", "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert [r["id"] for r in rows] == ["t2608071001"]
    assert rows[0]["origin"] == "R7"
