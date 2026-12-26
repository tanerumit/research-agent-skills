"""Board commands run only on adopted boards; adoption itself still works on pre-adoption boards."""
# covers: skills/todo-board/todoboard/cli.py
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pytest

from todoboard import cli, storage

from .conftest import commit_all, write_note

LEGACY_ID = "t2610232137"

#: Minimal valid arguments for every public command the gate must refuse.
#: Checked against the parser below, so a new command fails until it is listed.
REFUSED = {
    "add": ["add", "New work"],
    "next": ["next"],
    "status": ["status", LEGACY_ID, "active"],
    "done": ["done", LEGACY_ID, "--result", "Finished"],
    "drop": ["drop", LEGACY_ID, "--result", "Not needed"],
    "list": ["list", "--json"],
    "render": ["render"],
    "check": ["check", "--json"],
    "worktrees": ["worktrees"],
    "reopen": ["reopen", LEGACY_ID, "--reason", "Revisit"],
    "correct-close": ["correct-close", LEGACY_ID, "--result", "Corrected"],
    "relocate-closed": ["relocate-closed"],
    "init-fence": ["init-fence", "--new-clone", "--reason", "Fresh clone"],
}


def _public_commands() -> set[str]:
    sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
    return {action.dest for action in sub._choices_actions if action.help != argparse.SUPPRESS}


def _git_state(root: Path) -> tuple[str, dict[str, bytes]]:
    status = storage.git(root, "status", "--porcelain", "--ignored", "--untracked-files=all")
    files = {path.relative_to(root).as_posix(): path.read_bytes()
             for path in root.rglob("*") if path.is_file() and ".git" not in path.relative_to(root).parts}
    return status, files


@pytest.fixture
def legacy_board(board_repo: Path) -> Path:
    """A committed pre-adoption board: one flat timestamp-ID note and a LOG.md ledger."""
    write_note(board_repo / "dev" / "tasks", f"{LEGACY_ID}-legacy", queue=1, extra="status: backlog\n")
    commit_all(board_repo)
    return board_repo


def test_refused_commands_cover_every_public_command_except_adopt():
    assert set(REFUSED) == _public_commands() - {"adopt"}


@pytest.mark.parametrize("command", sorted(REFUSED))
def test_unadopted_board_refuses_without_changing_files(legacy_board, capsys, command):
    before = _git_state(legacy_board)
    assert cli.main(["--root", str(legacy_board), *REFUSED[command]]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "board operation refused" in captured.err
    assert "not adopted" in captured.err and "`adopt`" in captured.err
    assert "references/persistent-adoption.md" in captured.err
    assert _git_state(legacy_board) == before
    assert not storage.state_dir(legacy_board).exists()


def test_empty_unadopted_board_is_refused(board_repo, capsys):
    before = _git_state(board_repo)
    assert cli.main(["--root", str(board_repo), "list", "--json"]) == 1
    assert "not adopted" in capsys.readouterr().err
    assert _git_state(board_repo) == before


def test_missing_board_keeps_no_board_found(tmp_path, capsys):
    assert cli.main(["--root", str(tmp_path), "list"]) == 1
    assert "no board found" in capsys.readouterr().err


def _adopt(root: Path, capsys) -> dict:
    trunk = storage.git(root, "symbolic-ref", "--short", "HEAD")
    (root / ".git-workflow.yml").write_text(f"trunk: {trunk}\nworktree_policy: always\n", encoding="utf-8")
    commit_all(root)
    assert cli.main(["--root", str(root), "adopt"]) == 0
    inventory = json.loads(capsys.readouterr().out)
    evidence = root.parent / f"{root.name}-evidence.md"
    evidence.write_text("Reviewed fixture", encoding="utf-8")
    assert cli.main(["--root", str(root), "adopt", "--apply", "--reason", "Cutover",
                     "--evidence", str(evidence)]) == 0
    applied = json.loads(capsys.readouterr().out)
    assert applied["next_sequence"] == inventory["next_sequence"]
    commit_all(root)
    return applied


def test_adopt_on_a_legacy_board_allocates_above_every_existing_id(legacy_board, capsys):
    # A deleted short-sequence note survives only in history; adoption must still skip it.
    tasks = legacy_board / "dev" / "tasks"
    removed = write_note(tasks, "t007-removed", extra="status: backlog\n")
    commit_all(legacy_board)
    removed.unlink()
    with (legacy_board / "dev" / "LOG.md").open("a", encoding="utf-8") as ledger:
        ledger.write("| 2026-10-01 | t2610011200 | Closed earlier | dev |\n")
    commit_all(legacy_board)
    report = _adopt(legacy_board, capsys)
    assert report["next_sequence"] == 8
    assert {"t007", LEGACY_ID, "t2610011200"} <= set(report["existing_ids"])
    assert cli.main(["--root", str(legacy_board), "add", "After adoption", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["id"] == "t008"
    assert cli.main(["--root", str(legacy_board), "list", "--json"]) == 0
    assert {item["id"] for item in json.loads(capsys.readouterr().out)} == {LEGACY_ID, "t008"}


def test_adopt_on_an_empty_board_starts_at_t001(board_repo, capsys):
    (board_repo / "README.md").write_text("fixture\n", encoding="utf-8")
    commit_all(board_repo)
    assert _adopt(board_repo, capsys)["next_sequence"] == 1
    assert cli.main(["--root", str(board_repo), "add", "First", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["id"] == "t001"
