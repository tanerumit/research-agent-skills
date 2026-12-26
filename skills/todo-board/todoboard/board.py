"""Board note I/O: frontmatter parse, queue rank, status edits and the note template.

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
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import yaml

OUTCOMES = ("shipped", "dropped", "superseded")
STATUSES = ("backlog", "active", "blocked")
DEFAULT_STATUS = "backlog"
#: Merged into backlog on 2026-12-15. Older notes and closure histories may still
#: carry it: ``parse_meta`` reads it as backlog, and nothing writes it.
RETIRED_STATUS = "someday"
#: Whose move a task is waiting for, mapped to the word views show. Notes store
#: ``owner`` rather than "you", which an agent would read as itself.
WAITING_ON = {"owner": "You", "agent": "Agent", "others": "Others", "time": "Time"}
#: Longest ``waiting_for`` that views show whole.
WAITING_FOR_MAX = 60
#: The board's one note type. Kept as a tuple so ``check`` and ``parse_meta``
#: share a single membership rule.
ITEM_TYPES = ("todo-item",)
DEFAULT_TYPE = "todo-item"
#: The Overview callout's four line labels, in order. Each names the question
#: its line answers, so a cold reader knows what to look for. ``check``
#: requires these; ``add`` writes them.
OVERVIEW_LABELS = ("Problem", "Outcome", "Effort", "Risk")
#: The label sets earlier scaffolds wrote. Existing notes may keep them until
#: migrated; ``check`` warns, and ``add`` never writes it.
PREVIOUS_OVERVIEW_LABELS = (("Problem", "Outcome", "Size and unknowns"),
                            ("What changes", "Why it matters", "What it takes"))
#: The stub text ``add`` writes for each unfilled Overview line, in label order,
#: and for the first Progress step. ``check`` flags any of them left in a note.
OVERVIEW_PLACEHOLDERS = (
    "<what is wrong or missing now>",
    "<what is true once this is done>",
    "<Low, Medium or High, then the work left>",
    "<Low, Medium or High, then what could go wrong or is unknown>",
)
PREVIOUS_OVERVIEW_PLACEHOLDERS = (
    "<Small, Medium or Large, then the main unknown>",
    "<what will be different once this is done>",
    "<what stays broken or harder if nobody does it>",
    "<how big the job is, and the main open question>",
)
#: The word that opens the Effort and Risk lines.
LEVELS = ("Low", "Medium", "High")
_LEVEL_LINE = re.compile(rf"(?m)^> \*\*(Effort|Risk)\*\* [—-] ({'|'.join(LEVELS)})\b")


def overview_labels_in(text: str) -> tuple[str, ...]:
    """Return the label set a note's Overview uses: a previous one only when complete and unmixed."""
    for labels in PREVIOUS_OVERVIEW_LABELS:
        if (all(f"> **{label}**" in text for label in labels)
                and not any(f"> **{label}**" in text for label in OVERVIEW_LABELS if label not in labels)):
            return labels
    return OVERVIEW_LABELS


def overview_levels(text: str) -> dict[str, str]:
    """The level that opens the Effort and Risk lines, lowercase; a line without one is left out."""
    callout = re.search(r"(?m)^> \[!note\] Overview[ \t]*\n(?:>.*\n?)+", text)
    return {label.lower(): level.lower() for label, level in _LEVEL_LINE.findall(callout.group(0))} if callout else {}


def is_idea(text: str) -> bool:
    """True for a captured idea: an Overview with only its Problem line, and no Progress yet."""
    return (re.search(rf"(?m)^> \*\*{OVERVIEW_LABELS[0]}\*\* [—-] \S", text) is not None
            and not any(f"> **{label}**" in text for label in (*OVERVIEW_LABELS[1:], PREVIOUS_OVERVIEW_LABELS[0][-1]))
            and not re.search(r"(?m)^## Progress[ \t]*$", text))


STEP_PLACEHOLDER = "<first step>"
RESUME_LABELS = {"Next": "next_action", "Stop when": "stop_when", "Resume context": "resume_context"}

_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
_SLUG_RE = re.compile(r"[^a-z0-9]+")
#: Letters that Unicode does not decompose into a base letter and an accent.
_PLAIN_LETTERS = str.maketrans({"ø": "o", "ł": "l", "đ": "d", "ð": "d", "ı": "i",
                                "æ": "ae", "œ": "oe", "þ": "th", "ß": "ss"})
_ITEM_ID = r"t(?:\d{10}[a-z]?|\d{6}[a-z])"


class ReservationLockTimeout(RuntimeError):
    """A concurrent board-ID reservation did not clear before the timeout."""


# ---------------------------------------------------------------------------
# Pure helpers — no filesystem side effects.
# ---------------------------------------------------------------------------

def parse_meta(text: str, *, types: tuple[str, ...] = ITEM_TYPES) -> dict:
    """Parse a note's frontmatter; raise if its ``type`` is not in ``types``."""
    m = _FRONTMATTER_RE.match(text)
    try:
        data = yaml.safe_load(m.group(1)) if m else None
    except yaml.YAMLError as exc:
        raise ValueError(f"frontmatter is not valid YAML ({getattr(exc, 'problem', None) or exc})") from exc
    if not isinstance(data, dict):
        raise ValueError("no frontmatter")
    if data.get("type") not in types:
        raise ValueError(f"not a board item of {types} (type={data.get('type')!r})")
    if data.get("status") == RETIRED_STATUS:
        data["status"] = DEFAULT_STATUS
    return data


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


_STATUS_LINE_RE = re.compile(r'(?m)^status:[ \t]*(["\']?)[^\n]*\1[ \t]*$')
#: The Progress heading plus an optional italic ``*Blocked …*`` reason line
#: directly beneath it (blank lines allowed between) — note-anatomy's rule that a
#: blocked item says why, in the one place `set_status` reads and writes.
_PROGRESS_RE = re.compile(
    r"(?m)^(?P<head>## Progress[ \t]*\n)(?P<gap>(?:[ \t]*\n)*)"
    r"(?P<blocked>\*Blocked\b[^\n]*\*[ \t]*\n(?:[ \t]*\n)*)?")


def blocked_reason_of(text: str) -> str:
    """The note's italic ``*Blocked …*`` line under ``## Progress``, or ''."""
    m = _PROGRESS_RE.search(text)
    return m.group("blocked").strip() if m and m.group("blocked") else ""


def progress_counts(text: str) -> tuple[int, int]:
    """Count flat Progress steps, excluding fenced examples and other sections."""
    done = total = 0
    in_progress = False
    fence = ""
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            token = marker.group(1)
            if not fence:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = ""
            continue
        if fence:
            continue
        if re.fullmatch(r"## Progress\s*", line):
            in_progress = True
            continue
        if in_progress and re.match(r"^#{1,2}\s", line):
            break
        if in_progress:
            step = re.match(r"^[-*+] \[([ xX])\]\s+\S", line)
            if step:
                total += 1
                done += step.group(1).lower() == "x"
    return done, total


def resume_fields(text: str) -> dict[str, str]:
    """Read single-line restart cues from Progress, excluding fenced examples."""
    fields = {key: "" for key in RESUME_LABELS.values()}
    in_progress = False
    fence = ""
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            token = marker.group(1)
            if not fence:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = ""
            continue
        if fence:
            continue
        if re.fullmatch(r"## Progress\s*", line):
            in_progress = True
            continue
        if in_progress and re.match(r"^#{1,6}\s", line):
            break
        if in_progress:
            for label, key in RESUME_LABELS.items():
                if line.startswith(f"{label}:") and not fields[key]:
                    fields[key] = line[len(label) + 1:].strip()
    return fields


def set_status(text: str, status: str, reason: str = "") -> str:
    """Rewrite ``status:`` and keep the Progress blocked-reason line in step.

    Moving to ``blocked`` with a ``reason`` writes ``*Blocked — <reason>.*``
    under ``## Progress``, replacing any earlier reason line; moving to
    ``blocked`` without one keeps the existing line. Leaving ``blocked``
    removes the line, because a stale reason reads as current state. Raises
    ValueError for an unknown status or a note without the fields to edit.
    """
    if status not in STATUSES:
        raise ValueError(f"unknown status `{status}`; expected one of {', '.join(STATUSES)}")
    fm = _FRONTMATTER_RE.match(text)
    if not fm:
        raise ValueError("note has no frontmatter")
    block = fm.group(1)
    sm = _STATUS_LINE_RE.search(block)
    if sm:
        block = block[:sm.start()] + f"status: {status}" + block[sm.end():]
    else:
        # A todo-item without the field reads as the default; add it after `effort`/`type`.
        anchor = re.search(r"(?m)^(effort|type):[^\n]*$", block)
        if not anchor:
            raise ValueError("note has no status, effort, or type field to anchor status")
        block = block[:anchor.end()] + f"\nstatus: {status}" + block[anchor.end():]
    text = text[:fm.start(1)] + block + text[fm.end(1):]

    pm = _PROGRESS_RE.search(text)
    if status == "blocked" and reason:
        if not pm:
            raise ValueError("note has no `## Progress` heading for the blocked reason")
        # One line: only a single-line reason is recognised and removed again.
        sentence = " ".join(reason.split()).rstrip(".")
        line = f"*Blocked — {sentence}.*\n\n"
        start = pm.end("gap")
        end = pm.end("blocked") if pm.group("blocked") else start
        if not pm.group("gap"):
            line = "\n" + line
        text = text[:start] + line + text[end:]
    elif status != "blocked" and pm and pm.group("blocked"):
        text = text[:pm.start("blocked")] + text[pm.end("blocked"):]
    return text


def slugify(text: str) -> str:
    """Kebab-case slug: lowercase without accents, other characters collapsed to hyphens."""
    plain = unicodedata.normalize("NFKD", text.lower().translate(_PLAIN_LETTERS))
    return _SLUG_RE.sub("-", "".join(c for c in plain if not unicodedata.combining(c))).strip("-")


#: Generated slugs stop at a word boundary within this length; `--slug` is not capped.
SLUG_MAX = 40


def title_slug(title: str) -> str:
    """Slug derived from a title, cut at the last whole word within ``SLUG_MAX``."""
    slug = slugify(title)
    if len(slug) <= SLUG_MAX:
        return slug
    cut = slug[:SLUG_MAX + 1].rfind("-")
    return slug[:cut] if cut > 0 else slug[:SLUG_MAX]


# ---------------------------------------------------------------------------
# Filesystem helpers.
# ---------------------------------------------------------------------------

def resolve_note(item_id: str, tasks: Path) -> Path:
    """Find the single task note for ``item_id``, or raise."""
    if not re.fullmatch(r"t[0-9]+[a-z]?", item_id):
        raise ValueError("Invalid task identity")
    folder = tasks / item_id
    if folder.is_symlink() or getattr(folder, "is_junction", lambda: False)():
        raise ValueError("Task folders must not be links")
    matches = sorted([*tasks.glob(f"{item_id}-*.md"), *folder.glob(f"{item_id}-*.md")])
    if not matches:
        raise FileNotFoundError(item_id)
    if len(matches) > 1:
        raise ValueError(f"{item_id}: {len(matches)} notes match — expected one")
    if matches[0].is_symlink():
        raise ValueError("Task notes must not be links")
    return matches[0]


def git_environment() -> dict[str, str]:
    """Preserve process settings while targeting Git at the explicit cwd root."""
    env = dict(os.environ)
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
                "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                "GIT_PREFIX", "GIT_CONFIG_PARAMETERS"):
        env.pop(key, None)
    return env


def worktree_roots(root: Path) -> list[Path]:
    """Return Git worktree roots, or only ``root`` outside a Git repository."""
    result = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=root,
                            capture_output=True, text=True, encoding="utf-8", errors="surrogateescape",
                            env=git_environment())
    if result.returncode:
        return [root]
    roots = [Path(line[9:]).resolve() for line in result.stdout.splitlines()
             if line.startswith("worktree ")]
    return roots or [root]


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


def validate_progress(steps: list[str] | None, next_action: str | None) -> None:
    """Reject supplied progress fields that cannot occupy one nonempty line."""
    for label, values in (("step", steps or []),
                          ("next action", [] if next_action is None else [next_action])):
        for value in values:
            if not value.strip() or len(value.splitlines()) != 1 or "\r" in value or "\n" in value:
                raise ValueError(f"Each {label} must be a nonempty single line")


def _with_step_ids(steps: list[str]) -> list[str]:
    """Number supplied steps S1, S2, ...; steps the author already gave IDs (S3, F1) stay as written."""
    stripped = [step.strip() for step in steps]
    if any(re.match(r"[A-Z]{1,3}\d+\b", step) for step in stripped):
        return stripped
    return [f"S{number} {step}" for number, step in enumerate(stripped, 1)]


def render_note(item_id: str, title: str, *, area: str, sequence: int | None = None,
                queue: int | None, created: str, updated: str,
                status: str = DEFAULT_STATUS,
                branch: str = "", origin: str = "",
                problem: str = "", outcome: str = "", effort: str = "", risk: str = "",
                steps: list[str] | None = None, next_action: str | None = None,
                waiting_on: str = "", waiting_for: str = "") -> str:
    """Build the note text: frontmatter + an Overview stub + a Progress stub.

    Field order: ``title, type, sequence, status, branch, area, waiting_on,
    waiting_for, origin, queue, created, updated``; ``sequence`` appears only on persistent boards. ``branch`` is optional and stores only a portable Git
    ref; the current worktree path is discovered at runtime.
    ``status`` is the state machine (``backlog``/``active``/``blocked``); fresh
    items default to ``backlog``. ``queue`` is emitted bare when unranked and
    unquoted otherwise. No ``doc`` on a fresh item.

    ``origin`` names the bundle, phase or milestone the item came out of. It is
    a free-text project vocabulary, not a validated enum, and the line is
    omitted entirely when blank — an empty ``origin:`` in every note would make
    a board that does not use the field look like one that forgot to fill it.

    The body scaffolds the two specified sections and stops. ``## References`` and
    any further working-draft headings are conventions an item earns, not
    empty headings printed up front.

    This is the board's single note template.
    """
    validate_progress(steps, next_action)
    progress = "" if next_action is None else f"Next: {next_action.strip()}\n\n"
    progress += "".join(f"- [ ] {step}\n" for step in (_with_step_ids(steps) if steps else [STEP_PLACEHOLDER]))
    queue_line = f"queue: {queue}" if queue is not None else "queue:"
    branch_line = f"branch: {_yaml_str(branch)}\n" if branch else ""
    origin_line = f"origin: {_yaml_str(origin)}\n" if origin else ""
    waiting_lines = f"waiting_on: {waiting_on}\n" if waiting_on else ""
    waiting_lines += f"waiting_for: {_yaml_str(waiting_for)}\n" if waiting_for else ""
    sequence_line = f"sequence: {sequence}\n" if sequence is not None else ""
    frontmatter = (
        "---\n"
        f"title: {_yaml_str(title)}\n"
        "type: todo-item\n"
        f"{sequence_line}"
        f"status: {status}\n"
        f"{branch_line}"
        f"area: {_yaml_str(area)}\n"
        f"{waiting_lines}"
        f"{origin_line}"
        f"{queue_line}\n"
        f"created: {created}\n"
        f"updated: {updated}\n"
        "---\n"
    )
    values = (problem, outcome, effort, risk)
    # A bare `>` between lines makes each label its own paragraph in every renderer.
    lines = ">\n".join(f"> **{label}** — {value or placeholder}\n"
                       for label, value, placeholder in zip(OVERVIEW_LABELS, values, OVERVIEW_PLACEHOLDERS))
    body = (
        "\n"
        "> [!note] Overview\n"
        f"{lines}"
        "\n"
        "## Progress\n"
        "\n"
        f"{progress}"
    )
    return frontmatter + body


# ---------------------------------------------------------------------------
# Listing / selection.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Item:
    """A parsed open board item."""

    item_id: str
    path: Path
    meta: dict

    @property
    def item_type(self) -> str:
        return str(self.meta.get("type") or DEFAULT_TYPE)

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
    def waiting_on(self) -> str | None:
        """Whose move is next (a ``WAITING_ON`` key), or None when unset or unknown."""
        value = self.meta.get("waiting_on")
        return value if isinstance(value, str) and value in WAITING_ON else None

    @property
    def waiting_for(self) -> str:
        """What is needed from them, on one line."""
        return " ".join(str(self.meta.get("waiting_for") or "").split())

    @property
    def waiting_label(self) -> str:
        """The one text every view shows, such as ``You: approve the three checks``."""
        if self.waiting_on is None:
            return ""
        who = WAITING_ON[self.waiting_on]
        return f"{who}: {self.waiting_for}" if self.waiting_for else who

    @property
    def autonomous(self) -> bool:
        """Marked safe for an agent to start and finish alone, low risk, and an agent can start now."""
        return (self.meta.get("autonomous") is True and self.waiting_on == "agent"
                and self.status in ("backlog", "active") and self.levels.get("risk") == "low")

    @property
    def levels(self) -> dict[str, str]:
        """The note's ``effort`` and ``risk`` levels, each absent when its line states none."""
        try:
            return overview_levels(self.path.read_text(encoding="utf-8"))
        except OSError:
            return {}

    @property
    def status(self) -> str:
        """The state the note declares; ticked steps never imply that work is under way."""
        return str(self.meta.get("status") or DEFAULT_STATUS)

    @property
    def idea(self) -> bool:
        """A backlog item captured as a title and one Problem sentence."""
        try:
            return self.status == "backlog" and is_idea(self.path.read_text(encoding="utf-8"))
        except OSError:
            return False

    @property
    def progress(self) -> tuple[int, int]:
        try:
            return progress_counts(self.path.read_text(encoding="utf-8"))
        except OSError:
            return 0, 0

    @property
    def status_label(self) -> str:
        if self.idea:
            return "backlog (idea)"
        done, total = self.progress
        state = self.status
        return f"{state} ({done}/{total})" if total and state in {"active", "backlog", "blocked"} else state

    def progress_fields(self) -> dict:
        """Shared machine-readable progress and presentation for board consumers."""
        done, total = self.progress
        return {"status_label": self.status_label,
                "progress": {"done": done, "total": total}}

    @property
    def branch(self) -> str:
        """Portable Git branch associated with this item, if any."""
        return str(self.meta.get("branch") or "")

    @property
    def origin(self) -> str:
        """The bundle, phase or milestone this item came out of, or "".

        Free text in the project's own vocabulary (``R10``, ``2026-Q3``,
        ``onboarding``) — the board neither validates nor infers it, so a blank
        means "no owning bundle", never "not filled in yet".
        """
        return str(self.meta.get("origin") or "")

    @property
    def blocked(self) -> bool:
        return self.status == "blocked"
