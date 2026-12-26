"""Read-only structural checks for every open board note, including invalid types.

These checks intentionally leave prose quality to a reader. Length and step
counts are review prompts, never grounds for discarding retained evidence.
"""
from __future__ import annotations

import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote

import yaml

from .board import (_FRONTMATTER_RE, _ITEM_ID, ITEM_TYPES, OVERVIEW_LABELS,
                    OVERVIEW_PLACEHOLDERS, PREVIOUS_OVERVIEW_LABELS,
                    PREVIOUS_OVERVIEW_PLACEHOLDERS, LEVELS, STEP_PLACEHOLDER,
                    WAITING_FOR_MAX, WAITING_ON,
                    overview_labels_in, overview_levels, progress_counts, resume_fields, queue_value)
from .lifecycle import read_history
from .render import _ITEM_WIDTH as TITLE_HARD_LIMIT

_HEADING = re.compile(r"(?m)^## (.+)$")
_STEP = re.compile(r"(?m)^- \[[ x]\] .+$")
_NESTED_STEP = re.compile(r"(?m)^[ \t]+- \[[ x]\] .+$")
#: The stubs ``add`` writes today, plus the ones older scaffolds wrote.
_PLACEHOLDER = re.compile("|".join(re.escape(text) for text in (
    *OVERVIEW_PLACEHOLDERS, *PREVIOUS_OVERVIEW_PLACEHOLDERS, STEP_PLACEHOLDER,
    "<work shape and main unknown>", "<what the change is>",
    "<why it's worth doing / what it unblocks>",
)))


@dataclass(frozen=True)
class Issue:
    path: str
    line: int
    severity: str
    code: str
    message: str

    def as_dict(self) -> dict[str, str | int]:
        return asdict(self)


#: Board titles should scan at a glance; `render` clips at the hard limit.
TITLE_SOFT_CAP = 80
#: Area is a scan label: one or two words, ideally under 10 characters.
AREA_MAX = 12
#: The closed area list shared by every board (`references/note-anatomy.md` § Areas).
#: Open notes must use one of these; closed notes keep the area they closed with.
AREAS = ("science", "data", "pipeline", "figures", "code", "docs", "knowledge", "agents", "tooling")
#: Word budget for a note body, excluding the structured sections below.
NOTE_WORD_BUDGET = 300
#: A closure result is one short line of outcome plus links, not a report.
RESULT_WORD_BUDGET = 40
#: Structured sections that do not count toward the budget; ad hoc prose still does.
_UNCOUNTED_SECTIONS = ("Work location", "Scope and acceptance", "Evidence", "References", "Closure history")
#: ``Refs`` is the earlier name of ``References``; existing notes keep it.
_UNCOUNTED_HEADING = re.compile(rf"## (?:{'|'.join(map(re.escape, (*_UNCOUNTED_SECTIONS, 'Refs')))})\s*$")
#: A findings-tracker step opens with its finding ID (F1, R12) and may exceed the step ceiling.
#: Ordinary steps carry S-numbered IDs (S1, S2) and keep the ceiling.
_TRACKED_STEP = re.compile(r"- \[[ x]\] (?!S\d)[A-Z]{1,3}\d+\b")


def _budget_words(body: str) -> int:
    """Count body words outside the uncounted structured sections."""
    return sum(len(part.split()) for part in re.split(r"(?m)^(?=## )", body)
               if not _UNCOUNTED_HEADING.match(part.split("\n", 1)[0]))


#: A `.tmp/` path segment: ignored, disposable scratch rather than retained evidence.
_SCRATCH_PATH = re.compile(r"(?<![\w.-])\.tmp/")


#: A closure result that names unfinished work. Stated limits ("unverified") are not matched.
_OPEN_WORK = re.compile(r"\bopen:|\b(?:still|remains?|left) open\b|\bpending\b|\bnot yet\b|\bhas been \w+ yet\b",
                        re.IGNORECASE)
_TASK_ID = re.compile(r"\bt\d{3,}\b")


def closure_issues(text: str, relative: str, *, at_close: bool = False) -> list[Issue]:
    """Review prompts for a closed note's current content; closure history is excluded.

    Length prompts apply only ``at_close``, so retained historical notes are not
    re-flagged on every ``check``.
    """
    prefix, _ = read_history(text)
    issues: list[Issue] = []
    if at_close:
        front = _FRONTMATTER_RE.match(prefix + "\n")
        meta = yaml.safe_load(front.group(1)) if front else {}
        body = prefix[front.end():] if front else prefix
        if _budget_words(body) > NOTE_WORD_BUDGET:
            issues.append(Issue(relative, 1, "warning", "long-note",
                                f"closed note exceeds {NOTE_WORD_BUDGET} words outside structured sections; "
                                "move checkpoint detail into a task-folder evidence file"))
        result = str((meta or {}).get("result") or "")
        carriers = set(_TASK_ID.findall(result)) - {Path(relative).name.split("-", 1)[0]}
        if _OPEN_WORK.search(result) and not carriers:
            issues.append(Issue(relative, 1, "warning", "open-work",
                                "result names unfinished work but no task that carries it; open one and add its ID "
                                "with correct-close"))
        if len(result.split()) > RESULT_WORD_BUDGET:
            issues.append(Issue(relative, 1, "warning", "long-result",
                                f"closure result exceeds {RESULT_WORD_BUDGET} words; keep it short and link evidence"))
    if resume_fields(prefix)["next_action"]:
        issues.append(Issue(relative, 1, "warning", "closed-restart-cue",
                            "closed note keeps a Next: restart cue; remove the cue lines from Progress"))
    match = _SCRATCH_PATH.search(prefix)
    if match:
        issues.append(Issue(relative, prefix[:match.start()].count("\n") + 1, "warning",
                            "scratch-evidence",
                            "closed note cites .tmp/ scratch; move retained evidence into the task folder"))
    return issues


#: The document guide, under its current or earlier heading, up to the next section.
_REFERENCES = re.compile(r"(?ms)^## (?:References|Refs)[ \t]*$(.*?)(?=^## |\Z)")
#: Markdown link targets: inline ``[x](target)`` and reference-style ``[x]: target``.
_LINK_TARGET = re.compile(r"\]\(\s*(?:<([^>\n]+)>|([^\s)]+))|(?m:^\[[^\]\n]+\]:\s*(\S+))")
_WIKILINK = re.compile(r"\[\[([^\]|#\n]+)")
#: Unlisted documents named in one warning before the rest are only counted.
_NAMED_DOCUMENTS = 3


def reference_issues(text: str, note: Path, relative: str) -> list[Issue]:
    """Warn when the task folder holds documents the note's References section does not list.

    A link to a subfolder lists everything in it. Hidden files and folders
    (``.tmp/`` scratch included) are not documents. Flat notes have no folder.
    """
    folder = note.parent
    if folder.name != note.name.split("-", 1)[0]:
        return []
    section = _REFERENCES.search(text)
    guide = section.group(1) if section else ""
    targets = (unquote(next(filter(None, groups))).split("#", 1)[0]
               for groups in _LINK_TARGET.findall(guide))
    listed = {os.path.normpath(target) for target in targets if target}
    wiki = {name.strip().rsplit("/", 1)[-1] for name in _WIKILINK.findall(guide)}
    missing = []
    for directory, folders, files in os.walk(folder):
        folders[:] = sorted(name for name in folders if not name.startswith(".") and name != "__pycache__")
        for name in sorted(files):
            path = (Path(directory) / name).relative_to(folder)
            if name.startswith(".") or path == Path(note.name):
                continue
            covered = {str(path), *(str(parent) for parent in path.parents if parent != Path("."))}
            if not covered & listed and not {name, path.stem} & wiki:
                missing.append(path.as_posix())
    if not missing:
        return []
    names = ", ".join(missing[:_NAMED_DOCUMENTS])
    if len(missing) > _NAMED_DOCUMENTS:
        names += f" and {len(missing) - _NAMED_DOCUMENTS} more"
    line = text[:section.start()].count("\n") + 1 if section else 1
    return [Issue(relative, line, "warning", "unlisted-document",
                  f"list under ## References: {names}")]


def waiting_issues(meta: dict, relative: str, *, idea: bool = False, risk: str | None = None) -> list[Issue]:
    """Check an open note's rank, whose move is next, and its autonomous mark; an idea may leave all out."""
    levels = ", ".join(WAITING_ON)
    value = meta.get("waiting_on") or None
    reason = " ".join(str(meta.get("waiting_for") or "").split())
    if value is not None and (not isinstance(value, str) or value not in WAITING_ON):
        return [Issue(relative, 1, "error", "unknown-waiting-on",
                      f"waiting_on {value!r} is unsupported; use one of {levels}")]
    found: list[tuple[str, str]] = []
    rank = meta.get("queue")
    if rank is not None and str(rank).strip() and queue_value(meta) is None:
        found.append(("invalid-queue", f"queue {rank!r} is not a whole number, so the task counts as unranked"))
    if meta.get("execution"):
        found.append(("retired-execution",
                      f"execution is retired; replace it with waiting_on ({levels}) and waiting_for"))
    elif value is None and not idea:
        found.append(("missing-waiting-on", f"say whose move is next: set waiting_on to one of {levels}"))
    if value is None and reason:
        found.append(("missing-waiting-on", "waiting_for needs waiting_on"))
    if value not in (None, "agent") and not reason:
        found.append(("missing-waiting-for", f"waiting_on {value} needs waiting_for: say what is needed"))
    if len(reason) > WAITING_FOR_MAX:
        found.append(("long-waiting-for",
                      f"waiting_for is {len(reason)} characters; shorten to {WAITING_FOR_MAX} or fewer"))
    mark = meta.get("autonomous")
    if mark is not None and not isinstance(mark, bool):
        found.append(("invalid-autonomous", "autonomous must be true, or left out"))
    elif mark and (value != "agent" or idea or risk != "low"):
        found.append(("invalid-autonomous", "autonomous needs planned work with waiting_on: agent and Low risk; "
                      "remove it when either no longer holds"))
    elif mark and queue_value(meta) is None:
        found.append(("unranked-autonomous", "autonomous work needs a queue rank; set queue: to say when it runs"))
    if value == "agent" and meta.get("status") == "blocked":
        found.append(("blocked-on-agent", "blocked work waits on owner, others or time, not on an agent"))
    return [Issue(relative, 1, "warning", code, message) for code, message in found]


def scan(tasks: Path, *, notes: list[Path] | None = None,
         tasks_path: str = "dev/tasks") -> tuple[int, list[Issue]]:
    """Inspect all ``t*.md`` notes without changing files or hiding bad types."""
    inspect_folders = notes is None
    notes = sorted(tasks.glob("t*.md")) if notes is None else notes
    issues: list[Issue] = []
    for note in notes:
        text = note.read_text(encoding="utf-8")
        relative = f"{tasks_path}/{note.relative_to(tasks).as_posix()}"

        def add(line: int, severity: str, code: str, message: str,
                relative: str = relative) -> None:
            issues.append(Issue(relative, line, severity, code, message))

        front = _FRONTMATTER_RE.match(text)
        if front is None:
            add(1, "error", "frontmatter", "missing or malformed frontmatter")
            continue
        try:
            meta = yaml.safe_load(front.group(1))
        except yaml.YAMLError:
            add(1, "error", "frontmatter", "frontmatter is not valid YAML")
            continue
        if not isinstance(meta, dict):
            add(1, "error", "frontmatter", "frontmatter must be a mapping")
            continue
        if meta.get("status") != "closed":
            issues.extend(waiting_issues(meta, relative, risk=overview_levels(text).get("risk")))
        kind = meta.get("type")
        if kind not in ITEM_TYPES:
            add(1, "error", "unknown-type", f"type {kind!r} is unsupported; use todo-item")
            continue
        title = " ".join(str(meta.get("title") or "").split())
        if len(title) > TITLE_SOFT_CAP:
            clip = " and is clipped in the table" if len(title) > TITLE_HARD_LIMIT else ""
            add(1, "warning", "long-title",
                f"title is {len(title)} characters{clip}; shorten to {TITLE_SOFT_CAP} or fewer")
        area = str(meta.get("area") or "").strip()
        if len(area) > AREA_MAX or len(area.split()) > 2:
            add(1, "warning", "long-area",
                f"area {area!r} should be one or two words, at most {AREA_MAX} characters")
        if meta.get("status") != "closed" and area not in AREAS:
            add(1, "warning", "unknown-area",
                (f"area {area!r} is not in the board area list" if area else "area is missing")
                + "; use one of " + ", ".join(AREAS))
        issues.extend(reference_issues(text, note, relative))
        body = text[front.end():]
        body_line = text[:front.end()].count("\n") + 1

        def line_of(offset: int, body: str = body,
                    body_line: int = body_line) -> int:
            return body_line + body[:offset].count("\n")

        overview = body.find("> [!note] Overview")
        if overview < 0:
            add(body_line, "error", "overview", "missing Overview callout")
        else:
            before = body[:overview].strip()
            if before:
                add(body_line, "error", "overview-order", "Overview must open the note body")
            overview_end = body.find("\n## ", overview)
            callout = body[overview:overview_end if overview_end >= 0 else None]
            labels = overview_labels_in(callout)
            if labels in PREVIOUS_OVERVIEW_LABELS:
                add(line_of(overview), "warning", "previous-overview-labels",
                    "migrate Overview to " + " / ".join(OVERVIEW_LABELS))
            for label in labels:
                if not re.search(rf"(?m)^> \*\*{re.escape(label)}\*\* [—-] \S", callout):
                    add(line_of(overview), "error", "overview-field", f"Overview needs a nonempty {label} line")
            levels = overview_levels(callout)
            for label in ("Effort", "Risk"):
                line = re.search(rf"(?m)^> \*\*{label}\*\* [—-] [^\s<]", callout)
                if labels == OVERVIEW_LABELS and line and label.lower() not in levels:
                    add(line_of(overview + line.start()), "warning", "overview-level",
                        f"{label} should open with " + ", ".join(LEVELS[:-1]) + f" or {LEVELS[-1]}")
            if len(callout.split()) > 140:
                add(line_of(overview), "warning", "long-overview", "Overview exceeds 140 words; review for plain language and move detail below")

        for match in _PLACEHOLDER.finditer(body):
            add(line_of(match.start()), "error", "placeholder", "replace the scaffold placeholder")
        if _budget_words(body) > NOTE_WORD_BUDGET:
            add(1, "warning", "long-note",
                f"note exceeds {NOTE_WORD_BUDGET} words outside {', '.join(_UNCOUNTED_SECTIONS[:-1])}; "
                "review whether assessment or partial-work detail belongs in a linked document")

        headings = list(_HEADING.finditer(body))
        progress = next((m for m in headings if m.group(1) == "Progress"), None)
        if progress is None:
            add(body_line, "error", "missing-progress", "todo-item needs ## Progress")
            continue
        if headings[0] != progress:
            add(line_of(progress.start()), "error", "progress-order", "Progress must be the first ## section after Overview")
        end = next((m.start() for m in headings if m.start() > progress.start()), len(body))
        section = body[progress.end():end]
        started = meta.get("status") == "active" or (
            meta.get("status", "backlog") == "backlog" and progress_counts(text)[0] > 0)
        if started and not resume_fields(text)["next_action"]:
            add(line_of(progress.start()), "warning", "missing-next-action",
                "started item needs a concrete Next: line under Progress for resumption")
        steps = list(_STEP.finditer(section))
        if not steps:
            add(line_of(progress.start()), "error", "missing-step", "Progress needs an actionable checklist step")
        if len(steps) > 7 and not all(_TRACKED_STEP.match(step.group(0)) for step in steps):
            add(line_of(progress.start()), "warning", "long-checklist", f"{len(steps)} steps; review whether this is one item or needs a backing draft")
        for match in _NESTED_STEP.finditer(section):
            add(line_of(progress.end() + match.start()), "error", "nested-step", "Progress checklist must be flat")
    if inspect_folders and tasks.is_dir():
        note_ids = {note.name.split("-", 1)[0] for note in notes}
        for path in sorted(tasks.iterdir()):
            if not path.is_dir() and not path.is_symlink():
                continue
            relative = f"{tasks_path}/{path.name}/"
            if not re.fullmatch(_ITEM_ID, path.name):
                issues.append(Issue(relative, 1, "error", "invalid-task-folder",
                                    "task folder must use only the open item's ID"))
            elif path.is_symlink() or getattr(path, "is_junction", lambda: False)():
                issues.append(Issue(relative, 1, "error", "unsafe-task-folder",
                                    "task folder must be an ordinary directory"))
            elif path.name not in note_ids:
                issues.append(Issue(relative, 1, "error", "orphan-task-folder",
                                    "task folder has no matching flat board note"))
    return len(notes), issues
