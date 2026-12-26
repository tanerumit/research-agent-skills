"""Tests for runtime root resolution (todoboard.paths)."""
# covers: skills/todo-board/todoboard/paths.py
from __future__ import annotations

import pytest

from todoboard import paths


def test_find_root_walks_up_to_dev_tasks(tmp_path):
    (tmp_path / "dev" / "tasks").mkdir(parents=True)
    nested = tmp_path / "a" / "b" / "c"
    nested.mkdir(parents=True)
    assert paths.find_root(nested) == tmp_path.resolve()


def test_find_root_at_root_itself(tmp_path):
    (tmp_path / "dev" / "tasks").mkdir(parents=True)
    assert paths.find_root(tmp_path) == tmp_path.resolve()


def test_find_root_raises_when_absent(tmp_path, monkeypatch):
    base = tmp_path.resolve()
    candidates = [root / "dev" / "tasks" for root in (base, *base.parents)]
    checked = []
    real_is_dir = paths.Path.is_dir

    def absent_board(path):
        # Model an absent board even when tmp_path sits inside a host project.
        if path in candidates:
            checked.append(path)
            return False
        return real_is_dir(path)

    real_is_file = paths.Path.is_file
    ledgers = [root / "dev" / "LOG.md" for root in (base, *base.parents)]
    monkeypatch.setattr(paths.Path, "is_file",
                        lambda path: False if path in ledgers else real_is_file(path))
    monkeypatch.setattr(paths.Path, "is_dir", absent_board)
    with pytest.raises(paths.RootNotFound):
        paths.find_root(tmp_path)
    assert checked == candidates


def test_resolve_explicit_root(tmp_path):
    (tmp_path / "dev" / "tasks").mkdir(parents=True)
    bp = paths.resolve(tmp_path)
    assert bp.root == tmp_path.resolve()
    assert bp.tasks == tmp_path.resolve() / "dev" / "tasks"
    assert bp.log == tmp_path.resolve() / "dev" / "LOG.md"
    assert bp.todo == tmp_path.resolve() / "dev" / "TODO.md"


def test_resolve_explicit_root_without_board_raises(tmp_path):
    with pytest.raises(paths.RootNotFound):
        paths.resolve(tmp_path)
