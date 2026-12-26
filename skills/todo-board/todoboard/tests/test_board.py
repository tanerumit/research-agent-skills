"""Tests for board note I/O helpers (todoboard.board)."""
# covers: skills/todo-board/todoboard/board.py
from __future__ import annotations

import pytest

from todoboard import board


# ---------------------------------------------------------------------------
# parse_meta / queue_value / resolve_note
# ---------------------------------------------------------------------------


def test_restart_cues_ignore_examples_other_sections_and_checklist():
    text = """## Overview
Next: Not the current action.
## Progress
```markdown
Next: An example.
```
- [ ] Next: A broad checklist step.
Next: Inspect the current input.
Stop when: Its source is identified.
### Older context
Resume context: Obsolete advice.
"""
    assert board.resume_fields(text) == {
        "next_action": "Inspect the current input.",
        "stop_when": "Its source is identified.",
        "resume_context": "",
    }

def test_parse_meta_reads_todo_item():
    meta = board.parse_meta("---\ntitle: T\ntype: todo-item\narea: dev\n---\nbody\n")
    assert meta["title"] == "T"
    assert meta["area"] == "dev"


def test_parse_meta_rejects_non_todo_item():
    with pytest.raises(ValueError):
        board.parse_meta("---\ntitle: T\ntype: log\n---\n")


def test_parse_meta_rejects_missing_frontmatter():
    with pytest.raises(ValueError):
        board.parse_meta("no frontmatter at all\n")


def test_resolve_note_single_match(tmp_path):
    (tmp_path / "t260719a-slug.md").write_text("x", encoding="utf-8")
    assert board.resolve_note("t260719a", tmp_path).name == "t260719a-slug.md"


def test_resolve_note_missing_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        board.resolve_note("t999999z", tmp_path)


def test_resolve_note_ambiguous_raises(tmp_path):
    (tmp_path / "t1-a.md").write_text("x", encoding="utf-8")
    (tmp_path / "t1-b.md").write_text("x", encoding="utf-8")
    with pytest.raises(ValueError):
        board.resolve_note("t1", tmp_path)


def test_queue_value_reads_quoted_and_bare_numbers():
    assert board.queue_value({"queue": "4"}) == 4
    assert board.queue_value({"queue": 4}) == 4


def test_queue_value_none_for_unranked():
    assert board.queue_value({}) is None
    assert board.queue_value({"queue": None}) is None
    assert board.queue_value({"queue": ""}) is None
    assert board.queue_value({"queue": "  "}) is None


def test_queue_value_none_for_non_numeric():
    assert board.queue_value({"queue": "later"}) is None


def test_queue_sort_key_unranked_last():
    ranked = board.queue_sort_key({"queue": "3"})
    unranked = board.queue_sort_key({})
    assert ranked < unranked


def test_slugify_kebab_case():
    assert board.slugify("Add a New Board Item!") == "add-a-new-board-item"
    assert board.slugify("  multiple   spaces  ") == "multiple-spaces"
    assert board.slugify("Überschwemmung in Köln, ısı") == "uberschwemmung-in-koln-isi"


# ---------------------------------------------------------------------------
# render_note: the board's single note template
# ---------------------------------------------------------------------------

def _note(title: str = "A thing", **fields) -> str:
    fields.setdefault("area", "")
    fields.setdefault("queue", None)
    return board.render_note("t943", title, created="2026-07-24", updated="2026-07-24", **fields)


def test_render_note_frontmatter_and_body():
    text = _note("Convert dashboards to bases", area="agent-system", queue=3,
                 outcome="do the thing", problem="unblock X")
    # Field order + values match the live board schema exactly.
    assert text.startswith(
        "---\n"
        "title: Convert dashboards to bases\n"
        "type: todo-item\n"
        "status: backlog\n"
        "area: agent-system\n"
        "queue: 3\n"
        "created: 2026-07-24\n"
        "updated: 2026-07-24\n"
        "---\n"
    )
    assert "> [!note] Overview" in text
    assert ("> **Problem** — unblock X\n>\n> **Outcome** — do the thing\n>\n"
            "> **Effort** — <Low, Medium or High, then the work left>\n>\n"
            "> **Risk** — <Low, Medium or High, then what could go wrong or is unknown>\n") in text
    # The retired `progress:` field must not come back as frontmatter; the
    # `## Progress` checklist below is what replaced it.
    assert "progress:" not in text
    assert "\ndoc:" not in text


def test_render_note_scaffolds_a_progress_checklist():
    assert _note().endswith("\n## Progress\n\n- [ ] <first step>\n")


def test_render_note_leaves_further_sections_unscaffolded():
    """References and working-draft headings are earned, not printed empty."""
    text = _note()
    assert "## References" not in text
    assert "## Details" not in text


def test_render_note_queue_is_unquoted():
    """Obsidian rewrites `queue: "3"` to `queue: 3`, so emit it unquoted."""
    text = _note(queue=3)
    assert "\nqueue: 3\n" in text
    assert 'queue: "3"' not in text


def test_render_note_unranked_queue_is_bare():
    text = _note()
    assert "\nqueue:\n" in text
    assert "> **Effort** — <Low, Medium or High, then the work left>" in text


def test_render_note_default_status_is_backlog():
    assert "\nstatus: backlog\n" in _note()


def test_render_note_explicit_status():
    assert "\nstatus: blocked\n" in _note(status="blocked")


def test_render_note_optional_branch_is_portable_ref():
    text = _note(branch="feat/a-thing")
    assert "\nbranch: feat/a-thing\n" in text
    assert "worktree:" not in text


def test_item_status_defaults_and_blocked_flag(tmp_path):
    p = tmp_path / "t.md"
    active = board.Item("t1", p, {"type": "todo-item", "status": "active"})
    missing = board.Item("t2", p, {"type": "todo-item"})
    blocked = board.Item("t3", p, {"type": "todo-item", "status": "blocked"})
    assert active.status == "active" and not active.blocked
    assert missing.status == "backlog"  # missing → backlog
    assert blocked.blocked


def test_item_branch_defaults_to_empty(tmp_path):
    p = tmp_path / "t.md"
    linked = board.Item("t1", p, {"type": "todo-item", "branch": "fix/linked"})
    unlinked = board.Item("t2", p, {"type": "todo-item"})
    assert linked.branch == "fix/linked"
    assert unlinked.branch == ""
