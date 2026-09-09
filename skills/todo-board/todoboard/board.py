"""Board note I/O: frontmatter parse, queue math, id derivation, scaffolding.

The read side uses ``yaml.safe_load`` on the frontmatter block. The write side
(``add``) emits a hand-built template so field order, a bare ``queue:`` line,
and the absence of ``doc`` on a fresh item stay byte-parity with the existing
board notes — ``yaml.safe_dump`` would reorder and re-quote.

Scalar values are written unquoted whenever the plain spelling round-trips. A
quoted ``queue: "3"`` is valid YAML, but Obsidian's properties editor rewrites
it to ``queue: 3`` the moment the vault is open, so every board mutation would
leave the repository dirty through no edit of the user's. Free-text fields
(title, area, origin, branch) go through ``_yaml_str``, which quotes exactly
the values plain YAML would corrupt — a ``: `` mid-title breaks the parse, a
`` #`` silently truncates — and leaves everything else byte-identical.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import yaml

OUTCOMES = ("shipped", "dropped", "superseded")
STATUSES = ("backlog", "active", "blocked")
DEFAULT_STATUS = "backlog"
#: The two note types. ``todo-item`` is work; ``watch-item`` is something true
#: about the system that needs durable visibility but no action. A watch-item
#: carries no ``status``, ``effort`` or ``queue``, and ``next`` never returns
#: one — see SKILL.md "Two item types".
ITEM_TYPES = ("todo-item", "watch-item")
DEFAULT_TYPE = "todo-item"

_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
#: The Overview callout's Trigger line, a watch-item's load-bearing field: the
#: observable condition that would turn it into work. Read from the body rather
#: than duplicated into frontmatter, so the callout stays its one source.
_TRIGGER_RE = re.compile(r"(?m)^>\s*\*\*Trigger\*\*\s*[—-]\s*(?P<text>.+?)\s*$")
_QUEUE_LINE_RE = re.compile(
    r'(?m)^(?P<pre>queue:[ \t]*)(?P<quote>["\']?)(?P<num>\d+)(?P=quote)[ \t]*$')
_UPDATED_LINE_RE = re.compile(r'(?m)^updated:[ \t]*(["\']?)[^\n]*\1[ \t]*$')
_SLUG_RE = re.compile(r"[^a-z0-9]+")
_ITEM_ID = r"t(?:\d{10}[a-z]?|\d{6}[a-z])"
_LOG_ID_RE = re.compile(rf"\|\s*({_ITEM_ID})\s*\|")
_LOCK_STALE_AFTER = 60.0


class ReservationLockTimeout(RuntimeError):
    """A concurrent board-ID reservation did not clear before the timeout."""


# ---------------------------------------------------------------------------
# Pure helpers — no filesystem side effects.
# ---------------------------------------------------------------------------

def parse_meta(text: str, *, types: tuple[str, ...] = ITEM_TYPES) -> dict:
    """Parse a note's frontmatter; raise if its ``type`` is not in ``types``.

    ``types`` defaults to both board types. Callers that want one kind pass it
    explicitly — the filtering lives here rather than at each call site so a
    note of the wrong type is rejected by the same rule everywhere.
    """
    m = _FRONTMATTER_RE.match(text)
    data = yaml.safe_load(m.group(1)) if m else None
    if not isinstance(data, dict):
        raise ValueError("no frontmatter")
    if data.get("type") not in types:
        raise ValueError(f"not a board item of {types} (type={data.get('type')!r})")
    return data


def trigger_of(text: str) -> str:
    """The Overview callout's Trigger line, or "" when absent.

    A watch-item with no writable trigger is the case the type exists to
    refuse, so an empty return here is a lint signal, not a default.
    """
    m = _TRIGGER_RE.search(text)
    return m.group("text").strip() if m else ""


def queue_value(meta: dict) -> int | None:
    """Return a todo-item's ``queue`` rank as int, or None if unranked/non-numeric."""
    raw = meta.get("queue")
    if raw is None:
        return None
    s = str(raw).strip()
    if not s:
        return None
    try:
        return int(s)
    except ValueError:
        return None


def queue_sort_key(meta: dict) -> tuple[bool, int]:
    """Sort key placing unranked items last, otherwise ascending numeric queue."""
    qv = queue_value(meta)
    return (qv is None, qv if qv is not None else 0)


def decrement_queue(text: str) -> str | None:
    """Decrement the numeric ``queue:`` value in ``text``'s frontmatter by one.

    Returns the rewritten note text, or None if the frontmatter has no numeric
    queue line. Only the frontmatter block is touched. The new value is written
    unquoted whatever the old quoting was: preserving ``"3"`` only defers the
    rewrite to Obsidian, which unquotes it and leaves the note dirty.
    """
    fm = _FRONTMATTER_RE.match(text)
    if not fm:
        return None
    block = fm.group(1)
    qm = _QUEUE_LINE_RE.search(block)
    if not qm:
        return None
    new_line = f"{qm.group('pre')}{int(qm.group('num')) - 1}"
    new_block = block[:qm.start()] + new_line + block[qm.end():]
    return text[:fm.start(1)] + new_block + text[fm.end(1):]


def stamp_updated(text: str, date: str) -> str | None:
    """Rewrite the frontmatter's ``updated:`` value to ``date``.

    Returns the rewritten note text, or None if there is no frontmatter or no
    ``updated:`` line to stamp. Every board mutation that rewrites a note calls
    this: an ``updated`` the tool never touches reports a stale date on a note
    the tool itself changed, which is worse than having no field at all.
    """
    fm = _FRONTMATTER_RE.match(text)
    if not fm:
        return None
    block = fm.group(1)
    um = _UPDATED_LINE_RE.search(block)
    if not um:
        return None
    new_block = block[:um.start()] + f"updated: {date}" + block[um.end():]
    return text[:fm.start(1)] + new_block + text[fm.end(1):]


def slugify(text: str) -> str:
    """Kebab-case slug: lowercase, non-alphanumerics collapsed to hyphens."""
    return _SLUG_RE.sub("-", text.strip().lower()).strip("-")


def current_time() -> datetime:
    """Return the local wall-clock time; isolated for deterministic tests."""
    return datetime.now()


def minute_stamp(now: datetime | None = None) -> str:
    """Return a local ``YYMMDDHHMM`` stamp. Injectable for deterministic tests."""
    return (now or current_time()).strftime("%y%m%d%H%M")


def next_suffix(existing_ids: list[str], stamp: str) -> str:
    """Return the next suffix for a minute-stamped ID.

    The first item in a minute has no suffix; later items use ``a``, ``b``, and
    so on. Only exact ``t<YYMMDDHHMM>`` IDs participate, so legacy date-letter
    IDs stay readable without affecting new allocation.
    """
    prefix = f"t{stamp}"
    suffixes: set[str] = set()
    for item in existing_ids:
        if not item.startswith(prefix):
            continue
        suffix = item[len(prefix):]
        if suffix == "" or len(suffix) == 1 and suffix.islower():
            suffixes.add(suffix)
    if "" not in suffixes:
        return ""
    for letter in "abcdefghijklmnopqrstuvwxyz":
        if letter not in suffixes:
            return letter
    raise ValueError(f"no free suffixes for {prefix}")


# ---------------------------------------------------------------------------
# Filesystem helpers.
# ---------------------------------------------------------------------------

def resolve_note(item_id: str, tasks: Path) -> Path:
    """Find the single task note for ``item_id``, or raise."""
    matches = sorted(tasks.glob(f"{item_id}-*.md"))
    if not matches:
        raise FileNotFoundError(item_id)
    if len(matches) > 1:
        raise ValueError(f"{item_id}: {len(matches)} notes match — expected one")
    return matches[0]


def existing_ids_for(stamp: str, tasks: Path) -> list[str]:
    """Return IDs with a ``t<stamp>`` prefix already present under ``tasks``."""
    prefix = f"t{stamp}"
    ids: list[str] = []
    for note in tasks.glob(f"{prefix}*.md"):
        stem = note.name.split("-", 1)[0]
        ids.append(stem)
    return ids


def derive_id(tasks: Path, *, now: datetime | None = None) -> str:
    """Derive a ``t<YYMMDDHHMM>[a-z]`` ID, avoiding same-minute collisions."""
    stamp = minute_stamp(now)
    return f"t{stamp}{next_suffix(existing_ids_for(stamp, tasks), stamp)}"


def worktree_roots(root: Path) -> list[Path]:
    """Return Git worktree roots, or only ``root`` outside a Git repository."""
    result = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=root,
                            capture_output=True, text=True)
    if result.returncode:
        return [root]
    roots = [Path(line[9:]).resolve() for line in result.stdout.splitlines()
             if line.startswith("worktree ")]
    return roots or [root]


def reserved_ids(root: Path, stamp: str) -> list[str]:
    """Return same-minute IDs open or closed in any linked worktree."""
    ids: set[str] = set()
    for worktree in worktree_roots(root):
        tasks = worktree / "dev" / "tasks"
        if tasks.is_dir():
            ids.update(existing_ids_for(stamp, tasks))
        log = worktree / "dev" / "LOG.md"
        if log.exists():
            ids.update(item for item in _LOG_ID_RE.findall(log.read_text(encoding="utf-8"))
                       if item.startswith(f"t{stamp}"))
    return sorted(ids)


@contextmanager
def reservation_lock(root: Path, *, timeout: float = 10.0):
    """Serialize ID allocation across Git worktrees; fall back outside Git."""
    common = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=root,
                            capture_output=True, text=True)
    if common.returncode:
        yield
        return
    common_dir = Path(common.stdout.strip())
    if not common_dir.is_absolute():
        common_dir = (root / common_dir).resolve()
    lock = common_dir / "todoboard-id-reservation.lock"
    deadline = time.monotonic() + timeout
    fd = None
    while fd is None:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > _LOCK_STALE_AFTER:
                    lock.unlink()
                    continue
            except FileNotFoundError:
                continue
            if time.monotonic() >= deadline:
                raise ReservationLockTimeout(str(lock))
            time.sleep(0.05)
    try:
        os.write(fd, str(os.getpid()).encode())
        yield
    finally:
        os.close(fd)
        try:
            lock.unlink()
        except FileNotFoundError:
            pass


# ---------------------------------------------------------------------------
# Note scaffolding (add).
# ---------------------------------------------------------------------------

def _yaml_str(value: str) -> str:
    """Spell a free-text scalar so YAML parses it back verbatim.

    The templates build frontmatter by hand (see the module docstring), so a
    plain interpolation inherits YAML's plain-scalar hazards: a ``: `` in a
    title turns the rest of the line into a nested mapping and every later
    parse of the note raises; a `` #`` starts a comment and silently truncates
    the field. Both arrived through real ``add`` calls before this existed.

    A value that round-trips as a plain scalar is returned verbatim — the
    common case, and the Obsidian byte-parity the module docstring promises.
    Anything else is emitted double-quoted via ``json.dumps`` (JSON string
    syntax is valid YAML), which also catches values YAML would retype rather
    than corrupt (``true``, a bare date). The empty string passes through
    unquoted: optional fields omit their line entirely when blank, and
    ``area:`` has always been written bare.
    """
    if value == "":
        return value
    try:
        if yaml.safe_load(f"k: {value}") == {"k": value}:
            return value
    except yaml.YAMLError:
        pass
    return json.dumps(value, ensure_ascii=False)


@dataclass(frozen=True)
class NewNote:
    """A scaffolded board note ready to write."""

    item_id: str
    path: Path
    text: str


def render_watch_note(item_id: str, title: str, *, area: str, created: str,
                      updated: str, what: str = "", why: str = "",
                      trigger: str = "", origin: str = "") -> str:
    """Build a watch-item note: frontmatter + an Overview stub, and nothing else.

    Field order: ``title, type, area, origin, created, updated``. ``origin`` is
    optional and omitted entirely when blank — see ``render_note``. A watch-item carries
    no ``status``, ``effort``, ``queue`` or ``branch`` — it does not advance,
    so a state machine and a rank would be decoration that later reads as
    neglect ("why has this sat in backlog for a year?").

    No ``## Progress`` either: there are no steps. What replaces Effort is
    **Trigger** — the observable condition that would turn this into work. It
    is the field that keeps the type honest, so the stub says so rather than
    leaving a blank a writer can skip past.
    """
    what = what or "<what is true about the system>"
    why = why or "<why it needs to stay visible / what it costs to forget>"
    trigger = trigger or "<the observable condition that would make this work>"
    origin_line = f"origin: {_yaml_str(origin)}\n" if origin else ""
    frontmatter = (
        "---\n"
        f"title: {_yaml_str(title)}\n"
        "type: watch-item\n"
        f"area: {_yaml_str(area)}\n"
        f"{origin_line}"
        f"created: {created}\n"
        f"updated: {updated}\n"
        "---\n"
    )
    body = (
        "\n"
        "> [!note] Overview\n"
        f"> **What** — {what}\n"
        f"> **Why** — {why}\n"
        f"> **Trigger** — {trigger}\n"
    )
    return frontmatter + body


def render_note(item_id: str, title: str, *, effort: int, area: str,
                queue: int | None, created: str, updated: str,
                status: str = DEFAULT_STATUS,
                branch: str = "", origin: str = "",
                what: str = "", why: str = "", effort_word: str = "") -> str:
    """Build the note text: frontmatter + an Overview stub + a Progress stub.

    Field order: ``title, type, status, branch, effort, area, origin, queue,
    created, updated``. ``branch`` is optional and stores only a portable Git
    ref; the current worktree path is discovered at runtime.
    ``status`` is the state machine (``backlog``/``active``/``blocked``); fresh
    items default to ``backlog``. ``queue`` is emitted bare when unranked and
    unquoted otherwise. No ``doc`` on a fresh item.

    ``origin`` names the bundle, phase or milestone the item came out of. It is
    a free-text project vocabulary, not a validated enum, and the line is
    omitted entirely when blank — an empty ``origin:`` in every note would make
    a board that does not use the field look like one that forgot to fill it.

    The body scaffolds the two specified sections and stops. ``## Refs`` and
    any further working-draft headings are conventions an item earns, not
    empty headings printed up front.

    This is the ``todo-item`` template; ``render_watch_note`` is the other one.
    """
    queue_line = f"queue: {queue}" if queue is not None else "queue:"
    branch_line = f"branch: {_yaml_str(branch)}\n" if branch else ""
    origin_line = f"origin: {_yaml_str(origin)}\n" if origin else ""
    frontmatter = (
        "---\n"
        f"title: {_yaml_str(title)}\n"
        "type: todo-item\n"
        f"status: {status}\n"
        f"{branch_line}"
        f"effort: {effort}\n"
        f"area: {_yaml_str(area)}\n"
        f"{origin_line}"
        f"{queue_line}\n"
        f"created: {created}\n"
        f"updated: {updated}\n"
        "---\n"
    )
    if not effort_word:
        effort_word = "large" if effort == 2 else "small"
    what = what or "<what the change is>"
    why = why or "<why it's worth doing / what it unblocks>"
    body = (
        "\n"
        "> [!note] Overview\n"
        f"> **What** — {what}\n"
        f"> **Why** — {why}\n"
        f"> **Effort** — {effort_word}\n"
        "\n"
        "## Progress\n"
        "\n"
        "- [ ] <first step>\n"
    )
    return frontmatter + body


def scaffold_note(tasks: Path, title: str, *, effort: int = 1, area: str = "",
                  queue: int | None = None, slug: str | None = None,
                  status: str = DEFAULT_STATUS,
                  branch: str = "", origin: str = "",
                  what: str = "", why: str = "", now: datetime | None = None,
                  existing_ids: list[str] | None = None,
                  item_type: str = DEFAULT_TYPE, trigger: str = "") -> NewNote:
    """Derive an id and build the note text and path for a new board item.

    Does not write to disk — the caller writes ``NewNote.text`` to
    ``NewNote.path``. ``slug`` defaults to a slugified ``title``. Fresh
    todo-items default to ``status: backlog``.

    ``item_type="watch-item"`` selects the other template. The ID scheme,
    reservation lock and file naming are shared deliberately: both kinds live
    in one board under one ID space, which is the whole point of the second
    type. ``effort``/``queue``/``status``/``branch`` are ignored for a
    watch-item rather than rejected, so a caller passing defaults is not an
    error.
    """
    if item_type not in ITEM_TYPES:
        raise ValueError(f"unknown item type {item_type!r}; expected one of {ITEM_TYPES}")
    instant = now or current_time()
    stamp = minute_stamp(instant)
    item_id = (f"t{stamp}{next_suffix(existing_ids, stamp)}"
               if existing_ids is not None else derive_id(tasks, now=instant))
    the_slug = slug or slugify(title) or "item"
    path = tasks / f"{item_id}-{the_slug}.md"
    stamp_date = instant.date().isoformat()
    if item_type == "watch-item":
        text = render_watch_note(
            item_id, title, area=area, created=stamp_date, updated=stamp_date,
            what=what, why=why, trigger=trigger, origin=origin,
        )
    else:
        text = render_note(
            item_id, title, effort=effort, area=area, queue=queue, status=status,
            branch=branch, origin=origin, created=stamp_date, updated=stamp_date,
            what=what, why=why,
        )
    return NewNote(item_id=item_id, path=path, text=text)


# ---------------------------------------------------------------------------
# Listing / selection.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Item:
    """A parsed open board item."""

    item_id: str
    path: Path
    meta: dict
    #: A watch-item's Trigger line, read from the body. Empty for todo-items.
    trigger: str = ""

    @property
    def item_type(self) -> str:
        return str(self.meta.get("type") or DEFAULT_TYPE)

    @property
    def is_watch(self) -> bool:
        return self.item_type == "watch-item"

    @property
    def title(self) -> str:
        return str(self.meta.get("title", self.item_id))

    @property
    def queue(self) -> int | None:
        return queue_value(self.meta)

    @property
    def area(self) -> str:
        return str(self.meta.get("area", "") or "")

    @property
    def effort(self):
        return self.meta.get("effort")

    @property
    def status(self) -> str:
        """State-machine status; missing/blank defaults to ``backlog``."""
        return str(self.meta.get("status") or DEFAULT_STATUS)

    @property
    def branch(self) -> str:
        """Portable Git branch associated with this item, if any."""
        return str(self.meta.get("branch") or "")

    @property
    def origin(self) -> str:
        """The bundle, phase or milestone this item came out of, or "".

        Free text in the project's own vocabulary (``R10``, ``2026-Q3``,
        ``onboarding``) — the board neither validates nor infers it, so a blank
        means "no owning bundle", never "not filled in yet". Both item types
        carry it: a watch-item's trigger is read against the same backlog.
        """
        return str(self.meta.get("origin") or "")

    @property
    def blocked(self) -> bool:
        return self.status == "blocked"


def load_items(tasks: Path, *, item_type: str | None = DEFAULT_TYPE) -> list[Item]:
    """Load board notes under ``tasks``, sorted by queue (unranked last).

    ``item_type`` defaults to ``todo-item``, which is what every pre-existing
    caller means by "the board": ``next``, ``render``'s open table and
    ``worktrees`` all ask for work. That default is load-bearing — it is why
    ``next`` never returns a watch-item without ``next`` knowing the type
    exists. Pass ``"watch-item"`` for the watch set, or ``None`` for both.
    """
    types = ITEM_TYPES if item_type is None else (item_type,)
    items: list[Item] = []
    for note in sorted(tasks.glob("t*.md")):
        text = note.read_text(encoding="utf-8")
        try:
            meta = parse_meta(text, types=types)
        except ValueError:
            continue
        item_id = note.name.split("-", 1)[0]
        items.append(Item(item_id=item_id, path=note, meta=meta,
                          trigger=trigger_of(text)))
    items.sort(key=lambda it: queue_sort_key(it.meta))
    return items
