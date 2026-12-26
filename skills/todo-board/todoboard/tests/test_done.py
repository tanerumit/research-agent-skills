"""Closing on an adopted board, including old flat notes with timestamp IDs."""
# covers: skills/todo-board/todoboard/cli.py
from __future__ import annotations

import json

import pytest

from todoboard import cli

from .conftest import commit_all, write_note

FULL_NOTE = (
    "\n> [!note] Overview\n> **Problem** — Old flat note\n>\n> **Outcome** — Closed\n>\n"
    "> **Effort** — Low\n>\n> **Risk** — Low\n\n## Progress\n\n- [x] S1 Done\n"
)


def test_done_unknown_id_returns_1(adopted_repo, capsys):
    assert cli.main(["--root", str(adopted_repo), "done", "t999", "--result", "x"]) == 1
    assert "No task t999" in capsys.readouterr().err


def test_done_bad_outcome_exits(adopted_repo):
    with pytest.raises(SystemExit):  # argparse rejects the choice
        cli.main(["--root", str(adopted_repo), "done", "t1", "--outcome", "bogus"])


def test_done_removed_landed_argument_exits(adopted_repo):
    with pytest.raises(SystemExit):
        cli.main(["--root", str(adopted_repo), "done", "t1", "--landed", "ADR 0099"])


def test_flat_timestamp_note_lists_checks_closes_and_reopens(adopted_repo, capsys):
    root = adopted_repo
    tasks = root / "dev" / "tasks"
    note = write_note(tasks, "t2610232137-legacy", queue=1, title="Legacy flat note",
                      extra="status: backlog\n")
    note.write_text(note.read_text(encoding="utf-8").replace("body\n", FULL_NOTE), encoding="utf-8")
    commit_all(root)

    def run(*args: str) -> tuple[int, str]:
        code = cli.main(["--root", str(root), *args])
        return code, capsys.readouterr().out

    code, out = run("list", "--json")
    assert code == 0
    assert [item["id"] for item in json.loads(out)] == ["t2610232137"]
    code, out = run("check", "--json")
    assert code == 0 and json.loads(out)["errors"] == 0
    assert run("done", "t2610232137", "--result", "Closed after adoption", "--json")[0] == 0
    closed = tasks / "_completed" / "t2610232137" / note.name
    assert closed.is_file() and not note.exists()
    code, out = run("list", "--view", "closed", "--json")
    assert [item["id"] for item in json.loads(out)] == ["t2610232137"]
    assert run("reopen", "t2610232137", "--reason", "Revisit")[0] == 0
    reopened = tasks / "t2610232137" / note.name
    assert reopened.is_file() and not closed.exists()
