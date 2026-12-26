"""Provision a central-board projection into a new, unpopulated Git worktree."""
from __future__ import annotations

import uuid
from pathlib import Path

from . import storage
from .paths import dev_directory


def preflight(primary: Path) -> None:
    """Test link privilege before worktree creation; never fall back to a junction."""
    storage.require_trunk(primary)
    owner = storage.canonical_root(primary)
    storage.require_trunk(owner)
    storage.metadata(owner)
    state = storage.state_dir(owner)
    if not state.is_dir():
        raise ValueError("Initialize the canonical board metadata directory before provisioning")
    link = state / f"link-probe-{uuid.uuid4().hex}"
    try:
        link.symlink_to(dev_directory(owner) / "tasks", target_is_directory=True)
        if not link.is_symlink():
            raise ValueError("Directory symlink support required")
    finally:
        if link.is_symlink():
            link.unlink()


def prepare(primary: Path, target: Path) -> None:
    """Configure sparse paths before checkout, then install the verified task link."""
    primary, target = primary.resolve(), target.resolve()
    storage.require_trunk(primary)
    owner = storage.canonical_root(primary)
    if primary == target or storage.common_dir(primary) != storage.common_dir(target):
        raise ValueError("Projection requires a linked worktree of this primary")
    dev = dev_directory(primary).relative_to(primary).as_posix()
    board_files = storage.board_files(dev)
    task_path = f"{dev}/tasks"
    destination = target / task_path
    if destination.is_symlink():
        storage.canonical_root(target)
        if owner == primary and any((target / path).exists() for path in board_files
                                    if path != task_path):
            raise ValueError("Projected worktree contains branch-local board views or ledger")
        if storage.git(target, "config", "--get", "core.sparseCheckout") != "true":
            raise ValueError("Projected worktree requires sparse checkout")
        ignored = storage.git(target, "check-ignore", "--no-index", task_path)
        if ignored != task_path:
            raise ValueError("Task projection must be excluded from branch staging")
        return
    if any(path.name != ".git" for path in target.iterdir()):
        raise ValueError("Projection requires a new --no-checkout worktree; reconcile existing content first")
    if owner != primary and (storage.git(target, "ls-tree", "--name-only", "HEAD", "--",
                                         *storage.ALL_BOARD_FILES, storage.OWNER_BINDING)):
        raise ValueError("Private board paths must not be publicly tracked")
    # A custom primary core.worktree needs a separately reviewed config migration.
    local_keys = storage.git(primary, "config", "--local", "--name-only", "--list").splitlines()
    if "core.worktree" in local_keys:
        raise ValueError("Migrate custom core.worktree before enabling worktreeConfig")
    storage.git(primary, "config", "extensions.worktreeConfig", "true")
    patterns = ["/*", *[f"!/{path}{'/' if path == task_path else ''}" for path in board_files]]
    storage.git(target, "sparse-checkout", "set", "--no-cone", *patterns)
    storage.git(target, "config", "--worktree", "sparse.expectFilesOutsideOfPatterns", "true")
    private = Path(storage.git(target, "rev-parse", "--absolute-git-dir"))
    inherited = ""
    keys = storage.git(primary, "config", "--name-only", "--list").splitlines()
    if "core.excludesfile" in [key.lower() for key in keys]:
        path = Path(storage.git(primary, "config", "--path", "--get", "core.excludesFile"))
        if not path.is_absolute():
            path = primary / path
        if path.exists():
            inherited = path.read_text(encoding="utf-8")
    excludes = private / "todoboard-excludes"
    excludes.write_text(inherited + f"\n/{task_path}\n/{storage.OWNER_BINDING}\n",
                        encoding="utf-8", newline="\n")
    storage.git(target, "config", "--worktree", "core.excludesFile", str(excludes))
    storage.git(target, "read-tree", "-mu", "HEAD")
    if owner != primary:
        binding = target / storage.OWNER_BINDING
        if binding.resolve() != binding:
            raise ValueError("Generated private board binding cannot traverse a link")
        binding.parent.mkdir(parents=True, exist_ok=True)
        binding.write_bytes((primary / storage.OWNER_BINDING).read_bytes())
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.symlink_to(dev_directory(owner) / "tasks", target_is_directory=True)
    storage.canonical_root(target)
    if storage.git(target, "status", "--porcelain"):
        raise ValueError("New projected worktree is unexpectedly dirty; retained for inspection")


def check_landing(primary: Path, source: str, candidate: str | None = None) -> None:
    """Refuse branch board deltas even when Git would merge them cleanly."""
    storage.require_trunk(primary)
    owner = storage.canonical_root(primary)
    if owner != primary:
        if storage.git(primary, "log", "--format=%H", "--full-history", f"HEAD..{source}", "--",
                       *storage.ALL_BOARD_FILES, storage.OWNER_BINDING):
            raise ValueError("Feature history contains private board paths; reconcile explicitly")
        for ref in (source, candidate):
            if ref and storage.git(primary, "ls-tree", "--name-only", ref, "--",
                                   *storage.ALL_BOARD_FILES, storage.OWNER_BINDING):
                raise ValueError("Private board paths must not be publicly tracked")
    board_files = storage.ALL_BOARD_FILES
    base = storage.git(primary, "merge-base", "HEAD", source)
    changed = storage.git(primary, "diff", "--name-only", "--no-renames",
                          base, source, "--", *board_files)
    if changed:
        raise ValueError("Feature branch changes canonical board paths; reconcile explicitly:\n" + changed)
    if candidate:
        changed = storage.git(primary, "diff", "--name-only", "HEAD", candidate,
                              "--", *board_files)
        if changed:
            raise ValueError("Candidate merge tree differs from canonical board")
