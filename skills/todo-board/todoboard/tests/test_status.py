"""Tests for the status command (todoboard.cli) on an adopted board, and board.set_status."""
# covers: skills/todo-board/todoboard/cli.py
# covers: skills/todo-board/todoboard/board.py
from __future__ import annotations

import json
from datetime import date

import pytest

from todoboard import board, cli

NOTE = """---
title: Example
type: todo-item
status: backlog
effort: 1
area: dev
queue:
created: 2026-07-01
updated: 2026-07-01
---

> [!note] Overview
> **What changes** — x

## Progress

- [ ] first step
"""


@pytest.fixture
def note(adopted_repo):
    path = adopted_repo / "dev" / "tasks" / "t2607011200" / "t2607011200-example.md"
    path.parent.mkdir()
    path.write_text(NOTE, encoding="utf-8")
    return path


def run(root, *argv):
    return cli.main(["--root", str(root), "status", *argv])


def test_block_writes_status_reason_and_updated(adopted_repo, note):
    assert run(adopted_repo, "t2607011200", "blocked", "--reason", "upstream lands") == 0
    text = note.read_text(encoding="utf-8")
    assert "status: blocked" in text
    assert f"updated: {date.today().isoformat()}" in text
    assert "## Progress\n\n*Blocked — upstream lands.*\n\n- [ ] first step" in text


def test_block_requires_reason(adopted_repo, note, capsys):
    assert run(adopted_repo, "t2607011200", "blocked") == 1
    assert "status: backlog" in note.read_text(encoding="utf-8")


def test_reblock_replaces_reason_and_unblock_removes_it(adopted_repo, note):
    run(adopted_repo, "t2607011200", "blocked", "--reason", "first cause")
    run(adopted_repo, "t2607011200", "blocked", "--reason", "second cause.")
    text = note.read_text(encoding="utf-8")
    assert text.count("*Blocked") == 1 and "*Blocked — second cause.*" in text
    assert run(adopted_repo, "t2607011200", "active") == 0
    text = note.read_text(encoding="utf-8")
    assert "status: active" in text and "*Blocked" not in text
    assert "## Progress\n\n- [ ] first step" in text


def test_same_state_reports_unchanged_and_writes_nothing(adopted_repo, note, capsys):
    before = note.read_bytes()
    assert run(adopted_repo, "t2607011200", "backlog", "--json") == 0
    assert json.loads(capsys.readouterr().out)["changed"] is False
    assert note.read_bytes() == before
    run(adopted_repo, "t2607011200", "blocked", "--reason", "upstream lands")
    blocked = note.read_bytes()
    capsys.readouterr()
    assert run(adopted_repo, "t2607011200", "blocked", "--reason", "upstream lands", "--json") == 0
    assert json.loads(capsys.readouterr().out)["changed"] is False
    assert note.read_bytes() == blocked


@pytest.mark.parametrize("state", ["active", "backlog", "closed"])
def test_reason_refused_outside_blocked(adopted_repo, note, state):
    before = note.read_bytes()
    assert run(adopted_repo, "t2607011200", state, "--reason", "not a blocker", "--result", "x") == 1
    assert note.read_bytes() == before


def test_flat_note_changes_state_in_place(adopted_repo):
    flat = adopted_repo / "dev" / "tasks" / "t2607011300-flat.md"
    flat.write_text(NOTE, encoding="utf-8")
    assert run(adopted_repo, "t2607011300", "active") == 0
    assert "status: active" in flat.read_text(encoding="utf-8")
    assert not (adopted_repo / "dev" / "tasks" / "t2607011300").exists()


def test_existing_reason_line_allows_bare_block(adopted_repo, note):
    note.write_text(NOTE.replace("## Progress\n\n", "## Progress\n\n*Blocked until X lands.*\n\n"),
                    encoding="utf-8")
    assert run(adopted_repo, "t2607011200", "blocked") == 0
    text = note.read_text(encoding="utf-8")
    assert "status: blocked" in text and "*Blocked until X lands.*" in text


def test_retired_watch_item_type_refused(adopted_repo, monkeypatch):
    path = adopted_repo / "dev" / "tasks" / "t2607011201-watch.md"
    path.write_text("---\ntitle: W\ntype: watch-item\narea: dev\ncreated: 2026-07-01\n"
                    "updated: 2026-07-01\n---\nbody\n", encoding="utf-8")
    assert run(adopted_repo, "t2607011201", "active") == 1


def test_status_rerenders_todo(adopted_repo, note):
    todo = adopted_repo / "dev" / "TODO.md"
    cli.main(["--root", str(adopted_repo), "render"])
    run(adopted_repo, "t2607011200", "blocked", "--reason", "x")
    row = next(line for line in todo.read_text(encoding="utf-8").splitlines() if "t2607011200" in line)
    assert "blocked" in row


def test_missing_status_field_is_added():
    text = NOTE.replace("status: backlog\n", "")
    assert "status: active" in board.set_status(text, "active")


def test_status_writes_lf_line_endings(adopted_repo, note):
    # Windows text mode would otherwise turn each "\n" into "\r\n".
    assert run(adopted_repo, "t2607011200", "blocked", "--reason", "upstream lands") == 0
    assert b"\r\n" not in note.read_bytes()


def test_multiline_reason_is_one_line_that_unblocking_removes(adopted_repo, note):
    assert run(adopted_repo, "t2607011200", "blocked", "--reason", "Waiting for data\nfrom partner") == 0
    assert "*Blocked — Waiting for data from partner.*" in note.read_text(encoding="utf-8")
    assert run(adopted_repo, "t2607011200", "active") == 0
    assert "Waiting for data" not in note.read_text(encoding="utf-8")
