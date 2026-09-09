"""Tests for live Git-worktree discovery and task reconciliation."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from todoboard import board, worktrees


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


def test_reconcile_matches_branch_without_storing_path(tmp_path, monkeypatch):
    item = board.Item(
        "t1",
        tmp_path / "t1-task.md",
        {"type": "todo-item", "branch": "feat/task"},
    )
    linked = worktrees.Worktree(tmp_path / "runtime-task", "feat/task")
    monkeypatch.setattr(worktrees, "discover", lambda root: [linked])
    result = worktrees.reconcile(tmp_path, [item])
    assert result["tracked"] == [{
        "branch": "feat/task",
        "worktree": linked.path.as_posix(),
        "tasks": ["t1"],
    }]
    assert result["untracked_worktrees"] == []
    assert result["missing_worktrees"] == []
