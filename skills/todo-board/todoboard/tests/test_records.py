"""Persistent discovery excludes evidence and views agree on identity ordering."""
# covers: skills/todo-board/todoboard/records.py
from pathlib import Path

import pytest

from todoboard import board, cli, lifecycle, records, storage
from .conftest import commit_all, initialize  # noqa: F401 (sibling tests import initialize from here)


def test_capture_idea_close_reopen_and_evidence(board_repo: Path) -> None:
    initialize(board_repo)
    with storage.locked(board_repo):
        note = records.create(board_repo, "Improve search", idea="Search retained evidence",
                              area="tooling", origin="review")
        assert note.relative_to(board_repo).as_posix() == "dev/tasks/t001/t001-improve-search.md"
        (note.parent / "verification.md").write_text("evidence", encoding="utf-8")
        assert len(records.load(note.parent.parent)) == 1
        selected = records.select(records.load(note.parent.parent), area="tooling", origin="review")
        assert [item.item_id for item in selected] == ["t001"]
        assert selected[0].status_label == "backlog (idea)"
        for state in ("active", "blocked"):
            with pytest.raises(ValueError, match="Overview"):
                records.set_state(note, state, reason="Await data" if state == "blocked" else "")
        lifecycle.transition(note, "close", result="Later", outcome="dropped")
        items = records.select(records.load(note.parent.parent), view="closed")
        assert [item.item_id for item in items] == ["t001"]
        lifecycle.transition(note, "reopen", result="Consider again")
        assert board.parse_meta(note.read_text())["status"] == "backlog"
        assert (note.parent / "verification.md").read_text() == "evidence"


def test_duplicate_flat_and_nested_identity_refuses(board_repo: Path) -> None:
    initialize(board_repo)
    with storage.locked(board_repo):
        note = records.create(board_repo, "Example", idea="Useful")
    (note.parent.parent / note.name).write_bytes(note.read_bytes())
    with pytest.raises(ValueError, match="Duplicate"):
        records.load(note.parent.parent)


def test_prefixed_supporting_document_names_both_files(board_repo: Path) -> None:
    initialize(board_repo)
    with storage.locked(board_repo):
        note = records.create(board_repo, "Example", idea="Useful")
    (note.parent / "t001-aaa-review.md").write_text("# Review\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"t001-aaa-review\.md, t001-example\.md.*rename"):
        records.load(note.parent.parent)


@pytest.mark.parametrize("options, expected", [
    ([], "- [ ] <first step>\n"),
    (["--next", "Open fixture"], "Next: Open fixture\n\n- [ ] <first step>\n"),
    (["--step", "Investigate", "--step", "Fix", "--next", "Open fixture"],
     "Next: Open fixture\n\n- [ ] S1 Investigate\n- [ ] S2 Fix\n"),
    (["--step", "F1 Wrong path", "--step", "F2 Missing rule"], "- [ ] F1 Wrong path\n- [ ] F2 Missing rule\n"),
])
def test_persistent_add_progress(board_repo: Path, options, expected) -> None:
    initialize(board_repo)
    assert cli.main(["--root", str(board_repo), "add", "Work", *options]) == 0
    note = board_repo / "dev/tasks/t001/t001-work.md"
    text = note.read_text(encoding="utf-8")
    assert text.endswith("## Progress\n\n" + expected)


@pytest.mark.parametrize("options", [
    ["--step", ""], ["--step", "  "], ["--step", "First\nSecond"],
    ["--step", "Valid", "--step", "Invalid\r"],
    ["--next", ""], ["--next", "  "], ["--next", "First\rSecond"],
    ["--idea", "Useful", "--step", "Work"],
    ["--idea", "Useful", "--next", "Work"],
    ["--idea", "Useful", "--status", "active"],
    ["--idea", "Useful", "--outcome", "Better"],
])
def test_invalid_progress_does_not_allocate(board_repo: Path, options) -> None:
    initialize(board_repo)
    tasks = board_repo / "dev/tasks"
    before = {p.relative_to(tasks): p.read_bytes() for p in tasks.rglob("*") if p.is_file()}
    assert cli.main(["--root", str(board_repo), "add", "Work", *options]) == 1
    assert {p.relative_to(tasks): p.read_bytes() for p in tasks.rglob("*") if p.is_file()} == before
    assert cli.main(["--root", str(board_repo), "add", "Valid"]) == 0
    assert (tasks / "t001/t001-valid.md").exists()


def test_numeric_and_date_sorting_and_explicit_view_conflict() -> None:
    items = [board.Item(f"t{n:03d}", Path(f"t{n:03d}.md"),
                        {"status": state, "sequence": n, "created": "2026-10-23",
                         "updated": "2026-10-23", "queue": rank})
             for n, state, rank in [(999, "backlog", 1), (1000, "backlog", 1),
                                    (2, "backlog", None), (1, "closed", None)]]
    assert [it.item_id for it in records.select(items)] == ["t1000", "t999", "t002"]
    with pytest.raises(ValueError, match="incompatible"):
        records.select(items, view="work", status="closed")
    assert len(records.select(items, view="all")) == 4


def test_ideas_sort_last_start_once_planned_and_pass_check(board_repo: Path, capsys) -> None:
    initialize(board_repo)
    with storage.locked(board_repo):
        planned = records.create(board_repo, "Planned", problem="Slow", outcome="Fast", effort="Low", risk="Low",
                                 area="tooling", steps=["Fix it"])
        idea = records.create(board_repo, "Idea", idea="Finding one area is slow.")
        ranked = records.create(board_repo, "Ranked idea", idea="Worth doing next.", queue=1)
    items = records.select(records.load(planned.parent.parent))
    assert [item.path for item in items] == [ranked, planned, idea]
    assert cli.main(["--root", str(board_repo), "check"]) == 0
    text = idea.read_text(encoding="utf-8")
    idea.write_text(text + ">\n> **Outcome** — Quick\n>\n> **Effort** — Low\n>\n> **Risk** — Low\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Progress step"):
        records.set_state(idea, "active")
    with idea.open("a", encoding="utf-8") as stream:
        stream.write("\n## Progress\n\n- [ ] S1 Index the areas\n")
    assert records.set_state(idea, "active")


def test_retired_someday_note_reads_as_backlog_and_migrates(board_repo: Path, capsys) -> None:
    initialize(board_repo)
    with storage.locked(board_repo):
        note = records.create(board_repo, "Old idea", idea="Useful")
    note.write_text(note.read_text(encoding="utf-8").replace("status: backlog", "status: someday"), encoding="utf-8")
    item, = records.select(records.load(note.parent.parent))
    assert (item.status, item.status_label) == ("backlog", "backlog (idea)")
    assert records.set_state(note, "backlog")
    assert "status: backlog" in note.read_text(encoding="utf-8")
    assert not records.set_state(note, "backlog")
    for arguments in (["list", "--view", "someday"], ["status", "t001", "someday"]):
        with pytest.raises(SystemExit):
            cli.main(["--root", str(board_repo), *arguments])


@pytest.mark.parametrize("old, new, reason", [
    ("queue: null", "waiting_for: choose: A or B", "not valid YAML"),
    ("last_event: 1", "last_event: 2", "disagrees with closure history"),
])
def test_unreadable_note_is_named_in_the_refusal(tmp_path: Path, old: str, new: str, reason: str) -> None:
    note = tmp_path / "t001" / "t001-example.md"
    note.parent.mkdir()
    note.write_text("---\ntitle: Example\ntype: todo-item\nqueue: null\n---\n\nBody\n", encoding="utf-8")
    if "last_event" in old:
        lifecycle.transition(note, "close", result="Done")
    note.write_text(note.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
    with pytest.raises(ValueError, match=rf"t001/t001-example\.md: .*{reason}"):
        records.load(tmp_path)
