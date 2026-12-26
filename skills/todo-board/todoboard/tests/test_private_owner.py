"""Separate code and administrative Git owners keep their respective authorities."""
# covers: skills/todo-board/todoboard/storage.py
# covers: skills/todo-board/todoboard/projection.py
# covers: skills/todo-board/todoboard/persistent.py
# covers: skills/todo-board/todoboard/paths.py
# covers: skills/todo-board/todoboard/runtime.py
# covers: skills/git-workflow/scripts/worktree-session.py
import json
from pathlib import Path
import subprocess
import sys
import tomllib

import pytest

from todoboard import board, cli, paths, persistent, projection, records, storage
from .conftest import commit_all, init_repo
from .test_records import initialize


LAUNCHER = Path(__file__).resolve().parents[3] / "git-workflow/scripts/worktree-session.py"


def launch(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(LAUNCHER), "--cwd", str(root), *args],
        cwd=root, capture_output=True, text=True, env=board.git_environment(),
    )


@pytest.fixture
def private_pair(tmp_path: Path) -> tuple[Path, Path]:
    owner, code = tmp_path / "administrative", tmp_path / "public"
    for root in (owner, code):
        root.mkdir()
        init_repo(root)
    (owner / "dev/tasks").mkdir(parents=True)
    initialize(owner)
    persistent.render_work(owner, force=True)
    commit_all(owner)
    (code / ".git-workflow.yml").write_text(
        "mode: slot\ntrunk: dev\nsession_slots: [session-1]\n", encoding="utf-8")
    (code / ".gitignore").write_text(
        "/dev/tasks\n/dev/reference/private\n", encoding="utf-8")
    (code / "source.txt").write_text("code\n", encoding="utf-8")
    commit_all(code)
    storage.git(code, "branch", "-m", "dev")
    binding = code / storage.OWNER_BINDING
    binding.parent.mkdir(parents=True)
    binding.write_text(json.dumps({"root": str(owner)}), encoding="utf-8")
    try:
        (code / "dev/tasks").symlink_to(owner / "dev/tasks", target_is_directory=True)
    except OSError as exc:
        pytest.skip(f"directory symlinks unavailable: {exc}")
    return code, owner


@pytest.mark.parametrize("payload", [[], {"root": "relative"}, {"root": 1},
                                     {"root": "relative", "extra": True}])
def test_invalid_binding_refused(private_pair, payload) -> None:
    code, _ = private_pair
    (code / storage.OWNER_BINDING).write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="exactly one absolute root"):
        storage.canonical_root(code)
    assert launch(code, "session-create", "--session", "session-1").returncode != 0


@pytest.mark.parametrize("fault", ["missing-binding", "missing-link", "wrong-link",
                                   "duplicate-view", "missing-owner", "wrong-owner",
                                   "owner-branch", "linked-owner", "missing-metadata",
                                   "chained-owner", "not-ignored", "invalid-json"])
def test_no_foreign_fallback_or_duplicate_board(private_pair, fault) -> None:
    code, owner = private_pair
    link = code / "dev/tasks"
    if fault == "missing-binding":
        (code / storage.OWNER_BINDING).unlink()
    elif fault == "missing-link":
        link.unlink()
    elif fault == "wrong-link":
        link.unlink()
        link.symlink_to(code / "dev", target_is_directory=True)
    elif fault == "duplicate-view":
        (code / "dev/TODO.md").write_text("duplicate", encoding="utf-8")
    elif fault == "owner-branch":
        storage.git(owner, "switch", "-c", "wrong")
    elif fault == "missing-metadata":
        (owner / "dev/tasks/.board.yml").unlink()
    elif fault == "linked-owner":
        peer = owner.parent / "owner-peer"
        storage.git(owner, "worktree", "add", "--detach", str(peer))
        (code / storage.OWNER_BINDING).write_text(json.dumps({"root": str(peer)}), encoding="utf-8")
    elif fault == "chained-owner":
        binding = owner / storage.OWNER_BINDING
        binding.parent.mkdir(parents=True)
        binding.write_text(json.dumps({"root": str(code)}), encoding="utf-8")
    elif fault == "not-ignored":
        (code / ".gitignore").write_text("/dev/tasks\n", encoding="utf-8")
    elif fault == "invalid-json":
        (code / storage.OWNER_BINDING).write_text("{", encoding="utf-8")
    else:
        bound = owner / "absent" if fault == "missing-owner" else code
        (code / storage.OWNER_BINDING).write_text(json.dumps({"root": str(bound)}), encoding="utf-8")
    assert persistent.adopted(code)
    assert paths.resolve(code).root == code
    with pytest.raises((ValueError, OSError)):
        storage.canonical_root(code)
    assert launch(code, "session-create", "--session", "session-1").returncode != 0


@pytest.mark.parametrize("committed", [False, True])
@pytest.mark.parametrize("relative", [*storage.BOARD_FILES, storage.OWNER_BINDING])
def test_public_index_and_head_cannot_track_private_paths(private_pair, committed, relative) -> None:
    code, _ = private_pair
    path = code / relative
    if relative == "dev/tasks":
        path.unlink()
        path.mkdir()
        path = path / "private.md"
        path.write_text("private", encoding="utf-8")
    elif relative != storage.OWNER_BINDING:
        path.write_text("private", encoding="utf-8")
    storage.git(code, "add", "-f", relative)
    if committed:
        storage.git(code, "commit", "-qm", "unsafe public fixture")
        if relative != storage.OWNER_BINDING:
            path.unlink()  # A missing working file cannot hide a tracked blob.
    with pytest.raises(ValueError, match="publicly tracked"):
        storage.canonical_root(code)


@pytest.mark.parametrize("backend", ["advisory", "atomic"])
def test_private_lock_reservations_and_committed_identity(private_pair, backend) -> None:
    code, owner = private_pair
    if backend == "atomic":
        policy = code / ".git-workflow.yml"
        policy.write_text(policy.read_text().replace("mode: slot", "mode: lane"), encoding="utf-8")
        commit_all(code)
    before = (owner / "dev/tasks/.board.yml").read_bytes()
    with storage.locked(code) as locked_owner:
        assert locked_owner == owner
        with pytest.raises(board.ReservationLockTimeout):
            with storage.locked(owner, timeout=0.05):
                pytest.fail("public entry must hold the private owner's lock")
        note = records.create(locked_owner, "Private task", idea="Later")
    assert not (storage.common_dir(code) / "todoboard").exists()
    args = (["--", sys.executable, "-c", "pass"] if backend == "atomic" else ["--no-launch"])
    refused = launch(code, "task-start", "--task", "t001", "--type", "feat", *args)
    assert refused.returncode != 0
    assert "feat/t001" not in storage.git(code, "branch", "--list")
    commit_all(owner)
    note.write_text(note.read_text() + "\nUncommitted progress\n", encoding="utf-8")
    storage.require_committed(owner, note)
    with storage.locked(code) as locked_owner:
        (owner / "dev/tasks/.board.yml").write_bytes(before)
        assert storage.reserve(locked_owner, {"t001"}) == ("t002", 2)
    assert storage.read_fence(owner)["next_sequence"] == 3
    assert not storage.git(code, "status", "--porcelain")


@pytest.mark.parametrize("backend", ["advisory", "atomic"])
def test_distinct_owner_start_resume_and_landing(private_pair, backend, capsys) -> None:
    code, owner = private_pair
    ignore = code / ".gitignore"
    for relative in storage.BOARD_FILES:
        if relative == "dev/tasks":
            continue
        view = owner / relative
        if not view.exists():
            view.write_text("canonical view\n", encoding="utf-8")
        (code / relative).symlink_to(view)
        ignore.write_text(ignore.read_text() + f"/{relative}\n", encoding="utf-8")
    commit_all(code)
    if backend == "atomic":
        policy = code / ".git-workflow.yml"
        policy.write_text(policy.read_text().replace("mode: slot", "mode: lane")
                          + "integration_mode: self\n", encoding="utf-8")
        commit_all(code)
    with storage.locked(owner):
        note = records.create(owner, "Private task", idea="Later", branch="feat/t001")
    commit_all(owner)
    note.write_text(note.read_text() + "\nPreserve dirty progress\n", encoding="utf-8")
    owner_head, note_bytes = storage.git(owner, "rev-parse", "HEAD"), note.read_bytes()
    args = ["task-start", "--task", "t001", "--type", "feat"]
    args += (["--path", "source.txt", "--", sys.executable, "-c", "pass"]
             if backend == "atomic" else ["--no-launch"])
    started = launch(code, *args)
    assert started.returncode == 0, started.stderr
    allocation = json.loads(started.stdout)
    target = Path(allocation["worktree"])
    assert storage.canonical_root(target) == owner
    assert storage.primary_root(target) == code
    assert (target / storage.OWNER_BINDING).read_bytes() == (code / storage.OWNER_BINDING).read_bytes()
    assert cli.main(["--root", str(target), "list", "--view", "all", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["path"] == note.as_posix()
    resumed = launch(code, "task-resume", "t001", "--", sys.executable, "-c", "pass")
    assert resumed.returncode == 0, resumed.stderr
    assert cli.main(["--root", str(target), "worktrees", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["tracked"][0]["worktree"] == target.as_posix()
    # A changed binding or missing projection must also fail in a fresh process.
    binding = target / storage.OWNER_BINDING
    original = binding.read_bytes()
    binding.write_text(json.dumps({"root": str(code)}), encoding="utf-8")
    assert launch(code, "task-resume", "t001", "--", sys.executable, "-c", "pass").returncode != 0
    binding.write_bytes(original)
    (target / "source.txt").write_text("implemented\n", encoding="utf-8")
    if backend == "advisory":
        dirty = launch(code, "task-land", "t001", "--verify", f'"{sys.executable}" -c "pass"')
        assert dirty.returncode != 0 and "dirty" in dirty.stderr
    commit_all(target)
    source = storage.git(target, "rev-parse", "HEAD")
    assert not storage.git(target, "ls-tree", "--name-only", "HEAD", "--", *storage.BOARD_FILES)
    if backend == "atomic":
        done = launch(target, "task-done", "--claim", allocation["claim_id"],
                      "--validation", "fixture passed")
        assert done.returncode == 0, done.stderr
    verify = f'"{sys.executable}" -c "pass"'
    unrelated = code / "unrelated.txt"
    unrelated.write_text("preserve", encoding="utf-8")
    storage.git(code, "add", "unrelated.txt")
    staged = launch(code, "task-land", "t001", "--verify", verify)
    assert staged.returncode != 0 and "staged changes" in staged.stderr
    assert storage.git(code, "diff", "--cached", "--name-only") == "unrelated.txt"
    storage.git(code, "restore", "--staged", "unrelated.txt")
    unrelated.unlink()
    landed = launch(code, "task-land", "t001", "--verify", verify)
    assert landed.returncode == 0, landed.stderr
    storage.git(code, "merge-base", "--is-ancestor", source, "dev")
    assert (code / "source.txt").read_text() == "implemented\n"
    assert storage.git(owner, "rev-parse", "HEAD") == owner_head
    assert note.read_bytes() == note_bytes
    assert storage.canonical_root(target) == owner
    assert not storage.git(target, "status", "--porcelain")
    assert not storage.git(code, "status", "--porcelain")
    assert not storage.git(code, "branch", "--list", "feat/t001")


def test_private_guard_uses_public_candidate_refs(private_pair) -> None:
    code, owner = private_pair
    storage.git(code, "switch", "-c", "unsafe")
    (code / "dev/TODO.md").write_text("private view", encoding="utf-8")
    storage.git(code, "add", "-f", "dev/TODO.md")
    storage.git(code, "commit", "-qm", "unsafe candidate fixture")
    storage.git(code, "switch", "dev")
    with storage.locked(code):
        with pytest.raises(ValueError, match="private board paths"):
            projection.check_landing(code, "unsafe")
    assert launch(code, "merge-guarded", "unsafe").returncode != 0
    assert not (owner / "dev/TODO.md").read_text().startswith("private")


def test_removed_private_paths_cannot_enter_public_history(private_pair) -> None:
    code, _ = private_pair
    storage.git(code, "switch", "-c", "unsafe-history")
    view = code / "dev/TODO.md"
    view.write_text("private content", encoding="utf-8")
    commit_all(code)
    view.unlink()
    commit_all(code)
    storage.git(code, "switch", "dev")
    assert not storage.git(code, "diff", "--name-only", "HEAD", "unsafe-history")
    with pytest.raises(ValueError, match="Feature history contains private board paths"):
        projection.check_landing(code, "unsafe-history")
    assert launch(code, "merge-guarded", "unsafe-history").returncode != 0


def test_fresh_runtime_access_grants_private_owner_only(private_pair) -> None:
    code, owner = private_pair
    target = code.parent / "runtime-session"
    storage.git(code, "worktree", "add", "--no-checkout", "--detach", str(target))
    projection.prepare(code, target)
    environment = board.git_environment()
    environment["PYTHONPATH"] = str(Path(__file__).resolve().parents[2])
    for root, extends in ((code, ":read-only"), (owner, ":read-only"), (target, ":workspace")):
        result = subprocess.run(
            [sys.executable, "-m", "todoboard", "--root", str(root), "runtime-access"],
            cwd=root, env=environment, capture_output=True, text=True,
        )
        assert result.returncode == 0, result.stderr
        arguments = json.loads(result.stdout)
        profile = tomllib.loads(arguments[1])["permissions"]["todoboard"]
        assert profile["extends"] == extends
        assert profile["filesystem"] == {
            (owner / "dev/tasks").as_posix(): "write",
            (owner / "dev/TODO.md").as_posix(): "write",
            storage.state_dir(owner).as_posix(): "write",
        }
    assert not (storage.common_dir(code) / "todoboard").exists()


def test_optional_view_links_are_exact_and_ignored(private_pair) -> None:
    code, owner = private_pair
    target = code.parent / "view-session"
    storage.git(code, "worktree", "add", "--no-checkout", "--detach", str(target))
    projection.prepare(code, target)
    view = target / "dev/TODO.md"
    view.symlink_to(owner / "dev/TODO.md")
    excludes = Path(storage.git(target, "config", "--path", "--get", "core.excludesFile"))
    excludes.write_text(excludes.read_text() + "/dev/TODO.md\n", encoding="utf-8")
    projection.prepare(code, target)
    assert storage.canonical_root(target) == owner
    view.unlink()
    view.symlink_to(code / "source.txt")
    with pytest.raises(ValueError, match="incorrect board views"):
        storage.canonical_root(target)


def test_generated_binding_never_writes_through_foreign_parent(private_pair) -> None:
    code, _ = private_pair
    outside, seed, target = (code.parent / name for name in ("outside", "seed", "target"))
    outside.mkdir()
    storage.git(code, "worktree", "add", "--detach", str(seed))
    (seed / "dev").mkdir()
    (seed / "dev/reference").symlink_to(outside, target_is_directory=True)
    commit_all(seed)
    source = storage.git(seed, "rev-parse", "HEAD")
    storage.git(code, "worktree", "add", "--no-checkout", "--detach", str(target), source)
    with pytest.raises(ValueError, match="cannot traverse a link"):
        projection.prepare(code, target)
    assert not (outside / "private").exists()
