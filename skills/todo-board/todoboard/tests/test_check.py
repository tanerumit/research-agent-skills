"""The board check sees invalid notes that ordinary list/render skip."""
# covers: skills/todo-board/todoboard/check.py
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from todoboard.check import _budget_words, closure_issues, reference_issues, scan
from todoboard.cli import main


def _note(tasks: Path, stem: str, body: str) -> None:
    (tasks / f"{stem}.md").write_text(body, encoding="utf-8")


def test_missing_next_is_advisory_only_for_active_tasks(adopted_repo: Path, capsys) -> None:
    tasks = adopted_repo / "dev/tasks"
    for suffix, state, action in (("a", "active", ""), ("b", "backlog", ""),
                                  ("c", "blocked", ""), ("d", "active", "Next: Read the fixture.\n")):
        _note(tasks, f"t2601011200{suffix}-work", f"""---
title: Work
type: todo-item
status: {state}
area: code
waiting_on: time
waiting_for: the fixture run
---
> [!note] Overview
> **Problem** — repair the input
> **Outcome** — processing fails
> **Effort** — Low
> **Risk** — Low
## Progress
{action}
- [ ] Repair the parser
""")
    assert main(["--root", str(adopted_repo), "check", "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["errors"] == 0
    assert [(i["code"], i["severity"], i["path"]) for i in report["issues"]] == [
        ("missing-next-action", "warning", "dev/tasks/t2601011200a-work.md")]


def test_check_reports_all_structural_drift(adopted_repo: Path, capsys) -> None:
    tasks = adopted_repo / "dev/tasks"
    _note(tasks, "t2601011200-unknown", "---\ntitle: Unknown\ntype: known-issue\n---\n")
    _note(tasks, "t2601011201-watch", """---
title: Retired type
type: watch-item
---
> [!note] Overview
> **Problem** — a fact
> **Outcome** — it matters
> **Trigger** — an observable change
""")
    _note(tasks, "t2601011203-stub", """---
title: Stub
type: todo-item
---
> [!note] Overview
> **Problem** — a fact
> **Outcome** — it matters
> **Effort** — Low
> **Risk** — Low
## Progress
- [ ] <first step>
""")
    _note(tasks, "t2601011202-work", """---
title: Work
type: todo-item
status: backlog
---
> [!note] Overview
> **Problem** — change it
> **Outcome** — it costs time
> **Effort** — Low
> **Risk** — Low
## Context
An old record.
## Progress
- [ ] First step
  - [ ] Nested step
""")
    before = {p.name: p.read_bytes() for p in tasks.glob("t*.md")}
    # The scanner itself: an adopted board's `check` refuses unknown types before reporting.
    files, found = scan(tasks)
    assert before == {p.name: p.read_bytes() for p in tasks.glob("t*.md")}
    report = {"files": files, "issues": [issue.as_dict() for issue in found]}
    assert any(issue["severity"] == "error" for issue in report["issues"])
    codes = {issue["code"] for issue in report["issues"]}
    assert report["files"] == 4
    assert sum(i["code"] == "unknown-type" for i in report["issues"]) == 2
    assert {"unknown-type", "placeholder",
            "progress-order", "nested-step"} <= codes
    assert all(issue["path"].startswith("dev/tasks/") for issue in report["issues"])
    assert main(["--root", str(adopted_repo), "check", "--json"]) == 1
    assert "not a board item" in capsys.readouterr().err


def test_check_clean_and_advisory_only(adopted_repo: Path, capsys) -> None:
    tasks = adopted_repo / "dev/tasks"
    assert main(["--root", str(adopted_repo), "check"]) == 0
    assert "0 notes" in capsys.readouterr().out
    steps = "".join(f"- [ ] S{i} Step {i}\n" for i in range(1, 9))
    _note(tasks, "t2601011200-many", """---
title: Work
type: todo-item
status: backlog
area: code
waiting_on: agent
---
> [!note] Overview
> **Problem** — change it
> **Outcome** — it costs time
> **Effort** — Low
> **Risk** — Low
## Progress
""" + steps)
    assert main(["--root", str(adopted_repo), "check", "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["errors"] == 0
    assert report["warnings"] == 1
    assert report["issues"][0]["code"] == "long-checklist"


def test_check_warns_on_a_title_past_the_soft_cap(adopted_repo: Path, capsys) -> None:
    tasks = adopted_repo / "dev/tasks"
    for stem, title in (("t2601011200-ok", "x" * 80), ("t2601011201-long", "x" * 81),
                        ("t2601011202-clipped", "x" * 141)):
        _note(tasks, stem, f"""---
title: {title}
type: todo-item
---
> [!note] Overview
> **Problem** — a fact
> **Outcome** — it matters
> **Effort** — Low
> **Risk** — Low
## Progress
- [ ] First step
""")
    assert main(["--root", str(adopted_repo), "check", "--json"]) == 0
    issues = json.loads(capsys.readouterr().out)["issues"]
    long = sorted((i["path"], i["message"]) for i in issues if i["code"] == "long-title")
    assert [p.rsplit("/", 1)[-1] for p, _ in long] == [
        "t2601011201-long.md", "t2601011202-clipped.md"]
    assert "clipped" in long[1][1] and "clipped" not in long[0][1]


def test_open_notes_need_an_area_from_the_closed_list(adopted_repo: Path, capsys) -> None:
    for stem, status, area in (("t2601011200-ok", "backlog", "pipeline"),
                               ("t2601011201-old", "active", "wf4"),
                               ("t2601011202-none", "backlog", ""),
                               ("t2601011203-closed", "closed", "wf4")):
        _note(adopted_repo / "dev/tasks", stem, f"""---
title: Area
type: todo-item
status: {status}
area: {area}
---
> [!note] Overview
> **Problem** — a fact
>
> **Outcome** — a result
>
> **Effort** — Low
> **Risk** — Low
## Progress
- [ ] First step
""")
    # The scanner itself: an adopted board refuses a closed note without closure history.
    _, found = scan(adopted_repo / "dev/tasks")
    flagged = sorted((i.path.rsplit("/", 1)[-1], i.message.split(";")[0])
                     for i in found if i.code == "unknown-area")
    assert flagged == [("t2601011201-old.md", "area 'wf4' is not in the board area list"),
                       ("t2601011202-none.md", "area is missing")]


def test_area_list_matches_the_note_anatomy_table() -> None:
    from todoboard.check import AREAS
    reference = Path(__file__).resolve().parents[2] / "references" / "note-anatomy.md"
    if not reference.is_file():  # a vendored package may ship without the skill references
        return
    section = reference.read_text(encoding="utf-8").split("\n## Areas\n", 1)[1].split("\n## ", 1)[0]
    assert tuple(re.findall(r"(?m)^\| `([a-z-]+)` \|", section)) == AREAS


def test_check_warns_on_a_long_area(adopted_repo: Path, capsys) -> None:
    tasks = adopted_repo / "dev/tasks"
    for stem, area in (("t2601011200-ok", "wf1 catalog"), ("t2601011201-wide", "distribution"),
                       ("t2601011202-long", "architecture1"), ("t2601011203-words", "a b c")):
        _note(tasks, stem, f"""---
title: Short
type: todo-item
area: {area}
---
> [!note] Overview
> **Problem** — a fact
> **Outcome** — it matters
> **Effort** — Low
> **Risk** — Low
## Progress
- [ ] First step
""")
    assert main(["--root", str(adopted_repo), "check", "--json"]) == 0
    issues = json.loads(capsys.readouterr().out)["issues"]
    flagged = sorted(i["path"].rsplit("/", 1)[-1] for i in issues if i["code"] == "long-area")
    assert flagged == ["t2601011202-long.md", "t2601011203-words.md"]


def test_check_flags_the_retired_overview_labels(adopted_repo: Path, capsys) -> None:
    """A note still written with What / Why / Effort must be migrated, not passed."""
    _note(adopted_repo / "dev/tasks", "t2601011200-old", """---
title: Old labels
type: todo-item
---
> [!note] Overview
> **What** — a fact
> **Why** — it matters
> **Effort** — one edit
## Progress
- [ ] First step
""")
    assert main(["--root", str(adopted_repo), "check", "--json"]) == 1
    messages = [i["message"] for i in json.loads(capsys.readouterr().out)["issues"]
                if i["code"] == "overview-field"]
    assert messages == [f"Overview needs a nonempty {label} line"
                        for label in ("Problem", "Outcome", "Risk")]


def test_previous_labels_pass_with_a_migration_warning(adopted_repo: Path, capsys) -> None:
    _note(adopted_repo / "dev/tasks", "t2601011200-old", """---
title: Previous labels
type: todo-item
area: code
waiting_on: agent
---
> [!note] Overview
> **What changes** — a fact
> **Why it matters** — it matters
> **What it takes** — one edit
## Progress
- [ ] First step
""")
    assert main(["--root", str(adopted_repo), "check", "--json"]) == 0
    codes = [i["code"] for i in json.loads(capsys.readouterr().out)["issues"]]
    assert codes == ["previous-overview-labels"]


def test_size_and_unknowns_notes_pass_with_a_migration_warning_and_still_start(adopted_repo: Path, capsys) -> None:
    _note(adopted_repo / "dev/tasks", "t2601011200-old", """---
title: Size labels
type: todo-item
status: backlog
area: code
waiting_on: agent
---
> [!note] Overview
> **Problem** — a fact
> **Outcome** — a result
> **Size and unknowns** — Small. Unknown: none

## Progress

- [ ] First step
""")
    assert main(["--root", str(adopted_repo), "check", "--json"]) == 0
    codes = [i["code"] for i in json.loads(capsys.readouterr().out)["issues"]]
    assert codes == ["previous-overview-labels"]
    assert main(["--root", str(adopted_repo), "status", "t2601011200", "active"]) == 0


def test_effort_and_risk_open_with_a_level(adopted_repo: Path, capsys) -> None:
    for stem, effort in (("t2601011200-ok", "Medium. Three call sites"),
                       ("t2601011201-bad", "Two sessions")):
        _note(adopted_repo / "dev/tasks", stem, f"""---
title: Size
type: todo-item
---
> [!note] Overview
> **Problem** — a fact
> **Outcome** — a result
> **Effort** — {effort}
> **Risk** — Low
## Progress
- [ ] First step
""")
    assert main(["--root", str(adopted_repo), "check", "--json"]) == 0
    flagged = [i["path"].rsplit("/", 1)[-1] for i in json.loads(capsys.readouterr().out)["issues"]
               if i["code"] == "overview-level"]
    assert flagged == ["t2601011201-bad.md"]


def test_length_warnings_skip_structured_sections_and_finding_trackers(adopted_repo: Path, capsys) -> None:
    tracker = "".join(f"- [ ] F{i} Finding {i}\n" for i in range(1, 11))
    evidence = "## Evidence\n\n" + "word " * 400 + "\n"
    overview = """---
title: Work
type: todo-item
area: code
waiting_on: agent
---
> [!note] Overview
> **Problem** — a fact
>
> **Outcome** — a result
>
> **Effort** — Low
> **Risk** — Low
## Progress
"""
    _note(adopted_repo / "dev/tasks", "t2601011200-ok", overview + tracker + evidence)
    _note(adopted_repo / "dev/tasks", "t2601011201-long", overview + tracker.replace("F10", "Ten")
          + "## Notes\n\n" + "word " * 400 + "\n")
    assert main(["--root", str(adopted_repo), "check", "--json"]) == 0
    flagged = sorted((i["path"].rsplit("/", 1)[-1], i["code"])
                     for i in json.loads(capsys.readouterr().out)["issues"])
    assert flagged == [("t2601011201-long.md", "long-checklist"), ("t2601011201-long.md", "long-note")]


def test_document_guide_is_outside_the_word_budget_under_either_heading():
    """Notes written before the section was renamed keep ``## Refs``."""
    assert _budget_words("one two\n## References\nlinks here\n") == 2
    assert _budget_words("one two\n## Refs\nlinks here\n") == 2


def _task_folder(tmp_path: Path, *files: str) -> Path:
    folder = tmp_path / "t001"
    for name in ("t001-work.md", *files):
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x", encoding="utf-8")
    return folder / "t001-work.md"


def test_documents_missing_from_references_are_named(tmp_path: Path) -> None:
    note = _task_folder(tmp_path, "a.md", "b c.md", "fix.patch", "reviews/one.txt", "reviews/two.txt",
                        ".tmp/scratch.log")
    # A link elsewhere in the note does not list the document in its guide.
    text = "## Evidence\n\n[b](fix.patch)\n\n## {}\n\n- [a](a.md#top)\n- [b](b%20c.md)\n- [all](reviews/)\n"
    for heading in ("References", "Refs"):
        [issue] = reference_issues(text.format(heading), note, "note")
        assert (issue.code, issue.severity, issue.line) == ("unlisted-document", "warning", 5)
        assert issue.message.endswith(": fix.patch")
    assert not reference_issues(text.format("References") + "- [[fix.patch]]\n", note, "note")
    [issue] = reference_issues("## Progress\n", note, "note")
    assert issue.message.endswith(": a.md, b c.md, fix.patch and 2 more")


def test_linking_the_task_folder_itself_lists_nothing(tmp_path: Path) -> None:
    note = _task_folder(tmp_path, "a.md")
    assert reference_issues("## References\n\n[here](./) [up](../)\n", note, "note")


def test_flat_notes_and_lone_notes_need_no_references(tmp_path: Path) -> None:
    assert not reference_issues("## Progress\n", _task_folder(tmp_path), "note")
    (tmp_path / "t002-flat.md").write_text("x", encoding="utf-8")
    assert not reference_issues("## Progress\n", tmp_path / "t002-flat.md", "note")


def test_plain_check_and_done_name_the_unlisted_document(adopted_repo: Path, capsys) -> None:
    root = ["--root", str(adopted_repo)]
    assert main([*root, "add", "Work", "--area", "code", "--problem", "Now", "--outcome", "Then",
                 "--effort", "Low", "--risk", "Low", "--step", "Fix", "--waiting-on", "agent", "--json"]) == 0
    identifier = json.loads(capsys.readouterr().out)["id"]
    (adopted_repo / "dev/tasks" / identifier / "findings.md").write_text("x", encoding="utf-8")
    assert main([*root, "check"]) == 0
    out = capsys.readouterr().out
    assert "1 warnings" in out
    assert f"warning: dev/tasks/{identifier}/" in out and "References: findings.md" in out
    assert main([*root, "done", identifier, "--result", "Fixed"]) == 0
    assert "References: findings.md" in capsys.readouterr().out


@pytest.mark.parametrize(("result", "warns"), [
    ("Landed. Open: wire the count into the PDF route.", True),
    ("Landed; live check pending.", True),
    ("Detach built. No real detach has been run yet. Closes t001.", True),
    ("Landed; the live check is pending in t009.", False),
    ("Roles verified. Fresh-session behavior remains unverified.", False),
    ("Opened the dashboards and fixed both.", False),
])
def test_closing_with_open_work_needs_a_task_that_carries_it(result: str, warns: bool) -> None:
    text = f"---\ntitle: Work\nresult: '{result}'\n---\n\nBody\n"
    note = "dev/tasks/t001/t001-work.md"
    assert ("open-work" in {issue.code for issue in closure_issues(text, note, at_close=True)}) is warns
    assert not closure_issues(text, note)
