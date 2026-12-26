"""Public advisory session identity and adoption regressions."""
# covers: skills/git-workflow/scripts/worktree-session.py
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

SCRIPT = Path(__file__).parents[1] / "worktree-session.py"


def git(cwd, *args):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


def cli(cwd, *args):
    return subprocess.run([sys.executable, str(SCRIPT), "--cwd", str(cwd), *args],
                          cwd=cwd, capture_output=True, text=True)


@pytest.fixture(autouse=True)
def isolate_git_environment(monkeypatch):
    """Git hooks export repository variables that would redirect these commits to the real repository."""
    names = subprocess.check_output(["git", "rev-parse", "--local-env-vars"], text=True)
    for name in names.splitlines():
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def session(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.name", "Test")
    git(repo, "config", "user.email", "test@example.invalid")
    (repo / ".git-workflow.yml").write_text(
        "mode: slot\ntrunk: main\nsession_slots: [session-one]\n")
    (repo / "tracked").write_text("initial")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "initial")
    result = cli(repo, "task-start", "--task", "first", "--session", "session-one",
                 "--base", "main", "--type", "feat", "--no-launch")
    assert result.returncode == 0, result.stderr
    slot = tmp_path / ".worktrees" / "repo" / "session-one"
    claim = repo / ".git" / "worktrees" / "session-one" / "session-claim"
    return repo, slot, claim


@pytest.mark.parametrize("drift", [False, True])
def test_persistent_identity_survives_age_and_checks_are_read_only(session, drift):
    repo, slot, claim = session
    payload = json.loads(claim.read_text())
    assert payload["base_sha"] == git(repo, "rev-parse", "main")
    assert payload["base"] == "main"
    os.utime(claim, (1, 1))
    if drift:
        git(slot, "switch", "-c", "feat/other")
    before = claim.read_bytes(), claim.stat().st_mtime_ns, git(slot, "rev-parse", "HEAD")
    result = cli(slot, "session-check", "--json")
    assert result.returncode == (2 if drift else 0), result.stderr
    report = json.loads(result.stdout)
    assert report["recorded_branch"] == "feat/first"
    assert bool(report["problem"]) == drift
    assert before == (claim.read_bytes(), claim.stat().st_mtime_ns,
                      git(slot, "rev-parse", "HEAD"))
    assert cli(slot, "session-check", "--warn-only").returncode == 0


def test_trunk_drift_is_warning_and_adoption_preserves_work(session):
    repo, slot, claim = session
    original_base = git(repo, "rev-parse", "HEAD")
    (repo / "new").write_text("trunk")
    git(repo, "add", "new")
    git(repo, "commit", "-m", "trunk advances")
    report = json.loads(cli(slot, "session-check", "--json").stdout)
    assert report["status"] == "warning"
    assert report["behind"] == 1 and report["ahead"] == 0
    git(slot, "switch", "-c", "feat/adopted")
    (slot / "tracked").write_text("committed")
    git(slot, "commit", "-am", "task commit")
    (slot / "tracked").write_text("dirty work")
    before = claim.read_bytes(), git(slot, "rev-parse", "HEAD")
    preview = cli(slot, "task-adopt")
    assert preview.returncode == 0 and "feat/first" in preview.stdout
    assert before == (claim.read_bytes(), git(slot, "rev-parse", "HEAD"))
    result = cli(slot, "task-adopt", "--confirm")
    assert result.returncode == 0, result.stderr
    assert "feat/first" in result.stdout
    payload = json.loads(claim.read_text())
    assert payload["base_sha"] == original_base
    assert payload["branch"] == "feat/adopted"
    assert git(slot, "rev-parse", "HEAD") == before[1]
    assert (slot / "tracked").read_text() == "dirty work"
    report = json.loads(cli(slot, "session-check", "--json").stdout)
    assert report["dirty"] and report["ahead"] == 1 and report["behind"] == 1


@pytest.mark.parametrize("state", ["free", "unrecorded", "detached", "legacy", "expired", "corrupt"])
def test_session_check_identity_states_retain_claims(session, state):
    repo, slot, claim = session
    if state in {"free", "unrecorded"}:
        claim.unlink()
    if state in {"free", "detached"}:
        git(slot, "switch", "--detach")
    if state in {"legacy", "expired"}:
        claim.write_text(json.dumps({"branch": "feat/first"}))
    if state == "expired":
        os.utime(claim, (1, 1))
    if state == "corrupt":
        claim.write_text('{"persistent": true, "branch": 3}')
    before = claim.read_bytes() if claim.exists() else None
    result = cli(slot, "session-check", "--json")
    assert result.returncode == (0 if state in {"free", "legacy"} else 2)
    report = json.loads(result.stdout)
    if state == "legacy":
        assert report["warnings"]
    assert before == (claim.read_bytes() if claim.exists() else None)
    if state in {"legacy", "unrecorded", "detached", "corrupt"}:
        resumed = cli(slot, "task-resume", "session-one", "--", sys.executable,
                      "-c", "print('child launched')")
        assert resumed.returncode == (0 if state == "legacy" else 2)
        assert ("child launched" in resumed.stdout) == (state == "legacy")
        if state == "legacy":
            assert "legacy claim" in resumed.stderr
