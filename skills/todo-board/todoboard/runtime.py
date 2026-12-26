"""Narrow runtime access for the canonical board, without granting its parent."""
from __future__ import annotations

import json
from pathlib import Path

from . import persistent, storage
from .paths import dev_directory


def codex_arguments(root: Path) -> list[str]:
    """Return an ephemeral named profile; no user configuration is rewritten."""
    if not persistent.adopted(root):
        return []
    primary = storage.canonical_root(root)
    storage.require_trunk(primary)
    storage.metadata(primary)
    storage.read_fence(primary)
    view = dev_directory(primary) / "TODO.md"
    if not view.is_file() or view.is_symlink():
        raise ValueError("Provision the ordinary canonical TODO.md before runtime launch")
    # Main is a board-maintenance surface. Implementation worktrees keep their
    # own workspace write permission while adding only three canonical targets.
    parent = ":read-only" if root.resolve() == storage.primary_root(root) else ":workspace"
    paths = (dev_directory(primary) / "tasks", view, storage.state_dir(primary))
    entries = ",".join(f'{json.dumps(path.as_posix())}="write"' for path in paths)
    profile = f'permissions.todoboard={{extends="{parent}",filesystem={{{entries}}}}}'
    # -P belongs to `codex sandbox`, not the interactive/exec CLI.
    return ["-c", profile, "-c", 'default_permissions="todoboard"']
