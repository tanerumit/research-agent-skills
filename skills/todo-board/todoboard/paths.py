"""Runtime resolution of a project board root.

The root is the nearest ancestor with a board under ``dev/`` or
a vault system folder. Board discovery uses a tasks directory or a ledger,
and starts from the working directory unless the caller supplies a root.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


VAULT_BOARD_DIR = "99-system"
BOARD_DIRS = ("dev", "99-system/dev", VAULT_BOARD_DIR)
BOARD_NAMES = ("tasks", "TODO.md", "TODO.base", "LOG.md")
BOARD_METADATA_PATHS = tuple(f"{folder}/tasks/.board.yml" for folder in BOARD_DIRS)


class RootNotFound(Exception):
    """No ancestor of the start directory contains a board or ledger."""


@dataclass(frozen=True)
class BoardPaths:
    """Resolved board locations under a project root."""

    root: Path
    tasks: Path
    log: Path
    todo: Path


def dev_directory(root: Path) -> Path:
    """Find the board directory, defaulting to top-level dev."""
    top_level, nested, flat = (root / relative for relative in BOARD_DIRS)
    if any((flat / name).exists() or (flat / name).is_symlink() for name in BOARD_NAMES):
        if any((folder / name).exists() or (folder / name).is_symlink()
               for folder in (top_level, nested) for name in BOARD_NAMES):
            raise ValueError("Multiple board locations exist under dev, 99-system/dev, or 99-system")
        return flat
    if nested.exists() or nested.is_symlink():
        if top_level.exists() or top_level.is_symlink():
            raise ValueError("Both dev and 99-system/dev exist; select one development directory")
        return nested
    return top_level


def _has_board(root: Path) -> bool:
    """The ledger survives a checkout with zero tracked open notes."""
    dev = dev_directory(root)
    binding = root / "dev/reference/private/board-owner.json"
    return ((dev / "tasks").is_dir() or (dev / "LOG.md").is_file()
            or binding.exists() or binding.is_symlink() or (dev / "tasks").is_symlink())


def find_root(start: Path | str | None = None) -> Path:
    """Return the nearest ancestor of ``start`` containing a board or ledger.

    ``start`` defaults to the current working directory. Raises
    :class:`RootNotFound` if no such ancestor exists.
    """
    base = Path(start).resolve() if start is not None else Path.cwd().resolve()
    for candidate in (base, *base.parents):
        # Within a vault, the system directory is a layout component.
        if (candidate.name == VAULT_BOARD_DIR and (candidate.parent / ".git").exists()
                and not (candidate / ".git").exists()):
            continue
        if _has_board(candidate):
            return candidate
    raise RootNotFound(
        f"no tasks directory or board ledger found in {base} or any parent — "
        "run inside a project with a board, or pass --root"
    )


def resolve(root: Path | str | None = None, *, start: Path | str | None = None) -> BoardPaths:
    """Resolve board paths from an explicit ``root`` or by walking up from ``start``.

    ``root`` — if given, used directly (it must contain tasks or a ledger).
    ``start`` — where the walk-up begins when ``root`` is not given (default cwd).
    """
    if root is not None:
        base = Path(root).resolve()
        if not _has_board(base):
            raise RootNotFound(f"{base} has no tasks directory or board ledger")
    else:
        base = find_root(start)
    dev = dev_directory(base)
    return BoardPaths(
        root=base,
        tasks=dev / "tasks",
        log=dev / "LOG.md",
        todo=dev / "TODO.md",
    )
