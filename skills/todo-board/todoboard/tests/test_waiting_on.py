"""Every open task says whose move is next, and every view shows the same words."""
# covers: skills/todo-board/todoboard/board.py
# covers: skills/todo-board/todoboard/check.py
# covers: skills/todo-board/todoboard/cli.py
# covers: skills/todo-board/todoboard/lifecycle.py
# covers: skills/todo-board/todoboard/persistent.py
# covers: skills/todo-board/todoboard/records.py
# covers: skills/todo-board/todoboard/render.py
# covers: skills/todo-board/todoboard/table.py
import json
from pathlib import Path

import pytest

from todoboard import board, check, cli, lifecycle, records, storage, table

from .conftest import header_of, render_view, row_for

PLANNED = ("--problem", "Slow", "--outcome", "Fast", "--effort", "Low", "--risk", "Low", "--step", "Fix it", "--area", "code")


def run(root: Path, capsys, *args: str) -> str:
    assert cli.main(["--root", str(root), *args]) == 0
    return capsys.readouterr().out


def test_add_shows_the_same_words_in_every_view(adopted_repo: Path, capsys) -> None:
    run(adopted_repo, capsys, "add", "Agent work", *PLANNED, "--waiting-on", "agent")
    run(adopted_repo, capsys, "add", "Checks", *PLANNED, "--waiting-on", "owner",
        "--waiting-for", "decide: keep or drop")
    run(adopted_repo, capsys, "add", "Newest", *PLANNED, "--waiting-on", "others", "--waiting-for", "merge of PR 508")

    rows = json.loads(run(adopted_repo, capsys, "list", "--json"))
    assert [row["id"] for row in rows] == ["t002", "t003", "t001"]  # the owner's move first
    assert rows[0]["waiting_on"] == "owner" and rows[0]["waiting_for"] == "decide: keep or drop"
    assert [row["waiting_label"] for row in rows] == [
        "You: decide: keep or drop", "Others: merge of PR 508", "Agent"]
    assert [row["id"] for row in json.loads(
        run(adopted_repo, capsys, "list", "--waiting-on", "owner", "--json"))] == ["t002"]

    view = render_view(adopted_repo)
    assert header_of(view)[-1] == "Waiting on"
    assert row_for(view, "[t002][]")[-1] == "You: decide: keep or drop"
    assert json.loads(run(adopted_repo, capsys, "check", "--json"))["issues"] == []


def test_queue_rank_still_comes_before_the_owners_move(adopted_repo: Path) -> None:
    with storage.locked(adopted_repo):
        ranked = records.create(adopted_repo, "Ranked", idea="x", queue=1, waiting_on="agent")
        owner = records.create(adopted_repo, "Owner", idea="x", waiting_on="owner", waiting_for="decide")
    assert [item.path for item in records.select(records.load(ranked.parent.parent))] == [ranked, owner]


@pytest.mark.parametrize("options, message", [
    ({"waiting_for": "a decision"}, "needs --waiting-on"),
    ({"waiting_on": "owner"}, "needs --waiting-for"),
    ({"waiting_on": "you"}, "must be one of"),
])
def test_capture_refuses_half_an_answer(adopted_repo: Path, options: dict, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        records.create(adopted_repo, "Work", **options)
    assert records.load(adopted_repo / "dev/tasks") == []


@pytest.mark.parametrize("meta, idea, codes", [
    ({"waiting_on": "agent"}, False, []),
    ({"waiting_on": "time", "waiting_for": "21 December"}, False, []),
    ({}, False, ["missing-waiting-on"]),
    ({}, True, []),
    ({"waiting_on": "owner"}, False, ["missing-waiting-for"]),
    ({"waiting_for": "a decision"}, True, ["missing-waiting-on"]),
    ({"waiting_on": "you", "waiting_for": "a decision"}, False, ["unknown-waiting-on"]),
    ({"waiting_on": "owner", "waiting_for": "x" * 61}, False, ["long-waiting-for"]),
    ({"waiting_on": "agent", "status": "blocked"}, False, ["blocked-on-agent"]),
    ({"execution": "needs-input"}, False, ["retired-execution"]),
    ({"execution": "needs-input", "waiting_on": "agent"}, False, ["retired-execution"]),
    ({"waiting_on": "agent", "queue": "high"}, False, ["invalid-queue"]),
    ({"queue": 1.5}, True, ["invalid-queue"]),
    ({"waiting_on": "agent", "queue": "2"}, False, []),
    ({"waiting_on": "agent", "queue": " "}, False, []),
])
def test_check_prompts_for_a_complete_answer(meta: dict, idea: bool, codes: list[str]) -> None:
    issues = check.waiting_issues(meta, "note.md", idea=idea)
    assert [issue.code for issue in issues] == codes
    assert all((issue.severity == "error") == (issue.code == "unknown-waiting-on") for issue in issues)


@pytest.mark.parametrize("meta, idea, codes", [
    ({"waiting_on": "agent", "autonomous": True, "queue": 1}, False, []),
    ({"waiting_on": "agent", "autonomous": True}, False, ["unranked-autonomous"]),
    ({"waiting_on": "agent", "autonomous": False}, False, []),
    ({"waiting_on": "owner", "waiting_for": "decide", "autonomous": True}, False, ["invalid-autonomous"]),
    ({"waiting_on": "agent", "autonomous": True}, True, ["invalid-autonomous"]),
    ({"waiting_on": "agent", "autonomous": "maybe"}, False, ["invalid-autonomous"]),
])
def test_check_flags_an_autonomous_mark_that_cannot_hold(meta: dict, idea: bool, codes: list[str]) -> None:
    assert [issue.code for issue in check.waiting_issues(meta, "note.md", idea=idea, risk="low")] == codes


@pytest.mark.parametrize("risk", ["medium", "high", None])
def test_check_flags_an_autonomous_mark_without_low_risk(risk: str | None) -> None:
    meta = {"waiting_on": "agent", "autonomous": True}
    assert [issue.code for issue in check.waiting_issues(meta, "note.md", risk=risk)] == ["invalid-autonomous"]


def test_autonomous_lists_only_marked_work_an_agent_can_start(adopted_repo: Path, capsys) -> None:
    def note(title: str, *options: str) -> Path:
        run(adopted_repo, capsys, "add", title, *PLANNED, *options)
        return max((adopted_repo / "dev/tasks").glob("t*/t*.md"))

    def mark(path: Path) -> None:
        path.write_text(path.read_text(encoding="utf-8").replace("area: code\n", "area: code\nautonomous: true\n"),
                        encoding="utf-8")

    marked = note("Marked", "--waiting-on", "agent")
    mark(marked)
    note("Unmarked", "--waiting-on", "agent")
    mark(note("Owner first", "--waiting-on", "owner", "--waiting-for", "decide"))
    blocked = note("Blocked", "--waiting-on", "agent")
    mark(blocked)
    run(adopted_repo, capsys, "status", "t004", "blocked", "--reason", "Upstream release")
    risky = note("Risky", "--waiting-on", "agent", "--risk", "High. Cannot be undone")
    mark(risky)

    rows = json.loads(run(adopted_repo, capsys, "list", "--json"))
    assert {row["id"]: row["autonomous"] for row in rows} == {
        "t001": True, "t002": False, "t003": False, "t004": False, "t005": False}
    assert {row["id"]: (row["effort"], row["risk"]) for row in rows}["t005"] == ("low", "high")
    assert [row["id"] for row in json.loads(
        run(adopted_repo, capsys, "list", "--autonomous", "--json"))] == ["t001"]

    with storage.locked(adopted_repo):
        lifecycle.transition(marked, "close", result="Done")
    assert "autonomous" not in board.parse_meta(marked.read_text(encoding="utf-8"))


def test_next_autonomous_follows_rank_and_skips_other_work(adopted_repo: Path, capsys) -> None:
    def note(title: str, rank: str | None, *, marked: bool) -> Path:
        options = ("--queue", rank) if rank else ()
        run(adopted_repo, capsys, "add", title, *PLANNED, "--waiting-on", "agent", *options)
        path = max((adopted_repo / "dev/tasks").glob("t*/t*.md"))
        if marked:
            path.write_text(path.read_text(encoding="utf-8").replace("area: code\n", "area: code\nautonomous: true\n"),
                            encoding="utf-8")
        return path

    note("Not marked", "1", marked=False)
    assert json.loads(run(adopted_repo, capsys, "next", "--autonomous", "--json")) is None
    assert "No autonomous item" in run(adopted_repo, capsys, "next", "--autonomous")

    note("Unranked", None, marked=True)
    assert json.loads(run(adopted_repo, capsys, "next", "--autonomous", "--json")) is None
    assert "without a queue rank" in run(adopted_repo, capsys, "next", "--autonomous")

    note("Later", "3", marked=True)
    first = note("Sooner", "2", marked=True)
    assert json.loads(run(adopted_repo, capsys, "next", "--autonomous", "--json"))["id"] == "t004"
    assert json.loads(run(adopted_repo, capsys, "next", "--json"))["id"] == "t001"

    with storage.locked(adopted_repo):
        lifecycle.transition(first, "close", result="Done")
    assert json.loads(run(adopted_repo, capsys, "next", "--autonomous", "--json"))["id"] == "t003"


def test_closing_clears_the_answer_and_old_closed_notes_stay_valid(adopted_repo: Path, capsys) -> None:
    with storage.locked(adopted_repo):
        note = records.create(adopted_repo, "Work", problem="Slow", outcome="Fast", effort="Low", risk="Low", steps=["Fix"],
                              area="code", waiting_on="owner", waiting_for="decide")
        note.write_text(note.read_text(encoding="utf-8").replace("area: code\n", "area: code\nexecution: bespoke\n"),
                        encoding="utf-8")
        lifecycle.transition(note, "close", result="Done")
    meta = board.parse_meta(note.read_text(encoding="utf-8"))
    assert "waiting_on" not in meta and "waiting_for" not in meta
    assert meta["execution"] == "bespoke"
    report = json.loads(run(adopted_repo, capsys, "check", "--json"))
    assert {issue["code"] for issue in report["issues"]} <= {"closed-outside-completed"}


def test_terminal_list_puts_the_answer_under_the_title(adopted_repo: Path) -> None:
    with storage.locked(adopted_repo):
        note = records.create(adopted_repo, "Short", idea="x", waiting_on="owner", waiting_for="approve three checks")
    items = records.load(note.parent.parent)
    lines = table.format_items(items, terminal_columns=100).splitlines()
    column = lines[1].index("Item")
    assert lines[3][column:].startswith("Short")
    assert lines[4][column:].startswith("You: approve three checks")
    assert "You:" in table.format_items(items, terminal_columns=50)
    assert "You:" not in table.format_items(items, terminal_columns=100, view="all")
