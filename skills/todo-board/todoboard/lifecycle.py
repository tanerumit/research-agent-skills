"""Persistent task transitions for explicitly adopted boards.

One atomic note is the authority for state and its closure history. Callers own
the canonical board lock and rendering; these functions never commit or delete.
"""
from __future__ import annotations

import json
import os
import re
import uuid
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from . import board

OPEN_STATES = board.STATUSES
STATES = (*OPEN_STATES, "closed")
HISTORY_HEADING = "## Closure history"
HISTORY_MARKER = "<!-- todoboard:closure-history -->"
_DATE_FIELDS = ("created", "updated")
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_HISTORY = re.compile(
    r"(?ms)^## Closure history\n<!-- todoboard:closure-history -->\n"
    r"```json\n(.*?)\n```\s*\Z"
)


def atomic_write(path: Path, text: str, *, errors: str = "strict") -> None:
    """Flush a sibling temporary file before replacing the complete authority."""
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ValueError(f"Refusing linked authority: {path.name}")
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with temporary.open("x", encoding="utf-8", errors=errors, newline="\n") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def read_history(text: str) -> tuple[str, list[dict[str, Any]]]:
    """Separate the generated history; reject malformed or ambiguous sections."""
    match = _HISTORY.search(text)
    if not match:
        if HISTORY_MARKER in text or re.search(r"(?m)^## Closure history\s*$", text):
            raise ValueError("Malformed closure history; repair before transition")
        return text.rstrip(), []
    prefix = text[:match.start()].rstrip()
    if HISTORY_MARKER in prefix or re.search(r"(?m)^## Closure history\s*$", prefix):
        raise ValueError("Multiple closure histories")
    try:
        events = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid closure-history JSON") from exc
    if not isinstance(events, list):
        raise ValueError("Closure history must be an event list")
    for number, event in enumerate(events, 1):
        if (not isinstance(event, dict) or type(event.get("event")) is not int
                or event.get("event") != number):
            raise ValueError("Closure event numbers must be consecutive")
        if event.get("action") not in {"close", "reopen", "correct"}:
            raise ValueError("Unknown closure event action")
        if not isinstance(event.get("result"), str) or not event["result"].strip():
            raise ValueError("Closure event needs a result or reason")
        try:
            timestamp = datetime.fromisoformat(event["at"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Closure event needs an ISO timestamp") from exc
        if timestamp.tzinfo is None:
            raise ValueError("Closure event timestamps need a timezone")
    return prefix, events


def validate_history(meta: dict[str, Any], events: list[dict[str, Any]]) -> None:
    """Replay history and require frontmatter to agree with its current closure."""
    closed: dict[str, Any] | None = None
    for event in events:
        action = event["action"]
        if action == "close":
            if closed is not None or event.get("prior_state") not in (*OPEN_STATES, board.RETIRED_STATUS):
                raise ValueError("Close event has invalid prior state")
            if event.get("outcome") not in board.OUTCOMES:
                raise ValueError("Close event has invalid outcome")
            closed = dict(event)
        elif action == "correct":
            if closed is None or event.get("target") != closed["event"]:
                raise ValueError("Correction must target the current close event")
            closed["result"] = event["result"]
        else:
            if closed is None:
                raise ValueError("Reopen without a close")
            # Reopening returned a someday item to someday until that state was retired.
            allowed = {board.DEFAULT_STATUS}
            if closed["prior_state"] == board.RETIRED_STATUS:
                allowed.add(board.RETIRED_STATUS)
            if event.get("destination") not in allowed:
                raise ValueError("Reopen destination disagrees with latest close")
            closed = None
    if type(meta.get("last_event", 0)) is not int or meta.get("last_event", 0) != len(events):
        raise ValueError("Frontmatter event number disagrees with closure history")
    if meta.get("status", "backlog") not in STATES:
        raise ValueError("Invalid task status")
    if closed is None:
        if meta.get("status") == "closed" or any(
            key in meta for key in ("outcome", "closed_at", "result")
        ):
            raise ValueError("Open task has closure metadata")
    elif (meta.get("status") != "closed"
          or meta.get("closed_at") != closed["at"]
          or meta.get("outcome") != closed["outcome"]
          or meta.get("result") != closed["result"]):
        raise ValueError("Frontmatter disagrees with latest closure")


def compose(meta: dict[str, Any], body: str, events: list[dict[str, Any]]) -> str:
    """Serialize a complete note, preserving its authored body.

    Calendar dates and empty values are written bare (``updated: 2026-11-10``,
    ``queue:``), matching the scaffold, so Obsidian's property editor has nothing
    to normalize. Timestamps such as ``closed_at`` stay strings.
    """
    meta = {key: (date.fromisoformat(value) if key in _DATE_FIELDS and isinstance(value, str)
                  and _ISO_DATE.fullmatch(value) else value) for key, value in meta.items()}
    dumped = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True)
    result = "---\n" + re.sub(r"(?m)^([A-Za-z_]+): null$", r"\1:", dumped)
    result += "---\n\n" + body.strip() + "\n"
    if events:
        result += f"\n{HISTORY_HEADING}\n{HISTORY_MARKER}\n```json\n"
        result += json.dumps(events, indent=2, ensure_ascii=False) + "\n```\n"
    return result


def local_day(at: str) -> str:
    """The user's calendar date for a recorded UTC timestamp."""
    return datetime.fromisoformat(at).astimezone().date().isoformat()


def transition(
    note: Path, action: str, *, result: str, outcome: str = "shipped",
    now: str | None = None,
) -> bool:
    """Close, correct or reopen without moving or deleting any task material.

    Returns False for an identical close/correction retry. Caller holds the lock.
    """
    result = result.strip()
    if not result:
        raise ValueError("An explicit result or reopening reason is required")
    if action not in {"close", "correct", "reopen"}:
        raise ValueError("Unknown transition")
    original = note.read_text(encoding="utf-8")
    prefix, events = read_history(original)
    meta = board.parse_meta(prefix)
    validate_history(meta, events)
    front = board._FRONTMATTER_RE.match(prefix + "\n")
    assert front is not None
    body = prefix[front.end():]
    state = meta.get("status") or "backlog"
    at = now or datetime.now(timezone.utc).isoformat(timespec="microseconds")
    event: dict[str, Any] = {"event": len(events) + 1, "at": at,
                             "action": action, "result": result}
    if action == "close":
        if outcome not in board.OUTCOMES:
            raise ValueError("Invalid closure outcome")
        if state == "closed":
            if meta["outcome"] == outcome and meta["result"] == result:
                return False
            raise ValueError("Conflicting close; use correct-close or reopen first")
        event.update(outcome=outcome, prior_state=state)
        meta.update(status="closed", outcome=outcome, closed_at=at, result=result, queue=None)
        for key in ("waiting_on", "waiting_for", "autonomous"):
            meta.pop(key, None)
    else:
        if state != "closed":
            raise ValueError(f"Cannot {action} an open task")
        latest = next(event for event in reversed(events) if event["action"] == "close")
        if action == "correct":
            if meta["result"] == result:
                return False
            event["target"] = latest["event"]
            meta["result"] = result
        else:
            event["destination"] = board.DEFAULT_STATUS
            meta.update(status=board.DEFAULT_STATUS, queue=None)
            for key in ("outcome", "closed_at", "result"):
                meta.pop(key, None)
    events.append(event)
    meta.update(last_event=len(events), updated=local_day(at))
    validate_history(meta, events)
    text = compose(meta, body, events)
    if action == "reopen":
        text = board.set_status(text, board.DEFAULT_STATUS)  # Clears a leftover blocked reason.
    atomic_write(note, text)
    return True
