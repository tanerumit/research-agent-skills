"""The write and branch guards for a repository's checkouts.

The cases live in `test_worktree_session.py`, which is too slow to run at every commit. This file
offers them under the name that the commit gate runs, so it picks up new ones by itself.
"""
# covers: skills/git-workflow/scripts/worktree-session.py
from __future__ import annotations

import importlib.util
import io
import json
from pathlib import Path
import sys

import pytest

import test_worktree_session as cases

# Everything else in the module is a fixture or helper of the selected cases.
globals().update({name: value for name, value in vars(cases).items() if not name.startswith("__")
                  and (not name.startswith("test_") or "guard" in name)})


@pytest.fixture(scope="module")
def guard():
    """The guard as a module, so a test can watch when it starts Git."""
    sys.path.insert(0, str(cases.SCRIPT.parent))
    try:
        spec = importlib.util.spec_from_file_location("guard_under_test", cases.SCRIPT)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.path.remove(str(cases.SCRIPT.parent))


@pytest.fixture
def decide(guard, monkeypatch, capsys):
    """Send one edit through the guard; an empty answer allows it."""
    def ask(cwd: Path, target: Path) -> str:
        payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": str(target)}})
        monkeypatch.setattr(sys, "stdin", io.StringIO(payload))
        assert guard.command_guard_hook(cwd) == 0
        return capsys.readouterr().out
    return ask


@pytest.mark.parametrize(("place", "denied"), [
    ("elsewhere/a.txt", False), ("elsewhere/new/deep/a.txt", False),
    ("repo/README.md", True), ("repo/new/deep/a.txt", True),
    (".worktrees/repo/session-1/README.md", False), (".worktrees/repo/session-1/new/a.txt", False),
    # Git looks through a link, so these reach the guarded checkout.
    ("elsewhere/junction/a.txt", True), ("elsewhere/junction/new/deep/a.txt", True),
])
def test_the_guard_decides_the_same_with_fewer_git_calls(
    repo, guard, decide, monkeypatch, place, denied,
):
    (repo / "docs").mkdir()
    cases.git(repo, "worktree", "add", "-b", "feat/x", str(repo.parent / ".worktrees/repo/session-1"))
    (repo.parent / "elsewhere").mkdir()
    cases._junction(repo.parent / "elsewhere/junction", repo / "docs")
    target = repo.parent / place

    answer = decide(repo, target)
    assert ("deny" in answer) is denied
    monkeypatch.setattr(guard, "may_hold_repository", lambda folder: True)  # asks Git everywhere
    assert decide(repo, target) == answer


def test_the_guard_starts_no_git_outside_a_repository(guard, decide, monkeypatch, tmp_path):
    monkeypatch.setattr(guard, "run_git", lambda *a, **k: pytest.fail("Git was started"))
    assert decide(tmp_path, tmp_path / "new/deep/a.txt") == ""


@pytest.mark.parametrize("failure", ["unreadable folder", "GIT_DIR"])
def test_the_guard_asks_git_when_the_lookup_cannot_tell(guard, monkeypatch, tmp_path, failure):
    if failure == "GIT_DIR":
        monkeypatch.setenv("GIT_DIR", str(tmp_path))
    else:
        def refuse(self, **kwargs):
            raise PermissionError(13, "denied")
        monkeypatch.setattr(guard.Path, "exists", refuse)
    assert guard.may_hold_repository(tmp_path)
