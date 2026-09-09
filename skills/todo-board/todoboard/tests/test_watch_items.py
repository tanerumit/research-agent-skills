"""Tests for the ``watch-item`` type (SKILL.md "Two item types").

A watch-item is durable knowledge with no action intended. The properties that
matter are separation properties — that a watch-item never reaches the surfaces
that answer "what is next" — and those are *absences*, so each one is asserted
directly rather than inferred from a green board.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from todoboard import board, render
from todoboard.cli import main

from .conftest import header_of, write_note


def write_watch(tasks: Path, stem: str, *, area: str = "upstream",
                title: str | None = None, trigger: str = "upstream ships a fix") -> Path:
    note = tasks / f"{stem}.md"
    trigger_line = f"> **Trigger** — {trigger}\n" if trigger else ""
    note.write_text(
        f"---\ntitle: {title or stem}\ntype: watch-item\narea: {area}\n---\n"
        f"\n> [!note] Overview\n> **What** — a thing\n> **Why** — a cost\n{trigger_line}",
        encoding="utf-8",
    )
    return note


# ---------------------------------------------------------------------------
# The separation properties
# ---------------------------------------------------------------------------

def test_load_items_returns_only_work_by_default(board_repo: Path):
    """The default is what every pre-existing caller means by "the board"."""
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-work", queue=1)
    write_watch(tasks, "t2608071001-watched")
    ids = [it.item_id for it in board.load_items(tasks)]
    assert ids == ["t2608071000"]


def test_next_never_returns_a_watch_item(board_repo: Path, capsys):
    """The load-bearing consequence: `next` needs no knowledge of the type.

    A watch-item ranked ahead of everything still must not be returned — this
    is the case that would fail if selection filtered on `status` alone.
    """
    tasks = board_repo / "dev" / "tasks"
    write_watch(tasks, "t2608071001-watched")
    write_note(tasks, "t2608071002-work", queue=9)
    assert main(["--root", str(board_repo), "next"]) == 0
    out = capsys.readouterr().out
    assert "t2608071002" in out
    assert "t2608071001" not in out


def test_watch_items_are_reachable_when_asked_for(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-work", queue=1)
    write_watch(tasks, "t2608071001-watched", trigger="hydromt ships a fixed to_yml")
    watching = board.load_items(tasks, item_type="watch-item")
    assert [it.item_id for it in watching] == ["t2608071001"]
    assert watching[0].trigger == "hydromt ships a fixed to_yml"
    assert watching[0].is_watch


def test_both_types_load_together_when_requested(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-work", queue=1)
    write_watch(tasks, "t2608071001-watched")
    assert len(board.load_items(tasks, item_type=None)) == 2


# ---------------------------------------------------------------------------
# The note template
# ---------------------------------------------------------------------------

def test_a_watch_note_carries_trigger_and_no_progress():
    note = board.scaffold_note(
        Path("dev/tasks"), "Upstream strips preprocess",
        item_type="watch-item", area="upstream",
        trigger="hydromt ships a fixed to_yml",
        now=datetime(2026, 8, 7, 10, 0), existing_ids=[],
    )
    assert "type: watch-item" in note.text
    assert "> **Trigger** — hydromt ships a fixed to_yml" in note.text
    # The absences are the point: no state machine, no rank, no steps.
    assert "## Progress" not in note.text
    assert "status:" not in note.text
    assert "queue:" not in note.text
    assert "effort:" not in note.text


def test_a_todo_note_is_unchanged_by_the_new_parameter():
    """The default path must not drift — every existing board depends on it."""
    kwargs = dict(now=datetime(2026, 8, 7, 10, 0), existing_ids=[], area="dev")
    before = board.render_note(
        "t2608071000", "T", effort=1, area="dev", queue=None,
        created="2026-08-07", updated="2026-08-07",
    )
    after = board.scaffold_note(Path("dev/tasks"), "T", **kwargs).text
    assert "type: todo-item" in after
    assert "## Progress" in after
    assert before.splitlines()[1:6] == after.splitlines()[1:6]


def test_an_unknown_type_is_refused_by_name():
    with pytest.raises(ValueError, match="unknown item type"):
        board.scaffold_note(Path("dev/tasks"), "T", item_type="note",
                            now=datetime(2026, 8, 7, 10, 0), existing_ids=[])


def test_a_watch_item_with_no_trigger_reads_as_empty(board_repo: Path):
    """Not an error at parse time — it is the lint signal the SKILL names."""
    tasks = board_repo / "dev" / "tasks"
    write_watch(tasks, "t2608071001-watched", trigger="")
    assert board.load_items(tasks, item_type="watch-item")[0].trigger == ""


# ---------------------------------------------------------------------------
# render
# ---------------------------------------------------------------------------

def test_render_omits_the_watching_table_when_there_are_none(board_repo: Path):
    """A board that has not adopted the type must diff by zero bytes."""
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-work", queue=1)
    text = render.render(tasks, board_repo / "dev" / "TODO.md")
    assert "## Watching" not in text
    assert text == render.render_table(board.load_items(tasks),
                                       base=board_repo / "dev")


def test_render_emits_a_separate_watching_table(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-work", queue=1)
    write_watch(tasks, "t2608071001-watched", trigger="a Linux runner exists")
    text = render.render(tasks, board_repo / "dev" / "TODO.md")
    assert "## Watching" in text
    assert header_of(text, "## Watching") == render._WATCH_COLUMNS
    assert "a Linux runner exists" in text
    # The open table must not carry the watch row.
    open_table, watching = text.split("## Watching")
    assert "t2608071001" not in open_table
    assert "t2608071000" not in watching


def test_render_stays_idempotent_with_watch_items(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-work", queue=1)
    write_watch(tasks, "t2608071001-watched")
    todo = board_repo / "dev" / "TODO.md"
    assert render.render(tasks, todo) == render.render(tasks, todo)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def test_add_type_watch_item_writes_a_watch_note(board_repo: Path):
    assert main(["--root", str(board_repo), "add", "Upstream defect",
                 "--type", "watch-item", "--trigger", "upstream ships a fix",
                 "--area", "upstream"]) == 0
    notes = list((board_repo / "dev" / "tasks").glob("t*.md"))
    assert len(notes) == 1
    text = notes[0].read_text(encoding="utf-8")
    assert "type: watch-item" in text
    assert "> **Trigger** — upstream ships a fix" in text


def test_list_defaults_to_work_and_type_selects_the_other(board_repo: Path, capsys):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-work", queue=1, title="do the thing")
    write_watch(tasks, "t2608071001-watched", title="known upstream defect")

    assert main(["--root", str(board_repo), "list"]) == 0
    out = capsys.readouterr().out
    assert "do the thing" in out and "known upstream defect" not in out

    assert main(["--root", str(board_repo), "list", "--type", "watch-item"]) == 0
    out = capsys.readouterr().out
    assert "known upstream defect" in out and "do the thing" not in out
