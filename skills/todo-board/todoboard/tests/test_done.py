"""Tests for the `done` close command (todoboard.cli.cmd_done).

Ported from the original close-verb tests: full close, queue compaction
(lower-ranked, middle-item, unranked cases), and the dirty-note abort. The
package is pointed at a temp git repo via ``--root`` — the real portability
path — rather than by monkeypatching a module global.
"""
from __future__ import annotations

import subprocess
from datetime import date

import pytest

from todoboard import cli

from .conftest import LOG_STUB, commit_all, init_repo, write_note


def _staged(path) -> str:
    return subprocess.run(
        ["git", "diff", "--cached", "--name-status"],
        cwd=path, capture_output=True, text=True,
    ).stdout


def test_done_unknown_id_returns_1(board_repo):
    assert cli.main(["--root", str(board_repo), "done", "t999999z"]) == 1


def test_done_bad_outcome_exits(board_repo):
    import pytest
    with pytest.raises(SystemExit):  # argparse rejects the choice
        cli.main(["--root", str(board_repo), "done", "t1", "--outcome", "bogus"])


def test_done_removed_landed_argument_exits(board_repo):
    import pytest
    with pytest.raises(SystemExit):
        cli.main(["--root", str(board_repo), "done", "t1", "--landed", "ADR 0099"])


def test_done_full_close_appends_row_and_removes_note(tmp_path, capsys):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    tasks.mkdir(parents=True)
    note = tasks / "t260101a-a-thing.md"
    note.write_text(
        "---\ntitle: A thing\ntype: todo-item\narea: dev\n---\n> body\n",
        encoding="utf-8",
    )
    log = tmp_path / "dev" / "LOG.md"
    log.write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    rc = cli.main(["--root", str(tmp_path), "done", "t260101a"])
    assert rc == 0
    assert not note.exists()  # note removed
    body = log.read_text(encoding="utf-8")
    assert "t260101a" in body and "A thing" in body
    assert "shipped" not in body
    output = capsys.readouterr().out
    assert "closed t260101a" in output
    assert "— shipped" not in output
    assert "dev/tasks/t260101a-a-thing.md" in _staged(tmp_path)  # deletion staged


def test_done_close_compacts_queue_of_lower_ranked_items(tmp_path):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    tasks.mkdir(parents=True)
    write_note(tasks, "t260101a-closed", queue=1)   # the one we close
    write_note(tasks, "t260101b-four", queue=4)     # below → 3
    write_note(tasks, "t260101c-five", queue=5)     # below → 4
    write_note(tasks, "t260101d-none", queue=None)  # unranked → untouched
    (tmp_path / "dev" / "LOG.md").write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 0
    assert "queue: 3\n" in (tasks / "t260101b-four.md").read_text(encoding="utf-8")
    assert "queue: 4\n" in (tasks / "t260101c-five.md").read_text(encoding="utf-8")
    assert "queue:\n" in (tasks / "t260101d-none.md").read_text(encoding="utf-8")
    staged = _staged(tmp_path)
    assert "t260101b-four.md" in staged
    assert "t260101c-five.md" in staged
    assert "t260101d-none.md" not in staged


def test_done_does_not_compact_when_the_rank_is_still_occupied(tmp_path, capsys):
    """Closing one of several items at a rank leaves no gap, so nothing shifts.

    A rank holding more than one item is a TIER, not a slot. Compacting on a
    close that did not empty it promotes every lower tier by one and merges two
    tiers into one — the ordering is gone and the board reads as if it never
    had it. Regression: this fired on a real board and flattened rank 2 into
    rank 1 while six items still held rank 1.
    """
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    tasks.mkdir(parents=True)
    write_note(tasks, "t260101a-closed", queue=1)   # the one we close
    write_note(tasks, "t260101b-peer", queue=1)     # still holds rank 1
    write_note(tasks, "t260101c-two", queue=2)      # must NOT be promoted
    write_note(tasks, "t260101d-three", queue=3)    # must NOT be promoted
    (tmp_path / "dev" / "LOG.md").write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 0
    assert 'queue: "1"' in (tasks / "t260101b-peer.md").read_text(encoding="utf-8")
    assert 'queue: "2"' in (tasks / "t260101c-two.md").read_text(encoding="utf-8")
    assert 'queue: "3"' in (tasks / "t260101d-three.md").read_text(encoding="utf-8")
    staged = _staged(tmp_path)
    assert "t260101c-two.md" not in staged
    assert "t260101d-three.md" not in staged


def test_done_reports_the_compaction_it_skipped(tmp_path, capsys):
    """A skipped compaction is stated, not silent — the board changed shape."""
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    tasks.mkdir(parents=True)
    write_note(tasks, "t260101a-closed", queue=1)
    write_note(tasks, "t260101b-peer", queue=1)
    write_note(tasks, "t260101c-two", queue=2)
    (tmp_path / "dev" / "LOG.md").write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 0
    output = capsys.readouterr().out
    assert "kept rank" in output and "#1" in output
    assert "shifted down" not in output   # the requeue line, which must not print


def test_done_close_middle_item_leaves_higher_ranked_untouched(tmp_path):
    # Closing #5 from 1,4,5,8,10: only ranks BELOW 5 shift; 1 and 4 stay put.
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    tasks.mkdir(parents=True)
    write_note(tasks, "t260101a-one", queue=1)
    write_note(tasks, "t260101b-four", queue=4)
    write_note(tasks, "t260101c-five", queue=5)   # the one we close
    write_note(tasks, "t260101d-eight", queue=8)  # below → 7
    write_note(tasks, "t260101e-ten", queue=10)   # below → 9
    (tmp_path / "dev" / "LOG.md").write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101c"]) == 0

    def read(stem):
        return (tasks / stem).read_text(encoding="utf-8")

    # Untouched notes keep the fixture's quoting; only rewritten ones normalize.
    assert 'queue: "1"' in read("t260101a-one.md")    # above → untouched
    assert 'queue: "4"' in read("t260101b-four.md")   # above → untouched
    assert "queue: 7\n" in read("t260101d-eight.md")  # below → shifted
    assert "queue: 9\n" in read("t260101e-ten.md")    # below → shifted


def test_done_requeue_stamps_updated_on_shifted_notes(tmp_path):
    """A requeue mutates the note, so its `updated` date moves with it."""
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    tasks.mkdir(parents=True)
    write_note(tasks, "t260101a-closed", queue=1)
    (tasks / "t260101b-below.md").write_text(
        "---\ntitle: Below\ntype: todo-item\narea: dev\nqueue: 4\n"
        "updated: 2020-01-01\n---\nbody\n", encoding="utf-8")
    (tmp_path / "dev" / "LOG.md").write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 0
    shifted = (tasks / "t260101b-below.md").read_text(encoding="utf-8")
    assert "queue: 3\n" in shifted
    assert "updated: 2020-01-01" not in shifted
    assert f"updated: {date.today().isoformat()}\n" in shifted


def test_done_close_unranked_item_leaves_queue_untouched(tmp_path, capsys):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    tasks.mkdir(parents=True)
    write_note(tasks, "t260101a-closed", queue=None)
    write_note(tasks, "t260101b-two", queue=2)
    (tmp_path / "dev" / "LOG.md").write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101a",
                     "--outcome", "dropped"]) == 0
    assert "t260101a-closed [dropped]" in (
        tmp_path / "dev" / "LOG.md"
    ).read_text(encoding="utf-8")
    assert "closed t260101a — dropped" in capsys.readouterr().out
    assert 'queue: "2"' in (tasks / "t260101b-two.md").read_text(encoding="utf-8")


def test_done_dirty_note_aborts_before_touching_log(tmp_path):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    tasks.mkdir(parents=True)
    note = tasks / "t260101a-a-thing.md"
    note.write_text("---\ntitle: T\ntype: todo-item\n---\nbody\n", encoding="utf-8")
    log = tmp_path / "dev" / "LOG.md"
    log.write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)
    note.write_text("---\ntitle: T\ntype: todo-item\n---\nEDITED\n", encoding="utf-8")

    rc = cli.main(["--root", str(tmp_path), "done", "t260101a"])
    assert rc == 1
    assert note.exists()  # not removed
    assert log.read_text(encoding="utf-8") == LOG_STUB  # ledger untouched


@pytest.mark.parametrize(
    "doc",
    ["[[working-draft]]", "dev/drafts/working-draft.md"],
)
def test_done_removes_tracked_linked_draft_with_note(tmp_path, capsys, doc):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    drafts = tmp_path / "dev" / "drafts"
    tasks.mkdir(parents=True)
    drafts.mkdir()
    note = write_note(
        tasks,
        "t260101a-linked",
        extra=f'doc: "{doc}"\n',
    )
    draft = drafts / "working-draft.md"
    draft.write_text("# Working draft\n", encoding="utf-8")
    (tmp_path / "dev" / "LOG.md").write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 0

    assert not note.exists()
    assert not draft.exists()
    staged = _staged(tmp_path)
    assert "dev/tasks/t260101a-linked.md" in staged
    assert "dev/drafts/working-draft.md" in staged
    output = capsys.readouterr().out
    assert "cleanup" in output
    assert "dev/drafts/working-draft.md" in output


def test_done_rejects_untracked_linked_draft_before_mutation(tmp_path):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    drafts = tmp_path / "dev" / "drafts"
    tasks.mkdir(parents=True)
    drafts.mkdir()
    note = write_note(
        tasks,
        "t260101a-linked",
        extra='doc: "[[working-draft]]"\n',
    )
    log = tmp_path / "dev" / "LOG.md"
    log.write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)
    draft = drafts / "working-draft.md"
    draft.write_text("# Untracked work\n", encoding="utf-8")

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 1

    assert note.exists()
    assert draft.exists()
    assert log.read_text(encoding="utf-8") == LOG_STUB
    assert _staged(tmp_path) == ""


def test_done_dirty_linked_draft_aborts_note_removal(tmp_path):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    drafts = tmp_path / "dev" / "drafts"
    tasks.mkdir(parents=True)
    drafts.mkdir()
    note = write_note(
        tasks,
        "t260101a-linked",
        extra='doc: "[[working-draft]]"\n',
    )
    draft = drafts / "working-draft.md"
    draft.write_text("# Committed work\n", encoding="utf-8")
    log = tmp_path / "dev" / "LOG.md"
    log.write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)
    draft.write_text("# Uncommitted work\n", encoding="utf-8")

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 1

    assert note.exists()
    assert draft.exists()
    assert log.read_text(encoding="utf-8") == LOG_STUB
    assert _staged(tmp_path) == ""


@pytest.mark.parametrize(
    "doc",
    [
        "../../wiki/durable.md",
        "C:/outside.md",
        "dev/decisions/0001-durable.md",
        "dev/drafts/not-markdown.txt",
        "[[../traversal]]",
    ],
)
def test_done_rejects_unsafe_doc_before_mutation(tmp_path, doc):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    tasks.mkdir(parents=True)
    note = write_note(
        tasks,
        "t260101a-unsafe",
        extra=f'doc: "{doc}"\n',
    )
    log = tmp_path / "dev" / "LOG.md"
    log.write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 1

    assert note.exists()
    assert log.read_text(encoding="utf-8") == LOG_STUB
    assert _staged(tmp_path) == ""


def test_done_rejects_missing_explicit_draft_before_mutation(tmp_path):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    tasks.mkdir(parents=True)
    note = write_note(
        tasks,
        "t260101a-missing",
        extra='doc: "dev/drafts/missing.md"\n',
    )
    log = tmp_path / "dev" / "LOG.md"
    log.write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 1

    assert note.exists()
    assert log.read_text(encoding="utf-8") == LOG_STUB
    assert _staged(tmp_path) == ""


def test_done_preserves_unresolved_wikilink_and_durable_file(tmp_path, capsys):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    decisions = tmp_path / "dev" / "decisions"
    tasks.mkdir(parents=True)
    decisions.mkdir()
    note = write_note(
        tasks,
        "t260101a-durable",
        extra='doc: "[[0016-durable]]"\n',
    )
    durable = decisions / "0016-durable.md"
    durable.write_text("# Durable decision\n", encoding="utf-8")
    (tmp_path / "dev" / "LOG.md").write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 0

    assert not note.exists()
    assert durable.exists()
    output = capsys.readouterr().out
    assert "preserved" in output
    assert "[[0016-durable]]" in output


def test_done_preserves_draft_linked_by_another_open_task(tmp_path, capsys):
    init_repo(tmp_path)
    tasks = tmp_path / "dev" / "tasks"
    drafts = tmp_path / "dev" / "drafts"
    tasks.mkdir(parents=True)
    drafts.mkdir()
    closing = write_note(
        tasks,
        "t260101a-closing",
        extra='doc: "[[shared-draft]]"\n',
    )
    other = write_note(
        tasks,
        "t260101b-other",
        extra='doc: "[[shared-draft]]"\n',
    )
    draft = drafts / "shared-draft.md"
    draft.write_text("# Shared draft\n", encoding="utf-8")
    (tmp_path / "dev" / "LOG.md").write_text(LOG_STUB, encoding="utf-8")
    commit_all(tmp_path)

    assert cli.main(["--root", str(tmp_path), "done", "t260101a"]) == 0

    assert not closing.exists()
    assert other.exists()
    assert draft.exists()
    output = capsys.readouterr().out
    assert "preserved" in output
    assert "t260101b" in output
