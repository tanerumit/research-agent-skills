"""Runtime grants stay narrower than canonical code and common Git metadata."""
# covers: skills/todo-board/todoboard/runtime.py
import tomllib
from pathlib import Path

import pytest

from todoboard import projection, runtime, storage
from .conftest import commit_all
from .test_records import initialize


def test_profile_targets_and_worktree_inheritance(board_repo: Path) -> None:
    assert runtime.codex_arguments(board_repo) == []
    initialize(board_repo)
    view = board_repo / "dev/TODO.md"
    view.write_text("generated", encoding="utf-8")
    commit_all(board_repo)
    args = runtime.codex_arguments(board_repo)
    assert args[2:] == ["-c", 'default_permissions="todoboard"']
    profile = tomllib.loads(args[1])["permissions"]["todoboard"]
    assert profile["extends"] == ":read-only"
    assert profile["filesystem"] == {
        (board_repo / "dev/tasks").as_posix(): "write",
        view.as_posix(): "write", storage.state_dir(board_repo).as_posix(): "write"}
    target = board_repo.parent / "runtime-worktree"
    storage.git(board_repo, "worktree", "add", "--no-checkout", "-b", "runtime-test", str(target))
    projection.prepare(board_repo, target)
    assert tomllib.loads(runtime.codex_arguments(target)[1])["permissions"]["todoboard"]["extends"] == ":workspace"
    view.unlink()
    with pytest.raises(ValueError, match="TODO.md"):
        runtime.codex_arguments(target)


def test_missing_metadata_never_returns_legacy_permissions(board_repo: Path) -> None:
    initialize(board_repo)
    (board_repo / "dev/tasks/.board.yml").unlink()
    storage.fence_path(board_repo).unlink()
    with pytest.raises(ValueError, match="metadata"):
        runtime.codex_arguments(board_repo)
