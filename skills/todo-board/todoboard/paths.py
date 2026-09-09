"""Runtime resolution of a project's ``dev/`` board root.

The root is the nearest ancestor of the working directory that contains a
``dev/tasks/`` directory. It is resolved from the current directory (or an
explicit override), never relative to this file's location — that is the
decoupling that lets the package run inside any host project.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


class RootNotFound(Exception):
    """No ancestor of the start directory contains ``dev/tasks/``."""


@dataclass(frozen=True)
class BoardPaths:
    """Resolved board locations under a project root."""

    root: Path
    tasks: Path
    log: Path
    todo: Path


def find_root(start: Path | str | None = None) -> Path:
    """Return the nearest ancestor of ``start`` containing ``dev/tasks/``.

    ``start`` defaults to the current working directory. Raises
    :class:`RootNotFound` if no such ancestor exists.
    """
    base = Path(start).resolve() if start is not None else Path.cwd().resolve()
    for candidate in (base, *base.parents):
        if (candidate / "dev" / "tasks").is_dir():
            return candidate
    raise RootNotFound(
        f"no dev/tasks/ found in {base} or any parent — "
        "run inside a project whose board lives under dev/, or pass --root"
    )


def resolve(root: Path | str | None = None, *, start: Path | str | None = None) -> BoardPaths:
    """Resolve board paths from an explicit ``root`` or by walking up from ``start``.

    ``root`` — if given, used directly (it must contain ``dev/tasks/``).
    ``start`` — where the walk-up begins when ``root`` is not given (default cwd).
    """
    if root is not None:
        base = Path(root).resolve()
        if not (base / "dev" / "tasks").is_dir():
            raise RootNotFound(f"{base} has no dev/tasks/ directory")
    else:
        base = find_root(start)
    return BoardPaths(
        root=base,
        tasks=base / "dev" / "tasks",
        log=base / "dev" / "LOG.md",
        todo=base / "dev" / "TODO.md",
    )
