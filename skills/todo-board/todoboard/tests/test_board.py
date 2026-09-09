"""Tests for board note I/O helpers (todoboard.board)."""
from __future__ import annotations

from datetime import datetime
import os
import subprocess
import time

import pytest

from todoboard import board


# ---------------------------------------------------------------------------
# parse_meta / queue_value / decrement_queue / resolve_note (ported)
# ---------------------------------------------------------------------------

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


def test_decrement_queue_unquotes_a_quoted_value():
    """Preserving `"4"` only defers the rewrite to Obsidian, which unquotes it."""
    out = board.decrement_queue(
        '---\ntitle: T\ntype: todo-item\nqueue: "5"\n---\nbody\n')
    assert "queue: 4\n" in out
    assert '"4"' not in out
    assert out.endswith("body\n")


def test_decrement_queue_bare_value():
    out = board.decrement_queue("---\nqueue: 5\ntype: todo-item\n---\nx\n")
    assert "queue: 5" not in out and "queue: 4" in out


def test_decrement_queue_none_when_no_queue():
    assert board.decrement_queue("---\ntitle: T\ntype: todo-item\n---\nx\n") is None


def test_decrement_queue_ignores_body_occurrence():
    text = '---\nqueue: "3"\ntype: todo-item\n---\nnotes: queue: "9" in prose\n'
    out = board.decrement_queue(text)
    assert "queue: 2\n" in out
    assert 'queue: "9" in prose' in out  # body untouched


# ---------------------------------------------------------------------------
# stamp_updated
# ---------------------------------------------------------------------------

def test_stamp_updated_rewrites_the_date():
    out = board.stamp_updated(
        "---\ntitle: T\ntype: todo-item\nupdated: 2026-07-29\n---\nbody\n",
        "2026-08-05")
    assert "updated: 2026-08-05\n" in out
    assert "2026-07-29" not in out
    assert out.endswith("body\n")


def test_stamp_updated_ignores_body_occurrence():
    text = "---\nupdated: 2026-07-29\ntype: todo-item\n---\nsaid updated: 2026-01-01\n"
    out = board.stamp_updated(text, "2026-08-05")
    assert "updated: 2026-08-05\n" in out
    assert "said updated: 2026-01-01" in out  # body untouched


def test_stamp_updated_none_when_field_absent():
    assert board.stamp_updated("---\ntitle: T\ntype: todo-item\n---\nx\n",
                               "2026-08-05") is None


def test_stamp_updated_none_without_frontmatter():
    assert board.stamp_updated("no frontmatter here\n", "2026-08-05") is None


# ---------------------------------------------------------------------------
# id derivation (new)
# ---------------------------------------------------------------------------

def test_slugify_kebab_case():
    assert board.slugify("Add a New Board Item!") == "add-a-new-board-item"
    assert board.slugify("  multiple   spaces  ") == "multiple-spaces"


def test_minute_stamp_injectable():
    assert board.minute_stamp(datetime(2026, 7, 24, 16, 47)) == "2607241647"


def test_next_suffix_first_is_empty():
    assert board.next_suffix([], "2607241647") == ""


def test_next_suffix_advances_past_used_suffixes():
    assert board.next_suffix(["t2607241647", "t2607241647a"], "2607241647") == "b"
    assert board.next_suffix(["t2607241647"], "2607241647") == "a"


def test_next_suffix_ignores_other_minutes_and_legacy_ids():
    assert board.next_suffix(["t2607241646", "t260724a"], "2607241647") == ""


def test_derive_id_first_of_minute(tmp_path):
    assert board.derive_id(tmp_path, now=datetime(2026, 7, 24, 16, 47)) == "t2607241647"


def test_derive_id_same_minute_collision_a_b_c(tmp_path):
    now = datetime(2026, 7, 24, 16, 47)
    first = board.derive_id(tmp_path, now=now)
    (tmp_path / f"{first}-one.md").write_text("x", encoding="utf-8")
    second = board.derive_id(tmp_path, now=now)
    (tmp_path / f"{second}-two.md").write_text("x", encoding="utf-8")
    third = board.derive_id(tmp_path, now=now)
    assert (first, second, third) == ("t2607241647", "t2607241647a", "t2607241647b")


def test_reserved_ids_include_closed_log_entries(board_repo):
    (board_repo / "dev" / "LOG.md").write_text(
        "| Closed | ID |\n| --- | --- |\n| 2026-07-24 | t2607241647 |\n", encoding="utf-8")
    assert board.reserved_ids(board_repo, "2607241647") == ["t2607241647"]


def test_reserved_ids_recognizes_legacy_log_entries(board_repo):
    (board_repo / "dev" / "LOG.md").write_text(
        "| Closed | ID |\n| --- | --- |\n| 2026-07-24 | t260724a |\n", encoding="utf-8")
    assert board.reserved_ids(board_repo, "260724") == ["t260724a"]


def test_reservation_lock_excludes_another_adder(board_repo):
    with board.reservation_lock(board_repo, timeout=0):
        with pytest.raises(board.ReservationLockTimeout):
            with board.reservation_lock(board_repo, timeout=0):
                pass


def test_reservation_lock_recovers_stale_file(board_repo):
    common = subprocess.run(
        ["git", "rev-parse", "--git-common-dir"], cwd=board_repo,
        capture_output=True, text=True, check=True,
    )
    lock = (board_repo / common.stdout.strip()).resolve() / "todoboard-id-reservation.lock"
    lock.write_text("stale", encoding="utf-8")
    old = time.time() - board._LOCK_STALE_AFTER - 1
    os.utime(lock, (old, old))
    with board.reservation_lock(board_repo, timeout=0):
        assert lock.exists()
    assert not lock.exists()


# ---------------------------------------------------------------------------
# scaffold_note (new)
# ---------------------------------------------------------------------------

def test_scaffold_note_frontmatter_and_body(tmp_path):
    note = board.scaffold_note(
        tmp_path, "Convert dashboards to bases",
        effort=2, area="agent-system", queue=3,
        what="do the thing", why="unblock X", now=datetime(2026, 7, 24, 16, 47),
    )
    assert note.item_id == "t2607241647"
    assert note.path.name == "t2607241647-convert-dashboards-to-bases.md"
    text = note.text
    # Field order + values match the live board schema exactly.
    assert text.startswith(
        "---\n"
        "title: Convert dashboards to bases\n"
        "type: todo-item\n"
        "status: backlog\n"
        "effort: 2\n"
        "area: agent-system\n"
        "queue: 3\n"
        "created: 2026-07-24\n"
        "updated: 2026-07-24\n"
        "---\n"
    )
    assert "> [!note] Overview" in text
    assert "> **What** — do the thing" in text
    assert "> **Why** — unblock X" in text
    assert "> **Effort** — large" in text
    # The retired `progress:` field must not come back as frontmatter; the
    # `## Progress` checklist below is what replaced it.
    assert "progress:" not in text
    assert "\ndoc:" not in text


def test_scaffold_note_scaffolds_a_progress_checklist(tmp_path):
    note = board.scaffold_note(tmp_path, "A thing", now=datetime(2026, 7, 24, 16, 47))
    assert note.text.endswith("\n## Progress\n\n- [ ] <first step>\n")


def test_scaffold_note_leaves_further_sections_unscaffolded(tmp_path):
    """Refs and working-draft headings are earned, not printed empty."""
    note = board.scaffold_note(tmp_path, "A thing", now=datetime(2026, 7, 24, 16, 47))
    assert "## Refs" not in note.text
    assert "## Details" not in note.text


def test_scaffold_note_queue_is_unquoted(tmp_path):
    """Obsidian rewrites `queue: "3"` to `queue: 3`, so emit it unquoted."""
    note = board.scaffold_note(tmp_path, "A thing", queue=3,
                               now=datetime(2026, 7, 24, 16, 47))
    assert "\nqueue: 3\n" in note.text
    assert 'queue: "3"' not in note.text


def test_scaffold_note_unranked_queue_is_bare(tmp_path):
    note = board.scaffold_note(tmp_path, "A thing", now=datetime(2026, 7, 24, 16, 47))
    assert "\nqueue:\n" in note.text
    assert "> **Effort** — small" in note.text  # effort default 1


def test_scaffold_default_status_is_backlog(tmp_path):
    note = board.scaffold_note(tmp_path, "A thing", now=datetime(2026, 7, 24, 16, 47))
    assert "\nstatus: backlog\n" in note.text


def test_scaffold_explicit_status(tmp_path):
    note = board.scaffold_note(tmp_path, "A thing", status="blocked",
                               now=datetime(2026, 7, 24, 16, 47))
    assert "\nstatus: blocked\n" in note.text


def test_scaffold_optional_branch_is_portable_ref(tmp_path):
    note = board.scaffold_note(
        tmp_path, "A thing", branch="feat/a-thing",
        now=datetime(2026, 7, 24, 16, 47),
    )
    assert "\nbranch: feat/a-thing\n" in note.text
    assert "worktree:" not in note.text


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


def test_scaffold_note_explicit_slug(tmp_path):
    note = board.scaffold_note(
        tmp_path, "Some long title", slug="short", now=datetime(2026, 7, 24, 16, 47))
    assert note.path.name == "t2607241647-short.md"


# ---------------------------------------------------------------------------
# load_items (new)
# ---------------------------------------------------------------------------

def test_load_items_sorted_unranked_last(tmp_path):
    def note(stem, q):
        qline = f'queue: "{q}"\n' if q is not None else "queue:\n"
        (tmp_path / f"{stem}.md").write_text(
            f"---\ntitle: {stem}\ntype: todo-item\narea: dev\n{qline}---\nb\n",
            encoding="utf-8")

    note("t260101a-ten", 10)
    note("t260101b-two", 2)
    note("t260101c-none", None)
    note("t260101d-nine", 9)
    ids = [it.item_id for it in board.load_items(tmp_path)]
    # queue 2, 9, 10, then unranked
    assert ids == ["t260101b", "t260101d", "t260101a", "t260101c"]


def test_load_items_skips_non_todo_items(tmp_path):
    (tmp_path / "t260101a-item.md").write_text(
        "---\ntitle: T\ntype: todo-item\narea: dev\nqueue: \"1\"\n---\nb\n",
        encoding="utf-8")
    (tmp_path / "t260101b-log.md").write_text(
        "---\ntitle: L\ntype: log\n---\nb\n", encoding="utf-8")
    ids = [it.item_id for it in board.load_items(tmp_path)]
    assert ids == ["t260101a"]
