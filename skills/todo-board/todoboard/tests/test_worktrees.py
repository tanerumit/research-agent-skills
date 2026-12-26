"""Tests for live Git-worktree discovery and task reconciliation."""
# covers: skills/todo-board/todoboard/worktrees.py
from __future__ import annotations

import subprocess
from pathlib import Path
from types import SimpleNamespace

from todoboard import board, worktrees

from .conftest import init_repo


def test_discover_skips_primary_and_keeps_runtime_paths(tmp_path, monkeypatch):
    primary = tmp_path / "repo"
    linked = tmp_path / "repo-task"
    output = (
        f"worktree {primary}\n"
        "HEAD abc\n"
        "branch refs/heads/master\n\n"
        f"worktree {linked}\n"
        "HEAD def\n"
        "branch refs/heads/feat/task\n\n"
    )
    monkeypatch.setattr(
        worktrees.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(returncode=0, stdout=output),
    )
    assert worktrees.discover(primary) == [
        worktrees.Worktree(linked.resolve(), "feat/task"),
    ]
    assert worktrees.discover(primary, include_primary=True)[0] == worktrees.Worktree(
        primary.resolve(), "master")


def test_reconcile_matches_branch_without_storing_path(tmp_path, monkeypatch):
    item = board.Item(
        "t1",
        tmp_path / "t1-task.md",
        {"type": "todo-item", "branch": "feat/task"},
    )
    linked = worktrees.Worktree(tmp_path / "runtime-task", "feat/task")
    monkeypatch.setattr(worktrees, "discover", lambda root, **kwargs: [linked])
    result = worktrees.reconcile(tmp_path, [item])
    assert result["tracked"] == [{
        "branch": "feat/task",
        "worktree": linked.path.as_posix(),
        "tasks": ["t1"],
    }]
    assert result["untracked_worktrees"] == []
    assert result["missing_worktrees"] == []


def test_primary_is_a_valid_locator_but_not_an_untracked_lane(tmp_path, monkeypatch):
    primary = worktrees.Worktree(tmp_path, "main")
    parked = worktrees.Worktree(tmp_path / "session-1", "")  # A detached session is idle, not lost work.
    monkeypatch.setattr(worktrees, "discover", lambda root, **kwargs: [primary, parked])
    assert worktrees.reconcile(tmp_path, []) == {
        "tracked": [], "untracked_worktrees": [], "missing_worktrees": [],
    }
    item = board.Item("t010", tmp_path / "task.md", {"branch": "main"})
    result = worktrees.reconcile(tmp_path, [item])
    assert result["tracked"][0]["tasks"] == ["t010"]
    assert result["missing_worktrees"] == []


def test_non_ascii_paths_and_branches_are_read_as_git_wrote_them(tmp_path):
    primary, linked = tmp_path / "Árvíz", tmp_path / "Überß"
    primary.mkdir()
    init_repo(primary)
    for command in (["commit", "-q", "--allow-empty", "-m", "seed"],
                    ["worktree", "add", "-q", "-b", "feat/ångström", str(linked)]):
        subprocess.run(["git", *command], cwd=primary, check=True, env=board.git_environment())
    assert board.worktree_roots(primary) == [primary.resolve(), linked.resolve()]
    assert worktrees.discover(primary) == [worktrees.Worktree(linked.resolve(), "feat/ångström")]
