"""Standalone behavioral tests for the worktree-session helper."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import time

import pytest


SCRIPT = Path(__file__).parents[1] / "worktree-session.py"


def run(
    args: list[str],
    *,
    cwd: Path,
    input_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--cwd", str(cwd), *args],
        cwd=cwd,
        input=input_text,
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-b", "main")
    git(root, "config", "user.name", "Test User")
    git(root, "config", "user.email", "test@example.invalid")
    (root / ".git-workflow.yml").write_text(
        "mode: lite\nworktree_policy: always\n",
        encoding="utf-8",
    )
    (root / "README.md").write_text("# Test\n", encoding="utf-8")
    git(root, "add", ".git-workflow.yml", "README.md")
    git(root, "commit", "-m", "test: initialize repository")
    return root


def test_check_blocks_primary_checkout_under_always_policy(repo: Path) -> None:
    result = run(["check"], cwd=repo)
    assert result.returncode == 2
    assert "primary checkout is integration-only" in result.stderr


def test_concurrent_policy_allows_primary_checkout(repo: Path) -> None:
    (repo / ".git-workflow.yml").write_text(
        "mode: lite\nworktree_policy: concurrent\n",
        encoding="utf-8",
    )
    assert run(["check"], cwd=repo).returncode == 0


def test_dry_run_does_not_create_worktree(repo: Path) -> None:
    result = run(
        ["create", "--task", "dry-run", "--type", "test", "--dry-run"],
        cwd=repo,
    )
    target = repo.parent / ".worktrees" / repo.name / "dry-run"
    assert result.returncode == 0
    assert "would create" in result.stdout
    assert not target.exists()
    assert "test/dry-run" not in git(repo, "branch", "--format=%(refname:short)").stdout


def test_create_uses_exact_canonical_path_and_is_idempotent(repo: Path) -> None:
    first = run(
        ["create", "--task", "isolated-task", "--type", "feat"],
        cwd=repo,
    )
    assert first.returncode == 0, first.stderr
    target = repo.parent / ".worktrees" / repo.name / "isolated-task"
    assert Path(first.stdout.strip()).resolve() == target.resolve()
    assert target.exists()
    assert git(target, "branch", "--show-current").stdout.strip() == (
        "feat/isolated-task"
    )
    assert run(["check"], cwd=target).returncode == 0

    second = run(
        ["create", "--task", "isolated-task", "--type", "feat"],
        cwd=repo,
    )
    assert second.returncode == 0
    assert Path(second.stdout.strip()).resolve() == target.resolve()


def test_create_from_linked_checkout_preserves_canonical_root(repo: Path) -> None:
    first = run(
        ["create", "--task", "first-task", "--type", "test"],
        cwd=repo,
    )
    linked = Path(first.stdout.strip())

    result = run(
        ["create", "--task", "second-task", "--type", "test", "--dry-run"],
        cwd=linked,
    )

    assert result.returncode == 0
    expected = repo.parent / ".worktrees" / repo.name / "second-task"
    target = Path(result.stdout.strip().splitlines()[-1])
    assert target.resolve() == expected.resolve()


def test_slot_create_is_detached_and_idempotent(repo: Path) -> None:
    first = run(
        ["session-create", "--session", "session-one", "--base", "main"],
        cwd=repo,
    )
    assert first.returncode == 0, first.stderr
    target = repo.parent / ".worktrees" / repo.name / "session-one"
    assert Path(first.stdout.strip()).resolve() == target.resolve()
    assert target.exists()
    assert git(target, "branch", "--show-current").stdout.strip() == ""

    second = run(
        ["session-create", "--session", "session-one", "--base", "main"],
        cwd=repo,
    )
    assert second.returncode == 0, second.stderr
    assert Path(second.stdout.strip()).resolve() == target.resolve()


def configure_advisory_tasks(repo: Path) -> None:
    """Select the slot mode with two reusable sessions and a known trunk."""
    (repo / ".git-workflow.yml").write_text(
        "mode: slot\ntrunk: main\nsession_slots: [session-one, session-two]\n",
        encoding="utf-8",
    )
    git(repo, "add", ".git-workflow.yml")
    git(repo, "commit", "-m", "test: configure advisory task sessions")


def test_advisory_task_facade_runs_the_shared_lifecycle(repo: Path) -> None:
    """Slot mode uses the same task verbs while reporting weaker guarantees."""
    configure_advisory_tasks(repo)
    started = run(
        [
            "task-start",
            "--task",
            "shared-lifecycle",
            "--type",
            "feat",
            "--session",
            "session-two",
            "--",
            sys.executable,
            "-c",
            "pass",
        ],
        cwd=repo,
    )
    assert started.returncode == 0, started.stderr
    payload = json.loads(started.stdout)
    target = Path(payload["worktree"])
    assert payload["mode"] == "slot"
    assert payload["backend"] == "advisory"
    assert payload["session"] == payload["slot"] == "session-two"

    resumed = run(
        [
            "task-resume",
            "shared-lifecycle",
            "--",
            sys.executable,
            "-c",
            "pass",
        ],
        cwd=repo,
    )
    assert resumed.returncode == 0, resumed.stderr
    assert json.loads(resumed.stdout)["status"] == "OCCUPIED"

    (target / "change.txt").write_text("advisory change\n", encoding="utf-8")
    git(target, "add", "change.txt")
    git(target, "commit", "-m", "feat: add advisory change")
    done = run(
        ["task-done", "--validation", "focused tests passed"], cwd=target
    )
    assert done.returncode == 0, done.stderr
    ready = json.loads(done.stdout)
    assert ready["status"] == ready["state"] == "READY"
    assert ready["integration_disposition"] == "SELF_INTEGRATE"
    assert "no frozen SHA" in ready["guarantees"]

    (repo / "trunk-change.txt").write_text("concurrent trunk change\n", encoding="utf-8")
    git(repo, "add", "trunk-change.txt")
    git(repo, "commit", "-m", "test: advance trunk before advisory landing")

    status = json.loads(run(["task-status"], cwd=repo).stdout)
    assert status["mode"] == "slot"
    assert [session["state"] for session in status["sessions"]] == [
        "EMPTY",
        "OCCUPIED",
    ]
    assert status["slots"][0]["task"] == "shared-lifecycle"

    landed = run(["task-land", "shared-lifecycle"], cwd=repo)
    assert landed.returncode == 0, landed.stderr
    result = json.loads(landed.stdout)
    assert result["status"] == result["state"] == "EMPTY"
    assert result["integration_disposition"] == "LANDED"
    assert (repo / "change.txt").is_file()
    assert (repo / "trunk-change.txt").is_file()
    assert git(target, "branch", "--show-current").stdout.strip() == ""
    assert git(repo, "branch", "--list", "feat/shared-lifecycle").stdout.strip() == ""


def test_session_create_names_capacity_with_the_canonical_flag(repo: Path) -> None:
    configure_advisory_tasks(repo)
    created = run(
        ["session-create", "--session", "session-one", "--base", "main"],
        cwd=repo,
    )

    assert created.returncode == 0, created.stderr
    assert Path(created.stdout.strip()).name == "session-one"


def test_retired_slot_aliases_are_rejected(repo: Path) -> None:
    """The compatibility layer is gone; each spelling must fail as unknown.

    Retired together so a partial revert -- one alias quietly restored, or a new
    one added by habit -- fails here rather than growing a second vocabulary
    back one verb at a time.
    """
    configure_advisory_tasks(repo)
    for argv in (
        ["slot-create", "--slot", "session-one", "--base", "main"],
        ["slot-start", "--slot", "session-one", "--task", "x", "--no-launch"],
        ["slot-park", "--slot", "session-one", "--base", "main"],
        ["slot-recover", "x", "--action", "release", "--reason", "r"],
    ):
        retired = run(argv, cwd=repo)
        assert retired.returncode == 2, f"{argv[0]} must be retired"
        assert "invalid choice" in retired.stderr, retired.stderr

    ambiguous = run(
        ["task-start", "--task", "x", "--slot", "session-one", "--dry-run"],
        cwd=repo,
    )
    assert ambiguous.returncode == 2
    assert "unrecognized arguments: --slot" in ambiguous.stderr


def test_task_start_claims_idle_session_and_rejects_a_second_task(repo: Path) -> None:
    _ensure_sessions(repo)
    first = run(
        [
            "task-start", "--session",
            "session-one",
            "--task",
            "first-task",
            "--type",
            "feat",
            "--base",
            "main",
            "--",
            sys.executable,
            "-c",
            "from pathlib import Path; print(Path.cwd().name)",
        ],
        cwd=repo,
    )
    assert first.returncode == 0, first.stderr
    target = repo.parent / ".worktrees" / repo.name / "session-one"
    assert first.stdout.splitlines()[-1] == "session-one"
    assert git(target, "branch", "--show-current").stdout.strip() == (
        "feat/first-task"
    )

    second = run(
        [
            "task-start", "--session",
            "session-one",
            "--task",
            "second-task",
            "--type",
            "fix",
            "--base",
            "main",
            "--",
            sys.executable,
            "-c",
            "print('must not run')",
        ],
        cwd=repo,
    )
    assert second.returncode == 2
    assert "unavailable (OCCUPIED)" in second.stderr
    # The refusal still names the branch holding it, via the claim detail.
    assert "branch=feat/first-task" in second.stderr


def test_a_missing_session_command_refuses_before_claiming_the_slot(
    repo: Path,
) -> None:
    """The launch check must precede the claim, not follow it.

    Claiming first and validating after left the slot checked out on a task
    branch, carrying a session claim, for a session that never started -- while
    the nonzero exit read as "nothing happened". The next claim was then refused
    for a reason nobody connects to the earlier missing `--`.
    """
    result = run(
        [
            "task-start", "--session",
            "session-one",
            "--task",
            "first-task",
            "--type",
            "feat",
            "--base",
            "main",
        ],
        cwd=repo,
    )
    assert result.returncode == 2
    assert "--no-launch" in result.stderr

    target = repo.parent / ".worktrees" / repo.name / "session-one"
    assert not target.exists()
    assert not _claim_file(repo, "session-one").exists()
    branches = git(repo, "branch", "--list", "feat/first-task").stdout.strip()
    assert branches == ""


def test_no_launch_claims_the_slot_for_the_running_session(repo: Path) -> None:
    """A session already running claims a slot for itself, not for a child.

    Without this the only way to claim without launching was `git switch -c` by
    hand, which skips the seed refresh, the branch description, and above all
    the session claim -- the marker that keeps a second session out.
    """
    _ensure_sessions(repo)
    result = run(
        [
            "task-start", "--session",
            "session-one",
            "--task",
            "first-task",
            "--type",
            "feat",
            "--base",
            "main",
            "--no-launch",
        ],
        cwd=repo,
    )
    assert result.returncode == 0, result.stderr

    target = repo.parent / ".worktrees" / repo.name / "session-one"
    assert Path(json.loads(result.stdout)["worktree"]).resolve() == target.resolve()
    assert git(target, "branch", "--show-current").stdout.strip() == (
        "feat/first-task"
    )
    assert _claim_file(repo, "session-one").exists()


def test_no_launch_and_a_session_command_are_contradictory(repo: Path) -> None:
    result = run(
        [
            "task-start", "--session",
            "session-one",
            "--task",
            "first-task",
            "--type",
            "feat",
            "--base",
            "main",
            "--no-launch",
            "--",
            sys.executable,
            "-c",
            "print('must not run')",
        ],
        cwd=repo,
    )
    assert result.returncode == 2
    assert "takes no command" in result.stderr
    assert not (repo.parent / ".worktrees" / repo.name / "session-one").exists()


def _claim_file(repo: Path, slot: str) -> Path:
    """The claim lives in the slot's per-worktree Git dir, not its working tree."""
    return repo / ".git" / "worktrees" / slot / "session-claim"


def _ensure_sessions(repo: Path) -> None:
    """Declare the reusable session capacity `task-start --session` validates.

    The base fixture configures no `session_slots`. The retired `slot-start`
    claimed any named slot without consulting the config, so these tests never
    had to declare capacity; `task-start` refuses a session that is not
    configured, which is the safer behavior worth keeping.
    """
    if "session_slots" not in (repo / ".git-workflow.yml").read_text(encoding="utf-8"):
        configure_advisory_tasks(repo)


def _start(repo: Path, slot: str, task: str, branch_type: str = "feat"):
    _ensure_sessions(repo)
    return run(
        [
            "task-start",
            "--session",
            slot,
            "--task",
            task,
            "--type",
            branch_type,
            "--base",
            "main",
            "--",
            sys.executable,
            "-c",
            "print('started')",
        ],
        cwd=repo,
    )


def test_slot_claim_is_written_outside_the_working_tree(repo: Path) -> None:
    """It must not be visible to `git status`.

    The claim's whole job is to survive alongside the dirty check, so a claim
    that itself made the slot dirty would break the guard it belongs to -- and
    would need an ignore rule in every consuming repository.
    """
    started = _start(repo, "session-one", "first-task")
    assert started.returncode == 0, started.stderr

    target = repo.parent / ".worktrees" / repo.name / "session-one"
    claim = _claim_file(repo, "session-one")
    assert claim.is_file(), "task-start must record a claim"
    assert git(target, "status", "--porcelain").stdout.strip() == ""

    payload = json.loads(claim.read_text(encoding="utf-8"))
    assert payload["slot"] == "session-one"
    assert payload["task"] == "first-task"
    assert payload["branch"] == "feat/first-task"
    assert payload["pid"] and payload["host"] and payload["claimed_at"]


def test_a_live_claim_refuses_a_slot_git_reports_as_idle(repo: Path) -> None:
    """The case the claim exists for, and the one Git cannot see.

    A session that has branched, landed and parked leaves the slot detached and
    clean -- indistinguishable from unused -- yet may still be working in it.
    Reproduced here by parking and then re-staking the claim by hand, since the
    incident that motivated this (2026-08-19) had exactly that shape.
    """
    assert _start(repo, "session-one", "first-task").returncode == 0
    target = repo.parent / ".worktrees" / repo.name / "session-one"
    git(repo, "merge", "--no-ff", "feat/first-task", "-m", "merge first task")
    assert run(
        ["task-recover", "session-one", "--action", "release", "--target", "main", "--reason", "test release"], cwd=repo
    ).returncode == 0

    # Git now calls the slot idle: detached and clean.
    assert git(target, "branch", "--show-current").stdout.strip() == ""
    assert git(target, "status", "--porcelain").stdout.strip() == ""

    claim = _claim_file(repo, "session-one")
    claim.write_text(
        json.dumps(
            {
                "slot": "session-one",
                "task": "still-working",
                "branch": "feat/still-working",
                "pid": "4242",
                "host": "otherbox",
                "claimed_at": "2026-08-19T13:00:00+02:00",
            }
        ),
        encoding="utf-8",
    )

    refused = _start(repo, "session-one", "second-task", "fix")
    assert refused.returncode == 2
    assert "already claims this slot" in refused.stderr
    assert "unavailable (OCCUPIED)" in refused.stderr
    # The refusal must be actionable: who holds it, and how to release it.
    assert "task=still-working" in refused.stderr
    assert "pid=4242" in refused.stderr
    assert str(claim) in refused.stderr
    assert git(target, "branch", "--show-current").stdout.strip() == ""


def test_parking_releases_the_claim_but_a_refused_park_keeps_it(repo: Path) -> None:
    """A park that raises must leave the claim standing -- the slot is still held."""
    assert _start(repo, "session-one", "slot-change").returncode == 0
    target = repo.parent / ".worktrees" / repo.name / "session-one"
    claim = _claim_file(repo, "session-one")
    (target / "change.txt").write_text("change\n", encoding="utf-8")
    git(target, "add", "change.txt")
    git(target, "commit", "-m", "feat: add slot change")

    refused = run(["task-recover", "session-one", "--action", "release", "--target", "main", "--reason", "test release"], cwd=repo)
    assert refused.returncode == 2
    assert claim.is_file(), "an unlanded branch must not release the slot"

    git(repo, "merge", "--no-ff", "feat/slot-change", "-m", "merge slot change")
    parked = run(["task-recover", "session-one", "--action", "release", "--target", "main", "--reason", "test release"], cwd=repo)
    assert parked.returncode == 0, parked.stderr
    assert not claim.exists(), "parking must release the claim"

    # And the released slot is claimable again.
    assert _start(repo, "session-one", "next-task", "fix").returncode == 0


def test_an_expired_claim_releases_the_slot(repo: Path) -> None:
    """Nothing probes the recorded process -- on Windows `os.kill` terminates it.

    So a session that died without parking must not strand the slot forever; the
    claim ages out instead.
    """
    assert _start(repo, "session-one", "first-task").returncode == 0
    target = repo.parent / ".worktrees" / repo.name / "session-one"
    git(repo, "merge", "--no-ff", "feat/first-task", "-m", "merge first task")
    assert run(
        ["task-recover", "session-one", "--action", "release", "--target", "main", "--reason", "test release"], cwd=repo
    ).returncode == 0

    claim = _claim_file(repo, "session-one")
    claim.write_text(json.dumps({"slot": "session-one", "task": "dead"}), encoding="utf-8")
    stale = time.time() - (13 * 60 * 60)
    os.utime(claim, (stale, stale))

    started = _start(repo, "session-one", "second-task", "fix")
    assert started.returncode == 0, started.stderr
    assert git(target, "branch", "--show-current").stdout.strip() == "fix/second-task"
    # The stale claim must be REMOVED, not merely ignored. Asserting only that
    # the next claim succeeded passes either way, and the ignore-don't-delete
    # variant quietly accumulates dead files in every slot's git dir. What is
    # there now must be the new session's claim, not the dead one.
    assert json.loads(claim.read_text(encoding="utf-8"))["task"] == "second-task"


def test_release_requires_a_landed_branch_and_preserves_worktree(
    repo: Path,
) -> None:
    _ensure_sessions(repo)
    started = run(
        [
            "task-start", "--session",
            "session-one",
            "--task",
            "slot-change",
            "--type",
            "feat",
            "--base",
            "main",
            "--",
            sys.executable,
            "-c",
            "print('started')",
        ],
        cwd=repo,
    )
    assert started.returncode == 0, started.stderr
    target = repo.parent / ".worktrees" / repo.name / "session-one"
    (target / "change.txt").write_text("change\n", encoding="utf-8")
    git(target, "add", "change.txt")
    git(target, "commit", "-m", "feat: add slot change")

    refused = run(
        ["task-recover", "session-one", "--action", "release", "--target", "main", "--reason", "test release"],
        cwd=repo,
    )
    assert refused.returncode == 2
    assert "has not reached main" in refused.stderr
    assert git(target, "branch", "--show-current").stdout.strip() == (
        "feat/slot-change"
    )

    git(repo, "merge", "--no-ff", "feat/slot-change", "-m", "merge slot change")
    parked = run(
        ["task-recover", "session-one", "--action", "release", "--target", "main", "--reason", "test release"],
        cwd=repo,
    )
    assert parked.returncode == 0, parked.stderr
    assert target.exists()
    assert git(target, "branch", "--show-current").stdout.strip() == ""
    assert "feat/slot-change" in git(
        repo, "branch", "--format=%(refname:short)"
    ).stdout


def test_guard_hook_denies_primary_and_allows_canonical_linked(repo: Path) -> None:
    payload = json.dumps(
        {"tool_name": "Write", "tool_input": {"file_path": "README.md"}}
    )
    primary = run(["guard-hook"], cwd=repo, input_text=payload)
    decision = json.loads(primary.stdout)
    assert decision["hookSpecificOutput"]["permissionDecision"] == "deny"

    created = run(
        ["create", "--task", "guard-check", "--type", "test"],
        cwd=repo,
    )
    target = Path(created.stdout.strip())
    linked = run(["guard-hook"], cwd=target, input_text=payload)
    assert linked.returncode == 0
    assert linked.stdout == ""


def test_start_launches_command_inside_created_worktree(repo: Path) -> None:
    result = run(
        [
            "start",
            "--task",
            "launch-check",
            "--type",
            "test",
            "--",
            sys.executable,
            "-c",
            "from pathlib import Path; print(Path.cwd().name)",
        ],
        cwd=repo,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[-1] == "launch-check"


def test_invalid_policy_fails_with_actionable_error(repo: Path) -> None:
    (repo / ".git-workflow.yml").write_text(
        "mode: lite\nworktree_policy: sometimes\n",
        encoding="utf-8",
    )
    result = run(["check"], cwd=repo)
    assert result.returncode == 2
    assert "worktree_policy must be concurrent | always" in result.stderr


@pytest.mark.parametrize("command", ["create", "start"])
def test_worktree_dir_override_is_rejected(repo: Path, command: str) -> None:
    result = run(
        [
            command,
            "--task",
            "override-target",
            "--type",
            "test",
            "--worktree-dir",
            str(repo.parent / "alternate-target"),
        ],
        cwd=repo,
    )
    assert result.returncode == 2
    assert "unrecognized arguments: --worktree-dir" in result.stderr


def test_check_rejects_linked_checkout_outside_canonical_root(repo: Path) -> None:
    target = repo.parent / "alternate-root" / "manual-task"
    git(
        repo,
        "worktree",
        "add",
        str(target),
        "-b",
        "test/manual-task",
        "HEAD",
    )
    (target / ".git-workflow.yml").write_text(
        "mode: lite\nworktree_policy: concurrent\n",
        encoding="utf-8",
    )

    result = run(["check"], cwd=target)

    assert result.returncode == 2
    assert "outside the canonical worktree root" in result.stderr


def test_guard_hook_denies_native_edit_outside_canonical_root(repo: Path) -> None:
    target = repo.parent / "alternate-root" / "manual-guard"
    git(
        repo,
        "worktree",
        "add",
        str(target),
        "-b",
        "test/manual-guard",
        "HEAD",
    )
    (target / ".git-workflow.yml").write_text(
        "mode: lite\nworktree_policy: concurrent\n",
        encoding="utf-8",
    )
    payload = json.dumps(
        {"tool_name": "Write", "tool_input": {"file_path": "README.md"}}
    )

    result = run(["guard-hook"], cwd=target, input_text=payload)

    decision = json.loads(result.stdout)
    assert decision["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert "outside the canonical worktree root" in (
        decision["hookSpecificOutput"]["permissionDecisionReason"]
    )


def test_canonical_target_is_outside_the_repository(repo: Path) -> None:
    """The canonical and only worktree root is a sibling of the repository.

    Nothing walking the repository tree encounters a second checkout (ADR 0021).
    """
    result = run(
        ["create", "--task", "outside-task", "--type", "test", "--dry-run"],
        cwd=repo,
    )
    assert result.returncode == 0
    # dry-run prints the human "would create …" line first, then the path.
    target = Path(result.stdout.strip().splitlines()[-1].strip())
    expected = repo.parent / ".worktrees" / repo.name / "outside-task"

    def norm(p: Path) -> str:
        return os.path.normcase(os.path.realpath(p))

    assert norm(target) == norm(expected)
    assert not norm(target).startswith(norm(repo) + os.sep)


# --- the guard judges the TARGET, not the session's cwd -----------------------
# A session cd'd to an always-policy primary checkout legitimately edits files in
# its own linked worktrees. Judging by cwd denied those, locking an agent out of
# the very worktree the policy told it to create -- and out of every OTHER
# repository on the machine, since one repo's policy then decided every write.


def _guard(repo: Path, tool_input: dict) -> str:
    payload = json.dumps({"tool_name": "Edit", "tool_input": tool_input})
    return run(["guard-hook"], cwd=repo, input_text=payload).stdout


def test_guard_allows_writing_into_a_linked_worktree_from_the_primary(
    repo: Path,
) -> None:
    created = run(["create", "--task", "guarded", "--type", "fix"], cwd=repo)
    target = Path(created.stdout.strip().splitlines()[-1].strip())

    # cwd is the primary checkout, which `always` reserves for integration ...
    assert "deny" in _guard(repo, {"file_path": str(repo / "README.md")})
    # ... but this write lands in the task worktree, which is where it belongs.
    assert "deny" not in _guard(repo, {"file_path": str(target / "README.md")})


def test_guard_allows_a_file_that_does_not_exist_yet(repo: Path) -> None:
    """Write creates its file; the guard must not deny merely for absence."""
    created = run(["create", "--task", "newfile", "--type", "fix"], cwd=repo)
    target = Path(created.stdout.strip().splitlines()[-1].strip())
    unborn = target / "docs" / "deeply" / "nested" / "new.md"
    assert "deny" not in _guard(repo, {"file_path": str(unborn)})


def test_guard_ignores_targets_outside_any_repository(
    tmp_path: Path, repo: Path
) -> None:
    """One repository's policy must not govern writes to unrelated files."""
    outside = tmp_path / "elsewhere" / "notes.md"
    outside.parent.mkdir(parents=True)
    outside.write_text("x\n", encoding="utf-8")
    assert "deny" not in _guard(repo, {"file_path": str(outside)})


def test_guard_still_denies_the_primary_when_no_path_is_given(repo: Path) -> None:
    """Unknown tool shape falls back to cwd: as strict as before, not looser."""
    assert "deny" in _guard(repo, {})


def test_guard_denies_another_repos_protected_primary(tmp_path: Path, repo: Path) -> None:
    """The direction that fails OPEN if the guard keys on cwd.

    A session sitting in repo A's linked worktree is, by cwd, in a perfectly
    legal place — so a cwd-keyed guard permits everything it does, including a
    write into repo B's `always`-policy primary checkout. That is precisely the
    collision the policy exists to prevent, and it is invisible from A.

    Keying on the target inverts it: the write is judged by B's policy because
    the write lands in B.
    """
    other = tmp_path / "other-repo"
    other.mkdir()
    git(other, "init", "-b", "main")
    git(other, "config", "user.name", "Test User")
    git(other, "config", "user.email", "test@example.invalid")
    (other / ".git-workflow.yml").write_text(
        "mode: lite\nworktree_policy: always\n", encoding="utf-8",
    )
    (other / "README.md").write_text("# Other\n", encoding="utf-8")
    git(other, "add", ".git-workflow.yml", "README.md")
    git(other, "commit", "-m", "test: initialize the other repository")

    created = run(["create", "--task", "elsewhere", "--type", "fix"], cwd=repo)
    a_worktree = Path(created.stdout.strip().splitlines()[-1].strip())

    # cwd is a legal place to be working: repo A's own task worktree.
    assert "deny" not in _guard(a_worktree, {"file_path": str(a_worktree / "README.md")})
    # The same session writing into repo B's reserved primary must still be denied.
    assert "deny" in _guard(a_worktree, {"file_path": str(other / "README.md")})


def test_guard_permits_another_repo_that_does_not_ask_for_isolation(
    tmp_path: Path, repo: Path
) -> None:
    """Only the target repository's own policy decides — never the session's."""
    other = tmp_path / "relaxed-repo"
    other.mkdir()
    git(other, "init", "-b", "main")
    git(other, "config", "user.name", "Test User")
    git(other, "config", "user.email", "test@example.invalid")
    (other / ".git-workflow.yml").write_text(
        "mode: lite\nworktree_policy: concurrent\n", encoding="utf-8",
    )
    (other / "README.md").write_text("# Relaxed\n", encoding="utf-8")
    git(other, "add", ".git-workflow.yml", "README.md")
    git(other, "commit", "-m", "test: initialize the relaxed repository")

    # cwd is repo A's `always` primary, where A denies native edits ...
    assert "deny" in _guard(repo, {"file_path": str(repo / "README.md")})
    # ... but A's policy must not reach into a repo that never asked for it.
    assert "deny" not in _guard(repo, {"file_path": str(other / "README.md")})


# --- worktree_seed ------------------------------------------------------------
# Untracked-but-required trees do not follow `git worktree add`. Where the suite
# SKIPS on their absence rather than failing, the worktree reports green having
# never run that layer -- a false gate, which is worse than a red one.


def _with_seed(repo: Path, seed_block: str) -> None:
    (repo / ".git-workflow.yml").write_text(
        f"mode: lite\nworktree_policy: always\n{seed_block}",
        encoding="utf-8",
    )


def _fixture_tree(repo: Path) -> None:
    """An untracked fixture tree, as a test corpus kept out of history."""
    tree = repo / "test_case" / "local"
    tree.mkdir(parents=True)
    (tree / "data.txt").write_text("fixture\n", encoding="utf-8")


def test_seed_copies_the_declared_tree_into_a_new_worktree(repo: Path) -> None:
    _with_seed(repo, "worktree_seed:\n  - test_case/local\n")
    _fixture_tree(repo)

    result = run(["create", "--task", "seeded", "--type", "test"], cwd=repo)
    assert result.returncode == 0, result.stderr
    target = Path(result.stdout.strip().splitlines()[-1].strip())

    assert (target / "test_case" / "local" / "data.txt").read_text() == "fixture\n"
    assert "seeded test_case/local" in result.stdout


def test_seed_is_a_copy_not_a_link(repo: Path) -> None:
    """The whole point: a seed is usually a directory some tool WRITES into.

    A symlink would point two checkouts at one directory -- the shared-state
    corruption worktrees exist to prevent. Writing in the worktree must not be
    visible in the primary.
    """
    _with_seed(repo, "worktree_seed:\n  - test_case/local\n")
    _fixture_tree(repo)

    result = run(["create", "--task", "copied", "--type", "test"], cwd=repo)
    target = Path(result.stdout.strip().splitlines()[-1].strip())

    seeded = target / "test_case" / "local"
    assert not seeded.is_symlink()
    (seeded / "data.txt").write_text("mutated by the worktree\n", encoding="utf-8")
    assert (repo / "test_case" / "local" / "data.txt").read_text() == "fixture\n"


def test_seed_accepts_an_inline_flow_list(repo: Path) -> None:
    _with_seed(repo, "worktree_seed: [test_case/local, other]\n")
    _fixture_tree(repo)
    (repo / "other").mkdir()
    (repo / "other" / "f.txt").write_text("x\n", encoding="utf-8")

    result = run(["create", "--task", "inline", "--type", "test"], cwd=repo)
    target = Path(result.stdout.strip().splitlines()[-1].strip())

    assert (target / "test_case" / "local" / "data.txt").exists()
    assert (target / "other" / "f.txt").exists()


def test_a_missing_seed_is_reported_but_not_fatal(repo: Path) -> None:
    """Half a seeded worktree beats none; silence would be the real defect."""
    _with_seed(repo, "worktree_seed:\n  - test_case/local\n  - absent/tree\n")
    _fixture_tree(repo)

    result = run(["create", "--task", "partial", "--type", "test"], cwd=repo)
    assert result.returncode == 0, result.stderr
    target = Path(result.stdout.strip().splitlines()[-1].strip())

    assert (target / "test_case" / "local" / "data.txt").exists()
    assert "skipped absent/tree" in result.stdout


@pytest.mark.parametrize("bad", ["/etc/passwd", "../outside", "a/../../b"])
def test_seed_rejects_paths_that_escape_the_repository(repo: Path, bad: str) -> None:
    _with_seed(repo, f"worktree_seed:\n  - {bad}\n")
    result = run(["create", "--task", "escape", "--type", "test"], cwd=repo)
    assert result.returncode != 0
    assert "repo-relative" in result.stderr


def test_dry_run_announces_seeds_without_copying(repo: Path) -> None:
    _with_seed(repo, "worktree_seed:\n  - test_case/local\n")
    _fixture_tree(repo)

    result = run(
        ["create", "--task", "announced", "--type", "test", "--dry-run"],
        cwd=repo,
    )
    assert result.returncode == 0
    assert "would seed test_case/local" in result.stdout
    target = Path(result.stdout.strip().splitlines()[-1].strip())
    assert not target.exists()


def test_no_seed_key_leaves_creation_unchanged(repo: Path) -> None:
    """Back-compat: the key is optional and absent means absent."""
    _fixture_tree(repo)
    result = run(["create", "--task", "plain", "--type", "test"], cwd=repo)
    assert result.returncode == 0, result.stderr
    target = Path(result.stdout.strip().splitlines()[-1].strip())
    assert not (target / "test_case").exists()
    # Match the message, not the bare word -- a task slug can contain "seeded".
    assert not any(
        line.startswith(("seeded ", "worktree_seed:"))
        for line in result.stdout.splitlines()
    )


# --- worktree_link ------------------------------------------------------------
# The inverse case: untracked configuration a tool READS. Its absence in a
# worktree silently shrinks what a session there can do -- project skills and
# personas drop out of the catalog and nothing reports it -- and copying it
# forks a directory whose value is that there is one of it.


def _with_link(repo: Path, link_block: str) -> None:
    (repo / ".git-workflow.yml").write_text(
        f"mode: lite\nworktree_policy: always\n{link_block}",
        encoding="utf-8",
    )


def _config_tree(repo: Path) -> None:
    """An untracked configuration tree, as per-user agent config is."""
    tree = repo / ".agentcfg" / "skills"
    tree.mkdir(parents=True)
    (tree / "skill.md").write_text("original\n", encoding="utf-8")


def test_link_shares_the_declared_tree_with_the_primary(repo: Path) -> None:
    """A link, not a copy: one definition, edited once, seen everywhere.

    Asserted by behavior rather than ``islink`` -- the Windows fallback is a
    directory junction, which ``os.path.islink`` reports as False while sharing
    the same directory.
    """
    _with_link(repo, "worktree_link:\n  - .agentcfg\n")
    _config_tree(repo)

    result = run(["create", "--task", "linked", "--type", "test"], cwd=repo)
    assert result.returncode == 0, result.stderr
    target = Path(result.stdout.strip().splitlines()[-1].strip())

    shared = target / ".agentcfg" / "skills" / "skill.md"
    assert shared.read_text() == "original\n"
    assert "linked .agentcfg" in result.stdout

    (repo / ".agentcfg" / "skills" / "skill.md").write_text("edited\n", encoding="utf-8")
    assert shared.read_text() == "edited\n"


def test_link_accepts_an_inline_flow_list(repo: Path) -> None:
    _with_link(repo, "worktree_link: [.agentcfg, .editorcfg]\n")
    _config_tree(repo)
    (repo / ".editorcfg").mkdir()
    (repo / ".editorcfg" / "settings.json").write_text("{}\n", encoding="utf-8")

    result = run(["create", "--task", "inline-links", "--type", "test"], cwd=repo)
    target = Path(result.stdout.strip().splitlines()[-1].strip())

    assert (target / ".agentcfg" / "skills" / "skill.md").exists()
    assert (target / ".editorcfg" / "settings.json").exists()


def test_a_missing_link_is_reported_but_not_fatal(repo: Path) -> None:
    _with_link(repo, "worktree_link:\n  - .agentcfg\n  - .absent\n")
    _config_tree(repo)

    result = run(["create", "--task", "partial-links", "--type", "test"], cwd=repo)
    assert result.returncode == 0, result.stderr
    target = Path(result.stdout.strip().splitlines()[-1].strip())

    assert (target / ".agentcfg" / "skills" / "skill.md").exists()
    assert "skipped .absent" in result.stdout


@pytest.mark.parametrize("bad", ["/etc/passwd", "../outside", "a/../../b"])
def test_link_rejects_paths_that_escape_the_repository(repo: Path, bad: str) -> None:
    _with_link(repo, f"worktree_link:\n  - {bad}\n")
    result = run(["create", "--task", "escape-link", "--type", "test"], cwd=repo)
    assert result.returncode != 0
    assert "repo-relative" in result.stderr


def test_dry_run_announces_links_without_creating(repo: Path) -> None:
    _with_link(repo, "worktree_link:\n  - .agentcfg\n")
    _config_tree(repo)

    result = run(
        ["create", "--task", "announced-link", "--type", "test", "--dry-run"],
        cwd=repo,
    )
    assert result.returncode == 0
    assert "would link .agentcfg" in result.stdout
    target = Path(result.stdout.strip().splitlines()[-1].strip())
    assert not target.exists()


def _ignore(repo: Path, pattern: str) -> None:
    (repo / ".gitignore").write_text(f"{pattern}\n", encoding="utf-8")
    git(repo, "add", ".gitignore")
    git(repo, "commit", "-m", "chore: ignore local config")


def test_a_trailing_slash_ignore_pattern_is_reported(repo: Path) -> None:
    """The trap: `.agentcfg/` ignores the primary's DIRECTORY and not the link.

    Git reads a symlink as a file, so the pattern silently stops matching and
    the link shows as untracked in every `git status` -- one `git add -A` from
    committing an absolute path meaningless on any other machine.
    """
    _with_link(repo, "worktree_link:\n  - .agentcfg\n")
    _config_tree(repo)
    _ignore(repo, ".agentcfg/")

    result = run(["create", "--task", "slash-ignored", "--type", "test"], cwd=repo)
    assert result.returncode == 0, result.stderr
    assert "NOT gitignored" in result.stdout
    assert "drop the trailing slash" in result.stdout


def test_a_slashless_ignore_pattern_is_silent(repo: Path) -> None:
    _with_link(repo, "worktree_link:\n  - .agentcfg\n")
    _config_tree(repo)
    _ignore(repo, ".agentcfg")

    result = run(["create", "--task", "properly-ignored", "--type", "test"], cwd=repo)
    assert result.returncode == 0, result.stderr
    assert "NOT gitignored" not in result.stdout
    target = Path(result.stdout.strip().splitlines()[-1].strip())
    status = git(target, "status", "--porcelain").stdout
    assert ".agentcfg" not in status


def test_no_link_key_leaves_creation_unchanged(repo: Path) -> None:
    """Back-compat: the key is optional and absent means absent."""
    _config_tree(repo)
    result = run(["create", "--task", "plain-link", "--type", "test"], cwd=repo)
    assert result.returncode == 0, result.stderr
    target = Path(result.stdout.strip().splitlines()[-1].strip())
    assert not (target / ".agentcfg").exists()


# --- sync ---------------------------------------------------------------------
# The repair path for worktrees that predate a list -- or the launcher itself.


def test_sync_applies_both_lists_to_an_existing_worktree(repo: Path) -> None:
    result = run(["create", "--task", "later", "--type", "test"], cwd=repo)
    target = Path(result.stdout.strip().splitlines()[-1].strip())
    assert not (target / ".agentcfg").exists()

    # Both lists arrive after the worktree already exists.
    (repo / ".git-workflow.yml").write_text(
        "mode: lite\nworktree_policy: always\n"
        "worktree_seed:\n  - test_case/local\n"
        "worktree_link:\n  - .agentcfg\n",
        encoding="utf-8",
    )
    _fixture_tree(repo)
    _config_tree(repo)

    synced = run(["sync"], cwd=target)
    assert synced.returncode == 0, synced.stderr
    assert (target / "test_case" / "local" / "data.txt").exists()
    assert (target / ".agentcfg" / "skills" / "skill.md").exists()

    again = run(["sync"], cwd=target)
    assert "already in sync" in again.stdout


def test_sync_refuses_the_primary_checkout(repo: Path) -> None:
    """Linking the primary to itself is the one call that cannot mean anything."""
    _with_link(repo, "worktree_link:\n  - .agentcfg\n")
    _config_tree(repo)

    result = run(["sync"], cwd=repo)
    assert result.returncode == 2
    assert "primary checkout" in result.stderr
    assert not (repo / ".agentcfg" / ".agentcfg").exists()


# ---------------------------------------------------------------------------
# Branch pinning: a persistent session worktree holds ONE branch for the life
# of its task. Under `advisory` this is the only thing standing behind
# occupancy, which is derived from the checked-out branch rather than a claim.
# ---------------------------------------------------------------------------


def _pinning(cwd: Path, command: str, *, tool: str = "Bash"):
    """Run topology-guard-hook over one command; return the decision or None."""
    payload = json.dumps({"tool_name": tool, "tool_input": {"command": command}})
    result = run(["topology-guard-hook"], cwd=cwd, input_text=payload)
    assert result.returncode == 0, result.stderr
    if not result.stdout.strip():
        return None
    return json.loads(result.stdout)["hookSpecificOutput"]


def _occupied_session(repo: Path) -> Path:
    """An advisory session worktree sitting on its task branch."""
    configure_advisory_tasks(repo)
    started = run(
        [
            "task-start",
            "--session",
            "session-one",
            "--task",
            "pinned",
            "--type",
            "feat",
            "--base",
            "main",
            "--",
            sys.executable,
            "-c",
            "pass",
        ],
        cwd=repo,
    )
    assert started.returncode == 0, started.stderr
    return Path(json.loads(started.stdout)["worktree"])


@pytest.mark.parametrize(
    "command",
    [
        "git switch main",
        "git switch -c feat/other",
        "git checkout main",
        "git checkout -b feat/other",
        "git branch -D feat/pinned",
        "git worktree add ../elsewhere main",
    ],
)
def test_branch_pinning_denies_topology_in_an_advisory_session(
    repo: Path, command: str
) -> None:
    """Advisory sessions refuse every verb that can move HEAD off the branch."""
    target = _occupied_session(repo)
    decision = _pinning(target, command)
    assert decision is not None, f"{command!r} was allowed"
    assert decision["permissionDecision"] == "deny"


@pytest.mark.parametrize(
    "command",
    [
        "git merge main",
        "git rebase main",
        "git commit -m feat-work",
        "git restore config.yml",
        "git status --short",
        "git log --oneline -5",
        "git fetch origin",
    ],
)
def test_branch_pinning_leaves_the_working_verbs_alone(
    repo: Path, command: str
) -> None:
    """Pinning is about which branch is checked out, not about doing the work.

    `branching.md` treats rebasing an unpushed single-owner branch onto the
    trunk as standard synchronization, so an advisory session must be able to
    resync in place; it has no scope lease and no frozen SHA to protect.
    """
    target = _occupied_session(repo)
    assert _pinning(target, command) is None, f"{command!r} was denied"


def test_branch_pinning_never_touches_the_primary_checkout(repo: Path) -> None:
    """Landing happens in the primary; guarding it would block the merge."""
    _occupied_session(repo)
    for command in ("git switch main", "git merge feat/pinned", "git branch -d x"):
        assert _pinning(repo, command) is None, f"{command!r} was denied in primary"


def test_branch_pinning_is_off_under_concurrent_policy(repo: Path) -> None:
    """A repo that never asked for isolation keeps ordinary Git in a worktree.

    Regression guard: `trunk` and `branch` both resolve `worktree_policy:
    concurrent`, and their worktrees are ad-hoc isolation rather than a claimed
    session with occupancy to protect.
    """
    (repo / ".git-workflow.yml").write_text(
        "mode: trunk\ntrunk: main\n", encoding="utf-8"
    )
    git(repo, "add", ".git-workflow.yml")
    git(repo, "commit", "-m", "test: drop to the trunk rung")
    created = run(["create", "--task", "ad-hoc", "--type", "feat"], cwd=repo)
    assert created.returncode == 0, created.stderr
    target = Path(created.stdout.strip())
    assert _pinning(target, "git switch -c feat/other") is None


def test_branch_pinning_denial_names_the_branch_and_the_way_out(
    repo: Path,
) -> None:
    """The message must say what holds the session and how to release it."""
    target = _occupied_session(repo)
    decision = _pinning(target, "git switch main")
    reason = decision["permissionDecisionReason"]
    assert "feat/pinned" in reason
    assert "task-land" in reason
    assert str(repo) in reason
    assert "git restore" in reason


def test_branch_pinning_tells_a_parked_session_to_allocate_instead(
    repo: Path,
) -> None:
    """A detached session holds no task, so naming one would misread the state."""
    configure_advisory_tasks(repo)
    created = run(
        ["session-create", "--session", "session-one", "--base", "main"], cwd=repo
    )
    assert created.returncode == 0, created.stderr
    target = Path(created.stdout.strip())
    decision = _pinning(target, "git switch -c feat/sneak")
    reason = decision["permissionDecisionReason"]
    assert "detached HEAD" in reason
    assert "task-start" in reason
    assert "task-land" not in reason


def test_branch_pinning_allows_an_explicit_foreign_repository(
    repo: Path, tmp_path: Path
) -> None:
    """The 2026-08-20 carve-out survives: another repo named is not this one."""
    target = _occupied_session(repo)
    foreign = tmp_path / "foreign"
    foreign.mkdir()
    git(foreign, "init", "-b", "main")
    git(foreign, "config", "user.name", "Test User")
    git(foreign, "config", "user.email", "test@example.invalid")
    (foreign / "README.md").write_text("# Foreign\n", encoding="utf-8")
    git(foreign, "add", "README.md")
    git(foreign, "commit", "-m", "test: initialize foreign repository")
    allowed = 'git -C "{}" switch -c feat/there'.format(foreign)
    assert _pinning(target, allowed) is None
    # ...but -C pointing back at our own repository is not an escape hatch.
    refused = 'git -C "{}" switch -c feat/here'.format(repo)
    assert _pinning(target, refused) is not None


def test_branch_pinning_is_tool_agnostic(repo: Path) -> None:
    """PowerShell is the primary shell on this machine."""
    target = _occupied_session(repo)
    assert _pinning(target, "git switch main", tool="PowerShell") is not None


def test_occupancy_survives_a_claim_that_was_never_written(repo: Path) -> None:
    """The real flow: cd into the session worktree and start an agent there.

    Nothing writes a claim file on that path, and the 12-hour TTL expires one
    that was written. Occupancy has to hold anyway, because the branch is what
    carries it -- `advisory_session_records` reports OCCUPIED on `claim or
    branch`, so a deleted claim leaves the session just as taken.
    """
    target = _occupied_session(repo)
    claim_file = repo / ".git" / "worktrees" / "session-one" / "session-claim"
    assert claim_file.is_file()
    claim_file.unlink()

    status = json.loads(run(["task-status"], cwd=repo).stdout)
    session = next(s for s in status["sessions"] if s["session"] == "session-one")
    assert session["state"] == "OCCUPIED"
    assert session["available"] is False
    assert session["branch"] == "feat/pinned"

    refused = run(
        [
            "task-start",
            "--session",
            "session-one",
            "--task",
            "intruder",
            "--type",
            "fix",
            "--base",
            "main",
            "--",
            sys.executable,
            "-c",
            "pass",
        ],
        cwd=repo,
    )
    assert refused.returncode == 2
    assert "unavailable (OCCUPIED)" in refused.stderr
    # Pinning still holds with no claim file to read.
    assert _pinning(target, "git switch main") is not None


def test_occupancy_ends_only_when_the_task_lands(repo: Path) -> None:
    """Occupied until finished, then parked and reallocatable -- not before."""
    target = _occupied_session(repo)
    (target / "work.txt").write_text("done\n", encoding="utf-8")
    git(target, "add", "work.txt")
    git(target, "commit", "-m", "feat: finish the pinned task")

    # Committed but unlanded is still occupied, and still pinned.
    status = json.loads(run(["task-status"], cwd=repo).stdout)
    assert status["sessions"][0]["state"] == "OCCUPIED"
    assert _pinning(target, "git switch main") is not None

    done = run(["task-done", "--validation", "focused tests passed"], cwd=target)
    assert done.returncode == 0, done.stderr
    landed = run(["task-land", "pinned"], cwd=repo)
    assert landed.returncode == 0, landed.stderr

    status = json.loads(run(["task-status"], cwd=repo).stdout)
    session = next(s for s in status["sessions"] if s["session"] == "session-one")
    assert session["state"] == "EMPTY"
    assert session["available"] is True
    assert git(target, "branch", "--show-current").stdout.strip() == ""
    # A parked session is free capacity: pinning now points at task-start.
    reason = _pinning(target, "git switch -c feat/next")["permissionDecisionReason"]
    assert "task-start" in reason


def test_advisory_banner_names_the_session_at_prompt_time(repo: Path) -> None:
    """`cd` re-entry has no launcher output, so the prompt banner is the only
    thing that says where you landed. It was atomic-only and went silent in
    exactly the mode with no other identity signal.
    """
    target = _occupied_session(repo)
    banner = run(["lane-banner-hook", "--current"], cwd=target, input_text="{}")
    assert banner.returncode == 0, banner.stderr
    assert "TASK SESSION: session-one" in banner.stdout
    assert "pinned" in banner.stdout
    assert "feat/pinned" in banner.stdout
    assert "OCCUPIED" in banner.stdout


def test_advisory_banner_calls_a_parked_session_free(repo: Path) -> None:
    """A detached session is capacity, not a task; "holds its branch" misreads."""
    configure_advisory_tasks(repo)
    created = run(
        ["session-create", "--session", "session-one", "--base", "main"], cwd=repo
    )
    assert created.returncode == 0, created.stderr
    target = Path(created.stdout.strip())
    banner = run(["lane-banner-hook", "--current"], cwd=target, input_text="{}")
    assert "FREE TASK SESSION: session-one" in banner.stdout
    assert "task-start" in banner.stdout
    assert "task-land" not in banner.stdout


def test_advisory_banner_marks_the_primary_as_integration_only(repo: Path) -> None:
    """Under `always` the primary is not a place to start modifying work."""
    _occupied_session(repo)
    banner = run(["lane-banner-hook", "--current"], cwd=repo, input_text="{}")
    assert "INTEGRATION CHECKOUT: primary" in banner.stdout


def test_no_prompt_banner_where_isolation_was_never_asked_for(repo: Path) -> None:
    """`concurrent` repos get the worktree roster only, never a session line."""
    (repo / ".git-workflow.yml").write_text(
        "mode: trunk\ntrunk: main\n", encoding="utf-8"
    )
    git(repo, "add", ".git-workflow.yml")
    git(repo, "commit", "-m", "test: drop to the trunk rung")
    banner = run(["lane-banner-hook", "--current"], cwd=repo, input_text="{}")
    assert banner.returncode == 0, banner.stderr
    assert banner.stdout.strip() == ""


# ---------------------------------------------------------------------------
# Runtime neutrality: both guards are registered on Claude Code, Codex, and
# Copilot CLI, which spell their write tools differently and read the decision
# from different places. A table or payload pinned to one runtime's spelling
# makes the guard fail OPEN on the others.
# ---------------------------------------------------------------------------

RUNTIME_WRITE_TOOLS = [
    "Edit",                # Claude Code
    "Write",
    "MultiEdit",
    "NotebookEdit",
    "ApplyPatch",
    "apply_patch",         # Codex
    "create",              # Copilot CLI (documented lowercase)
    "edit",
    "str_replace_editor",
    "WRITE",               # case variant — the match must not be spelling-pinned
    "Str_Replace_Editor",
]


def _assert_both_decision_shapes(decision: dict) -> None:
    """Claude reads the nested block; Copilot reads the top level."""
    nested = decision["hookSpecificOutput"]
    assert nested["hookEventName"] == "PreToolUse"
    assert nested["permissionDecision"] == "deny"
    assert decision["permissionDecision"] == "deny"
    assert decision["permissionDecisionReason"] == nested["permissionDecisionReason"]


def test_guard_hook_denies_every_runtime_write_tool_spelling(repo: Path) -> None:
    """One `always`-policy primary checkout, every spelling — all denied.

    The names loop inside a single test body rather than through
    `parametrize`, which would rebuild the fixture repository per name.
    """
    for tool_name in RUNTIME_WRITE_TOOLS:
        payload = json.dumps(
            {"tool_name": tool_name, "tool_input": {"file_path": "README.md"}}
        )
        result = run(["guard-hook"], cwd=repo, input_text=payload)
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip(), f"{tool_name} was not recognized as a write tool"
        _assert_both_decision_shapes(json.loads(result.stdout))


def test_guard_hook_ignores_a_shell_tool(repo: Path) -> None:
    """The write guard sees native writes only; shell is the detector's job."""
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "true"}})
    result = run(["guard-hook"], cwd=repo, input_text=payload)
    assert (result.returncode, result.stdout.strip()) == (0, "")


def test_guard_hook_reads_an_undocumented_pathlike_argument_key(repo: Path) -> None:
    """Copilot does not publish the argument keys of `create` / `edit`.

    A key that merely reads like a path is therefore still resolved as the
    write target — and the target, not the session cwd, is what the guard
    judges: the same envelope is denied against the primary and allowed
    against the task worktree it created.
    """
    created = run(["create", "--task", "copilot-key", "--type", "fix"], cwd=repo)
    target = Path(created.stdout.strip().splitlines()[-1].strip())

    def guard(path: Path) -> str:
        payload = json.dumps(
            {"tool_name": "create", "tool_input": {"target_file": str(path)}}
        )
        return run(["guard-hook"], cwd=repo, input_text=payload).stdout

    assert "deny" in guard(repo / "README.md")
    assert "deny" not in guard(target / "README.md")


def test_guard_hook_never_mistakes_file_content_for_a_path(repo: Path) -> None:
    """A multi-line body is not a candidate target, so the checkout-policy
    check still runs on the session itself rather than being skipped."""
    payload = json.dumps(
        {
            "tool_name": "create",
            "tool_input": {"content": "# heading\nbody text\n"},
        }
    )
    result = run(["guard-hook"], cwd=repo, input_text=payload)
    assert result.returncode == 0, result.stderr
    _assert_both_decision_shapes(json.loads(result.stdout))


@pytest.mark.parametrize("stdin", ["", "not json", "[]", '"a string"'])
def test_guard_hook_fails_open_on_unusable_input(repo: Path, stdin: str) -> None:
    result = run(["guard-hook"], cwd=repo, input_text=stdin)
    assert (result.returncode, result.stdout.strip()) == (0, "")


def test_topology_guard_emits_both_decision_shapes(repo: Path) -> None:
    session = _occupied_session(repo)
    payload = json.dumps(
        {"tool_name": "Bash", "tool_input": {"command": "git switch main"}}
    )
    result = run(["topology-guard-hook"], cwd=session, input_text=payload)
    assert result.returncode == 0, result.stderr
    _assert_both_decision_shapes(json.loads(result.stdout))
