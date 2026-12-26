# covers: skills/git-workflow/scripts/worktree-session.py
from __future__ import annotations

import importlib.util
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).parents[1] / "scripts" / "worktree-session.py"
SPEC = importlib.util.spec_from_file_location("worktree_session", SCRIPT)
assert SPEC and SPEC.loader
launcher = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = launcher
SPEC.loader.exec_module(launcher)


def touch(path: Path, *, content: str = "x", mtime: float | None = None) -> Path:
    """Write ``content`` to ``path``, optionally stamping an explicit mtime."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    if mtime is not None:
        os.utime(path, (mtime, mtime))
    return path


def stamp(root: Path, mtime: float) -> Path:
    """Stamp every directory and file in a tree, bottom-up.

    Directories carry their own mtime and ``newest_mtime`` counts it, so a
    fixture that stamps only files leaves each directory at creation time --
    which is what actually differs between two freshly built trees.
    """
    if root.is_dir():
        for current, dirs, files in os.walk(root, topdown=False):
            for name in files + dirs:
                os.utime(Path(current) / name, (mtime, mtime))
    os.utime(root, (mtime, mtime))
    return root


def make_seed(root: Path, files: dict[str, str], mtime: float) -> Path:
    """Build a seed tree with every entry stamped at ``mtime``."""
    for relative, content in files.items():
        touch(root / relative, content=content)
    return stamp(root, mtime)


@pytest.fixture
def checkouts(tmp_path, monkeypatch):
    """A primary checkout and a slot worktree, with drift helpers wired up.

    ``primary_worktree_root`` normally resolves through Git; the seed logic only
    needs the directory, so the tests stub it and exercise the drift comparison
    itself.
    """
    primary = tmp_path / "primary"
    slot = tmp_path / "slot"
    primary.mkdir()
    slot.mkdir()
    monkeypatch.setattr(launcher, "primary_worktree_root", lambda repo_root: primary)
    return primary, slot


# --- newest_mtime ----------------------------------------------------------


def test_newest_mtime_reads_a_plain_file(tmp_path):
    target = touch(tmp_path / "fixture.csv", mtime=1_000.0)
    assert launcher.newest_mtime(target) == pytest.approx(1_000.0)


def test_newest_mtime_finds_the_newest_file_nested_in_a_tree(tmp_path):
    root = make_seed(
        tmp_path / "fixture",
        {"a.csv": "a", "nested/deep/b.csv": "b", "c.csv": "c"},
        1_000.0,
    )
    os.utime(root / "nested" / "deep" / "b.csv", (5_000.0, 5_000.0))
    assert launcher.newest_mtime(root) == pytest.approx(5_000.0)


def test_newest_mtime_counts_a_directorys_own_stamp(tmp_path):
    """Removing a file bumps only its parent directory, so dirs must count."""
    root = make_seed(tmp_path / "fixture", {"nested/b.csv": "b"}, 1_000.0)
    os.utime(root / "nested", (7_000.0, 7_000.0))
    assert launcher.newest_mtime(root) == pytest.approx(7_000.0)


# --- seed_drift ------------------------------------------------------------


def test_seed_drift_reports_stale_when_the_source_moved_on(checkouts):
    primary, slot = checkouts
    make_seed(primary / "fixture", {"a.csv": "new"}, 5_000.0)
    make_seed(slot / "fixture", {"a.csv": "old"}, 1_000.0)
    assert launcher.seed_drift(primary, slot, ["fixture"]) == [("fixture", "stale")]


def test_seed_drift_reports_ahead_when_the_copy_was_regenerated(checkouts):
    """The v0.38.0 failure: the worktree holds the current fixture, not the primary."""
    primary, slot = checkouts
    make_seed(primary / "fixture", {"a.csv": "stale-primary"}, 1_000.0)
    make_seed(slot / "fixture", {"a.csv": "regenerated"}, 5_000.0)
    assert launcher.seed_drift(primary, slot, ["fixture"]) == [("fixture", "ahead")]


def test_seed_drift_is_silent_when_the_copies_agree(checkouts):
    primary, slot = checkouts
    make_seed(primary / "fixture", {"a.csv": "same"}, 3_000.0)
    make_seed(slot / "fixture", {"a.csv": "same"}, 3_000.0)
    assert launcher.seed_drift(primary, slot, ["fixture"]) == []


def test_seed_drift_skips_a_seed_absent_from_either_side(checkouts):
    primary, slot = checkouts
    make_seed(primary / "only-primary", {"a.csv": "a"}, 5_000.0)
    make_seed(slot / "only-slot", {"a.csv": "a"}, 5_000.0)
    drift = launcher.seed_drift(primary, slot, ["only-primary", "only-slot", "absent"])
    assert drift == []


def test_seed_drift_skips_the_primary_compared_against_itself(checkouts):
    """A sync run inside the primary must not diff a seed with its own source."""
    primary, _ = checkouts
    make_seed(primary / "fixture", {"a.csv": "a"}, 5_000.0)
    assert launcher.seed_drift(primary, primary, ["fixture"]) == []


# --- refresh_stale_seeds ---------------------------------------------------


def test_refresh_replaces_a_stale_copy_with_the_current_source(checkouts):
    primary, slot = checkouts
    make_seed(primary / "fixture", {"a.csv": "new"}, 5_000.0)
    make_seed(slot / "fixture", {"a.csv": "old"}, 1_000.0)

    refreshed, ahead = launcher.refresh_stale_seeds(primary, slot, ["fixture"])

    assert refreshed == ["fixture"]
    assert ahead == []
    assert (slot / "fixture" / "a.csv").read_text(encoding="utf-8") == "new"


def test_refresh_drops_a_file_the_source_no_longer_carries(checkouts):
    """A refresh is a replacement, not a merge over the stale tree."""
    primary, slot = checkouts
    make_seed(primary / "fixture", {"a.csv": "new"}, 5_000.0)
    make_seed(slot / "fixture", {"a.csv": "old", "removed.csv": "gone"}, 1_000.0)

    launcher.refresh_stale_seeds(primary, slot, ["fixture"])

    assert not (slot / "fixture" / "removed.csv").exists()


def test_refresh_never_clobbers_a_copy_that_leads_the_primary(checkouts):
    primary, slot = checkouts
    make_seed(primary / "fixture", {"a.csv": "stale-primary"}, 1_000.0)
    make_seed(slot / "fixture", {"a.csv": "regenerated"}, 5_000.0)

    refreshed, ahead = launcher.refresh_stale_seeds(primary, slot, ["fixture"])

    assert refreshed == []
    assert ahead == ["fixture"]
    assert (slot / "fixture" / "a.csv").read_text(encoding="utf-8") == "regenerated"


def test_refresh_warns_on_the_ahead_copy(checkouts, capsys):
    primary, slot = checkouts
    make_seed(primary / "fixture", {"a.csv": "a"}, 1_000.0)
    make_seed(slot / "fixture", {"a.csv": "a"}, 5_000.0)

    launcher.refresh_stale_seeds(primary, slot, ["fixture"])

    assert "primary may be the stale copy" in capsys.readouterr().out


def test_refresh_handles_a_plain_file_seed(checkouts):
    primary, slot = checkouts
    touch(primary / "fixture.csv", content="new", mtime=5_000.0)
    touch(slot / "fixture.csv", content="old", mtime=1_000.0)

    refreshed, _ = launcher.refresh_stale_seeds(primary, slot, ["fixture.csv"])

    assert refreshed == ["fixture.csv"]
    assert (slot / "fixture.csv").read_text(encoding="utf-8") == "new"


def test_refresh_is_a_noop_when_every_seed_is_current(checkouts):
    primary, slot = checkouts
    make_seed(primary / "fixture", {"a.csv": "same"}, 3_000.0)
    make_seed(slot / "fixture", {"a.csv": "same"}, 3_000.0)

    assert launcher.refresh_stale_seeds(primary, slot, ["fixture"]) == ([], [])


# --- copy_seed -------------------------------------------------------------


def test_copy_seed_replaces_a_directory_with_a_file(tmp_path):
    source = touch(tmp_path / "source", content="file-now")
    destination = tmp_path / "destination"
    touch(destination / "leftover.csv")

    launcher.copy_seed(source, destination)

    assert destination.is_file()
    assert destination.read_text(encoding="utf-8") == "file-now"


def test_copy_seed_creates_missing_parent_directories(tmp_path):
    source = touch(tmp_path / "source.csv", content="v")
    destination = tmp_path / "deep" / "nested" / "source.csv"

    launcher.copy_seed(source, destination)

    assert destination.read_text(encoding="utf-8") == "v"



def test_copy_seed_replaces_a_tree_holding_read_only_files(tmp_path):
    # Windows cannot unlink a read-only file; a seed holding read-only
    # snapshots aborted task-start's reseed before this was handled.
    source = touch(tmp_path / "source" / "fresh.csv", content="new").parent
    destination = tmp_path / "destination"
    stale = touch(destination / "snapshots" / "locked.csv", content="old")
    stale.chmod(stat.S_IREAD)

    launcher.copy_seed(source, destination)

    assert (destination / "fresh.csv").read_text(encoding="utf-8") == "new"
    assert not (destination / "snapshots").exists()


def test_copy_seed_replaces_a_read_only_file(tmp_path):
    source = touch(tmp_path / "source.csv", content="new")
    destination = touch(tmp_path / "destination.csv", content="old")
    destination.chmod(stat.S_IREAD)

    launcher.copy_seed(source, destination)

    assert destination.read_text(encoding="utf-8") == "new"

# --- worktree_provision ----------------------------------------------------


def write_config(root: Path, body: str) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / ".git-workflow.yml").write_text(body, encoding="utf-8")
    return root


def test_launcher_resolves_toggles_through_the_declared_preset(tmp_path):
    """The launcher and the validator must read one preset table.

    Before the tables were unified the launcher used hardcoded literals, so a
    preset implying `always`/`atomic` would be reported by `check-config` and
    silently ignored by the guards that actually block the edit.
    """
    root = write_config(tmp_path, "mode: lane\n")

    assert launcher.read_worktree_policy(root) == "always"
    assert launcher.read_slot_registry(root) == "atomic"
    assert launcher.read_integration_mode(root) == "self"
    assert launcher.read_session_slots(root) == ["session-1"]


def test_launcher_resolves_the_slot_rung(tmp_path):
    root = write_config(tmp_path, "mode: slot\n")

    assert launcher.read_worktree_policy(root) == "always"
    assert launcher.read_slot_registry(root) == "advisory"
    assert launcher.read_session_slots(root) == ["session-1"]


def test_launcher_lets_an_explicit_key_beat_its_preset(tmp_path):
    root = write_config(tmp_path, "mode: lane\nintegration_mode: hybrid\n")

    assert launcher.read_integration_mode(root) == "hybrid"
    assert launcher.read_slot_registry(root) == "atomic"


@pytest.mark.parametrize("mode", ["lite", "full"])
def test_launcher_keeps_legacy_aliases_on_their_historical_values(tmp_path, mode):
    root = write_config(tmp_path / mode, f"mode: {mode}\n")

    assert launcher.read_worktree_policy(root) == "concurrent"
    assert launcher.read_slot_registry(root) == "advisory"
    assert launcher.read_integration_mode(root) == "approval"
    assert launcher.read_session_slots(root) == []


def test_launcher_rejects_an_unknown_mode(tmp_path):
    root = write_config(tmp_path, "mode: strict\n")

    with pytest.raises(launcher.WorkflowError, match="mode must be"):
        launcher.read_worktree_policy(root)


def test_absent_config_still_resolves_the_default_preset(tmp_path):
    root = tmp_path / "bare"
    root.mkdir()

    assert launcher.read_worktree_policy(root) == "concurrent"
    assert launcher.read_integration_mode(root) == "approval"


@pytest.mark.parametrize("moves, unsaved", [
    (["amend", "amend"], False),
    (["commit next", "rebase --onto side main~2"], False),
    (["reset --hard HEAD~1"], True),
    (["commit next", "reset --hard HEAD~2", "commit other"], True),
    (["amend", "reset --hard HEAD~1", "commit other"], True),
    (["commit next", "rebase --onto main~2 main~1"], True),
], ids=["amended", "rebased", "taken-back", "taken-back-later", "amended-and-taken-back", "dropped-by-a-rebase"])
def test_a_checkout_on_a_former_trunk_commit_holds_no_work_only_when_it_was_replaced(
        tmp_path, monkeypatch, moves, unsaved):
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    repo, lane = tmp_path / "repo", tmp_path / "lane"

    def git(*args, cwd=repo):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                       cwd=cwd, check=True, capture_output=True)

    def commit(name, *options, cwd=repo):
        with open(cwd / name, "a", encoding="utf-8") as file:
            file.write("more\n")
        git("add", name, cwd=cwd)
        git("commit", "-q", "-m", name, *options, cwd=cwd)

    repo.mkdir()
    git("init", "-q", "-b", "main")
    commit("first")
    git("checkout", "-q", "-b", "side")
    commit("side")
    git("checkout", "-q", "main")
    commit("landed")
    git("worktree", "add", "-q", "--detach", str(lane))
    assert launcher.unsaved_head(lane) is None
    for move in moves:
        verb, *rest = move.split()
        if verb == "amend":
            commit("landed", "--amend")
        elif verb == "commit":
            commit(*rest)
        else:
            git(verb, *rest)
    assert bool(launcher.unsaved_head(lane)) is unsaved
    commit("work of the session", cwd=lane)
    assert "in no branch or tag" in launcher.unsaved_head(lane)


def test_provision_list_reads_a_block_sequence(tmp_path):
    root = write_config(
        tmp_path,
        "worktree_provision:\n  - pixi install\n  - pixi run install\n",
    )
    assert launcher.read_worktree_provision(root) == ["pixi install", "pixi run install"]


def test_lists_read_comments_and_quotes_as_yaml_does(tmp_path):
    yaml = pytest.importorskip("yaml")
    body = (
        "worktree_provision:  # built once\n"
        "  # a comment line\n"
        "  - python -c \"print('hi')\"\n"
        "  - npm install some#frag  # pinned\n"
        "worktree_seed: ['data/run #1', data/c#/x, \"plain\"]  # see [notes]\n"
        "worktree_link:\n  - \"data/run #2\"  # quoted\n"
    )
    root = write_config(tmp_path, body)
    for key, expected in yaml.safe_load(body).items():
        assert launcher.read_raw_list(root, key) == expected


def test_provision_list_is_empty_when_the_key_is_absent(tmp_path):
    root = write_config(tmp_path, "mode: full\nworktree_seed:\n  - fixtures\n")
    assert launcher.read_worktree_provision(root) == []


def test_provision_commands_bypass_repo_relative_path_validation(tmp_path):
    """A command is not a path: `..` and absolute paths are legal in one."""
    root = write_config(
        tmp_path,
        "worktree_provision:\n  - bash ../tools/setup.sh\n  - /usr/bin/make env\n",
    )
    assert launcher.read_worktree_provision(root) == [
        "bash ../tools/setup.sh",
        "/usr/bin/make env",
    ]


def test_path_list_still_rejects_escaping_paths(tmp_path):
    """The split must not weaken validation on the keys that ARE paths."""
    root = write_config(tmp_path, "worktree_seed:\n  - ../outside\n")
    with pytest.raises(launcher.WorkflowError):
        launcher.read_worktree_seed(root)


def test_provision_runs_each_command_in_the_worktree(tmp_path):
    target = tmp_path / "wt"
    target.mkdir()
    results = launcher.provision_worktree(
        target, [f"{sys.executable} -c \"open('ran.txt','w').write('y')\""]
    )
    assert [code for _, code in results] == [0]
    assert (target / "ran.txt").read_text(encoding="utf-8") == "y"


def test_provision_reports_a_failing_command_without_raising(tmp_path, capsys):
    """A long network build that fails must not unwind a correct checkout."""
    target = tmp_path / "wt"
    target.mkdir()
    results = launcher.provision_worktree(target, [f"{sys.executable} -c \"raise SystemExit(3)\""])
    assert [code for _, code in results] == [3]
    assert "INCOMPLETE" in capsys.readouterr().out


def test_provision_continues_after_a_failure(tmp_path):
    target = tmp_path / "wt"
    target.mkdir()
    results = launcher.provision_worktree(
        target,
        [
            f"{sys.executable} -c \"raise SystemExit(1)\"",
            f"{sys.executable} -c \"open('second.txt','w').write('y')\"",
        ],
    )
    assert [code for _, code in results] == [1, 0]
    assert (target / "second.txt").exists()


def test_provision_dry_run_executes_nothing(tmp_path, capsys):
    target = tmp_path / "wt"
    target.mkdir()
    results = launcher.provision_worktree(
        target, [f"{sys.executable} -c \"open('ran.txt','w').write('y')\""], dry_run=True
    )
    assert [code for _, code in results] == [0]
    assert not (target / "ran.txt").exists()
    assert "would run" in capsys.readouterr().out


def test_provision_is_a_noop_with_no_commands(tmp_path):
    target = tmp_path / "wt"
    target.mkdir()
    assert launcher.provision_worktree(target, []) == []


# --- task-start wiring -----------------------------------------------------


def test_task_start_reseeds_by_default():
    args = launcher.build_parser().parse_args(
        ["task-start", "--session", "session-1", "--task", "x", "--", "codex"]
    )
    assert args.reseed is True


def test_no_reseed_flag_disables_the_refresh():
    args = launcher.build_parser().parse_args(
        ["task-start", "--session", "session-1", "--task", "x", "--no-reseed", "--", "codex"]
    )
    assert args.reseed is False


def test_task_start_launches_by_default():
    args = launcher.build_parser().parse_args(
        ["task-start", "--session", "session-1", "--task", "x", "--", "codex"]
    )
    assert args.launch is True


def test_atomic_registry_refuses_no_launch(tmp_path, monkeypatch, capsys):
    """`--no-launch` cannot hand a lane to the conversation already running.

    The write guard honors only the claim token `task-start` injects into the
    session it launches, so a `--no-launch` claim leaves an unusable lane.
    """
    monkeypatch.setattr(launcher, "repository_root", lambda cwd: tmp_path)
    monkeypatch.setattr(launcher, "primary_worktree_root", lambda repo_root: tmp_path)
    monkeypatch.setattr(launcher, "require_primary_checkout", lambda root: tmp_path)
    monkeypatch.setattr(launcher, "task_backend", lambda primary: "atomic")

    exit_code = launcher.main(
        [
            "--cwd",
            str(tmp_path),
            "task-start",
            "--session",
            "session-1",
            "--task",
            "x",
            "--no-launch",
        ]
    )

    assert exit_code == 2
    message = capsys.readouterr().err
    assert "--no-launch" in message
    assert "task-start" in message


@pytest.mark.parametrize("command", ["session-create", "create", "start"])
def test_provisioning_is_on_by_default(command):
    argv = (
        [command, "--session", "session-1"]
        if command == "session-create"
        else [command, "--task", "x"]
    )
    assert launcher.build_parser().parse_args(argv).provision_env is True


@pytest.mark.parametrize("command", ["session-create", "create", "start"])
def test_no_provision_flag_disables_the_build(command):
    argv = (
        [command, "--session", "session-1", "--no-provision"]
        if command == "session-create"
        else [command, "--task", "x", "--no-provision"]
    )
    assert launcher.build_parser().parse_args(argv).provision_env is False
