"""The terminal table keeps the accepted geometry and complete board identities."""
# covers: skills/todo-board/todoboard/table.py
from __future__ import annotations

from todoboard import records, table

from .conftest import write_note


def test_accepted_widths_at_100_columns(board_repo):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608202351a-long", queue=1, area="risk mapping",
               title="Review flood exposure before the next planning meeting")
    output = table.format_items(records.load(tasks), terminal_columns=100)
    lines = output.splitlines()
    assert lines[0] == "TODO"
    assert lines[1].startswith("  #   ID")
    assert len(lines[1]) == 100
    assert len(lines[2]) == 100
    assert all(len(line) == 100 for line in lines[3:])
    assert "t2608202351a" in output
    assert "risk mapping" in output
    assert table._widths(100) == [2, 12, table.ITEM_MIN, 12, 12]


def test_only_item_grows_with_the_terminal():
    narrow, wide = table._widths(100), table._widths(160)
    assert wide[2] - narrow[2] == 60
    assert [w for i, w in enumerate(wide) if i != 2] == [w for i, w in enumerate(narrow) if i != 2]


def test_narrow_table_wraps_without_losing_id_or_status(board_repo):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608202351a-long", queue=12, area="workflow architecture",
               title="A long item title that should continue on later lines",
               extra="status: blocked\n")
    output = table.format_items(records.load(tasks), terminal_columns=50)
    assert all(len(line) <= 50 for line in output.splitlines())
    assert "t2608202351" in output
    assert "blocked" in output
    assert "12" in output.splitlines()[3][2:4]


def test_empty_table_has_no_header():
    assert table.format_items([], terminal_columns=100) == "TODO\n  No open items"


def test_wrap_breaks_after_a_hyphen_not_mid_word():
    assert table._wrap("the raw-climate path", 9) == ["the raw-", "climate", "path"]
    assert table._wrap("raw-climate", 20) == ["raw-climate"]


def test_title_names_repo_and_update_time():
    from datetime import datetime
    assert table.title("repo", datetime(2026, 10, 3, 9, 5)) == "TODO · repo\nupdated 2026-10-03 09:05"
    assert table.title("repo", None) == "TODO · repo"
    assert table.format_items([], terminal_columns=100, heading="TODO · repo").startswith("TODO · repo\n")
    heading = table.title("repo", datetime(2026, 10, 3, 9, 5))
    lines = table.format_items([], terminal_columns=100, heading=heading).splitlines()
    assert lines[:3] == ["TODO · repo", "updated 2026-10-03 09:05", ""]


def test_item_column_shrinks_to_its_longest_title(board_repo):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608202351a-short", queue=1, area="dev", title="Short title")
    lines = table.format_items(records.load(tasks), terminal_columns=160).splitlines()
    header = lines[1]
    assert header.index("Area") - header.index("Item") == len("Short title") + len(table.GAP)
