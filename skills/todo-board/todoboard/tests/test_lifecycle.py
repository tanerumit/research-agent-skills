"""Persistent closure must preserve evidence and follow the latest close cycle."""
# covers: skills/todo-board/todoboard/lifecycle.py
# covers: skills/todo-board/todoboard/table.py
from datetime import datetime, timezone
from pathlib import Path

import pytest

from todoboard import board, lifecycle, table


def note_at(root: Path, status: str = "backlog") -> Path:
    note = root / "t001-example.md"
    note.write_text(lifecycle.compose(
        {"title": "Example", "type": "todo-item", "status": status, "queue": 4},
        "Authored evidence stays here.\n\n## Progress\n\n- [x] Verified.", [],
    ), encoding="utf-8")
    return note


def metadata(note: Path) -> dict:
    return board.parse_meta(note.read_text(encoding="utf-8"))


@pytest.mark.parametrize("outcome", board.OUTCOMES)
def test_close_retains_all_material_and_identical_retry(tmp_path: Path, outcome: str) -> None:
    note = note_at(tmp_path)
    evidence = tmp_path / "evidence.bin"
    evidence.write_bytes(b"retained evidence")
    assert lifecycle.transition(note, "close", result="Verified", outcome=outcome)
    closed = note.read_bytes()
    assert metadata(note)["queue"] is None
    assert metadata(note)["status"] == "closed"
    assert metadata(note)["outcome"] == outcome
    assert evidence.read_bytes() == b"retained evidence"
    assert "Authored evidence stays here." in closed.decode()
    assert not lifecycle.transition(note, "close", result="Verified", outcome=outcome)
    assert note.read_bytes() == closed
    with pytest.raises(ValueError, match="Conflicting"):
        lifecycle.transition(note, "close", result="Different")
    assert note.read_bytes() == closed


def test_reopen_uses_latest_close_not_creation_or_correction(tmp_path: Path) -> None:
    note = note_at(tmp_path)
    lifecycle.transition(note, "close", result="Retired", outcome="dropped")
    lifecycle.transition(note, "reopen", result="Reconsider")
    assert metadata(note)["status"] == "backlog"
    text = note.read_text(encoding="utf-8").replace("status: backlog", "status: active")
    note.write_text(text, encoding="utf-8")
    lifecycle.transition(note, "close", result="Shipped")
    lifecycle.transition(note, "correct", result="Shipped with evidence")
    lifecycle.transition(note, "correct", result="Clarified evidence")
    lifecycle.transition(note, "reopen", result="Follow-up")
    meta = metadata(note)
    assert meta["status"] == "backlog" and meta["queue"] is None
    assert not {"result", "outcome", "closed_at"} & meta.keys()
    _, events = lifecycle.read_history(note.read_text(encoding="utf-8"))
    assert events[0]["result"] == "Retired"
    assert events[2]["result"] == "Shipped"
    assert events[3]["target"] == events[4]["target"] == 3
    lifecycle.validate_history(meta, events)


def test_retired_someday_records_stay_valid_and_reopen_to_backlog(tmp_path: Path) -> None:
    """Boards hold open notes and closure histories written before someday joined backlog."""
    note = note_at(tmp_path)
    lifecycle.transition(note, "close", result="Retired", outcome="dropped")
    note.write_text(note.read_text(encoding="utf-8").replace(
        '"prior_state": "backlog"', '"prior_state": "someday"'), encoding="utf-8")
    lifecycle.transition(note, "reopen", result="Reconsider")
    assert metadata(note)["status"] == "backlog"
    old = note.read_text(encoding="utf-8").replace('"destination": "backlog"', '"destination": "someday"').replace(
        "status: backlog", "status: someday")
    note.write_text(old, encoding="utf-8")
    assert metadata(note)["status"] == "backlog"
    lifecycle.transition(note, "close", result="Shipped")
    _, events = lifecycle.read_history(note.read_text(encoding="utf-8"))
    assert events[1]["destination"] == "someday" and events[2]["prior_state"] == "backlog"


def test_corrupt_metadata_refuses_without_writes(tmp_path: Path) -> None:
    note = note_at(tmp_path)
    lifecycle.transition(note, "close", result="Verified")
    text = note.read_text(encoding="utf-8").replace("last_event: 1", "last_event: 9")
    note.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="event number"):
        lifecycle.transition(note, "reopen", result="New work")
    assert note.read_text(encoding="utf-8") == text


def test_result_required_and_generated_section_not_overwritten(tmp_path: Path) -> None:
    note = note_at(tmp_path)
    with pytest.raises(ValueError, match="explicit result"):
        lifecycle.transition(note, "close", result=" ")
    with note.open("a", encoding="utf-8") as stream:
        stream.write("\n## Closure history\nManual content\n")
    before = note.read_bytes()
    with pytest.raises(ValueError, match="Malformed"):
        lifecycle.transition(note, "close", result="Verified")
    assert note.read_bytes() == before


def test_reopening_removes_the_blocked_reason(tmp_path: Path) -> None:
    note = note_at(tmp_path, "blocked")
    note.write_text(note.read_text(encoding="utf-8").replace(
        "## Progress\n", "## Progress\n\n*Blocked — Waiting for data.*\n"), encoding="utf-8")
    lifecycle.transition(note, "close", result="Shipped")
    lifecycle.transition(note, "reopen", result="Revisit")
    text = note.read_text(encoding="utf-8")
    assert "*Blocked" not in text and "## Progress\n\n- [x] Verified." in text


@pytest.mark.parametrize("hour", [0, 23])
def test_updated_and_the_closed_column_show_the_local_day(tmp_path: Path, hour: int) -> None:
    note = note_at(tmp_path)
    at = datetime(2026, 12, 24, hour, 30).astimezone(timezone.utc).isoformat()
    lifecycle.transition(note, "close", result="Shipped", now=at)
    meta = metadata(note)
    assert str(meta["updated"]) == "2026-12-24" and meta["closed_at"] == at
    assert "2026-12-24" in table.format_items([board.Item("t001", note, meta)], view="closed")
