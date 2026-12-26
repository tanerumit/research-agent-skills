"""Progress drives consistent reporting without mutating lifecycle authorities."""
# covers: skills/todo-board/todoboard/board.py
# covers: skills/todo-board/todoboard/render.py
# covers: skills/todo-board/todoboard/cli.py
# covers: skills/todo-board/todoboard/persistent.py
# covers: skills/todo-board/todoboard/table.py
# covers: skills/todo-board/todoboard/check.py
import json
import re
from pathlib import Path

import pytest

from todoboard import board, cli
from .test_records import initialize


def test_progress_excludes_examples_nested_steps_and_other_sections() -> None:
    text = (
        "```md\n## Progress\n- [x] An example\n```\n"
        "## Progress\n- [x] Implemented\n- [ ] Verify\n"
        "  - [x] Nested detail\n~~~md\n- [x] Another example\n~~~\n"
        "### Qualification\n- [X] Qualified\n## Evidence\n- [x] Unrelated\n"
    )
    assert board.progress_counts(text) == (2, 3)


@pytest.mark.parametrize("state", ["backlog", "active", "blocked", "closed"])
@pytest.mark.parametrize("completed", [0, 1, 2])
def test_ticked_steps_never_change_the_declared_state(
    tmp_path: Path, state: str, completed: int,
) -> None:
    path = tmp_path / "note.md"
    path.write_text("## Progress\n" + "".join(
        f"- [{'x' if i < completed else ' '}] Step {i}\n" for i in range(2)
    ), encoding="utf-8")
    item = board.Item("t001", path, {"status": state})
    assert item.status == state
    assert item.progress_fields()["progress"] == {"done": completed, "total": 2}


def test_live_json_filters_terminal_and_markdown_agree(board_repo: Path, capsys) -> None:
    initialize(board_repo)

    def run(*args: str) -> str:
        assert cli.main(["--root", str(board_repo), *args]) == 0
        return capsys.readouterr().out

    capsys.readouterr()
    created = json.loads(run(
        "add", "Repair progress", "--queue", "1", "--step", "Implement", "--step", "Verify",
        "--problem", "The board is stale", "--outcome", "Report current progress",
        "--effort", "Low", "--risk", "Low", "--next", "Run qualification", "--json",
    ))
    note = Path(created["path"])
    note.write_text(note.read_text(encoding="utf-8").replace("- [ ] S1 Implement", "- [x] S1 Implement"),
                    encoding="utf-8")
    before = note.read_bytes()
    row = json.loads(run("list", "--status", "backlog", "--json"))[0]
    assert (row["status"], row["status_label"]) == ("backlog", "backlog (1/2)")
    assert row["progress"] == {"done": 1, "total": 2}
    declared = re.search(r"^updated: (\S+)$", note.read_text(encoding="utf-8"), re.M)
    assert declared and row["updated"] == declared.group(1)
    assert json.loads(run("list", "--status", "active", "--json")) == []
    assert json.loads(run("next", "--json"))["progress"] == row["progress"]
    assert "(1/2)" in run("list")
    run("render")
    assert "backlog (1/2)" in (board_repo / "dev/TODO.md").read_text(encoding="utf-8")
    assert note.read_bytes() == before
    run("status", created["id"], "blocked", "--reason", "Awaiting qualification")
    blocked = json.loads(run("list", "--status", "blocked", "--json"))[0]
    assert blocked["status"] == "blocked" and blocked["progress"] == row["progress"]
