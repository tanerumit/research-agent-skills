"""Free-text frontmatter scalars survive YAML hazards (todoboard.board._yaml_str).

Both cases arrived through real ``add`` calls on 2026-08-13: a title with a
``: `` scaffolded a note whose every later parse raised (crashing the autorender
mid-``add``), and an ``origin`` with `` #`` parsed back silently truncated at
the comment marker.
"""
# covers: skills/todo-board/todoboard/board.py
from __future__ import annotations

from todoboard import board

KW = dict(queue=None, created="2026-08-13", updated="2026-08-13")


def test_title_with_colon_round_trips():
    text = board.render_note(
        "t1", "Console polish: color the verdicts", area="dev", **KW)
    assert board.parse_meta(text)["title"] == "Console polish: color the verdicts"


def test_origin_with_hash_is_not_truncated():
    origin = "console-output assessment #2 (2026-08-13), items 3-4"
    text = board.render_note("t1", "T", area="dev", origin=origin, **KW)
    assert board.parse_meta(text)["origin"] == origin


def test_plain_scalars_stay_byte_identical():
    """The Obsidian byte-parity promise: quote only what plain YAML corrupts."""
    text = board.render_note(
        "t1", "Simple title", area="logging / console", origin="R10", **KW)
    assert "title: Simple title\n" in text
    assert "area: logging / console\n" in text
    assert "origin: R10\n" in text


def test_values_yaml_would_retype_are_quoted():
    text = board.render_note("t1", "true", area="2026-08-13", **KW)
    meta = board.parse_meta(text)
    assert meta["title"] == "true"
    assert meta["area"] == "2026-08-13"
