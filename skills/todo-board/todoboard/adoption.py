"""Explicit initial adoption; preserve legacy identities, notes and history."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml
from .paths import BOARD_DIRS, BOARD_METADATA_PATHS, dev_directory

from . import lifecycle, records, storage


def inventory(root: Path) -> dict:
    """Inventory live and historical IDs without creating or moving anything."""
    root = storage.canonical_root(root)
    storage.require_trunk(root)
    items = records.load(dev_directory(root) / "tasks")
    occupied = {item.item_id for item in items}
    task_paths = [f"{directory}/tasks" for directory in BOARD_DIRS]
    history = storage.git(root, "log", "--all", "--format=", "--name-only", "--", *task_paths)
    for line in history.splitlines():
        directory, _, relative = line.partition("/tasks/")
        match = re.match(rf"({records.IDENTIFIER})(?:-|/)", relative)
        if directory in BOARD_DIRS and match:
            occupied.add(match.group(1))
    commits = storage.git(root, "log", "--all", "--format=%H", "--", "dev/LOG.md").splitlines()
    for commit in commits:
        # A deletion commit has no ledger blob. Its parent remains in the history walk.
        if not storage.git(root, "ls-tree", "--name-only", commit, "--", "dev/LOG.md"):
            continue
        text = storage.git(root, "show", f"{commit}:dev/LOG.md")
        occupied.update(re.findall(rf"\|\s*({records.IDENTIFIER})\s*\|", text))
    sequences = [item.meta["sequence"] for item in items if "sequence" in item.meta]
    for identifier in occupied:
        # The former producer issued ten-digit minute IDs and six-digit letter IDs.
        if re.fullmatch(r"t(?:\d{10}[a-z]?|\d{6}[a-z])", identifier):
            continue
        if not re.fullmatch(r"t\d{3,}", identifier):
            raise ValueError(f"Ambiguous historical identity: {identifier}")
        sequences.append(int(identifier[1:]))
    return {"schema_version": storage.SCHEMA_VERSION,
            "next_sequence": max(sequences, default=0) + 1,
            "existing_ids": sorted(occupied), "live_records": len(items),
            "source_commit": storage.git(root, "rev-parse", "HEAD")}


def apply(root: Path, *, reason: str, evidence: Path) -> dict:
    """Adopt only with explicit policy, clean tracked board and projection evidence."""
    root = storage.canonical_root(root)
    if not reason.strip() or not evidence.is_file():
        raise ValueError("Adoption needs a reason and an existing reviewed projection-evidence file")
    config = yaml.safe_load((root / ".git-workflow.yml").read_text(encoding="utf-8"))
    posture = config.get("worktree_policy", "always" if config.get("mode") in {"slot", "lane"} else None)
    if posture not in {"always", "concurrent"}:
        raise ValueError("Configure concurrent or always worktree isolation before adoption")
    if storage.git(root, "diff", "HEAD", "--name-only", "--", *storage.board_files(dev_directory(root).relative_to(root).as_posix())):
        raise ValueError("Commit canonical board changes before adoption")
    if (dev_directory(root) / "tasks/.board.yml").exists() or storage.fence_path(root).exists():
        raise ValueError("Board already adopted or partially initialized; use explicit recovery")
    if storage.git(root, "log", "--all", "--format=%H", "--", *BOARD_METADATA_PATHS):
        raise ValueError("Prior adoption exists in history; recover instead of reinitializing")
    storage.state_dir(root).mkdir(exist_ok=True)
    with storage.locked(root):
        report = inventory(root)
        fence = {"schema_version": storage.SCHEMA_VERSION,
                 "next_sequence": report["next_sequence"], "reason": reason.strip(),
                 "initialized_at": datetime.now(timezone.utc).isoformat(),
                 "source_commit": report["source_commit"], "initialization": "legacy-adoption"}
        lifecycle.atomic_write(storage.fence_path(root), json.dumps(fence, indent=2) + "\n")
        state = {key: report[key] for key in ("schema_version", "next_sequence")}
        lifecycle.atomic_write(dev_directory(root) / "tasks/.board.yml", yaml.safe_dump(state, sort_keys=False))
    return report
