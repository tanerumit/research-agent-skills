"""Canonical identity and durable sequential reservations for adopted boards."""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

import yaml
from .paths import BOARD_DIRS, BOARD_NAMES, dev_directory

from . import board
from .lifecycle import atomic_write

SCHEMA_VERSION = 2
OWNER_BINDING = "dev/reference/private/board-owner.json"


def board_files(dev_relative: str) -> tuple[str, ...]:
    """Git pathspecs for the tasks, generated views, and historical ledger."""
    return tuple(f"{dev_relative}/{name}" for name in BOARD_NAMES)


BOARD_FILES = board_files("dev")
ALL_BOARD_FILES = tuple(path for folder in BOARD_DIRS for path in board_files(folder))


def git(root: Path, *args: str) -> str:
    """Run Git against exactly the supplied checkout."""
    result = subprocess.run(["git", *args], cwd=root, capture_output=True,
                            text=True, encoding="utf-8", env=board.git_environment())
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout.strip()


def common_dir(root: Path) -> Path:
    """Return the common Git metadata directory, shared by all worktrees."""
    return Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"))


def state_dir(root: Path) -> Path:
    """Dedicated writable metadata subtree; never grant all common Git metadata."""
    path = common_dir(root) / "todoboard"
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ValueError("Board metadata directory cannot be a link")
    return path


def primary_root(root: Path) -> Path:
    """Return the primary of the supplied code repository, without following board links."""
    records = git(root, "worktree", "list", "--porcelain").split("\n\n")
    first = records[0].splitlines()
    if not first or not first[0].startswith("worktree ") or "bare" in first:
        raise ValueError("A non-bare primary checkout is required")
    primary = Path(first[0][9:]).resolve()
    if common_dir(primary) != common_dir(root):
        raise ValueError("Board target belongs to another Git repository")
    return primary


def _binding(root: Path) -> Path:
    """Read the sole explicit, machine-local administrative ownership contract."""
    path = root / OWNER_BINDING
    if path.resolve() != path or not path.is_file():
        raise ValueError("Private board binding must be an ordinary local file")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError("Invalid private board binding") from exc
    if (not isinstance(value, dict) or set(value) != {"root"}
            or not isinstance(value["root"], str) or not Path(value["root"]).is_absolute()):
        raise ValueError("Private board binding requires exactly one absolute root")
    owner = Path(value["root"]).resolve(strict=True)
    if (git(root, "ls-files", "--", OWNER_BINDING)
            or git(root, "ls-tree", "--name-only", "HEAD", "--", OWNER_BINDING)):
        raise ValueError("Private board binding must not be publicly tracked")
    if git(root, "check-ignore", "--no-index", OWNER_BINDING) != OWNER_BINDING:
        raise ValueError("Private board binding must be ignored")
    return owner


def _private_projection(root: Path, owner: Path) -> None:
    """Reject public board content and require the exact administrative task symlink."""
    if (git(root, "ls-files", "--", *ALL_BOARD_FILES)
            or git(root, "ls-tree", "--name-only", "HEAD", "--", *ALL_BOARD_FILES)):
        raise ValueError("Private board paths must not be publicly tracked")
    link = root / "dev/tasks"
    if (not link.is_symlink() or link.resolve() != dev_directory(owner) / "tasks"
            or getattr(link, "is_junction", lambda: False)()):
        raise ValueError("Missing or incorrect canonical tasks directory symlink")
    for relative in BOARD_FILES:
        if relative == "dev/tasks":
            continue
        view = root / relative
        if view.exists() or view.is_symlink():
            if (not view.is_symlink() or view.resolve() != dev_directory(owner) / view.name
                    or not (dev_directory(owner) / view.name).is_file()):
                raise ValueError("Public checkout contains duplicate or incorrect board views or ledger")
            if git(root, "check-ignore", "--no-index", relative) != relative:
                raise ValueError("Canonical view links must be excluded from branch staging")
    if git(root, "check-ignore", "--no-index", "dev/tasks") != "dev/tasks":
        raise ValueError("Task projection must be excluded from branch staging")


def canonical_root(root: Path) -> Path:
    """Resolve the same-repo board or an explicitly bound private primary owner."""
    root = root.resolve()
    primary = primary_root(root)
    binding = primary / OWNER_BINDING
    if binding.exists() or binding.is_symlink():
        owner = _binding(primary)
        if owner != primary_root(owner) or common_dir(owner) == common_dir(primary):
            raise ValueError("Private board owner must be a distinct repository's primary checkout")
        if (owner / OWNER_BINDING).exists() or (owner / OWNER_BINDING).is_symlink():
            raise ValueError("Private board ownership cannot be chained")
        dev = dev_directory(owner)
        target = dev / "tasks"
        if (dev.resolve() != dev or target.resolve() != target
                or not target.is_dir()):
            raise ValueError("Canonical tasks must be an ordinary directory")
        require_trunk(owner)
        metadata(owner)
        _private_projection(primary, owner)
        if root != primary:
            if _binding(root) != owner:
                raise ValueError("Session private board binding disagrees with code primary")
            _private_projection(root, owner)
        return owner
    if (root / OWNER_BINDING).exists() or (root / OWNER_BINDING).is_symlink():
        raise ValueError("Private board binding is missing from the code primary")
    dev = dev_directory(primary)
    target = dev / "tasks"
    if dev.resolve() != dev or target.resolve() != target:
        raise ValueError("Canonical tasks must be an ordinary directory")
    if root != primary:
        link = root / target.relative_to(primary)
        if not link.is_symlink() or link.resolve() != target:
            raise ValueError("Missing or incorrect canonical tasks directory symlink")
        if getattr(link, "is_junction", lambda: False)():
            raise ValueError("Task projection cannot be a junction")
    return primary


def require_trunk(root: Path) -> None:
    """Validate the configured trunk and refuse unresolved Git operations."""
    config = root / ".git-workflow.yml"
    data = yaml.safe_load(config.read_text(encoding="utf-8")) if config.exists() else {}
    trunk = data.get("trunk") if isinstance(data, dict) else None
    if not isinstance(trunk, str) or not trunk.strip():
        raise ValueError("Set an explicit trunk in .git-workflow.yml before adoption")
    posture = data.get("worktree_policy", "always" if data.get("mode") in {"slot", "lane"} else None)
    if (dev_directory(root) / "tasks/.board.yml").exists() and posture not in {"always", "concurrent"}:
        raise ValueError("Adopted board requires worktree_policy: always or concurrent")
    if git(root, "symbolic-ref", "--short", "HEAD") != trunk:
        raise ValueError("Canonical board requires the primary checkout on configured trunk")
    private = Path(git(root, "rev-parse", "--absolute-git-dir"))
    if any((private / name).exists() for name in
           ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")):
        raise ValueError("Finish the primary Git operation before board mutation")
    if git(root, "ls-files", "--unmerged", "--",
           *board_files(dev_directory(root).relative_to(root).as_posix())):
        raise ValueError("Resolve the canonical board index before mutation")


@contextmanager
def locked(root: Path, *, timeout: float = 10.0) -> Iterator[Path]:
    """Hold a kernel lock; process death releases it, elapsed time never steals it."""
    primary = canonical_root(root)
    path = state_dir(primary) / "mutation.lock"
    deadline = time.monotonic() + timeout
    with path.open("a+b") as stream:
        stream.seek(0, os.SEEK_END)
        if stream.tell() == 0:
            stream.write(b"\0")
            stream.flush()
        while True:
            try:
                stream.seek(0)
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError as exc:
                if time.monotonic() >= deadline:
                    raise board.ReservationLockTimeout(str(path)) from exc
                time.sleep(0.05)
        try:
            require_trunk(primary)
            yield primary
        finally:
            stream.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def metadata(root: Path) -> dict:
    """Require valid tracked allocation state; never reconstruct it silently."""
    try:
        value = yaml.safe_load((dev_directory(root) / "tasks/.board.yml").read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise ValueError("Missing/corrupt board metadata; explicit recovery required") from exc
    if not isinstance(value, dict) or value.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Unsupported board schema")
    if type(value.get("next_sequence")) is not int or value["next_sequence"] < 1:
        raise ValueError("Invalid board allocation floor")
    names = value.get("names", [])
    if not isinstance(names, list) or not all(
            isinstance(name, str) and re.fullmatch(r"[\w.-]+", name) for name in names):
        raise ValueError("Invalid board names; list this project's own names, such as [infrastructure]")
    return value


def fence_path(root: Path) -> Path:
    """Machine-local reservation high-water mark, outside checkout rollback."""
    return state_dir(root) / "todoboard-id-floor.json"


def read_fence(root: Path) -> dict:
    """Refuse missing or corrupt clone state, including on a clean checkout."""
    try:
        value = json.loads(fence_path(root).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Missing/corrupt ID fence; explicit initialization or recovery required") from exc
    if (not isinstance(value, dict) or value.get("schema_version") != SCHEMA_VERSION
            or type(value.get("next_sequence")) is not int or value["next_sequence"] < 1):
        raise ValueError("Invalid ID fence; explicit recovery required")
    return value


def initialize_fence(root: Path, *, new_clone: bool, reason: str) -> None:
    """Initialize only after explicit new-clone assertion, under the board lock."""
    require_trunk(root)
    state = metadata(root)
    if not new_clone or not reason.strip():
        raise ValueError("Explicit new-clone assertion and reason required; otherwise recover")
    if fence_path(root).exists():
        raise ValueError("Fence already exists; never reset it")
    if git(root, "status", "--porcelain", "--untracked-files=all", "--ignored", "--",
           *board_files(dev_directory(root).relative_to(root).as_posix())):
        raise ValueError("New-clone initialization requires a clean board, including ignored files")
    value = {"schema_version": SCHEMA_VERSION, "next_sequence": state["next_sequence"],
             "initialized_at": datetime.now(timezone.utc).isoformat(),
             "reason": reason.strip(), "source_commit": git(root, "rev-parse", "HEAD")}
    atomic_write(fence_path(root), json.dumps(value, indent=2) + "\n")


def reserve(root: Path, occupied: set[str]) -> tuple[str, int]:
    """Burn a sequence before publishing a note; caller holds the board lock."""
    require_trunk(root)
    state, fence = metadata(root), read_fence(root)
    sequence = max(state["next_sequence"], fence["next_sequence"])
    while f"t{sequence:03d}" in occupied:
        sequence += 1
    fence["next_sequence"] = sequence + 1
    atomic_write(fence_path(root), json.dumps(fence, indent=2) + "\n")
    state["next_sequence"] = sequence + 1
    atomic_write(dev_directory(root) / "tasks/.board.yml", yaml.safe_dump(state, sort_keys=False))
    return f"t{sequence:03d}", sequence


def require_committed(root: Path, note: Path) -> None:
    """Check the original committed identity, not later uncommitted progress."""
    require_trunk(root)
    relative = note.relative_to(root).as_posix()
    committed = board.parse_meta(git(root, "show", f"HEAD:{relative}") + "\n")
    sequence = committed.get("sequence")
    if sequence is None:
        return
    identifier = note.name.split("-", 1)[0]
    if type(sequence) is not int or sequence < 1 or identifier != f"t{sequence:03d}":
        raise ValueError("Committed task identity disagrees with sequence")
    state_path = (dev_directory(root) / "tasks/.board.yml").relative_to(root).as_posix()
    state = yaml.safe_load(git(root, "show", f"HEAD:{state_path}"))
    if type(state.get("next_sequence")) is not int or state["next_sequence"] <= sequence:
        raise ValueError("Commit the note and advanced allocation floor together before task start")
