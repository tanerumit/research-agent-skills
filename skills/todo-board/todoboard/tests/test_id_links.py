"""Tests for the ID column's Markdown links into the task notes.

The retired Obsidian `.base` made the ID a clickable link (`file.asLink`), and
the generated table has to keep that affordance or the switch is a downgrade.
The link is an ordinary `[id](path)`, not a `[[wikilink]]`, because the table
is read in Obsidian, in a terminal, on GitHub, and in an editor preview — and
only the plain form works in all four.
"""
from __future__ import annotations

from pathlib import Path

from todoboard import board, cli, render

from .conftest import write_note


def _rows(text: str) -> list[str]:
    return [ln for ln in text.splitlines() if ln.startswith("| [")]


def test_id_cell_links_relative_to_the_table(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a-thing", queue=1)
    text = render.render(tasks, board_repo / "dev" / "TODO.md")
    assert "| [t2608071000](tasks/t2608071000-a-thing.md) |" in text


def test_link_target_resolves_to_a_real_file(board_repo: Path):
    """The whole point: following the link must land on the note."""
    tasks = board_repo / "dev" / "tasks"
    note = write_note(tasks, "t2608071000-a-thing", queue=1)
    todo = board_repo / "dev" / "TODO.md"
    render.render(tasks, todo)

    row = _rows(todo.read_text(encoding="utf-8"))[0]
    target = row.split("](", 1)[1].split(")", 1)[0]
    assert (todo.parent / target).resolve() == note.resolve()


def test_watch_rows_link_too(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    (tasks / "t2608071001-watched.md").write_text(
        "---\ntitle: Watched thing\ntype: watch-item\narea: dev\n---\n\n"
        "> [!note] Overview\n> **Trigger** — upstream ships a fix\n",
        encoding="utf-8",
    )
    text = render.render(tasks, board_repo / "dev" / "TODO.md")
    assert "## Watching" in text
    assert "| [t2608071001](tasks/t2608071001-watched.md) |" in text


def test_legacy_ids_link_as_well(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t260707a-legacy-item", queue=1)
    text = render.render(tasks, board_repo / "dev" / "TODO.md")
    assert "| [t260707a](tasks/t260707a-legacy-item.md) |" in text


def test_a_space_in_a_note_name_is_encoded_not_left_raw(board_repo: Path):
    """A hand-named legacy note must not break the link or the table row."""
    tasks = board_repo / "dev" / "tasks"
    (tasks / "t2608071002-odd name.md").write_text(
        "---\ntitle: Odd\ntype: todo-item\narea: dev\nqueue:\n---\nbody\n",
        encoding="utf-8",
    )
    text = render.render(tasks, board_repo / "dev" / "TODO.md")
    assert "odd%20name.md" in text
    assert "odd name.md" not in text


def test_rendering_is_still_idempotent_with_links(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1)
    write_note(tasks, "t2608071001-b", queue=2)
    todo = board_repo / "dev" / "TODO.md"
    first = render.render(tasks, todo)
    assert render.render(tasks, todo) == first


def test_render_table_without_a_base_emits_bare_ids(board_repo: Path):
    """No destination means no correct relative path, so emit no link at all."""
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1)
    text = render.render_table(board.load_items(tasks))
    assert "| t2608071000 |" in text
    assert "](" not in text


def test_the_cli_render_verb_writes_links(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1)
    assert cli.main(["--root", str(board_repo), "render"]) == 0
    todo = (board_repo / "dev" / "TODO.md").read_text(encoding="utf-8")
    assert "](tasks/t2608071000-a.md)" in todo


# ---------------------------------------------------------------------------
# Column padding — what keeps the file from fighting Obsidian's formatter
# ---------------------------------------------------------------------------

def test_every_row_is_padded_to_one_width(board_repo: Path):
    """Ragged rows are what the formatter rewrites, dirtying a generated file."""
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-short", queue=1, title="Tiny")
    write_note(tasks, "t2608071001-much-longer-name", queue=2,
               title="A considerably longer item title than the other one")
    text = render.render(tasks, board_repo / "dev" / "TODO.md")

    rows = [ln for ln in text.splitlines() if ln.startswith("|")]
    assert len({len(r) for r in rows}) == 1, "all rows share one width"
    assert len({tuple(len(c) for c in r.split("|")[1:-1]) for r in rows}) == 1


def test_padding_matches_the_formatters_own_rule():
    """Locks the rule reverse-engineered from a table Obsidian had rewritten.

    Cell = one space, content left-justified to the column's longest cell
    (header included), one space. Divider = that width in dashes, minimum 3.
    Widths count characters, not display columns — an em-dash occupies one.
    """
    out = render._format_table(
        ["ID", "Item", "#"],
        [["t260707a", "Phases 2–3 — build", "5"], ["t1", "x", ""]],
    )
    assert out == [
        "| ID       | Item               | #   |",
        "| -------- | ------------------ | --- |",
        "| t260707a | Phases 2–3 — build | 5   |",
        "| t1       | x                  |     |",
    ]


def test_a_divider_never_falls_below_three_dashes(board_repo: Path):
    tasks = board_repo / "dev" / "tasks"
    write_note(tasks, "t2608071000-a", queue=1, area="x", title="y")
    text = render.render(tasks, board_repo / "dev" / "TODO.md")
    divider = [ln for ln in text.splitlines() if ln.startswith("| --")][0]
    assert all(len(c.strip()) >= 3 for c in divider.split("|")[1:-1])
