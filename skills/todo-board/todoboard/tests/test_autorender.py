"""Tests for the mutation-time re-render of the generated ``dev/TODO.md``.

`render` used to be a verb nobody called, so the Markdown view drifted from
the notes on every `add` and `done` while claiming to be regenerated on every
mutation. `cli._autorender` closes that gap, and its opt-in is the file's own
existence: an Obsidian board has no `dev/TODO.md`, so nothing here fires and
that board diffs by zero bytes.
"""
from __future__ import annotations

import subprocess

from todoboard import cli

from .conftest import commit_all, write_note


def _staged(path) -> str:
    return subprocess.run(
        ["git", "diff", "--cached", "--name-status"],
        cwd=path, capture_output=True, text=True,
    ).stdout


def _seed_todo(board_repo):
    """Create the generated table, opting this board into the Markdown view."""
    todo = board_repo / "dev" / "TODO.md"
    cli.main(["--root", str(board_repo), "render"])
    assert todo.exists()
    return todo


# --------------------------------------------------------------------------
# The opt-in: no dev/TODO.md → no behavior change at all
# --------------------------------------------------------------------------

def test_add_does_not_create_todo_md_when_absent(board_repo):
    """An Obsidian board must not sprout a Markdown table it never had."""
    assert cli.main(["--root", str(board_repo), "add", "First item"]) == 0
    assert not (board_repo / "dev" / "TODO.md").exists()


def test_done_does_not_create_todo_md_when_absent(board_repo):
    write_note(board_repo / "dev" / "tasks", "t2601010900-x", queue=1)
    commit_all(board_repo)
    assert cli.main(["--root", str(board_repo), "done", "t2601010900"]) == 0
    assert not (board_repo / "dev" / "TODO.md").exists()


# --------------------------------------------------------------------------
# The behavior: an existing table tracks every mutation
# --------------------------------------------------------------------------

def test_add_rerenders_existing_table(board_repo):
    todo = _seed_todo(board_repo)
    before = todo.read_text(encoding="utf-8")

    assert cli.main(["--root", str(board_repo), "add", "Sync the board view",
                     "--slug", "sync-the-board-view"]) == 0

    after = todo.read_text(encoding="utf-8")
    assert after != before
    assert "Sync the board view" in after


def test_done_rerenders_and_stages_the_table(board_repo):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2601010900-gone", queue=1, title="Closing item")
    write_note(tasks, "t2601010901-stays", queue=2, title="Surviving item")
    _seed_todo(board_repo)
    commit_all(board_repo)

    assert cli.main(["--root", str(board_repo), "done", "t2601010900"]) == 0

    after = (board_repo / "dev" / "TODO.md").read_text(encoding="utf-8")
    assert "Closing item" not in after
    assert "Surviving item" in after
    # The close lands as one commit, so the regenerated table is staged with it.
    assert "dev/TODO.md" in _staged(board_repo)


def test_done_requeue_is_reflected_in_the_table(board_repo):
    """Queue compaction is a note mutation, so the table must show the new rank."""
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2601010900-first", queue=1, title="Closing item")
    write_note(tasks, "t2601010901-second", queue=2, title="Promoted item")
    _seed_todo(board_repo)
    commit_all(board_repo)

    assert cli.main(["--root", str(board_repo), "done", "t2601010900"]) == 0

    after = (board_repo / "dev" / "TODO.md").read_text(encoding="utf-8")
    row = next(ln for ln in after.splitlines() if "Promoted item" in ln)
    assert "| 1 " in row or "| 1|" in row.replace(" ", "|")


# --------------------------------------------------------------------------
# Idempotence — the skill's own documented signal
# --------------------------------------------------------------------------

def test_autorender_output_matches_an_explicit_render(board_repo):
    """A mutation's table must equal what `render` would produce from scratch."""
    todo = _seed_todo(board_repo)
    cli.main(["--root", str(board_repo), "add", "Item A", "--slug", "item-a"])
    auto = todo.read_text(encoding="utf-8")

    cli.main(["--root", str(board_repo), "render"])
    assert todo.read_text(encoding="utf-8") == auto


def test_render_writes_lf_bytes_on_every_platform(board_repo):
    todo = _seed_todo(board_repo)
    raw = todo.read_bytes()
    assert b"\r\n" not in raw
    assert raw.endswith(b"\n")


def test_add_reports_the_rendered_path_in_json(board_repo):
    _seed_todo(board_repo)
    import io
    import json
    from contextlib import redirect_stdout

    buf = io.StringIO()
    with redirect_stdout(buf):
        cli.main(["--root", str(board_repo), "add", "Item B",
                  "--slug", "item-b", "--json"])
    payload = json.loads(buf.getvalue())
    assert payload["rendered"].endswith("dev/TODO.md")


def test_add_json_rendered_is_empty_without_a_table(board_repo):
    import io
    import json
    from contextlib import redirect_stdout

    buf = io.StringIO()
    with redirect_stdout(buf):
        cli.main(["--root", str(board_repo), "add", "Item C",
                  "--slug", "item-c", "--json"])
    assert json.loads(buf.getvalue())["rendered"] == ""
