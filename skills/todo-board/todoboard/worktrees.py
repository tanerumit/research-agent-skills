"""Reconcile portable task ``branch`` metadata with live Git worktrees."""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

from .board import Item


@dataclass(frozen=True)
class Worktree:
    """One registered Git worktree discovered at runtime."""

    path: Path
    branch: str


def discover(root: Path) -> list[Worktree]:
    """Return linked worktrees, excluding the primary checkout.

    Paths are runtime evidence only. Task notes store the portable branch ref,
    never a machine-specific worktree path.
    """
    result = subprocess.run(
        ["git", "worktree", "list", "--porcelain"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        return []

    records: list[Worktree] = []
    path: Path | None = None
    branch = ""
    for line in [*result.stdout.splitlines(), ""]:
        if line.startswith("worktree "):
            path = Path(line[9:]).resolve()
            branch = ""
        elif line.startswith("branch refs/heads/"):
            branch = line.removeprefix("branch refs/heads/")
        elif not line and path is not None:
            records.append(Worktree(path=path, branch=branch))
            path = None

    return records[1:] if records else []


def reconcile(root: Path, items: list[Item]) -> dict[str, list[dict]]:
    """Compare live linked worktrees with open task ``branch`` fields."""
    live = discover(root)
    tasks_by_branch: dict[str, list[Item]] = {}
    for item in items:
        if item.branch:
            tasks_by_branch.setdefault(item.branch, []).append(item)

    live_branches = {worktree.branch for worktree in live if worktree.branch}
    tracked: list[dict] = []
    untracked: list[dict] = []

    for worktree in live:
        matches = tasks_by_branch.get(worktree.branch, [])
        row: dict = {
            "branch": worktree.branch,
            "worktree": worktree.path.as_posix(),
        }
        if matches:
            row["tasks"] = [item.item_id for item in matches]
            tracked.append(row)
        else:
            untracked.append(row)

    missing = [
        {"branch": branch, "task": item.item_id}
        for branch, branch_items in tasks_by_branch.items()
        if branch not in live_branches
        for item in branch_items
    ]
    return {
        "tracked": tracked,
        "untracked_worktrees": untracked,
        "missing_worktrees": missing,
    }
