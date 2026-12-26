"""Shared fixtures for the todoboard package tests.

The tests build a throwaway git repo under ``tmp_path`` with a ``dev/tasks/``
board and point the package at it via ``--root`` (the real portability path)
or the ``BoardPaths`` resolver. Nothing here touches a host repo's board.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from todoboard import persistent, storage
from todoboard.board import git_environment

LOG_STUB = (
    "# LOG\n\n"
    "| Closed | ID | Item | Area |\n"
    "| ------ | -- | ---- | ---- |\n"
)


def init_repo(path: Path) -> None:
    """Initialise a minimal git repo for the temp board."""
    subprocess.run(["git", "init", "-q"], cwd=path, check=True, env=git_environment())
    subprocess.run(["git", "config", "user.email", "t@e.st"], cwd=path, check=True, env=git_environment())
    subprocess.run(["git", "config", "user.name", "test"], cwd=path, check=True, env=git_environment())


def write_note(tasks: Path, stem: str, *, queue=None, area: str = "dev",
               title: str | None = None, extra: str = "") -> Path:
    """Write a todo-item note under ``tasks``. ``queue`` None → bare ``queue:``."""
    q = f'queue: "{queue}"\n' if queue is not None else "queue:\n"
    note = tasks / f"{stem}.md"
    note.write_text(
        f"---\ntitle: {title or stem}\ntype: todo-item\narea: {area}\n{q}{extra}---\nbody\n",
        encoding="utf-8",
    )
    return note


@pytest.fixture
def board_repo(tmp_path: Path) -> Path:
    """A temp git repo with an unadopted ``dev/tasks/`` board and a seeded LOG.md."""
    init_repo(tmp_path)
    (tmp_path / "dev" / "tasks").mkdir(parents=True)
    (tmp_path / "dev" / "LOG.md").write_text(LOG_STUB, encoding="utf-8")
    return tmp_path


def initialize(root: Path) -> None:
    """Adopt the board at ``root``: workflow policy, committed schema-2 metadata and a fresh fence."""
    trunk = storage.git(root, "symbolic-ref", "--short", "HEAD")
    (root / ".git-workflow.yml").write_text(f"trunk: {trunk}\nworktree_policy: always\n", encoding="utf-8")
    (root / "dev/tasks/.board.yml").write_text(
        "schema_version: 2\nnext_sequence: 1\n", encoding="utf-8")
    commit_all(root)
    storage.state_dir(root).mkdir()
    with storage.locked(root):
        storage.initialize_fence(root, new_clone=True, reason="fresh test clone")


@pytest.fixture
def adopted_repo(board_repo: Path) -> Path:
    """``board_repo`` adopted as a schema-2 board, the only contract board commands accept."""
    initialize(board_repo)
    return board_repo


def cells(line: str) -> list[str]:
    """The cell contents of a Markdown table row, padding stripped.

    Rendered tables are column-padded so Obsidian's formatter has nothing to
    rewrite, which makes every width a function of the longest cell in its
    column. Assert on cells rather than on the whole line, or a test breaks
    whenever an unrelated row grows a longer title.
    """
    return [c.strip() for c in line.split("|")[1:-1]]


def row_for(text: str, needle: str) -> list[str]:
    """Cells of the first table row containing ``needle``."""
    return cells(next(ln for ln in text.splitlines()
                      if ln.startswith("|") and needle in ln))


def header_of(text: str, after: str = "# TODO") -> list[str]:
    """Cells of the header row of the table following the ``after`` heading."""
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.strip() == after)
    return cells(next(ln for ln in lines[start:] if ln.startswith("|")))


def commit_all(path: Path) -> None:
    subprocess.run(["git", "add", "-A"], cwd=path, check=True, env=git_environment())
    subprocess.run(["git", "commit", "-qm", "seed"], cwd=path, check=True, env=git_environment())


def render_view(root: Path) -> str:
    """Write the board's canonical Work view (``dev/TODO.md``) and return its text."""
    persistent.render_work(root, force=True)
    return (root / "dev" / "TODO.md").read_text(encoding="utf-8")
