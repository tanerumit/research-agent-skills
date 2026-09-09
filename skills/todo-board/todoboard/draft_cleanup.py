"""Safe linked-draft cleanup policy for task closure."""
from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath

from . import board

_WIKILINK_RE = re.compile(r"^\[\[([^\[\]]+)\]\]$")


@dataclass(frozen=True)
class CleanupPlan:
    """One eligible cleanup target or an explanation for preserving it."""

    target: Path | None
    preserved: str = ""


def plan(
    root: Path,
    tasks: Path,
    closing_note: Path,
    raw_doc: object,
) -> CleanupPlan:
    """Plan safe cleanup for a closing task's ``doc:`` field.

    Basename wikilinks resolve only into ``dev/drafts/``. Missing wikilinks
    are preserved because they may resolve to durable notes elsewhere. An
    existing draft shared by another open task is also preserved.

    Raises:
        FileNotFoundError: An explicit ``dev/drafts/`` path does not exist.
        ValueError: The field is not a safe repo-local Markdown draft target.
    """
    target, preserved = _resolve_doc(root, raw_doc)
    if target is None:
        return CleanupPlan(None, preserved)
    shared_by = _shared_links(root, tasks, closing_note, target)
    if shared_by:
        relative = target.relative_to(root).as_posix()
        reason = f"{relative} — still linked by {', '.join(shared_by)}"
        return CleanupPlan(None, reason)
    return CleanupPlan(target)


def is_tracked(root: Path, path: Path) -> bool:
    """Return whether ``path`` is present in the repository index."""
    relative = path.relative_to(root).as_posix()
    result = subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", relative],
        cwd=root,
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def _resolve_doc(root: Path, raw_doc: object) -> tuple[Path | None, str]:
    """Resolve a doc field to a safe draft target or preservation reason."""
    if raw_doc is None:
        return None, ""
    if not isinstance(raw_doc, str):
        raise ValueError("doc must be a string, a basename wikilink, or blank")
    doc = raw_doc.strip()
    if not doc:
        return None, ""

    wikilink = _WIKILINK_RE.fullmatch(doc)
    if wikilink:
        link = wikilink.group(1).split("|", 1)[0].split("#", 1)[0].strip()
        basename = PurePosixPath(link.replace("\\", "/"))
        if (
            not link
            or len(basename.parts) != 1
            or basename.name in {".", ".."}
            or PureWindowsPath(link).drive
        ):
            raise ValueError(
                "doc wikilinks must contain one draft basename, for example "
                "[[working-draft]]"
            )
        if basename.suffix and basename.suffix.lower() != ".md":
            raise ValueError("linked draft must be a Markdown (.md) file")
        filename = basename.name if basename.suffix else f"{basename.name}.md"
        relative = PurePosixPath("dev", "drafts", filename)
        target = _safe_path(root, relative)
        if not target.is_file():
            return None, f"{doc} — no matching {relative.as_posix()}"
        return target, ""

    relative = PurePosixPath(doc.replace("\\", "/"))
    windows_path = PureWindowsPath(doc)
    if (
        relative.is_absolute()
        or windows_path.is_absolute()
        or windows_path.drive
        or ".." in relative.parts
    ):
        raise ValueError("doc must not be absolute or traverse outside the repository")
    target = _safe_path(root, relative)
    if not target.is_file():
        raise FileNotFoundError(relative.as_posix())
    return target, ""


def _safe_path(root: Path, relative: PurePosixPath) -> Path:
    """Return a resolved Markdown path contained by repo-local ``dev/drafts/``."""
    if (
        len(relative.parts) < 3
        or relative.parts[:2] != ("dev", "drafts")
        or relative.suffix.lower() != ".md"
    ):
        raise ValueError("doc must point to a Markdown file under dev/drafts/")
    root = root.resolve()
    drafts = (root / "dev" / "drafts").resolve()
    target = (root / Path(*relative.parts)).resolve()
    try:
        drafts.relative_to(root)
        target.relative_to(drafts)
    except ValueError as exc:
        raise ValueError("doc resolves outside repo-local dev/drafts/") from exc
    return target


def _shared_links(
    root: Path,
    tasks: Path,
    closing_note: Path,
    target: Path,
) -> list[str]:
    """Return IDs of other open tasks that resolve to ``target``."""
    shared: list[str] = []
    for other in sorted(tasks.glob("t*.md")):
        if other == closing_note:
            continue
        try:
            meta = board.parse_meta(other.read_text(encoding="utf-8"))
            other_target, _ = _resolve_doc(root, meta.get("doc"))
        except (FileNotFoundError, ValueError):
            continue
        if other_target == target:
            shared.append(other.name.split("-", 1)[0])
    return shared
