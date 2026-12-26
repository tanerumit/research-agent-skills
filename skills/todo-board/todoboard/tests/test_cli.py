"""Tests for the add / next / list / render commands (todoboard.cli) on an adopted board."""
# covers: skills/todo-board/todoboard/cli.py
from __future__ import annotations

import json
from pathlib import Path

import pytest

from todoboard import board, cli, render, worktrees

from .conftest import header_of, row_for, write_note


@pytest.fixture
def empty_board(adopted_repo):
    return adopted_repo


# ---------------------------------------------------------------------------
# add
# ---------------------------------------------------------------------------

def _notes(root: Path) -> list[Path]:
    return sorted((root / "dev" / "tasks").glob("t*/t*.md"))


def test_add_creates_note_with_schema(empty_board, capsys):
    rc = cli.main(["--root", str(empty_board), "add", "Convert dashboards",
                   "--effort", "2", "--area", "agent-system", "--queue", "3"])
    assert rc == 0
    notes = _notes(empty_board)
    assert len(notes) == 1
    text = notes[0].read_text(encoding="utf-8")
    assert notes[0].relative_to(empty_board).as_posix() == "dev/tasks/t001/t001-convert-dashboards.md"
    assert "type: todo-item" in text
    assert "effort" not in text  # retired; the flag is accepted and ignored
    assert "queue: 3\n" in text
    assert "\ncreated: " in text
    assert "> [!note] Overview" in text


def test_add_allocates_sequential_ids(empty_board):
    for title in ("First", "Second", "Third"):
        assert cli.main(["--root", str(empty_board), "add", title, "--json"]) == 0
    assert [note.name.split("-", 1)[0] for note in _notes(empty_board)] == ["t001", "t002", "t003"]


def test_add_progress_options(empty_board):
    assert cli.main(["--root", str(empty_board), "add", "Work",
                     "--step", "Investigate", "--step", "Fix",
                     "--next", "Open the fixture"]) == 0
    text = _notes(empty_board)[0].read_text(encoding="utf-8")
    assert "## Progress\n\nNext: Open the fixture\n\n- [ ] S1 Investigate\n- [ ] S2 Fix\n" in text
    assert board.STEP_PLACEHOLDER not in text


@pytest.mark.parametrize("flag", ["--step", "--next"])
@pytest.mark.parametrize("value", ["", "  ", "First\nSecond", "First\rSecond", "First\n"])
def test_add_invalid_progress_leaves_no_note(empty_board, flag, value):
    assert cli.main(["--root", str(empty_board), "add", "Work", flag, value]) == 1
    assert [path.name for path in (empty_board / "dev/tasks").iterdir()] == [".board.yml"]


def test_add_json_envelope(empty_board, capsys):
    rc = cli.main(["--root", str(empty_board), "add", "A thing", "--json"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["id"] == "t001"
    assert out["path"].endswith("t001/t001-a-thing.md")


def test_add_optional_branch(empty_board):
    rc = cli.main([
        "--root", str(empty_board), "add", "A thing",
        "--branch", "feat/a-thing",
    ])
    assert rc == 0
    text = _notes(empty_board)[0].read_text(encoding="utf-8")
    assert "\nbranch: feat/a-thing\n" in text
    assert "worktree:" not in text


@pytest.mark.parametrize("value", [
    "C:\\Users\\someone\\.worktrees\\repo\\session-1", "../.worktrees/repo/session-1",
    "/srv/worktrees/session-1", ".worktrees/repo/session-1", "@{-1}",
])
def test_add_branch_refuses_a_path_and_allocates_nothing(empty_board, value):
    assert cli.main(["--root", str(empty_board), "add", "A thing", "--branch", value]) == 1
    assert [path.name for path in (empty_board / "dev/tasks").iterdir()] == [".board.yml"]
    assert "next_sequence: 1" in (empty_board / "dev/tasks/.board.yml").read_text(encoding="utf-8")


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


def test_next_shows_restart_cues_without_mutation(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    note = write_note(tasks, "t260101a-work", queue=1)
    with note.open("a", encoding="utf-8") as stream:
        stream.write("\n## Progress\n\nNext: Open the failing fixture.\n"
                     "Stop when: The failing input is isolated.\n"
                     "Resume context: Keep the existing API.\n\n- [ ] Repair the parser\n")
    before = note.read_bytes()
    out = json.loads(_run_json(["--root", str(empty_board), "next", "--json"], capsys))
    assert out["next_action"] == "Open the failing fixture."
    assert out["stop_when"] == "The failing input is isolated."
    assert out["resume_context"] == "Keep the existing API."
    assert cli.main(["--root", str(empty_board), "next"]) == 0
    text = capsys.readouterr().out
    assert "next Open the failing fixture." in text
    assert "stop when The failing input is isolated." in text
    assert "resume context Keep the existing API." in text
    assert note.read_bytes() == before


def test_next_prompts_for_missing_action_without_inventing_one(empty_board, capsys):
    write_note(empty_board / "dev" / "tasks", "t260101a-work", queue=1)
    out = json.loads(_run_json(["--root", str(empty_board), "next", "--json"], capsys))
    assert out["next_action"] == out["stop_when"] == out["resume_context"] == ""
    cli.main(["--root", str(empty_board), "next"])
    assert "record one concrete Next: action" in capsys.readouterr().out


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
    assert cli.main(["--root", str(empty_board), "next"]) == 0
    assert "all 1 open items are blocked" in capsys.readouterr().out


@pytest.mark.parametrize("blocked", [False, True])
def test_next_never_promotes_deferred_work(empty_board, capsys, blocked):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-deferred", queue=None)
    if blocked:
        write_note(tasks, "t260101b-waiting", queue=1, extra="status: blocked\n")
    assert cli.main(["--root", str(empty_board), "next", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) is None
    assert cli.main(["--root", str(empty_board), "next"]) == 0
    assert "No ranked item to suggest · 1 open without a queue rank" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# list
# ---------------------------------------------------------------------------

def test_list_sorted_by_queue(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-three", queue=3)
    write_note(tasks, "t260101b-one", queue=1)
    out = json.loads(_run_json(["--root", str(empty_board), "list", "--json"], capsys))
    assert [it["id"] for it in out] == ["t260101b", "t260101a"]


@pytest.mark.parametrize("options", [[], ["--json"], ["--area", "dev", "--json"]])
def test_list_preserves_every_note(empty_board, capsys, options):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-first", queue=8)
    write_note(tasks, "t260101b-deferred", queue=None, area="docs")
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in tasks.iterdir()}
    assert cli.main(["--root", str(empty_board), "list", *options]) == 0
    assert {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in tasks.iterdir()} == before
    assert not (empty_board / "dev" / "TODO.md").exists()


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

def test_list_summary_counts_items_by_status(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-waiting", queue=1, extra="status: blocked\n")
    write_note(tasks, "t260101b-open", queue=2)
    write_note(tasks, "t260101c-open", queue=3)
    assert cli.main(["--root", str(empty_board), "list", "--summary"]) == 0
    assert capsys.readouterr().out.endswith("\n\n3 notes · 2 backlog · 1 blocked · 0 active\n")


def test_worktrees_reconciles_runtime_paths(empty_board, monkeypatch, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-linked", extra="branch: feat/linked\n")
    monkeypatch.setattr(
        worktrees,
        "discover",
        lambda root, **_: [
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
    monkeypatch.setattr(worktrees, "discover", lambda root, **_: [])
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
        lambda root, **_: [worktrees.Worktree(Path("C:/runtime/linked"), "feat/linked")],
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
    assert todo.startswith("---\ncssclasses: [todo-board]\n---\n")
    assert render.BANNER in todo
    assert header_of(todo) == render._COLUMNS
    assert row_for(todo, "[t260101b][]") == [
        "1", "[t260101b][]", "t260101b-one", "agent-system", "backlog"]
    assert "Branch" not in todo
    assert "Effort" not in todo
    # Explicit priority puts b first.
    lines = todo.splitlines()
    one = next(i for i, ln in enumerate(lines) if "t260101b" in ln)
    two = next(i for i, ln in enumerate(lines) if "t260101a" in ln)
    assert one < two
    # Status column present; notes without an explicit status render as backlog.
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


def test_render_preserves_priorities_and_unranked_notes(empty_board):
    tasks = empty_board / "dev" / "tasks"
    unranked = write_note(tasks, "t260101a-none", queue=None, area="dev")
    active = write_note(tasks, "t260101b-act", queue=7, extra="status: active\n")
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in (unranked, active)}
    cli.main(["--root", str(empty_board), "render"])
    todo = (empty_board / "dev" / "TODO.md").read_text(encoding="utf-8")
    assert row_for(todo, "[t260101b][]")[0] == "7"
    assert row_for(todo, "[t260101a][]") == [
        "", "[t260101a][]", "t260101a-none", "dev", "backlog"]
    assert {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in (unranked, active)} == before


def test_views_and_next_share_priority_order(empty_board, capsys):
    tasks = empty_board / "dev" / "tasks"
    write_note(tasks, "t260101a-older-active", queue=6, extra="status: active\n")
    write_note(tasks, "t260101c-newer-active", queue=5, extra="status: active\n")
    write_note(tasks, "t260101d-newer-blocked", queue=1, extra="status: blocked\n")
    write_note(tasks, "t260101b-older-blocked", queue=2, extra="status: blocked\n")
    write_note(tasks, "t260101e-older-backlog")
    write_note(tasks, "t260101f-newer-backlog", queue=1)

    cli.main(["--root", str(empty_board), "render"])
    todo = (empty_board / "dev" / "TODO.md").read_text(encoding="utf-8")
    ids = [
        line.split("| [", 1)[1].split("]", 1)[0]
        for line in todo.splitlines()
        if "| [t" in line
    ]

    # Queue first; ties fall back to the ID, ascending, when notes carry no created date.
    assert ids == ["t260101d", "t260101f", "t260101b", "t260101c", "t260101a", "t260101e"]
    listed = json.loads(_run_json(["--root", str(empty_board), "list", "--json"], capsys))
    assert [it["id"] for it in listed] == ids
    selected = json.loads(_run_json(["--root", str(empty_board), "next", "--json"], capsys))
    assert selected["id"] == "t260101f"


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _run_json(argv, capsys) -> str:
    capsys.readouterr()  # clear
    cli.main(argv)
    return capsys.readouterr().out


def test_add_writes_lf_line_endings(empty_board, capsys):
    # Windows text mode would otherwise turn each "\n" into "\r\n".
    assert cli.main(["--root", str(empty_board), "add", "A thing", "--json"]) == 0
    path = Path(json.loads(capsys.readouterr().out)["path"])
    if not path.is_absolute():
        path = empty_board / path
    assert b"\r\n" not in path.read_bytes()
