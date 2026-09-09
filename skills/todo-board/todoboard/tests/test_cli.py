"""Tests for the add / next / list / render commands (todoboard.cli)."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pytest

from todoboard import board, cli, render, worktrees

from .conftest import header_of, row_for, write_note


@pytest.fixture
def empty_board(tmp_path):
    (tmp_path / "dev" / "tasks").mkdir(parents=True)
    return tmp_path


# ---------------------------------------------------------------------------
# add
# ---------------------------------------------------------------------------

def test_add_creates_note_with_schema(empty_board, monkeypatch, capsys):
    monkeypatch.setattr(board, "current_time", lambda: datetime(2026, 7, 24, 16, 47))

    rc = cli.main(["--root", str(empty_board), "add", "Convert dashboards",
                   "--effort", "2", "--area", "agent-system", "--queue", "3"])
    assert rc == 0
    tasks = empty_board / "dev" / "tasks"
    notes = list(tasks.glob("t*.md"))
    assert len(notes) == 1
    text = notes[0].read_text(encoding="utf-8")
    assert notes[0].name == "t2607241647-convert-dashboards.md"
    assert "type: todo-item" in text
    assert "effort: 2" in text
    assert "queue: 3\n" in text
    assert "created: 2026-07-24" in text
    assert "> [!note] Overview" in text


def test_add_same_minute_suffix_collision(empty_board, monkeypatch):
    monkeypatch.setattr(board, "current_time", lambda: datetime(2026, 7, 24, 16, 47))

    ids = []
    for title in ("First", "Second", "Third"):
        cli.main(["--root", str(empty_board), "add", title, "--json"])
    for note in sorted((empty_board / "dev" / "tasks").glob("t*.md")):
        ids.append(note.name.split("-", 1)[0])
    assert ids == ["t2607241647", "t2607241647a", "t2607241647b"]


def test_add_uses_id_reserved_in_peer_worktree(board_repo, monkeypatch):
    peer = board_repo.parent / "peer"
    peer_tasks = peer / "dev" / "tasks"
    peer_tasks.mkdir(parents=True)
    write_note(peer_tasks, "t2607241647-peer")
    monkeypatch.setattr(board, "worktree_roots", lambda root: [root, peer])
    monkeypatch.setattr(board, "current_time", lambda: datetime(2026, 7, 24, 16, 47))
    assert cli.main(["--root", str(board_repo), "add", "Guard IDs"]) == 0
    assert (board_repo / "dev" / "tasks" / "t2607241647a-guard-ids.md").exists()


def test_add_json_envelope(empty_board, monkeypatch, capsys):
    monkeypatch.setattr(board, "current_time", lambda: datetime(2026, 7, 24, 16, 47))

    rc = cli.main(["--root", str(empty_board), "add", "A thing", "--json"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["id"] == "t2607241647"
    assert out["path"].endswith("t2607241647-a-thing.md")


def test_add_optional_branch(empty_board, monkeypatch):
    monkeypatch.setattr(board, "current_time", lambda: datetime(2026, 7, 24, 16, 47))
    rc = cli.main([
        "--root", str(empty_board), "add", "A thing",
        "--branch", "feat/a-thing",
    ])
    assert rc == 0
    text = next((empty_board / "dev" / "tasks").glob("t*.md")).read_text(encoding="utf-8")
    assert "\nbranch: feat/a-thing\n" in text
    assert "worktree:" not in text


def test_add_rejects_worktree_path_as_branch(empty_board):
    rc = cli.main([
        "--root", str(empty_board), "add", "A thing",
        "--branch", "C:/workspace/.worktrees/repo/a-thing",
    ])
    assert rc == 1
    assert list((empty_board / "dev" / "tasks").glob("t*.md")) == []


# ---------------------------------------------------------------------------
# next
# ---------------------------------------------------------------------------

def test_next_picks_lowest_queue(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-ten", queue=10)
    write_note(tasks, "t260101b-two", queue=2)
    write_note(tasks, "t260101c-none", queue=None)
    rc = cli.main(["--root", str(empty_board), "next", "--json"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["id"] == "t260101b"
    assert out["queue"] == 2


def test_next_unranked_last(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-none", queue=None)
    write_note(tasks, "t260101b-five", queue=5)
    out = json.loads(_run_json(["--root", str(empty_board), "next", "--json"], capsys))
    assert out["id"] == "t260101b"


def test_next_empty_board_returns_0(empty_board, capsys):
    rc = cli.main(["--root", str(empty_board), "next", "--json"])
    assert rc == 0
    assert json.loads(capsys.readouterr().out) is None


def test_next_skips_blocked(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-blocked", queue=1, extra="status: blocked\n")
    write_note(tasks, "t260101b-open", queue=2)
    out = json.loads(_run_json(["--root", str(empty_board), "next", "--json"], capsys))
    # Blocked #1 is skipped; the open #2 is the next advanceable item.
    assert out["id"] == "t260101b"
    assert out["status"] == "backlog"


def test_next_all_blocked_returns_none(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-b", queue=1, extra="status: blocked\n")
    out = _run_json(["--root", str(empty_board), "next", "--json"], capsys)
    assert json.loads(out) is None


# ---------------------------------------------------------------------------
# list
# ---------------------------------------------------------------------------

def test_list_sorted_by_queue(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-three", queue=3)
    write_note(tasks, "t260101b-one", queue=1)
    out = json.loads(_run_json(["--root", str(empty_board), "list", "--json"], capsys))
    assert [it["id"] for it in out] == ["t260101b", "t260101a"]


def test_list_area_filter(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-dev", queue=1, area="dev")
    write_note(tasks, "t260101b-doc", queue=2, area="docs")
    out = json.loads(_run_json(
        ["--root", str(empty_board), "list", "--area", "docs", "--json"], capsys))
    assert [it["id"] for it in out] == ["t260101b"]


def test_list_status_filter(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-active", queue=1, extra="status: active\n")
    write_note(tasks, "t260101b-backlog", queue=2)  # no status → defaults backlog
    out = json.loads(_run_json(
        ["--root", str(empty_board), "list", "--status", "active", "--json"], capsys))
    assert [it["id"] for it in out] == ["t260101a"]
    assert out[0]["status"] == "active"


# ---------------------------------------------------------------------------
# worktrees
# ---------------------------------------------------------------------------

def test_worktrees_reconciles_runtime_paths(empty_board, monkeypatch, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-linked", extra="branch: feat/linked\n")
    monkeypatch.setattr(
        worktrees,
        "discover",
        lambda root: [
            worktrees.Worktree(Path("C:/runtime/linked"), "feat/linked"),
            worktrees.Worktree(Path("C:/runtime/orphan"), "fix/orphan"),
        ],
    )
    rc = cli.main(["--root", str(empty_board), "worktrees", "--json"])
    out = json.loads(capsys.readouterr().out)
    assert rc == 1
    assert out["tracked"][0]["tasks"] == ["t260101a"]
    assert out["untracked_worktrees"][0]["branch"] == "fix/orphan"
    assert out["missing_worktrees"] == []


def test_worktrees_flags_task_link_without_live_worktree(empty_board, monkeypatch, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-missing", extra="branch: docs/missing\n")
    monkeypatch.setattr(worktrees, "discover", lambda root: [])
    rc = cli.main(["--root", str(empty_board), "worktrees", "--json"])
    out = json.loads(capsys.readouterr().out)
    assert rc == 1
    assert out["missing_worktrees"] == [
        {"branch": "docs/missing", "task": "t260101a"},
    ]


def test_worktrees_clean_when_all_linked(empty_board, monkeypatch, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-linked", extra="branch: feat/linked\n")
    monkeypatch.setattr(
        worktrees,
        "discover",
        lambda root: [worktrees.Worktree(Path("C:/runtime/linked"), "feat/linked")],
    )
    rc = cli.main(["--root", str(empty_board), "worktrees", "--json"])
    out = json.loads(capsys.readouterr().out)
    assert rc == 0
    assert out["untracked_worktrees"] == []
    assert out["missing_worktrees"] == []


# ---------------------------------------------------------------------------
# render
# ---------------------------------------------------------------------------

def test_render_banner_and_rows(empty_board):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-two", queue=2, area="dev")
    write_note(tasks, "t260101b-one", queue=1, area="agent-system")
    rc = cli.main(["--root", str(empty_board), "render"])
    assert rc == 0
    todo = (empty_board / "dev" / "TODO.md").read_text(encoding="utf-8")
    assert todo.startswith(render.BANNER)
    assert header_of(todo) == render._COLUMNS
    assert row_for(todo, "t260101b-one.md") == [
        "[t260101b](tasks/t260101b-one.md)", "t260101b-one", "agent-system", "1", "backlog"]
    assert "Branch" not in todo
    assert "Effort" not in todo
    # Rows are queue-sorted: one (queue 1) before two (queue 2).
    lines = todo.splitlines()
    one = next(i for i, ln in enumerate(lines) if "t260101b" in ln)
    two = next(i for i, ln in enumerate(lines) if "t260101a" in ln)
    assert one < two
    # State column present; notes without an explicit status render as backlog.
    assert header_of(todo) == render._COLUMNS


def test_render_is_idempotent(empty_board):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-one", queue=1)
    write_note(tasks, "t260101b-none", queue=None)
    todo = empty_board / "dev" / "TODO.md"
    cli.main(["--root", str(empty_board), "render"])
    first = todo.read_text(encoding="utf-8")
    cli.main(["--root", str(empty_board), "render"])
    second = todo.read_text(encoding="utf-8")
    assert first == second


def test_render_unranked_empty_queue_cell(empty_board):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-none", queue=None, area="dev")
    cli.main(["--root", str(empty_board), "render"])
    todo = (empty_board / "dev" / "TODO.md").read_text(encoding="utf-8")
    # The row's Queue cell is blank for an unranked item; status defaults to backlog.
    assert row_for(todo, "t260101a-none.md") == [
        "[t260101a](tasks/t260101a-none.md)", "t260101a-none", "dev", "", "backlog"]


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _run_json(argv, capsys) -> str:
    capsys.readouterr()  # clear
    cli.main(argv)
    return capsys.readouterr().out
