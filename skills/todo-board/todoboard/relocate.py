"""Move closed task folders under ``dev/tasks/_completed/`` and keep links resolving.

Closing moves ``dev/tasks/<id>/`` to ``dev/tasks/_completed/<id>/``; reopening moves it
back. The move rewrites relative Markdown links and root-relative ``dev/tasks/<id>/``
mentions in the board owner's tracked Markdown, and recomputes relative links inside
the moved folder. Closure history and the frontmatter ``result`` are never rewritten.
References from other repositories are not rewritten, and neither is a mention under
another project's name, such as ``knowledge:dev/tasks/t010/``: the same number on
another board is another task. ``names`` in ``.board.yml`` lists this project's own.
"""
from __future__ import annotations

import os
import re
from collections.abc import Callable
from functools import partial
from pathlib import Path, PurePosixPath

from . import board, lifecycle, storage
from .paths import dev_directory

from .records import _NOTE, COMPLETED
_INLINE = re.compile(r"(\]\()([^)\s]+)(\))")
_REFERENCE = re.compile(r"(?m)^(\s{0,3}\[[^\]]+\]:\s*)(\S+)")
_SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
_SKIP_PARTS = {".tmp", ".git"}

Mapper = Callable[[PurePosixPath], "PurePosixPath | None"]
Mentions = list[tuple[re.Pattern[str], str]]


def completed_dir(tasks: Path) -> Path:
    return tasks / COMPLETED


def home(tasks: Path, identifier: str, *, closed: bool) -> Path:
    """Folder a task should occupy for its state."""
    return completed_dir(tasks) / identifier if closed else tasks / identifier


def _posix(path: Path, root: Path) -> PurePosixPath:
    return PurePosixPath(path.relative_to(root).as_posix())


def _normalize(path: PurePosixPath) -> PurePosixPath:
    return PurePosixPath(os.path.normpath(str(path)).replace("\\", "/"))


def _relink(target: str, file_old: PurePosixPath, file_new: PurePosixPath, mapped: Mapper) -> str:
    """Return a relative link target rewritten for the move, or unchanged."""
    if not target or target.startswith(("#", "/", "<")) or _SCHEME.match(target):
        return target
    path, sep, anchor = target.partition("#")
    if not path:
        return target
    resolved = _normalize(file_old.parent / path)
    destination = mapped(resolved)
    if destination is None and file_old == file_new:
        return target
    rewritten = os.path.relpath(str(destination or resolved), str(file_new.parent)).replace("\\", "/")
    if path.endswith("/") and not rewritten.endswith("/"):
        rewritten += "/"
    return target if rewritten == path else rewritten + sep + anchor


def _mention(path: str, names: list[str]) -> re.Pattern[str]:
    """Match a root-relative `path`, as in `dev/tasks/t013/x.md` or `doc: dev/tasks/t013/x.md`,
    with no project name before it or with one of `names`."""
    own = "".join(rf"|(?<![\w./-]){re.escape(name)}:" for name in names)
    return re.compile(rf"((?<![\w./:-]){own}){re.escape(path)}")


def _rewrite(text: str, file_old: PurePosixPath, file_new: PurePosixPath, mapped: Mapper,
             mentions: Mentions) -> str:
    text = _INLINE.sub(lambda m: m.group(1) + _relink(m.group(2), file_old, file_new, mapped)
                       + m.group(3), text)
    text = _REFERENCE.sub(lambda m: m.group(1) + _relink(m.group(2), file_old, file_new, mapped), text)
    for pattern, after in mentions:
        text = pattern.sub(rf"\g<1>{after}", text)
    return text


def _rewrite_note(text: str, file_old: PurePosixPath, file_new: PurePosixPath, mapped: Mapper,
                  mentions: Mentions) -> str:
    """Rewrite a task note but keep its closure history and, once closed, all frontmatter except `doc:`."""
    prefix, _ = lifecycle.read_history(text)
    front = board._FRONTMATTER_RE.match(prefix + "\n")
    if front is None:
        return _rewrite(text, file_old, file_new, mapped, mentions)
    if re.search(r"(?m)^result:", front.group(1)):
        head = re.sub(r"(?m)^(doc:[ \t]*)(\S+)$",
                      lambda m: m.group(1) + _rewrite(m.group(2), file_old, file_new, mapped, mentions),
                      front.group(0))
    else:
        head = _rewrite(front.group(0), file_old, file_new, mapped, mentions)
    body = _rewrite(prefix[front.end():], file_old, file_new, mapped, mentions)
    return head + body + text[len(prefix):]


def _markdown_files(root: Path, extra: list[Path]) -> list[Path]:
    tracked = storage.git(root, "ls-files", "-z", "--", "*.md").split("\0")
    files = {root / name for name in tracked if name} | set(extra)
    # Board notes moved earlier but not yet committed are untracked at their new path.
    tasks = dev_directory(root) / "tasks"
    files.update(path for path in tasks.rglob("*.md")
                 if not _SKIP_PARTS.intersection(path.relative_to(tasks).parts))
    generated = dev_directory(root) / "TODO.md"
    return sorted(path for path in files
                  if path != generated and path.is_file() and not path.is_symlink())


def move(root: Path, identifier: str, *, closed: bool) -> tuple[Path, list[str]]:
    """Move one task to its state's folder; return the new folder and rewritten files.

    Idempotent: a task already in place only gets the link updates an earlier attempt
    left undone. A flat legacy note and its optional ID folder move together at closure;
    while open, a flat note without a folder stays in ``tasks``. The folder moves before any
    link is rewritten, so a refused move changes no file. Files that cannot be written are
    named in a ValueError after all others are updated. Caller holds the board lock and
    renders afterwards.
    """
    tasks = dev_directory(root) / "tasks"
    source = home(tasks, identifier, closed=not closed)
    destination = home(tasks, identifier, closed=closed)
    flat_notes = sorted(tasks.glob(f"{identifier}-*.md"))
    flat = flat_notes if closed else []
    in_place = not source.is_dir() and not flat
    if in_place and not destination.is_dir():
        if flat_notes:
            return tasks, []
        raise ValueError(f"No task folder for {identifier}")
    for path in (source, completed_dir(tasks), *flat):
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError("Task folders and notes cannot be links")
    if destination.exists() and not in_place:
        raise ValueError(f"{identifier} exists in both open and completed locations; reconcile first")
    old, new = _posix(source, root), _posix(destination, root)
    # Once in place, whether the note used to be flat is no longer visible, so its flat path counts too.
    was_flat = destination.glob(f"{identifier}-*.md") if in_place and closed else flat
    flat_map = {_posix(tasks / note.name, root): new / note.name for note in was_flat}

    def mapped(path: PurePosixPath) -> PurePosixPath | None:
        if path in flat_map:
            return flat_map[path]
        if path == old:
            return new
        try:
            return new / path.relative_to(old)
        except ValueError:
            return None

    def unfinished(path: PurePosixPath, folder: PurePosixPath) -> PurePosixPath | None:
        """Target of a moved file's link that resolves only from the folder's old location."""
        if (root / path).exists():
            return None
        before = _normalize(old / folder.relative_to(new) / os.path.relpath(path, folder))
        target = mapped(before) or before
        return target if (root / target).exists() else None

    names = storage.metadata(root).get("names", [])
    mentions = [(_mention(before, names), after) for before, after in
                [(f"{old}/", f"{new}/"), *((str(a), str(b)) for a, b in flat_map.items())]]
    members = list(flat)
    if source.is_dir():
        members += [path for path in source.rglob("*.md")
                    if not _SKIP_PARTS.intersection(path.relative_to(source).parts)]
    changes: list[tuple[PurePosixPath, str]] = []
    for path in _markdown_files(root, members):
        file_old = _posix(path, root)
        file_new = mapped(file_old) or file_old
        mapper = mapped
        if in_place and new in file_new.parents:
            mapper = partial(unfinished, folder=file_new.parent)
        # A file in another encoding keeps its undecodable bytes instead of refusing every move.
        text = path.read_text(encoding="utf-8", errors="surrogateescape")
        name = _NOTE.fullmatch(path.name)
        is_note = name and path.parent in (tasks, *(home(tasks, name[1], closed=state) for state in (False, True)))
        changed = (_rewrite_note if is_note else _rewrite)(text, file_old, file_new, mapper, mentions)
        if changed != text:
            changes.append((file_new, changed))
    # Move before writing any link. Windows refuses to rename a folder another program holds
    # open; nothing is rewritten then, so the links still resolve and a rerun starts clean.
    destination.parent.mkdir(exist_ok=True)
    try:
        if source.is_dir():
            os.replace(source, destination)
        elif not in_place:
            destination.mkdir()
        for note in flat:
            os.replace(note, destination / note.name)
    except OSError as exc:
        raise ValueError(f"Could not move {identifier} to {new}/ ({exc}). No link was changed; close "
                         "any program using the task folder, then rerun the command") from exc
    unwritten = []
    for file_new, changed in changes:
        try:
            lifecycle.atomic_write(root / file_new, changed, errors="surrogateescape")
        except OSError as exc:
            unwritten.append(f"{file_new} ({exc.strerror})")
    if unwritten:
        repeat = "close the task again with the same outcome and result" if closed else "reopen the task again"
        raise ValueError(f"{identifier} is in {new}/, but its links could not be updated in: "
                         f"{', '.join(unwritten)}. Close any program using these files, then {repeat}")
    return destination, [file_new.as_posix() for file_new, _ in changes]
