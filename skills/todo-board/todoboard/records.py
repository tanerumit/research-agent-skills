"""Discovery, filtering and capture for persistent task records."""
from __future__ import annotations

import re
from datetime import date, datetime, timezone
from pathlib import Path

from . import board, lifecycle, storage
from .paths import dev_directory

IDENTIFIER = r"t(?:\d{3,}|\d{10}[a-z]|\d{6}[a-z])"
_NOTE = re.compile(rf"^({IDENTIFIER})-[a-z0-9][a-z0-9-]*\.md$")
#: Closed task folders live under ``dev/tasks/_completed/<id>/``.
COMPLETED = "_completed"
VIEWS = ("work", "closed", "all")
VIEW_STATES = {"work": lifecycle.OPEN_STATES, "closed": ("closed",), "all": lifecycle.STATES}


def _is_link(path: Path) -> bool:
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def task_folders(tasks: Path) -> list[Path]:
    """Open task folders plus closed ones under ``_completed/``; reject anything else."""
    folders: list[Path] = []
    completed = tasks / COMPLETED
    for container in (tasks, completed):
        if container == completed and not (completed.exists() or completed.is_symlink()):
            continue
        if container == completed and (_is_link(completed) or not completed.is_dir()):
            raise ValueError(f"{COMPLETED} must be an ordinary directory")
        for folder in container.iterdir():
            if container == tasks and folder.name == COMPLETED:
                continue
            if not folder.is_dir() and not _is_link(folder):
                if container == completed:
                    raise ValueError(f"Unexpected file in {COMPLETED}: {folder.name}")
                continue
            if _is_link(folder):
                raise ValueError(f"Task folder cannot be a link: {folder.name}")
            if not re.fullmatch(IDENTIFIER, folder.name):
                raise ValueError(f"Invalid task folder: {folder.name}")
            folders.append(folder)
    return folders


def load(tasks: Path) -> list[board.Item]:
    """Read exactly one flat or nested canonical note per identity, never evidence.

    Closed tasks may live in ``_completed/<id>/``; open tasks never do.
    """
    candidates = list(tasks.glob("t*.md"))
    folders = task_folders(tasks)
    for folder in folders:
        candidates.extend(folder.glob(f"{folder.name}-*.md"))
    by_identity: dict[str, list[Path]] = {}
    for note in sorted(candidates):
        match = _NOTE.fullmatch(note.name)
        if not match or note.is_symlink():
            raise ValueError(f"Invalid canonical task note: {note.name}")
        by_identity.setdefault(match.group(1), []).append(note)
    for identifier, notes in by_identity.items():
        if len(notes) > 1:
            names = ", ".join(note.name for note in notes)
            raise ValueError(
                f"Duplicate task identity: {identifier} ({names}); only the canonical note may "
                f"start with '{identifier}-', so rename supporting documents")
    result: list[board.Item] = []
    identifiers = set(by_identity)
    for identifier, (note,) in by_identity.items():
        try:
            text = note.read_text(encoding="utf-8")
            meta = board.parse_meta(text)
            _, events = lifecycle.read_history(text)
            lifecycle.validate_history(meta, events)
        except ValueError as exc:
            raise ValueError(f"{note.relative_to(tasks).as_posix()}: {exc}") from exc
        if meta.get("type") != "todo-item":
            raise ValueError(f"{identifier}: canonical note must have type todo-item")
        if meta.get("status") == "closed" and meta.get("queue") is not None:
            raise ValueError(f"{identifier}: closed records cannot have queue ranks")
        sequence = meta.get("sequence")
        if sequence is not None and (
            type(sequence) is not int or sequence < 1 or identifier != f"t{sequence:03d}"
        ):
            raise ValueError(f"{identifier}: invalid numeric sequence")
        if not str(meta.get("title") or "").strip():
            raise ValueError(f"{identifier}: missing title")
        if note.parent.parent.name == COMPLETED and note.parent.parent.parent == tasks \
                and meta.get("status") != "closed":
            raise ValueError(f"{identifier}: open task inside {COMPLETED}; restore its "
                             "closed note, then reopen through the CLI")
        result.append(board.Item(identifier, note, meta))
    for folder in folders:
        if folder.name not in identifiers:
            raise ValueError(f"Orphan task folder: {folder.name}")
    return result


def _date_key(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        instant = value
    elif isinstance(value, date):
        instant = datetime.combine(value, datetime.min.time(), timezone.utc)
    else:
        instant = datetime.fromisoformat(str(value))
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=timezone.utc)
    return instant.astimezone(timezone.utc).isoformat()


def select(items: list[board.Item], *, view: str | None = None,
           status: str | None = None, area: str | None = None,
           origin: str | None = None, waiting_on: str | None = None,
           autonomous: bool = False) -> list[board.Item]:
    """Use the same selection and date/numeric ordering for every view surface."""
    if view is not None and view not in VIEWS:
        raise ValueError("Unknown board view")
    if status is not None and status not in lifecycle.STATES:
        raise ValueError("Unknown task status")
    effective = view or ("all" if status else "work")
    states = VIEW_STATES[effective]
    if status and status not in states:
        raise ValueError(f"Status {status} is incompatible with view {effective}")
    result = [item for item in items if item.status in states
              and (not status or item.status == status)
              and (area is None or item.area == area)
              and (origin is None or item.origin == origin)
              and (waiting_on is None or item.waiting_on == waiting_on)
              and (not autonomous or item.autonomous)]
    result.sort(key=lambda item: item.item_id)
    result.sort(key=lambda item: item.meta.get("sequence") or -1, reverse=True)
    result.sort(key=lambda item: _date_key(item.meta.get("created")), reverse=True)
    if effective == "work":
        # Ranked items, then other work, then ideas nobody has planned yet;
        # within each, what waits on the owner comes first.
        result.sort(key=lambda item: (*board.queue_sort_key(item.meta), item.idea, item.waiting_on != "owner"))
    else:
        field = "closed_at" if effective == "closed" else "updated"
        result.sort(key=lambda item: _date_key(item.meta.get(field)), reverse=True)
    return result


def create(root: Path, title: str, *, status: str = "backlog", idea: str = "",
           problem: str = "", outcome: str = "", effort: str = "", risk: str = "",
           area: str = "", queue: int | None = None,
           origin: str = "", branch: str = "", slug: str | None = None,
           steps: list[str] | None = None, next_action: str | None = None,
           waiting_on: str = "", waiting_for: str = "") -> Path:
    """Reserve then create a stable task folder; caller holds the canonical lock."""
    board.validate_progress(steps, next_action)
    waiting_for = " ".join(waiting_for.split())
    if waiting_on and waiting_on not in board.WAITING_ON:
        raise ValueError(f"waiting_on must be one of {', '.join(board.WAITING_ON)}")
    if waiting_for and not waiting_on:
        raise ValueError("--waiting-for needs --waiting-on")
    if waiting_on not in ("", "agent") and not waiting_for:
        raise ValueError(f"--waiting-on {waiting_on} needs --waiting-for: say what is needed")
    if idea.strip() and (status != board.DEFAULT_STATUS or steps or next_action is not None
                         or any(value.strip() for value in (problem, outcome, effort, risk))):
        raise ValueError("--idea captures a backlog idea in one sentence; for planned work use "
                         "--problem, --outcome, --effort, --risk and --step instead")
    if not title.strip() or status not in lifecycle.OPEN_STATES:
        raise ValueError("Capture requires a title and an open status")
    if status == "blocked":
        raise ValueError("Capture backlog first, then block with a reason")
    name = slug or board.title_slug(title)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name or ""):
        raise ValueError("Slug must be a nonempty lowercase kebab-case name")
    if branch:
        try:
            valid = storage.git(root, "check-ref-format", "--branch", branch) == branch
        except ValueError:
            valid = False
        if not valid:
            raise ValueError(f"--branch takes a Git branch name, not a path or other ref: {branch}")
    tasks = dev_directory(root) / "tasks"
    items = load(tasks)
    occupied = {item.item_id for item in items} | {p.name for p in task_folders(tasks)}
    history = dev_directory(root) / "LOG.md"
    if history.exists():
        occupied.update(re.findall(rf"\|\s*({IDENTIFIER})\s*\|", history.read_text(encoding="utf-8")))
    identifier, sequence = storage.reserve(root, occupied)
    today = date.today().isoformat()
    if idea.strip():
        meta = {"title": title.strip(), "type": "todo-item", "sequence": sequence, "status": status,
                "queue": queue, "created": today, "updated": today}
        meta.update({key: value for key, value in {"area": area, "waiting_on": waiting_on, "waiting_for": waiting_for,
                                                "origin": origin, "branch": branch}.items()
                     if value})
        # A partial Overview: starting the item completes the box instead of restructuring the note.
        text = lifecycle.compose(meta, f"> [!note] Overview\n> **{board.OVERVIEW_LABELS[0]}** — {idea.strip()}", [])
    else:
        text = board.render_note(identifier, title.strip(), area=area, sequence=sequence,
                                 queue=queue, created=today, updated=today, status=status,
                                 branch=branch, origin=origin, problem=problem, outcome=outcome,
                                 effort=effort, risk=risk, steps=steps, next_action=next_action,
                                 waiting_on=waiting_on, waiting_for=waiting_for)
    folder = tasks / identifier
    folder.mkdir()
    note = folder / f"{identifier}-{name}.md"
    lifecycle.atomic_write(note, text)
    return note


def set_state(note: Path, state: str, *, reason: str = "") -> bool:
    """Update open state; an idea needs its Overview and Progress before it starts."""
    if state not in lifecycle.OPEN_STATES:
        raise ValueError("Use the closure transition for closed status")
    original = note.read_text(encoding="utf-8")
    prefix, events = lifecycle.read_history(original)
    meta = board.parse_meta(prefix)
    lifecycle.validate_history(meta, events)
    if meta.get("status") == "closed":
        raise ValueError("Reopen the task before changing its state")
    if meta.get("status") == "backlog" and state != "backlog" and f"> **{board.OVERVIEW_LABELS[0]}**" in prefix:
        if not all(f"> **{label}**" in prefix for label in board.overview_labels_in(prefix)):
            raise ValueError("Complete the Overview (Outcome, Effort, Risk) before starting this idea")
        if not board.progress_counts(prefix)[1]:
            raise ValueError("Add a Progress step before starting this idea")
    if state == "blocked" and not reason.strip() and not board.blocked_reason_of(prefix):
        raise ValueError("Blocked work needs a reason")
    source = prefix + "\n"
    front = board._FRONTMATTER_RE.match(source)
    assert front is not None
    current = source[front.end():]
    changed = board.set_status(source, state, reason)
    changed_front = board._FRONTMATTER_RE.match(changed)
    assert changed_front is not None
    body = changed[changed_front.end():]
    retired = re.search(rf"(?m)^status:[ \t]*['\"]?{board.RETIRED_STATUS}\b", front.group(1))
    if meta.get("status") == state and body == current and not retired:
        return False
    meta.update(status=state, updated=date.today().isoformat())
    lifecycle.atomic_write(note, lifecycle.compose(meta, body, events))
    return True
