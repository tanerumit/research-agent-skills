"""Closed tasks move under dev/tasks/_completed/ and links keep resolving."""
# covers: skills/todo-board/todoboard/relocate.py
# covers: skills/todo-board/todoboard/persistent.py
import json
import os
from pathlib import Path

import pytest

from todoboard import cli, lifecycle, records, relocate
from .conftest import commit_all
from .test_records import initialize


def _run(root: Path, capsys, *args: str) -> dict:
    assert cli.main(["--root", str(root), *args, "--json"]) == 0
    return json.loads(capsys.readouterr().out)


def test_close_reopen_and_migration_keep_links(board_repo: Path, capsys) -> None:
    initialize(board_repo)
    capsys.readouterr()
    first = Path(_run(board_repo, capsys, "add", "First", "--outcome", "One", "--problem", "Two",
                      "--effort", "Low", "--risk", "Low", "--step", "Do it", "--area", "code", "--waiting-on", "agent")["path"])
    second = Path(_run(board_repo, capsys, "add", "Second", "--outcome", "One", "--problem", "Two",
                       "--effort", "Low", "--risk", "Low", "--step", "Do it", "--area", "code", "--waiting-on", "agent")["path"])
    (first.parent / "evidence.md").write_text("[back](../t002/t002-second.md)\n", encoding="utf-8")
    first.write_text(first.read_text(encoding="utf-8").replace("doc:", "")
                     + "\n## References\n\nSee [second](../t002/t002-second.md) and [own](evidence.md).\n", encoding="utf-8")
    second.write_text(second.read_text(encoding="utf-8")
                      + "\nUses [evidence](../t001/evidence.md#top).\n", encoding="utf-8")
    status = board_repo / "STATUS.md"
    status.write_text("[e](dev/tasks/t001/evidence.md) and `dev/tasks/t001/evidence.md`\n", encoding="utf-8")
    originals = {path: path.read_text(encoding="utf-8") for path in (second, status)}
    commit_all(board_repo)

    closed = _run(board_repo, capsys, "done", "t001", "--result", "Shipped")
    moved = board_repo / "dev/tasks/_completed/t001"
    assert Path(closed["path"]) == moved / "t001-first.md"
    assert not (board_repo / "dev/tasks/t001").exists()
    assert "[evidence](../_completed/t001/evidence.md#top)" in second.read_text(encoding="utf-8")
    assert status.read_text(encoding="utf-8") == (
        "[e](dev/tasks/_completed/t001/evidence.md) and `dev/tasks/_completed/t001/evidence.md`\n")
    note = (moved / "t001-first.md").read_text(encoding="utf-8")
    assert "[second](../../t002/t002-second.md)" in note and "[own](evidence.md)" in note
    assert (moved / "evidence.md").read_text(encoding="utf-8") == "[back](../../t002/t002-second.md)\n"
    assert _run(board_repo, capsys, "check")["errors"] == 0
    assert [row["id"] for row in _run(board_repo, capsys, "list", "--view", "closed")] == ["t001"]

    # The files to commit with the move are named, as they are in the JSON.
    assert set(closed["rewritten"]) >= {"STATUS.md", "dev/tasks/t002/t002-second.md"}
    assert cli.main(["--root", str(board_repo), "reopen", "t001", "--reason", "Revisit"]) == 0
    named = [line.split(": ")[1] for line in capsys.readouterr().out.splitlines() if "links updated" in line]
    assert sorted(named) == sorted(path.replace("_completed/", "") for path in closed["rewritten"])
    assert (board_repo / "dev/tasks/t001/t001-first.md").exists()
    assert not moved.exists()
    assert {path: path.read_text(encoding="utf-8") for path in originals} == originals

    # A closed task left in place, as on a board adopted before _completed/, is migrated.
    _run(board_repo, capsys, "done", "t002", "--result", "Shipped")
    os.replace(board_repo / "dev/tasks/_completed/t002", board_repo / "dev/tasks/t002")
    codes = {issue.get("code") for issue in _run(board_repo, capsys, "check")["issues"]}
    assert "closed-outside-completed" in codes
    assert set(_run(board_repo, capsys, "relocate-closed")["moved"]) == {"t002"}
    assert (board_repo / "dev/tasks/_completed/t002/t002-second.md").exists()
    # Closing cleared whose move is next, so only the reopened t001 needs a new answer.
    issues = _run(board_repo, capsys, "check")["issues"]
    assert [issue["code"] for issue in issues] == ["missing-waiting-on"]


def test_migration_rewrites_links_between_tasks_moved_in_one_run(board_repo: Path, capsys) -> None:
    initialize(board_repo)
    capsys.readouterr()
    paths = [Path(_run(board_repo, capsys, "add", name, "--outcome", "One", "--problem", "Two",
                       "--effort", "Low", "--risk", "Low", "--step", "Do it")["path"]) for name in ("First", "Second")]
    paths[0].write_text(paths[0].read_text(encoding="utf-8") + "\n[next](../t002/t002-second.md)\n",
                        encoding="utf-8")
    commit_all(board_repo)
    for identifier in ("t001", "t002"):
        _run(board_repo, capsys, "done", identifier, "--result", "Shipped")
        os.replace(board_repo / f"dev/tasks/_completed/{identifier}", board_repo / f"dev/tasks/{identifier}")
    # Restore the pre-move link, as a board adopted before _completed/ would have it.
    first = board_repo / "dev/tasks/t001/t001-first.md"
    first.write_text(first.read_text(encoding="utf-8").replace("../../t002/", "../t002/"), encoding="utf-8")
    assert set(_run(board_repo, capsys, "relocate-closed")["moved"]) == {"t001", "t002"}
    text = (board_repo / "dev/tasks/_completed/t001/t001-first.md").read_text(encoding="utf-8")
    assert "[next](../t002/t002-second.md)" in text

def test_refused_move_rewrites_nothing_and_a_rerun_finishes(board_repo: Path, capsys, monkeypatch) -> None:
    """Windows refuses to rename a folder another program holds open."""
    initialize(board_repo)
    capsys.readouterr()
    first = Path(_run(board_repo, capsys, "add", "First", "--outcome", "One", "--problem", "Two",
                      "--effort", "Low", "--risk", "Low", "--step", "Do it", "--area", "code", "--waiting-on", "agent")["path"])
    second = Path(_run(board_repo, capsys, "add", "Second", "--outcome", "One", "--problem", "Two",
                       "--effort", "Low", "--risk", "Low", "--step", "Do it", "--area", "code", "--waiting-on", "agent")["path"])
    first.write_text(first.read_text(encoding="utf-8") + "\nSee [second](../t002/t002-second.md).\n",
                     encoding="utf-8")
    second.write_text(second.read_text(encoding="utf-8") + "\nUses [first](../t001/t001-first.md).\n",
                      encoding="utf-8")
    commit_all(board_repo)
    untouched = second.read_text(encoding="utf-8")
    held = {"on": True}
    replace = os.replace

    def refuse(source, target):
        if held["on"] and Path(source).name == "t001":
            raise PermissionError(5, "Access is denied")
        return replace(source, target)

    monkeypatch.setattr(relocate.os, "replace", refuse)
    for command in (["done", "t001", "--result", "Shipped"], ["reopen", "t001", "--reason", "Revisit"]):
        closing = command[0] == "done"
        note = board_repo / ("dev/tasks/t001" if closing else "dev/tasks/_completed/t001") / "t001-first.md"
        before = note.read_text(encoding="utf-8")
        assert cli.main(["--root", str(board_repo), *command]) == 1
        refusal = " ".join("".join(capsys.readouterr()).split())
        assert "Could not move t001" in refusal and "rerun the command" in refusal
        # The move did not happen, so neither did the state change or any link rewrite.
        assert note.read_text(encoding="utf-8") == before
        assert second.read_text(encoding="utf-8") == untouched
        assert _run(board_repo, capsys, "check")["errors"] == 0

        held["on"] = False
        assert cli.main(["--root", str(board_repo), *command]) == 0
        capsys.readouterr()
        assert (board_repo / "dev/tasks/t001").exists() != closing
        assert (board_repo / "dev/tasks/_completed/t001").exists() == closing
        expected = "../_completed/t001/t001-first.md" if closing else "../t001/t001-first.md"
        assert f"[first]({expected})" in second.read_text(encoding="utf-8")
        report = _run(board_repo, capsys, "check")
        assert [issue["code"] for issue in report["issues"]] == ([] if closing else ["missing-waiting-on"])
        untouched = second.read_text(encoding="utf-8")
        held["on"] = True


def _task(root: Path, identifier: str, *, result: str = "", body: str = "") -> Path:
    """Write a planned note for one task, closed in place when ``result`` is given."""
    folder = root / "dev/tasks" / identifier
    folder.mkdir()
    note = folder / f"{identifier}-task.md"
    lifecycle.atomic_write(note, lifecycle.compose(
        {"title": "Task", "type": "todo-item", "status": "backlog", "queue": None},
        f"## Progress\n\n- [ ] S1 Do it\n{body}", []))
    if result:
        lifecycle.transition(note, "close", result=result)
    return note


def test_interrupted_reopen_leaves_a_readable_board_and_a_rerun_finishes(
        adopted_repo: Path, capsys, monkeypatch) -> None:
    _task(adopted_repo, "t001", result="Shipped")
    relocate.move(adopted_repo, "t001", closed=True)
    tasks = adopted_repo / "dev/tasks"
    command = ["--root", str(adopted_repo), "reopen", "t001", "--reason", "Revisit"]

    def interrupt(*args, **kwargs):
        raise KeyboardInterrupt

    for module, step in ((relocate, "_markdown_files"), (lifecycle, "transition")):
        with monkeypatch.context() as patch:
            patch.setattr(module, step, interrupt)
            with pytest.raises(KeyboardInterrupt):
                cli.main(command)
        assert [item.status for item in records.load(tasks)] == ["closed"]
    assert cli.main(command) == 0
    assert "status: backlog" in (tasks / "t001/t001-task.md").read_text(encoding="utf-8")


def test_unreadable_file_refuses_a_close_unchanged(adopted_repo: Path, capsys, monkeypatch) -> None:
    note = _task(adopted_repo, "t001")
    before = note.read_bytes()

    def refuse(*args):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(relocate, "_markdown_files", refuse)
    assert cli.main(["--root", str(adopted_repo), "done", "t001", "--result", "Shipped"]) == 1
    assert note.read_bytes() == before


@pytest.mark.parametrize("closed", [True, False])
def test_rerun_updates_the_links_a_first_attempt_could_not_write(
        adopted_repo: Path, monkeypatch, closed: bool) -> None:
    """A program that has a linking file open makes Windows refuse to replace it."""
    board_repo = adopted_repo
    note = _task(board_repo, "t001", result="Shipped", body="\nSee [other](../t002/t002-task.md) and [own](own.md).\n")
    (note.parent / "own.md").write_text("[other](../t002/t002-task.md#top)\n", encoding="utf-8")
    (note.parent / "held.md").write_text("[other](../t002/t002-task.md) [gone](../t009/x.md)\n", encoding="utf-8")
    _task(board_repo, "t002", body="\nUses [first](../t001/t001-task.md).\n")
    (board_repo / "README.md").write_text("`dev/tasks/t001/own.md`\n", encoding="utf-8")
    commit_all(board_repo)
    if not closed:
        relocate.move(board_repo, "t001", closed=True)
    replace = os.replace

    def refuse(source, target):
        if Path(target).name in {"held.md", "t002-task.md"}:
            raise PermissionError(5, "Access is denied")
        return replace(source, target)

    with monkeypatch.context() as patch:
        patch.setattr(relocate.os, "replace", refuse)
        with pytest.raises(ValueError, match=r"held\.md.*t002/t002-task\.md.*again"):
            relocate.move(board_repo, "t001", closed=closed)
    # One refused file does not keep the others from being updated.
    home, up = ("_completed/t001", "../../t002") if closed else ("t001", "../t002")
    assert (board_repo / "README.md").read_text(encoding="utf-8") == f"`dev/tasks/{home}/own.md`\n"

    folder, rewritten = relocate.move(board_repo, "t001", closed=closed)
    assert rewritten == [f"dev/tasks/{home}/held.md", "dev/tasks/t002/t002-task.md"]
    assert f"[first](../{home}/t001-task.md)" in (board_repo / "dev/tasks/t002/t002-task.md").read_text(encoding="utf-8")
    assert f"[other]({up}/t002-task.md) and [own](own.md)" in (folder / "t001-task.md").read_text(encoding="utf-8")
    assert (folder / "own.md").read_text(encoding="utf-8") == f"[other]({up}/t002-task.md#top)\n"
    assert f"[other]({up}/t002-task.md) [gone](" in (folder / "held.md").read_text(encoding="utf-8")
    assert relocate.move(board_repo, "t001", closed=closed) == (folder, [])


@pytest.mark.parametrize("result", ["See dev/tasks/t001/t001-task.md", "Merged.\ndev/tasks/t001/t001-task.md has the rest."])
def test_move_keeps_the_recorded_result_of_other_tasks(adopted_repo: Path, result: str) -> None:
    board_repo = adopted_repo
    _task(board_repo, "t001", result="Shipped")
    citing = _task(board_repo, "t002", result=result, body="\nSee `dev/tasks/t001/t001-task.md`.\n")
    waiting = _task(board_repo, "t003")
    waiting.write_text(waiting.read_text(encoding="utf-8").replace(
        "queue:", "waiting_for: read dev/tasks/t001/t001-task.md\nqueue:"), encoding="utf-8")
    before = citing.read_text(encoding="utf-8")
    relocate.move(board_repo, "t001", closed=True)
    # Only the authored body follows the move; the closure record stays as it was written.
    assert citing.read_text(encoding="utf-8") == before.replace(
        "`dev/tasks/t001/", "`dev/tasks/_completed/t001/")
    assert "waiting_for: read dev/tasks/_completed/t001/" in waiting.read_text(encoding="utf-8")
    assert {item.item_id for item in records.load(board_repo / "dev/tasks")} == {"t001", "t002", "t003"}


def test_move_leaves_the_tasks_of_other_projects_alone(adopted_repo: Path) -> None:
    """The same number on another board is another task."""
    state = adopted_repo / "dev/tasks/.board.yml"
    state.write_text(state.read_text(encoding="utf-8") + "names: [tools, big.tools]\n", encoding="utf-8")
    _task(adopted_repo, "t001", result="Shipped")
    own = ("dev/tasks/t001/a.md `tools:dev/tasks/t001/` (big.tools:dev/tasks/t001/a.md) "
           "[x](tools:dev/tasks/t001/a.md)\n")
    other = ("notes:dev/tasks/t001/a.md [x](notes:dev/tasks/t001/a.md) my-tools:dev/tasks/t001/ "
             "bigxtools:dev/tasks/t001/ a/notes:dev/tasks/t001/\n")
    page = adopted_repo / "README.md"
    page.write_text(own + other, encoding="utf-8")
    commit_all(adopted_repo)
    relocate.move(adopted_repo, "t001", closed=True)
    assert page.read_text(encoding="utf-8") == own.replace("dev/tasks/", "dev/tasks/_completed/") + other
    relocate.move(adopted_repo, "t001", closed=False)
    assert page.read_text(encoding="utf-8") == own + other


def test_move_accepts_markdown_in_another_encoding(adopted_repo: Path) -> None:
    board_repo = adopted_repo
    _task(board_repo, "t001", result="Shipped")
    (board_repo / "legacy.md").write_bytes(b"caf\xe9\n")
    (board_repo / "linking.md").write_bytes(b"caf\xe9 `dev/tasks/t001/t001-task.md`\n")
    commit_all(board_repo)
    assert relocate.move(board_repo, "t001", closed=True)[1] == ["linking.md"]
    assert (board_repo / "legacy.md").read_bytes() == b"caf\xe9\n"
    assert (board_repo / "linking.md").read_bytes() == b"caf\xe9 `dev/tasks/_completed/t001/t001-task.md`\n"
