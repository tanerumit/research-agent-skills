"""End-to-end opt-in CLI lifecycle and rendered view behavior."""
# covers: skills/todo-board/todoboard/persistent.py
# covers: skills/todo-board/todoboard/cli.py
# covers: skills/todo-board/todoboard/table.py
import json
from pathlib import Path

import pytest

from todoboard import cli, storage
from .test_records import initialize


def test_cli_capture_close_correct_reopen(board_repo: Path, capsys) -> None:
    initialize(board_repo)

    def run(*args: str) -> tuple[int, str]:
        code = cli.main(["--root", str(board_repo), *args])
        return code, capsys.readouterr().out

    capsys.readouterr()
    assert run("render")[0] == 0
    code, output = run("add", "New idea", "--idea", "Useful later", "--json")
    assert code == 0
    note = Path(json.loads(output)["path"])
    evidence = note.parent / "evidence.txt"
    evidence.write_text("keep", encoding="utf-8")
    assert "| backlog (idea)" in (board_repo / "dev/TODO.md").read_text()
    assert run("done", "t001", "--result", "Considered", "--json")[0] == 0
    assert "t001" not in (board_repo / "dev/TODO.md").read_text()
    code, output = run("list", "--view", "closed", "--json")
    assert code == 0 and json.loads(output)[0]["outcome"] == "shipped"
    assert run("correct-close", "t001", "--result", "Evidence clarified")[0] == 0
    assert run("reopen", "t001", "--reason", "Revisit")[0] == 0
    code, output = run("list", "--status", "backlog", "--json")
    assert code == 0 and len(json.loads(output)) == 1
    assert run("drop", "t001", "--result", "No longer needed")[0] == 0
    completed = board_repo / "dev/tasks/_completed/t001"
    assert (completed / evidence.name).read_text() == "keep" and (completed / note.name).exists()
    assert run("done", "t001", "--discard-scratch", "--result", "No longer needed")[0] == 1
    assert run("check", "--json")[0] == 0


def test_legacy_board_does_not_accept_persistent_close_semantics(board_repo: Path, capsys) -> None:
    assert cli.main(["--root", str(board_repo), "drop", "t001", "--result", "Keep evidence"]) == 1
    assert "adoption" in capsys.readouterr().err


def test_trunk_read_refusal(board_repo: Path) -> None:
    initialize(board_repo)
    storage.git(board_repo, "switch", "-c", "feature")
    assert cli.main(["--root", str(board_repo), "list", "--json"]) == 1


@pytest.mark.parametrize("with_cues", [False, True])
def test_next_shows_restart_cues_without_mutation(board_repo: Path, capsys, with_cues: bool) -> None:
    initialize(board_repo)
    options = ["--next", "Open the failing fixture."] if with_cues else []
    assert cli.main(["--root", str(board_repo), "add", "Repair parser", "--queue", "1",
                     "--branch", "fix/parser", *options]) == 0
    note = board_repo / "dev/tasks/t001/t001-repair-parser.md"
    if with_cues:
        text = note.read_text(encoding="utf-8").replace(
            "Next: Open the failing fixture.\n",
            "Next: Open the failing fixture.\nStop when: The failing input is isolated.\n"
            "Resume context: Keep the existing API.\n",
        )
        note.write_text(text, encoding="utf-8")
    before = {path: path.read_bytes() for path in (board_repo / "dev/tasks").rglob("*") if path.is_file()}
    capsys.readouterr()
    assert cli.main(["--root", str(board_repo), "next", "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["next_action"] == ("Open the failing fixture." if with_cues else "")
    assert result["stop_when"] == ("The failing input is isolated." if with_cues else "")
    assert result["resume_context"] == ("Keep the existing API." if with_cues else "")
    assert cli.main(["--root", str(board_repo), "next"]) == 0
    output = capsys.readouterr().out
    assert "t001 [#1] — Repair parser" in output
    assert "note " in output and note.name in output
    assert "branch fix/parser" in output
    if with_cues:
        assert "next Open the failing fixture." in output
        assert "stop when The failing input is isolated." in output
        assert "resume context Keep the existing API." in output
    else:
        assert "record one concrete Next: action" in output
        assert "stop when" not in output and "resume context" not in output
    assert {path: path.read_bytes() for path in before} == before


def test_closure_warns_about_restart_cues_and_scratch_evidence(board_repo: Path, capsys) -> None:
    initialize(board_repo)
    assert cli.main(["--root", str(board_repo), "add", "Repair parser", "--next", "Open the fixture."]) == 0
    capsys.readouterr()
    assert cli.main(["--root", str(board_repo), "done", "t001", "--json",
                     "--result", "Fixed; logs under .tmp/run.log"]) == 0
    warnings = json.loads(capsys.readouterr().out)["warnings"]
    assert any("restart cue" in warning for warning in warnings)
    assert any(".tmp/" in warning for warning in warnings)
    assert cli.main(["--root", str(board_repo), "check", "--json"]) == 0
    codes = {issue["code"] for issue in json.loads(capsys.readouterr().out)["issues"]}
    assert codes == {"closed-restart-cue", "scratch-evidence"}

    note = board_repo / "dev/tasks/_completed/t001/t001-repair-parser.md"
    note.write_text(note.read_text(encoding="utf-8").replace("Next: Open the fixture.\n", ""),
                    encoding="utf-8")
    assert cli.main(["--root", str(board_repo), "correct-close", "t001", "--json",
                     "--result", "Fixed; logs in completion-evidence.md"]) == 0
    assert json.loads(capsys.readouterr().out)["warnings"] == []
    assert cli.main(["--root", str(board_repo), "check", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["issues"] == []


def test_scaffold_shapes_slug_idea_dates_and_closure_length(board_repo: Path, capsys) -> None:
    initialize(board_repo)

    def run(*args: str) -> dict:
        assert cli.main(["--root", str(board_repo), *args, "--json"]) == 0
        return json.loads(capsys.readouterr().out)

    capsys.readouterr()
    long_title = "Return diagram design to official upstream after channel pull request merges"
    note = Path(run("add", long_title)["path"])
    assert note.name == "t001-return-diagram-design-to-official.md"
    assert "effort" not in note.read_text(encoding="utf-8")

    idea = Path(run("add", "Later", "--idea", "Finding one area is slow.")["path"])
    assert "> [!note] Overview\n> **Problem** — Finding one area is slow." in idea.read_text(encoding="utf-8")

    run("status", "t001", "active")
    front = note.read_text(encoding="utf-8").split("---\n")[1]
    assert "\nqueue:\n" in front and "null" not in front and "'" not in front

    warnings = run("done", "t001", "--result", " ".join(["word"] * 41))["warnings"]
    assert any("closure result exceeds" in warning for warning in warnings)


def test_check_warns_when_the_view_is_behind_the_notes(board_repo: Path, capsys) -> None:
    initialize(board_repo)
    view = board_repo / "dev/TODO.md"

    def stale() -> list[dict]:
        capsys.readouterr()
        cli.main(["--root", str(board_repo), "check", "--json"])
        return [issue for issue in json.loads(capsys.readouterr().out)["issues"] if issue.get("code") == "stale-view"]

    assert cli.main(["--root", str(board_repo), "add", "Repair parser", "--step", "Fix it"]) == 0
    view.unlink(missing_ok=True)
    assert stale() == []  # A board without the view has nothing to go stale.
    assert cli.main(["--root", str(board_repo), "render"]) == 0
    assert stale() == []
    view.write_bytes(view.read_bytes().replace(b"\n", b"\r\n"))
    assert stale() == []  # Checkout line endings are not a difference.

    note = next((board_repo / "dev/tasks/t001").glob("t001-*.md"))
    note.write_text(note.read_text(encoding="utf-8").replace("- [ ] S1", "- [x] S1"), encoding="utf-8")
    before = view.read_bytes()
    assert [(issue["path"], issue["severity"]) for issue in stale()] == [("dev/TODO.md", "warning")]
    assert view.read_bytes() == before
    assert cli.main(["--root", str(board_repo), "render"]) == 0
    assert stale() == []
