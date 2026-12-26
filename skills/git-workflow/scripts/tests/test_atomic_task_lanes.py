"""Behavioral tests for the filesystem-backed atomic task-lane lifecycle."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest


SCRIPTS = Path(__file__).parents[1]
SCRIPT = SCRIPTS / "worktree-session.py"
sys.path.insert(0, str(SCRIPTS))
from task_lane_registry import Registry, RegistryError, write_json_atomic  # noqa: E402


def run(
    args: list[str],
    *,
    cwd: Path,
    input_text: str | None = None,
    claim: str | None = None,
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    if claim:
        env["GIT_TASK_CLAIM"] = claim
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--cwd", str(cwd), *args],
        cwd=cwd,
        env=env,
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


@pytest.fixture(autouse=True)
def isolate_git_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Git hooks export repository variables that must not leak into fixtures."""
    names = subprocess.check_output(["git", "rev-parse", "--local-env-vars"], text=True)
    for name in names.splitlines():
        monkeypatch.delenv(name, raising=False)


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-b", "main")
    git(root, "config", "user.name", "Test User")
    git(root, "config", "user.email", "test@example.invalid")
    (root / ".git-workflow.yml").write_text(
        "mode: lite\n"
        "trunk: main\n"
        "worktree_policy: always\n"
        "slot_registry: atomic\n"
        "integration_mode: hybrid\n"
        "session_slots: [session-one, session-two]\n",
        encoding="utf-8",
    )
    (root / "README.md").write_text("# Test\n", encoding="utf-8")
    git(root, "add", ".git-workflow.yml", "README.md")
    git(root, "commit", "-m", "test: initialize repository")
    return root


def start(repo: Path, task: str, branch_type: str = "feat") -> dict:
    result = run(
        [
            "task-start",
            "--task",
            task,
            "--type",
            branch_type,
            "--base",
            "main",
            "--",
            sys.executable,
            "-c",
            "pass",
        ],
        cwd=repo,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def scope(claim: dict, *paths: str) -> subprocess.CompletedProcess[str]:
    args = ["task-scope", "--claim", claim["claim_id"]]
    for path in paths:
        args.extend(["--path", path])
    return run(args, cwd=Path(claim["worktree"]))


def ready(claim: dict, *risk_flags: str) -> subprocess.CompletedProcess[str]:
    args = ["task-done", "--claim", claim["claim_id"], "--validation", "focused tests passed"]
    for flag in risk_flags:
        args.extend(["--risk", flag])
    return run(args, cwd=Path(claim["worktree"]))


def test_task_done_replaces_task_ready(repo: Path) -> None:
    canonical = run(["task-done", "--help"], cwd=repo)
    retired = run(["task-ready", "--help"], cwd=repo)

    assert canonical.returncode == 0, canonical.stderr
    assert retired.returncode == 2
    assert "invalid choice" in retired.stderr


def drop_trunk_key(repo: Path) -> None:
    """Remove `trunk:` so the origin/HEAD and no-trunk rungs can be reached."""
    config = repo / ".git-workflow.yml"
    config.write_text(
        "".join(
            line
            for line in config.read_text(encoding="utf-8").splitlines(keepends=True)
            if not line.startswith("trunk:")
        ),
        encoding="utf-8",
    )


def set_integration_mode(repo: Path, mode: str) -> None:
    """Rewrite the primary checkout's mode; task-done reads it from there."""
    config = repo / ".git-workflow.yml"
    config.write_text(
        config.read_text(encoding="utf-8").replace(
            "integration_mode: hybrid", f"integration_mode: {mode}"
        ),
        encoding="utf-8",
    )


def commit_change(claim: dict, filename: str = "change.txt") -> None:
    target = Path(claim["worktree"])
    (target / filename).write_text("change\n", encoding="utf-8")
    git(target, "add", filename)
    git(target, "commit", "-m", "feat: add change")


def test_state_is_saved_once_a_concurrent_reader_lets_go(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    state = tmp_path / "state.json"
    write_json_atomic(state, {"state": "old"})
    replace = os.replace
    refusals = iter([True, True])

    def busy_at_first(source: Path, target: Path) -> None:
        if next(refusals, False):
            raise PermissionError(5, "Access is denied")
        replace(source, target)

    monkeypatch.setattr(os, "replace", busy_at_first)
    write_json_atomic(state, {"state": "new"})
    assert json.loads(state.read_text(encoding="utf-8")) == {"state": "new"}

    def always_busy(source: Path, target: Path) -> None:
        raise PermissionError(5, "Access is denied")

    monkeypatch.setattr(os, "replace", always_busy)
    with pytest.raises(PermissionError):
        write_json_atomic(state, {"state": "lost"})
    assert [path.name for path in tmp_path.iterdir()] == ["state.json"]


def test_atomic_mkdir_allows_only_one_claimant(tmp_path: Path) -> None:
    registry = Registry(tmp_path / "registry")
    def claim(index: int) -> str:
        try:
            task = f"task-{index}"
            return str(
                registry.claim_first(
                    ["session-one"],
                    task=task,
                    branch=f"feat/{task}",
                    base="main",
                    base_sha="a" * 40,
                    worktrees={"session-one": str(tmp_path / "session-one")},
                )["claim_id"]
            )
        except RegistryError:
            return "REFUSED"

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(claim, range(2)))
    assert outcomes.count("REFUSED") == 1
    assert len([item for item in outcomes if item != "REFUSED"]) == 1


def test_concurrent_allocators_use_distinct_available_slots(tmp_path: Path) -> None:
    registry = Registry(tmp_path / "registry")
    slots = ["session-one", "session-two"]
    worktrees = {slot: str(tmp_path / slot) for slot in slots}

    def claim(index: int) -> str:
        task = f"parallel-{index}"
        payload = registry.claim_first(
            slots,
            task=task,
            branch=f"feat/{task}",
            base="main",
            base_sha="a" * 40,
            worktrees=worktrees,
        )
        return str(payload["slot"])

    with ThreadPoolExecutor(max_workers=2) as pool:
        allocated = list(pool.map(claim, range(2)))
    assert sorted(allocated) == slots


def test_claims_do_not_expire_or_release_on_age(tmp_path: Path) -> None:
    registry = Registry(tmp_path / "registry")
    registry.claim_first(
        ["session-one"],
        task="first-task",
        branch="feat/first-task",
        base="main",
        base_sha="a" * 40,
        worktrees={"session-one": str(tmp_path / "session-one")},
    )
    state = registry.state_path("session-one")
    os.utime(state, (1, 1))
    with pytest.raises(RegistryError, match="no EMPTY"):
        registry.claim_first(
            ["session-one"],
            task="second-task",
            branch="feat/second-task",
            base="main",
            base_sha="b" * 40,
            worktrees={"session-one": str(tmp_path / "session-one")},
        )


def test_stale_mutex_is_visible_and_requires_explicit_unlock(tmp_path: Path) -> None:
    registry = Registry(tmp_path / "registry")
    registry.ensure()
    lock = registry.root / ".allocation-lock"
    lock.mkdir()
    assert str(lock) in registry.snapshot()["locks"]
    assert registry.clear_stale_lock("allocation") == lock
    assert not lock.exists()


def test_duplicate_task_cannot_claim_a_second_slot(repo: Path) -> None:
    first = start(repo, "one-identity")
    duplicate = run(
        [
            "task-start",
            "--task",
            "one-identity",
            "--base",
            "main",
            "--",
            sys.executable,
            "-c",
            "pass",
        ],
        cwd=repo,
    )
    assert first["slot"] == "session-one"
    assert duplicate.returncode == 2
    assert "already has a live claim" in duplicate.stderr


def test_task_start_defaults_to_first_available_slot(repo: Path) -> None:
    first = start(repo, "first-task")
    second = start(repo, "second-task", "fix")
    assert first["slot"] == "session-one"
    assert second["slot"] == "session-two"
    assert Path(first["worktree"]).name == "session-one"
    assert git(Path(first["worktree"]), "branch", "--show-current").stdout.strip() == "feat/first-task"

    # --no-launch is advisory-only: under mode: lane the write guard honors only
    # the claim token task-start injects into the session it launches, so a
    # claim for the already-running process would leave an UNCLAIMED lane.
    direct = run(
        ["task-start", "--session", "session-one", "--task", "bypass", "--no-launch"],
        cwd=repo,
    )
    assert direct.returncode == 2
    assert "--no-launch cannot claim a lane for a running session" in direct.stderr


def test_task_start_can_allocate_a_specific_configured_slot(repo: Path) -> None:
    selected = run(
        [
            "task-start",
            "--task",
            "tracked-task",
            "--type",
            "feat",
            "--base",
            "main",
            "--session",
            "session-two",
            "--",
            sys.executable,
            "-c",
            "pass",
        ],
        cwd=repo,
    )

    assert selected.returncode == 0, selected.stderr
    payload = json.loads(selected.stdout)
    assert payload["mode"] == "lane"
    assert payload["backend"] == "atomic"
    assert payload["session"] == payload["slot"] == "session-two"


def test_task_start_refuses_an_unconfigured_specific_slot(repo: Path) -> None:
    refused = run(
        [
            "task-start",
            "--task",
            "unknown-slot-task",
            "--base",
            "main",
            "--session",
            "session-three",
            "--dry-run",
        ],
        cwd=repo,
    )

    assert refused.returncode == 2
    assert "not configured" in refused.stderr
    assert "session-one, session-two" in refused.stderr


def test_task_start_refuses_an_occupied_specific_slot(repo: Path) -> None:
    first = start(repo, "first-task")
    assert first["slot"] == "session-one"

    refused = run(
        [
            "task-start",
            "--task",
            "same-slot-task",
            "--base",
            "main",
            "--session",
            "session-one",
            "--",
            sys.executable,
            "-c",
            "pass",
        ],
        cwd=repo,
    )

    assert refused.returncode == 2
    assert "no EMPTY session slot is available" in refused.stderr


def test_task_start_default_head_is_resolved_in_primary_not_stale_slot(repo: Path) -> None:
    created = run(
        ["session-create", "--session", "session-one", "--base", "main"], cwd=repo
    )
    assert created.returncode == 0, created.stderr
    (repo / "new-base.txt").write_text("new base\n", encoding="utf-8")
    git(repo, "add", "new-base.txt")
    git(repo, "commit", "-m", "test: advance primary after slot creation")

    result = run(
        [
            "task-start",
            "--task",
            "current-base",
            "--",
            sys.executable,
            "-c",
            "pass",
        ],
        cwd=repo,
    )
    assert result.returncode == 0, result.stderr
    claim = json.loads(result.stdout)
    assert (Path(claim["worktree"]) / "new-base.txt").is_file()


def test_task_start_keeps_commits_made_on_an_unclaimed_detached_slot(repo: Path) -> None:
    created = run(["session-create", "--session", "session-one", "--base", "main"], cwd=repo)
    assert created.returncode == 0, created.stderr
    target = Path(created.stdout.strip())
    git(target, "commit", "--allow-empty", "-m", "feat: commit without a branch")
    sha = git(target, "rev-parse", "HEAD").stdout.strip()

    refused = run(["task-start", "--task", "two", "--", sys.executable, "-c", "pass"], cwd=repo)

    assert refused.returncode == 2, refused.stdout
    assert sha[:12] in refused.stderr
    assert git(target, "rev-parse", "HEAD").stdout.strip() == sha


def test_scope_overlap_is_refused_across_live_claims(repo: Path) -> None:
    first = start(repo, "first-task")
    second = start(repo, "second-task")
    assert scope(first, "src").returncode == 0
    refused = scope(second, "src/module.py")
    assert refused.returncode == 2
    assert "overlaps" in refused.stderr


def test_write_guard_requires_owner_state_and_declared_path(repo: Path) -> None:
    claim = start(repo, "guarded-task")
    target = Path(claim["worktree"])

    event = json.dumps(
        {"tool_name": "Write", "tool_input": {"file_path": str(target / "src" / "ok.py")}}
    )
    before_scope = run(["guard-hook"], cwd=target, input_text=event, claim=claim["claim_id"])
    assert "writes require OCCUPIED" in before_scope.stdout

    assert scope(claim, "src").returncode == 0
    allowed = run(["guard-hook"], cwd=target, input_text=event, claim=claim["claim_id"])
    assert allowed.stdout == ""

    outside = json.dumps(
        {"tool_name": "Write", "tool_input": {"file_path": str(target / "README.md")}}
    )
    refused = run(["guard-hook"], cwd=target, input_text=outside, claim=claim["claim_id"])
    assert "outside the declared task scope" in refused.stdout

    wrong_owner = run(["guard-hook"], cwd=target, input_text=event, claim="wrong-token")
    assert "does not own" in wrong_owner.stdout


def test_apply_patch_guard_validates_every_declared_path(repo: Path) -> None:
    claim = start(repo, "patch-guard")
    target = Path(claim["worktree"])
    assert scope(claim, "src").returncode == 0

    allowed_event = json.dumps(
        {
            "tool_name": "apply_patch",
            "tool_input": {
                "patch": "*** Begin Patch\n*** Update File: src/ok.py\n*** Add File: src/new.py\n*** End Patch"
            },
        }
    )
    allowed = run(
        ["guard-hook"], cwd=target, input_text=allowed_event, claim=claim["claim_id"]
    )
    assert allowed.stdout == ""

    refused_event = json.dumps(
        {
            "tool_name": "apply_patch",
            "tool_input": {
                "patch": "*** Begin Patch\n*** Update File: src/ok.py\n*** Add File: README.md\n*** End Patch"
            },
        }
    )
    refused = run(
        ["guard-hook"], cwd=target, input_text=refused_event, claim=claim["claim_id"]
    )
    assert "outside the declared task scope" in refused.stdout


def test_apply_patch_guard_checks_lane_when_outside_target_is_first(
    repo: Path,
) -> None:
    claim = start(repo, "ordered-patch-guard")
    target = Path(claim["worktree"])
    assert scope(claim, "src").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0

    outside = repo.parent / "outside.txt"
    event = json.dumps(
        {
            "tool_name": "apply_patch",
            "tool_input": {
                "patch": (
                    f"*** Begin Patch\n*** Add File: {outside}\n"
                    f"*** Update File: {target / 'src' / 'ok.py'}\n*** End Patch"
                )
            },
        }
    )
    refused = run(
        ["guard-hook"], cwd=target, input_text=event, claim=claim["claim_id"]
    )
    assert "writes require OCCUPIED" in refused.stdout


def test_ready_freezes_sha_revokes_writes_and_flags_auto_integration(repo: Path) -> None:
    claim = start(repo, "ready-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    result = ready(claim)
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["state"] == "READY"
    assert payload["ready_sha"] == git(Path(claim["worktree"]), "rev-parse", "HEAD").stdout.strip()
    assert payload["integration_disposition"] == "AUTO_TRIGGER_GIT_INTEGRATOR"

    event = json.dumps(
        {"tool_name": "Write", "tool_input": {"file_path": str(Path(claim["worktree"]) / "change.txt")}}
    )
    refused = run(["guard-hook"], cwd=Path(claim["worktree"]), input_text=event, claim=claim["claim_id"])
    assert "writes require OCCUPIED" in refused.stdout


def test_self_mode_disposes_an_unflagged_lane_to_the_lane_session(repo: Path) -> None:
    set_integration_mode(repo, "self")
    claim = start(repo, "self-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    result = ready(claim)
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["state"] == "READY"
    assert payload["integration_disposition"] == "SELF_INTEGRATE"


def test_self_mode_still_holds_a_flagged_lane_for_the_owner(repo: Path) -> None:
    set_integration_mode(repo, "self")
    claim = start(repo, "self-risky-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    result = ready(claim, "configuration")
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["risk_flags"] == ["configuration"]
    assert payload["integration_disposition"] == "AWAIT_HUMAN_APPROVAL"


def test_hybrid_mode_still_holds_a_flagged_lane_for_the_owner(repo: Path) -> None:
    claim = start(repo, "hybrid-risky-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    result = ready(claim, "release")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["integration_disposition"] == "AWAIT_HUMAN_APPROVAL"


def test_integration_mode_rejects_an_unknown_value(repo: Path) -> None:
    set_integration_mode(repo, "nobody")
    claim = start(repo, "bad-mode-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    result = ready(claim)
    assert result.returncode != 0
    assert "integration_mode must be approval | hybrid | self" in result.stderr


def test_topology_guard_blocks_branch_changes_in_task_session(repo: Path) -> None:
    claim = start(repo, "topology-task")
    assert scope(claim, "README.md").returncode == 0
    event = json.dumps(
        {"tool_name": "Bash", "tool_input": {"command": "git switch -c feat/parallel"}}
    )
    refused = run(
        ["topology-guard-hook"],
        cwd=Path(claim["worktree"]),
        input_text=event,
        claim=claim["claim_id"],
    )
    assert "may not change branches" in refused.stdout
    # A read-only command whose name begins with a guarded verb.
    assert topology(claim, "git merge-base --is-ancestor main HEAD").stdout == ""


def topology(claim: dict, command: str, *, tool: str = "Bash", token: str | None = None):
    return run(
        ["topology-guard-hook"],
        cwd=Path(claim["worktree"]),
        input_text=json.dumps({"tool_name": tool, "tool_input": {"command": command}}),
        claim=claim["claim_id"] if token is None else token,
    )


@pytest.fixture()
def foreign_repo(tmp_path: Path) -> Path:
    """An ordinary repository the guarded lane has no authority over."""
    root = tmp_path / "foreign"
    root.mkdir()
    git(root, "init", "-b", "main")
    git(root, "config", "user.name", "Test User")
    git(root, "config", "user.email", "test@example.invalid")
    (root / "README.md").write_text("# Foreign\n", encoding="utf-8")
    git(root, "add", "README.md")
    git(root, "commit", "-m", "test: initialize foreign repository")
    return root


def test_topology_guard_allows_explicit_other_repository(repo: Path, foreign_repo: Path) -> None:
    claim = start(repo, "cross-repo-task")
    assert scope(claim, "README.md").returncode == 0

    allowed = topology(claim, f'git -C "{foreign_repo}" merge feature')

    assert allowed.returncode == 0, allowed.stderr
    assert allowed.stdout.strip() == ""


def test_topology_guard_still_ignores_same_repo_dash_c(repo: Path) -> None:
    """`-C` must not become an evasion route inside the guarded repository."""
    claim = start(repo, "evasion-task")
    assert scope(claim, "README.md").returncode == 0

    refused = topology(claim, f'git -C "{repo}" switch -c feat/parallel')

    assert "may not change branches" in refused.stdout


def test_topology_guard_folds_cumulative_dash_c_back_into_the_lane(repo: Path) -> None:
    """`git -C a -C b` resolves b against a; the fold must land back home."""
    claim = start(repo, "cumulative-task")
    assert scope(claim, "README.md").returncode == 0
    worktree = Path(claim["worktree"])

    refused = topology(claim, f'git -C "{worktree.parent}" -C {worktree.name} reset --hard')

    assert "may not change branches" in refused.stdout


def test_topology_guard_denies_when_one_invocation_targets_the_lane(
    repo: Path, foreign_repo: Path
) -> None:
    """A foreign-targeted call does not license the same command's local one."""
    claim = start(repo, "chained-task")
    assert scope(claim, "README.md").returncode == 0

    refused = topology(claim, f'git -C "{foreign_repo}" merge main && git switch -c feat/x')

    assert "may not change branches" in refused.stdout


def test_topology_guard_fails_closed_on_unresolvable_target(repo: Path, tmp_path: Path) -> None:
    claim = start(repo, "unresolvable-task")
    assert scope(claim, "README.md").returncode == 0

    refused = topology(claim, f'git -C "{tmp_path / "nowhere"}" merge main')

    assert "may not change branches" in refused.stdout


def test_topology_guard_is_tool_agnostic(repo: Path) -> None:
    """Registration decides which tools reach the hook; the hook judges none."""
    claim = start(repo, "shell-tool-task")
    assert scope(claim, "README.md").returncode == 0

    refused = topology(claim, "git switch -c feat/parallel", tool="PowerShell")

    assert "may not change branches" in refused.stdout


def test_topology_guard_denial_names_the_remediation(repo: Path) -> None:
    claim = start(repo, "remediation-task")
    assert scope(claim, "README.md").returncode == 0

    refused = topology(claim, "git merge main")

    payload = json.loads(refused.stdout)
    reason = payload["hookSpecificOutput"]["permissionDecisionReason"]
    assert "explicitly authorized independent reviewer or human integration owner" in reason
    assert "host's routing policy" in reason
    assert "primary checkout" in reason
    assert str(repo) in reason
    assert "git -C" in reason


def test_topology_guard_allows_the_integration_claim_holder(repo: Path) -> None:
    """The integrator is the sanctioned actor, so its token lifts the guard.

    The claim records the lane's own id, so this exempts any session carrying
    that token -- the token is the authority, not the process holding it.
    """
    claim = start(repo, "integration-holder-task")
    assert scope(claim, "README.md").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0
    started = run(
        ["integration-start", "--claim", claim["claim_id"], "--target", "main"],
        cwd=repo,
    )
    assert started.returncode == 0, started.stderr

    allowed = topology(claim, "git merge main")

    assert allowed.returncode == 0, allowed.stderr
    assert allowed.stdout.strip() == ""


@pytest.mark.parametrize("policy", ["concurrent", "none"])
def test_primary_maintenance_banner_requires_always_policy(repo: Path, policy: str) -> None:
    config = repo / ".git-workflow.yml"
    config.write_text(
        config.read_text(encoding="utf-8").replace("worktree_policy: always", f"worktree_policy: {policy}")
        + "primary_maintenance_paths: [dev/]\n", encoding="utf-8",
    )
    assert "Direct maintenance" not in run(["lane-banner-hook", "--current"], cwd=repo).stdout


def test_primary_maintenance_respects_atomic_integration(repo: Path) -> None:
    with (repo / ".git-workflow.yml").open("a", encoding="utf-8") as stream:
        stream.write("primary_maintenance_paths: [dev/]\n")
    git(repo, "add", ".git-workflow.yml")
    git(repo, "commit", "-m", "configure maintenance")
    payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "dev/task.md"}})
    assert not run(["guard-hook"], cwd=repo, input_text=payload).stdout
    assert "Direct maintenance under dev/" in run(["lane-banner-hook", "--current"], cwd=repo).stdout
    registry = Registry(repo / ".git/agent-slots/v1")
    registry.ensure()
    registry.set_hold("maintenance-test", target_sha=git(repo, "rev-parse", "HEAD").stdout.strip(), reason="test hold")
    assert "deny" in run(["guard-hook"], cwd=repo, input_text=payload).stdout
    assert "Direct maintenance" not in run(["lane-banner-hook", "--current"], cwd=repo).stdout
    registry.integration_hold.unlink()
    claim = start(repo, "maintenance-integration")
    assert scope(claim, "README.md").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0
    assert run(["integration-start", "--claim", claim["claim_id"], "--target", "main"], cwd=repo).returncode == 0
    assert "deny" in run(["guard-hook"], cwd=repo, input_text=payload).stdout
    assert "Direct maintenance" not in run(["lane-banner-hook", "--current"], cwd=repo).stdout


def test_topology_guard_denies_a_foreign_token_holder(repo: Path) -> None:
    """Only the live integration claim exempts; any other token is refused."""
    claim = start(repo, "wrong-token-task")
    assert scope(claim, "README.md").returncode == 0

    refused = topology(claim, "git merge main", token="claim_not-the-integration-claim")

    assert "may not change branches" in refused.stdout


def test_lane_banner_identifies_current_claim_and_scope(repo: Path) -> None:
    claim = start(repo, "banner-task")
    assert scope(claim, "src", "tests").returncode == 0

    banner = run(
        ["lane-banner-hook", "--current"],
        cwd=Path(claim["worktree"]),
    )

    assert banner.returncode == 0, banner.stderr
    assert (
        "TASK LANE: session-one | banner-task | feat/banner-task | OCCUPIED"
        in banner.stdout
    )
    assert "scope: src, tests" in banner.stdout
    assert "If this prompt names a different task, stop" in banner.stdout
    assert claim["claim_id"] not in banner.stdout
    assert "Worktrees (" not in banner.stdout


def test_lane_banner_warns_on_unclaimed_atomic_worktree(repo: Path) -> None:
    created = run(
        ["session-create", "--session", "session-one", "--base", "main"],
        cwd=repo,
    )
    assert created.returncode == 0, created.stderr
    target = repo.parent / ".worktrees" / repo.name / "session-one"

    banner = run(["lane-banner-hook", "--current"], cwd=target)

    assert banner.returncode == 0, banner.stderr
    assert "UNCLAIMED TASK LANE: session-one | (detached)" in banner.stdout
    assert "Stop before modifying" in banner.stdout


def test_lane_banner_marks_primary_and_lists_roster_at_session_start(
    repo: Path,
) -> None:
    claim = start(repo, "roster-task")

    banner = run(["lane-banner-hook"], cwd=repo)

    assert banner.returncode == 0, banner.stderr
    assert "INTEGRATION CHECKOUT: primary | no active integration" in banner.stdout
    assert "Worktrees (2) - confirm you're in the right one:" in banner.stdout
    assert "session-one  [feat/roster-task] - roster task" in banner.stdout
    assert Path(claim["worktree"]).name == "session-one"


def test_successful_integration_cleans_branch_and_returns_slot_to_empty(repo: Path) -> None:
    claim = start(repo, "integrated-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0
    started = run(
        ["integration-start", "--claim", claim["claim_id"], "--target", "main"],
        cwd=repo,
    )
    assert started.returncode == 0, started.stderr
    git(repo, "merge", "--no-ff", claim["branch"], "-m", "merge integrated task")
    complete = run(
        ["integration-complete", "--claim", claim["claim_id"], "--target", "main"],
        cwd=repo,
    )
    assert complete.returncode == 0, complete.stderr
    assert json.loads(complete.stdout)["status"] == "EMPTY"
    assert git(Path(claim["worktree"]), "branch", "--show-current").stdout.strip() == ""
    assert git(repo, "branch", "--list", claim["branch"]).stdout.strip() == ""
    status = json.loads(run(["task-status"], cwd=repo).stdout)
    assert status["slots"] == []
    assert status["integration_claim"] is None


def test_release_after_a_refused_cleanup_frees_only_its_own_integration_lock(repo: Path) -> None:
    set_integration_mode(repo, "self")
    claims = [start(repo, task) for task in ("first", "second")]
    for claim in claims:
        filename = f"{claim['task']}.txt"
        assert scope(claim, filename).returncode == 0
        commit_change(claim, filename)
        assert ready(claim).returncode == 0
    leftover = Path(claims[0]["worktree"]) / "leftover.log"
    leftover.write_text("log\n", encoding="utf-8")
    refused = run(["task-land", "first"], cwd=repo)
    assert refused.returncode == 2 and "cleanup refused" in refused.stderr
    leftover.rename(repo.parent / "leftover.log")

    release = ["--action", "release", "--reason", "cleaned", "--target", "main"]
    # The second lane is already merged, so it can be released while the first holds the lock.
    git(repo, "merge", "--no-ff", "--no-edit", claims[1]["branch"])
    other = run(["task-recover", "second", *release], cwd=repo)
    assert other.returncode == 0, other.stderr
    status = json.loads(run(["task-status"], cwd=repo).stdout)
    assert status["integration_claim"]["claim_id"] == claims[0]["claim_id"]

    recovered = run(["task-recover", "first", *release], cwd=repo)
    assert recovered.returncode == 0, recovered.stderr
    status = json.loads(run(["task-status"], cwd=repo).stdout)
    assert status["integration_claim"] is None
    assert status["slots"] == []


def test_post_merge_hold_blocks_further_allocation_until_explicit_recovery(repo: Path) -> None:
    claim = start(repo, "failed-verify")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0
    assert run(
        ["integration-start", "--claim", claim["claim_id"], "--target", "main"],
        cwd=repo,
    ).returncode == 0
    git(repo, "merge", "--no-ff", claim["branch"], "-m", "merge before failed verification")
    held = run(
        [
            "integration-hold",
            "--claim",
            claim["claim_id"],
            "--target",
            "main",
            "--reason",
            "post-merge tests failed",
        ],
        cwd=repo,
    )
    assert held.returncode == 0, held.stderr
    blocked = run(
        [
            "task-start",
            "--task",
            "must-wait",
            "--base",
            "main",
            "--",
            sys.executable,
            "-c",
            "pass",
        ],
        cwd=repo,
    )
    assert blocked.returncode == 2
    assert "INTEGRATION_HOLD" in blocked.stderr

    recovered = run(
        ["integration-recover", "--acknowledge", "failure repaired and target reverified"],
        cwd=repo,
    )
    assert recovered.returncode == 0, recovered.stderr
    assert start(repo, "after-recovery")["slot"] == "session-two"


BASH_EVENT = json.dumps({"tool_name": "Bash", "tool_input": {"command": "sed -i s/a/b/ x"}})


def test_scope_backstop_reports_shell_writes_outside_scope(repo: Path) -> None:
    """The native guard cannot see shell writes; the backstop catches them after."""
    claim = start(repo, "bash-scope")
    target = Path(claim["worktree"])
    assert scope(claim, "src").returncode == 0

    (target / "README.md").write_text("# edited outside scope\n", encoding="utf-8")
    caught = run(["scope-backstop-hook"], cwd=target, input_text=BASH_EVENT)
    assert caught.returncode == 2
    assert "scope violation" in caught.stderr
    assert "README.md" in caught.stderr
    assert "Nothing was reverted" in caught.stderr


def test_scope_backstop_reports_committed_writes_outside_scope(repo: Path) -> None:
    """Committing an out-of-scope change must not clear the violation.

    The tree check alone cannot see this: once the change is committed
    ``git status`` is empty, so the violation would reach ``ready_sha``
    unreported. Measured on a real lane 2026-08-21 before the fix.
    """
    claim = start(repo, "committed-scope")
    target = Path(claim["worktree"])
    assert scope(claim, "src").returncode == 0

    (target / "README.md").write_text("# edited outside scope\n", encoding="utf-8")
    git(target, "commit", "-q", "-m", "docs: out of scope", "--", "README.md")
    assert git(target, "status", "--porcelain").stdout.strip() == ""

    caught = run(["scope-backstop-hook"], cwd=target, input_text=BASH_EVENT)
    assert caught.returncode == 2
    assert "README.md" in caught.stderr


def test_scope_backstop_stays_silent_inside_scope(repo: Path) -> None:
    claim = start(repo, "bash-in-scope")
    target = Path(claim["worktree"])
    assert scope(claim, "src").returncode == 0

    (target / "src").mkdir()
    (target / "src" / "module.py").write_text("value = 1\n", encoding="utf-8")
    quiet = run(["scope-backstop-hook"], cwd=target, input_text=BASH_EVENT)
    assert quiet.returncode == 0
    assert quiet.stderr == ""


def test_scope_accepts_a_trailing_glob_and_still_matches(repo: Path) -> None:
    """`dev/tasks/**` must cover `dev/tasks/<file>` -- it read as a literal segment.

    Measured on a live lane 2026-08-22: a lane scoped
    `dev/TODO.md, dev/milestones/r14/**, dev/tasks/**` raised a violation on
    every write to a file directly inside `dev/tasks/`, while the sibling
    literal `dev/TODO.md` matched normally. Scope matching is prefix-based, so
    the trailing glob is redundant; storing it verbatim made it match nothing.
    """
    claim = start(repo, "trailing-glob")
    target = Path(claim["worktree"])
    assert scope(claim, "src/**").returncode == 0

    (target / "src").mkdir()
    (target / "src" / "module.py").write_text("value = 1\n", encoding="utf-8")
    quiet = run(["scope-backstop-hook"], cwd=target, input_text=BASH_EVENT)
    assert quiet.returncode == 0, quiet.stderr
    assert quiet.stderr == ""


def test_scope_trailing_glob_does_not_widen_the_declaration(repo: Path) -> None:
    """Stripping the glob must not turn `src/**` into the whole repository."""
    claim = start(repo, "glob-not-wide")
    target = Path(claim["worktree"])
    assert scope(claim, "src/**").returncode == 0

    (target / "README.md").write_text("# outside\n", encoding="utf-8")
    caught = run(["scope-backstop-hook"], cwd=target, input_text=BASH_EVENT)
    assert caught.returncode == 2
    assert "README.md" in caught.stderr


def test_scope_refuses_a_bare_glob(repo: Path) -> None:
    """`**` alone is no scope at all; say so rather than store it."""
    claim = start(repo, "bare-glob")
    refused = scope(claim, "**")
    assert refused.returncode != 0
    assert "bare glob" in refused.stderr


def test_scope_refuses_a_wildcard_that_would_match_nothing(repo: Path) -> None:
    """A non-trailing or partial wildcard is stored literally, so refuse it."""
    claim = start(repo, "partial-glob")
    refused = scope(claim, "dev/tasks/*.md")
    assert refused.returncode != 0
    assert "PREFIX" in refused.stderr


def test_scope_overlap_sees_through_a_trailing_glob(repo: Path) -> None:
    """`src/**` and `src` are one territory; the registry must refuse the second."""
    first = start(repo, "glob-territory")
    assert scope(first, "src/**").returncode == 0
    second = start(repo, "plain-territory")
    refused = scope(second, "src")
    assert refused.returncode != 0


def test_scope_backstop_reports_each_path_once(repo: Path) -> None:
    """A violation persists in the tree; repeating it would bury the next one."""
    claim = start(repo, "bash-scope-once")
    target = Path(claim["worktree"])
    assert scope(claim, "src").returncode == 0

    (target / "README.md").write_text("# edited outside scope\n", encoding="utf-8")
    assert run(["scope-backstop-hook"], cwd=target, input_text=BASH_EVENT).returncode == 2

    repeated = run(["scope-backstop-hook"], cwd=target, input_text=BASH_EVENT)
    assert repeated.returncode == 0
    assert repeated.stderr == ""

    (target / "extra.txt").write_text("also outside\n", encoding="utf-8")
    fresh = run(["scope-backstop-hook"], cwd=target, input_text=BASH_EVENT)
    assert fresh.returncode == 2
    assert "extra.txt" in fresh.stderr
    assert "README.md" not in fresh.stderr


def test_scope_backstop_flags_any_change_before_task_scope(repo: Path) -> None:
    """A CLAIMED lane has declared nothing, so every change is out of scope."""
    claim = start(repo, "bash-unscoped")
    target = Path(claim["worktree"])

    (target / "README.md").write_text("# written before scoping\n", encoding="utf-8")
    caught = run(["scope-backstop-hook"], cwd=target, input_text=BASH_EVENT)
    assert caught.returncode == 2
    assert "task-scope has not run" in caught.stderr


def test_scope_backstop_skips_tools_the_pre_hook_already_vetted(repo: Path) -> None:
    """A native write cleared the PreToolUse guard, so re-reading the tree is cost."""
    claim = start(repo, "backstop-native")
    target = Path(claim["worktree"])
    assert scope(claim, "src").returncode == 0

    (target / "README.md").write_text("# outside\n", encoding="utf-8")
    event = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "README.md"}})
    ignored = run(["scope-backstop-hook"], cwd=target, input_text=event)
    assert ignored.returncode == 0
    assert ignored.stderr == ""


def test_scope_backstop_is_shell_agnostic(repo: Path) -> None:
    """It judges the worktree, so a second shell tool is not a standing bypass."""
    claim = start(repo, "backstop-pwsh")
    target = Path(claim["worktree"])
    assert scope(claim, "src").returncode == 0

    (target / "README.md").write_text("# outside\n", encoding="utf-8")
    event = json.dumps(
        {"tool_name": "PowerShell", "tool_input": {"command": "Set-Content README.md x"}}
    )
    caught = run(["scope-backstop-hook"], cwd=target, input_text=event)
    assert caught.returncode == 2
    assert "README.md" in caught.stderr
def test_notebook_edit_is_guarded_like_other_native_writes(repo: Path) -> None:
    """NotebookEdit is matched by the hook config, so it must be in the tool set."""
    claim = start(repo, "notebook-guard")
    target = Path(claim["worktree"])
    assert scope(claim, "src").returncode == 0

    inside = json.dumps(
        {"tool_name": "NotebookEdit", "tool_input": {"notebook_path": str(target / "src" / "ok.ipynb")}}
    )
    assert run(["guard-hook"], cwd=target, input_text=inside, claim=claim["claim_id"]).stdout == ""

    outside = json.dumps(
        {"tool_name": "NotebookEdit", "tool_input": {"notebook_path": str(target / "notes.ipynb")}}
    )
    refused = run(["guard-hook"], cwd=target, input_text=outside, claim=claim["claim_id"])
    assert "outside the declared task scope" in refused.stdout


def test_integration_start_resolves_a_lane_by_task_name(repo: Path) -> None:
    """The whole point of the selector: no token pasted from JSON.

    Falsified if the lane cannot be named by the task the operator typed at
    task-start, or if omitting --target stops resolving to the primary's
    branch.
    """
    claim = start(repo, "by-name-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0

    started = run(["integration-start", "by-name-task"], cwd=repo)

    assert started.returncode == 0, started.stderr
    payload = json.loads(started.stdout)
    assert payload["state"] == "INTEGRATING"
    assert payload["claim_id"] == claim["claim_id"]
    assert payload["integration_target"] == "main"


def test_integration_start_resolves_a_lane_by_branch_name(repo: Path) -> None:
    claim = start(repo, "by-branch-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0

    started = run(["integration-start", claim["branch"]], cwd=repo)

    assert started.returncode == 0, started.stderr
    assert json.loads(started.stdout)["claim_id"] == claim["claim_id"]


def test_integration_complete_defaults_its_target_to_the_primary_branch(repo: Path) -> None:
    claim = start(repo, "default-target-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0
    assert run(["integration-start", "default-target-task"], cwd=repo).returncode == 0
    git(repo, "merge", "--no-ff", claim["branch"], "-m", "merge default-target task")

    complete = run(["integration-complete", "default-target-task"], cwd=repo)

    assert complete.returncode == 0, complete.stderr
    assert json.loads(complete.stdout)["target"] == "main"


def test_selector_and_claim_together_are_refused(repo: Path) -> None:
    """Naming the lane twice is a caller bug, not a precedence question."""
    claim = start(repo, "both-forms-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0

    refused = run(
        ["integration-start", "both-forms-task", "--claim", claim["claim_id"]],
        cwd=repo,
    )

    assert refused.returncode != 0
    assert "not both" in refused.stderr


def test_unknown_selector_is_refused_with_a_listing_hint(repo: Path) -> None:
    refused = run(["integration-start", "no-such-task"], cwd=repo)

    assert refused.returncode != 0
    assert "no live task lane matches" in refused.stderr
    assert "task-status" in refused.stderr


def test_reopen_rotates_the_token_while_the_task_name_still_resolves(repo: Path) -> None:
    """The selector names a lane; it must not soften token fencing.

    `task-recover --action reopen` rotates the claim precisely so the previous
    session goes read-only. Falsified if the superseded token still resolves --
    that would mean the convenience key widened authority instead of only
    naming a lane.
    """
    claim = start(repo, "rotate-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0

    reopened = run(
        [
            "task-recover", "rotate-task",
            "--action", "reopen",
            "--reason", "resumed after review",
            "--", sys.executable, "-c", "pass",
        ],
        cwd=repo,
    )
    assert reopened.returncode == 0, reopened.stderr
    assert json.loads(reopened.stdout)["claim_id"] != claim["claim_id"]

    stale = run(["integration-start", "--claim", claim["claim_id"]], cwd=repo)
    assert stale.returncode != 0
    assert "claim token is unknown" in stale.stderr

    # The name still resolves -- it reaches the state check rather than dying
    # at resolution, which is how we know the lookup succeeded.
    by_name = run(["integration-start", "rotate-task"], cwd=repo)
    assert by_name.returncode != 0
    assert "task lane is OCCUPIED" in by_name.stderr


def test_slot_recover_keeps_its_session_command_with_a_claim(
    repo: Path, tmp_path: Path
) -> None:
    """Regression guard for the selector's first implementation.

    argparse's REMAINDER outranks an optional positional, so adding `selector`
    made `task-recover --claim <tok> -- <cmd>` parse <cmd> as the SELECTOR and
    leave the session command empty -- silently breaking an invocation that
    had worked. Falsified if the marker is never written.
    """
    claim = start(repo, "relaunch-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0
    marker = tmp_path / "relaunched-by-claim.txt"

    reopened = run(
        [
            "task-recover",
            "--claim", claim["claim_id"],
            "--action", "reopen",
            "--reason", "relaunch",
            "--", sys.executable, "-c",
            f"open(r'{marker.as_posix()}', 'w').write('ran')",
        ],
        cwd=repo,
    )

    assert reopened.returncode == 0, reopened.stderr
    assert marker.read_text(encoding="utf-8") == "ran"


def test_task_recover_accepts_a_selector_with_a_session_command(
    repo: Path, tmp_path: Path
) -> None:
    """The selector form must launch too, not merely parse."""
    claim = start(repo, "relaunch-by-name")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0
    marker = tmp_path / "relaunched-by-name.txt"

    reopened = run(
        [
            "task-recover", "relaunch-by-name",
            "--action", "reopen",
            "--reason", "relaunch",
            "--", sys.executable, "-c",
            f"open(r'{marker.as_posix()}', 'w').write('ran')",
        ],
        cwd=repo,
    )

    assert reopened.returncode == 0, reopened.stderr
    assert marker.read_text(encoding="utf-8") == "ran"


def test_task_start_declares_scope_and_lands_occupied(repo: Path) -> None:
    """Day one is one command: allocate, branch, scope, launch."""
    result = run(
        [
            "task-start", "--task", "scoped-start", "--type", "feat",
            "--base", "main",
            "--path", "src", "--path", "docs",
            "--resource", "test-db",
            "--", sys.executable, "-c", "pass",
        ],
        cwd=repo,
    )

    assert result.returncode == 0, result.stderr
    claim = json.loads(result.stdout)
    assert claim["status"] == "OCCUPIED"
    assert claim["expected_paths"] == ["docs", "src"]

    entry = json.loads(run(["task-status"], cwd=repo).stdout)["slots"][0]
    assert entry["state"] == "OCCUPIED"
    assert entry["expected_paths"] == ["docs", "src"]
    assert entry["runtime_resources"] == ["test-db"]


def test_task_start_without_paths_still_lands_claimed(repo: Path) -> None:
    """Omitting --path must leave the two-step flow exactly as it was."""
    claim = start(repo, "unscoped-start")

    assert claim["status"] == "CLAIMED"
    assert json.loads(run(["task-status"], cwd=repo).stdout)["slots"][0]["state"] == "CLAIMED"


def test_an_overlapping_path_at_task_start_burns_no_slot(repo: Path) -> None:
    """Falsifier for validating ahead of claim_first.

    task-start quarantines rather than rolling back, so an overlap discovered
    after allocation would strand a slot in QUARANTINED over a typo. Falsified
    if a second registry row appears, or a branch is left behind.
    """
    held = start(repo, "holder-task")
    assert scope(held, "src").returncode == 0

    refused = run(
        [
            "task-start", "--task", "overlapping-task", "--type", "feat",
            "--base", "main", "--path", "src/deep",
            "--", sys.executable, "-c", "pass",
        ],
        cwd=repo,
    )

    assert refused.returncode != 0
    assert "overlaps" in refused.stderr
    states = [s["state"] for s in json.loads(run(["task-status"], cwd=repo).stdout)["slots"]]
    assert states == ["OCCUPIED"]
    assert git(repo, "branch", "--list", "feat/overlapping-task").stdout.strip() == ""


def test_an_invalid_path_at_task_start_burns_no_slot(repo: Path) -> None:
    refused = run(
        [
            "task-start", "--task", "escaping-task", "--type", "feat",
            "--base", "main", "--path", "../outside",
            "--", sys.executable, "-c", "pass",
        ],
        cwd=repo,
    )

    assert refused.returncode != 0
    assert "repository-relative" in refused.stderr
    assert json.loads(run(["task-status"], cwd=repo).stdout)["slots"] == []


def test_trunk_base_ignores_the_primary_checkout_state(repo: Path) -> None:
    """Falsifier: base_sha must track the trunk ref, never HEAD.

    landing-merge.md documents that the primary can be left detached at a
    branch tip. With --base defaulting to HEAD a lane would branch from
    whatever happened to be checked out -- or from the right sha by luck,
    which hides the bug rather than surfacing it.
    """
    trunk_sha = git(repo, "rev-parse", "main").stdout.strip()

    git(repo, "switch", "-c", "unrelated")
    (repo / "noise.txt").write_text("noise\n", encoding="utf-8")
    git(repo, "add", "noise.txt")
    git(repo, "commit", "-m", "chore: unrelated work")
    assert git(repo, "rev-parse", "HEAD").stdout.strip() != trunk_sha

    on_branch = run(
        ["task-start", "--task", "trunk-based", "--type", "feat", "--dry-run"],
        cwd=repo,
    )
    assert on_branch.returncode == 0, on_branch.stderr
    assert json.loads(on_branch.stdout)["base_sha"] == trunk_sha

    git(repo, "switch", "--detach", "HEAD")
    detached = run(
        ["task-start", "--task", "trunk-based", "--type", "feat", "--dry-run"],
        cwd=repo,
    )
    assert detached.returncode == 0, detached.stderr
    assert json.loads(detached.stdout)["base_sha"] == trunk_sha


def test_trunk_base_falls_back_to_origin_head(repo: Path, tmp_path: Path) -> None:
    drop_trunk_key(repo)
    remote = tmp_path / "remote.git"
    git(repo, "init", "--bare", str(remote))
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "-u", "origin", "main")
    git(repo, "remote", "set-head", "origin", "main")
    trunk_sha = git(repo, "rev-parse", "main").stdout.strip()

    git(repo, "switch", "-c", "elsewhere")
    (repo / "noise.txt").write_text("noise\n", encoding="utf-8")
    git(repo, "add", "noise.txt")
    git(repo, "commit", "-m", "chore: unrelated work")

    preview = run(
        ["task-start", "--task", "origin-head-task", "--type", "feat", "--dry-run"],
        cwd=repo,
    )

    assert preview.returncode == 0, preview.stderr
    assert json.loads(preview.stdout)["base"] == "main"
    assert json.loads(preview.stdout)["base_sha"] == trunk_sha


def test_task_start_asks_for_a_trunk_it_cannot_resolve(repo: Path) -> None:
    """No `trunk:` and no origin/HEAD must ask, never assume `main`."""
    drop_trunk_key(repo)
    refused = run(
        ["task-start", "--task", "no-trunk-task", "--type", "feat", "--dry-run"],
        cwd=repo,
    )

    assert refused.returncode != 0
    assert "trunk: <branch>" in refused.stderr


def slot_state_path(repo: Path, claim: dict) -> Path:
    common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()
    return Path(common) / "agent-slots" / "v1" / "slots" / claim["slot"] / "state.json"


def test_task_resume_writes_nothing_to_the_registry(repo: Path, tmp_path: Path) -> None:
    """Falsifier for re-attachment: the claim must survive byte-identical.

    task-recover --action reopen is the command that rotates authority. If
    resuming moved claim_id, updated_at, or last_transition, it would silently
    invalidate a session that may still be alive. Falsified if a single byte
    of state.json changes.
    """
    claim = start(repo, "resume-task")
    assert scope(claim, "src").returncode == 0
    state = slot_state_path(repo, claim)
    before = state.read_bytes()
    marker = tmp_path / "resumed.txt"

    resumed = run(
        [
            "task-resume", "resume-task",
            "--", sys.executable, "-c",
            f"open(r'{marker.as_posix()}', 'w').write('ran')",
        ],
        cwd=repo,
    )

    assert resumed.returncode == 0, resumed.stderr
    assert marker.read_text(encoding="utf-8") == "ran"
    assert state.read_bytes() == before


def test_task_resume_hands_the_child_its_claim_and_lane(repo: Path, tmp_path: Path) -> None:
    """The child must arrive holding the token, in the lane's directory."""
    claim = start(repo, "resume-env-task")
    assert scope(claim, "src").returncode == 0
    dump = tmp_path / "env.json"

    resumed = run(
        [
            "task-resume", "resume-env-task",
            "--", sys.executable, "-c",
            "import json,os,pathlib;"
            f"pathlib.Path(r'{dump.as_posix()}').write_text(json.dumps("
            "{'claim': os.environ.get('GIT_TASK_CLAIM'),"
            " 'slot': os.environ.get('GIT_TASK_SLOT'),"
            " 'task': os.environ.get('GIT_TASK_ID'),"
            " 'cwd': os.getcwd()}))",
        ],
        cwd=repo,
    )

    assert resumed.returncode == 0, resumed.stderr
    seen = json.loads(dump.read_text(encoding="utf-8"))
    assert seen["claim"] == claim["claim_id"]
    assert seen["slot"] == claim["slot"]
    assert seen["task"] == "resume-env-task"
    assert Path(seen["cwd"]).resolve() == Path(claim["worktree"]).resolve()


def test_task_resume_refuses_a_ready_lane_and_names_reopen(repo: Path) -> None:
    """READY has had its write lease revoked; resuming must not restore it."""
    claim = start(repo, "frozen-task")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0

    refused = run(
        ["task-resume", "frozen-task", "--", sys.executable, "-c", "pass"],
        cwd=repo,
    )

    assert refused.returncode != 0
    assert "READY" in refused.stderr
    assert "--action reopen" in refused.stderr


def test_task_resume_requires_a_session_command(repo: Path) -> None:
    """Printing the token would let a running conversation adopt a lane."""
    claim = start(repo, "no-command-task")
    assert scope(claim, "src").returncode == 0

    refused = run(["task-resume", "no-command-task"], cwd=repo)

    assert refused.returncode != 0
    assert "requires a fresh session command" in refused.stderr
    assert claim["claim_id"] not in refused.stdout


def test_task_resume_runs_from_a_linked_worktree(repo: Path, tmp_path: Path) -> None:
    """A lane is resumed from wherever it was noticed, not only the primary."""
    other = start(repo, "bystander-task")
    claim = start(repo, "resume-anywhere-task")
    assert scope(claim, "src").returncode == 0
    marker = tmp_path / "resumed-elsewhere.txt"

    resumed = run(
        [
            "task-resume", "resume-anywhere-task",
            "--", sys.executable, "-c",
            f"open(r'{marker.as_posix()}', 'w').write('ran')",
        ],
        cwd=Path(other["worktree"]),
    )

    assert resumed.returncode == 0, resumed.stderr
    assert marker.read_text(encoding="utf-8") == "ran"


def test_task_resume_accepts_a_separator_stripped_by_powershell(
    repo: Path, tmp_path: Path
) -> None:
    """The PowerShell gw function consumes an unquoted ``--`` marker."""
    claim = start(repo, "powershell-resume-task")
    assert scope(claim, "src").returncode == 0
    marker = tmp_path / "resumed-after-stripped-separator.txt"

    resumed = run(
        [
            "task-resume",
            "powershell-resume-task",
            sys.executable,
            "-c",
            f"open(r'{marker.as_posix()}', 'w').write('ran')",
        ],
        cwd=repo,
    )

    assert resumed.returncode == 0, resumed.stderr
    assert marker.read_text(encoding="utf-8") == "ran"


@pytest.mark.parametrize("stale_upstream", [False, True])
def test_task_land_integrates_merges_and_cleans_in_one_step(
    repo: Path, stale_upstream: bool
) -> None:
    """Finishing is one command: start, merge --no-ff, complete."""
    set_integration_mode(repo, "self")
    claim = start(repo, "land-task")
    backup_ref = f"refs/remotes/backup/{claim['branch']}"
    original = git(repo, "rev-parse", "main").stdout.strip()
    if stale_upstream:
        git(repo, "remote", "add", "backup", str(repo))
        git(repo, "update-ref", backup_ref, original)
        git(repo, "branch", f"--set-upstream-to=backup/{claim['branch']}", claim["branch"])
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0

    landed = run(["task-land", "land-task"], cwd=repo)

    assert landed.returncode == 0, landed.stderr
    assert json.loads(landed.stdout)["status"] == "EMPTY"
    assert (repo / "change.txt").is_file()
    if stale_upstream:
        assert git(repo, "rev-parse", backup_ref).stdout.strip() == original
    assert git(repo, "branch", "--list", claim["branch"]).stdout.strip() == ""
    assert git(Path(claim["worktree"]), "branch", "--show-current").stdout.strip() == ""
    status = json.loads(run(["task-status"], cwd=repo).stdout)
    assert status["slots"] == []
    assert status["integration_claim"] is None
    assert status["integration_hold"] is None


def test_task_land_runs_its_verify_command_on_candidate_before_merge(
    repo: Path, tmp_path: Path
) -> None:
    set_integration_mode(repo, "self")
    claim = start(repo, "verified-land")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0
    marker = tmp_path / "verified.txt"
    check = (
        f"{sys.executable} -c \"import pathlib;"
        f"pathlib.Path(r'{marker.as_posix()}').write_text("
        f"pathlib.Path('change.txt').read_text())\""
    )

    landed = run(["task-land", "verified-land", "--verify", check], cwd=repo)

    assert landed.returncode == 0, landed.stderr
    assert marker.read_text(encoding="utf-8") == "change\n"


def test_task_land_leaves_a_conflict_recoverable(repo: Path) -> None:
    """Falsifier for the rollback clause: a conflict must not strand the lane.

    The brief's rollback condition is exactly this -- if task-land cannot leave
    a conflicted merge recoverable, it should not ship. Falsified if the lane
    leaves INTEGRATING, the branch disappears, the slot is parked, or the
    integration lock is released.
    """
    set_integration_mode(repo, "self")
    claim = start(repo, "conflict-task")
    assert scope(claim, "contested.txt").returncode == 0
    target = Path(claim["worktree"])
    (target / "contested.txt").write_text("from the lane\n", encoding="utf-8")
    git(target, "add", "contested.txt")
    git(target, "commit", "-m", "feat: lane version")
    assert ready(claim).returncode == 0

    # The trunk grows a conflicting version of the same file.
    (repo / "contested.txt").write_text("from the trunk\n", encoding="utf-8")
    git(repo, "add", "contested.txt")
    git(repo, "commit", "-m", "feat: trunk version")

    landed = run(["task-land", "conflict-task"], cwd=repo)

    assert landed.returncode != 0
    assert "conflicted" in landed.stderr
    assert "integration-complete" in landed.stderr
    # Nothing was cleaned up: the lane is recoverable exactly as promised.
    status = json.loads(run(["task-status"], cwd=repo).stdout)
    assert status["slots"][0]["state"] == "INTEGRATING"
    assert status["integration_claim"] is not None
    assert git(repo, "branch", "--list", claim["branch"]).stdout.strip() != ""
    assert "contested.txt" in git(repo, "status", "--porcelain").stdout
    assert (repo / ".git" / "MERGE_HEAD").is_file()

    # And the documented recovery actually finishes the job.
    (repo / "contested.txt").write_text("resolved\n", encoding="utf-8")
    git(repo, "add", "contested.txt")
    git(repo, "commit", "--no-edit")
    completed = run(["integration-complete", "conflict-task"], cwd=repo)
    assert completed.returncode == 0, completed.stderr
    assert json.loads(run(["task-status"], cwd=repo).stdout)["slots"] == []


def test_task_land_returns_a_merge_refusal_to_ready(repo: Path) -> None:
    """A refusal before MERGE_HEAD exists is not a conflict to resolve."""
    set_integration_mode(repo, "self")
    claim = start(repo, "refused-merge-task")
    assert scope(claim, "README.md").returncode == 0
    target = Path(claim["worktree"])
    (target / "README.md").write_text("# From the lane\n", encoding="utf-8")
    git(target, "add", "README.md")
    git(target, "commit", "-m", "docs: change the lane readme")
    assert ready(claim).returncode == 0

    # The primary has real overlapping work, so Git refuses before starting a
    # merge. task-land must return the claim to READY instead of stranding the
    # integration lock behind instructions for a nonexistent MERGE_HEAD.
    (repo / "README.md").write_text("# Uncommitted primary work\n", encoding="utf-8")

    refused = run(["task-land", "refused-merge-task"], cwd=repo)

    assert refused.returncode != 0
    assert "refused before a merge started" in refused.stderr
    assert not (repo / ".git" / "MERGE_HEAD").exists()
    status = json.loads(run(["task-status"], cwd=repo).stdout)
    assert status["slots"][0]["state"] == "READY"
    assert status["integration_claim"] is None
    assert git(repo, "branch", "--list", claim["branch"]).stdout.strip() != ""
    assert (repo / "README.md").read_text(encoding="utf-8") == "# Uncommitted primary work\n"


@pytest.mark.parametrize("verify, reason", [
    (f"{sys.executable} -c \"raise SystemExit(3)\"", "no merge was attempted"),
    ("echo first check\nexit 1", "--verify must be one line"),
])
def test_task_land_verify_failure_leaves_candidate_unmerged(
    repo: Path, verify: str, reason: str
) -> None:
    set_integration_mode(repo, "self")
    claim = start(repo, "failing-verify-land")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0

    landed = run(
        ["task-land", "failing-verify-land", "--verify", verify],
        cwd=repo,
    )

    assert landed.returncode != 0
    assert reason in landed.stderr
    assert not (repo / "change.txt").exists()
    status = json.loads(run(["task-status"], cwd=repo).stdout)
    assert status["slots"][0]["state"] == "READY"
    assert status["integration_hold"] is None


def test_task_land_refuses_a_flagged_lane(repo: Path) -> None:
    """A risk flag outranks the mode everywhere, including under self."""
    set_integration_mode(repo, "self")
    claim = start(repo, "flagged-land")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim, "release").returncode == 0

    refused = run(["task-land", "flagged-land"], cwd=repo)

    assert refused.returncode != 0
    assert "risk flags" in refused.stderr
    assert json.loads(run(["task-status"], cwd=repo).stdout)["slots"][0]["state"] == "READY"


def test_task_land_refuses_an_unflagged_lane_under_hybrid(repo: Path) -> None:
    """Pins the gate reading: `self` AND unflagged, not `self` OR unflagged.

    session-slots.md says hybrid still requires independent admission,
    so an unflagged hybrid lane must not self-land.
    """
    claim = start(repo, "hybrid-land")
    assert scope(claim, "change.txt").returncode == 0
    commit_change(claim)
    assert ready(claim).returncode == 0

    refused = run(["task-land", "hybrid-land"], cwd=repo)

    assert refused.returncode != 0
    assert "integration_mode is 'hybrid'" in refused.stderr
    assert json.loads(run(["task-status"], cwd=repo).stdout)["slots"][0]["state"] == "READY"
