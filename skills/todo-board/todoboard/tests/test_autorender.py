"""Tests for the mutation-time re-render of the generated ``dev/TODO.md``.

The Markdown view is regenerated on every mutation, and its opt-in is the
file's own existence: an Obsidian board has no `dev/TODO.md`, so nothing here
fires and that board diffs by zero bytes.
"""
# covers: skills/todo-board/todoboard/persistent.py
from __future__ import annotations

import json

from todoboard import cli


def _seed_todo(root):
    """Create the generated table, opting this board into the Markdown view."""
    todo = root / "dev" / "TODO.md"
    assert cli.main(["--root", str(root), "render"]) == 0
    assert todo.exists()
    return todo


def _add(root, title: str, capsys, *options: str) -> str:
    capsys.readouterr()
    assert cli.main(["--root", str(root), "add", title, "--json", *options]) == 0
    return json.loads(capsys.readouterr().out)["id"]


# --------------------------------------------------------------------------
# The opt-in: no dev/TODO.md → no behavior change at all
# --------------------------------------------------------------------------

def test_add_and_done_do_not_create_todo_md_when_absent(adopted_repo, capsys):
    """An Obsidian board must not sprout a Markdown table it never had."""
    identifier = _add(adopted_repo, "First item", capsys)
    assert not (adopted_repo / "dev" / "TODO.md").exists()
    assert cli.main(["--root", str(adopted_repo), "done", identifier, "--result", "Done"]) == 0
    assert not (adopted_repo / "dev" / "TODO.md").exists()


# --------------------------------------------------------------------------
# The behavior: an existing table tracks every mutation
# --------------------------------------------------------------------------

def test_add_rerenders_existing_table(adopted_repo, capsys):
    todo = _seed_todo(adopted_repo)
    before = todo.read_text(encoding="utf-8")
    _add(adopted_repo, "Sync the board view", capsys)
    after = todo.read_text(encoding="utf-8")
    assert after != before
    assert "Sync the board view" in after


def test_done_rerenders_the_table(adopted_repo, capsys):
    closing = _add(adopted_repo, "Closing item", capsys, "--queue", "1")
    _add(adopted_repo, "Surviving item", capsys, "--queue", "2")
    todo = _seed_todo(adopted_repo)
    assert cli.main(["--root", str(adopted_repo), "done", closing, "--result", "Done"]) == 0
    after = todo.read_text(encoding="utf-8")
    assert "Closing item" not in after
    assert "Surviving item" in after


# --------------------------------------------------------------------------
# Idempotence — the skill's own documented signal
# --------------------------------------------------------------------------

def test_autorender_output_matches_an_explicit_render(adopted_repo, capsys):
    """A mutation's table must equal what `render` would produce from scratch."""
    todo = _seed_todo(adopted_repo)
    _add(adopted_repo, "Item A", capsys)
    auto = todo.read_text(encoding="utf-8")
    assert cli.main(["--root", str(adopted_repo), "render"]) == 0
    assert todo.read_text(encoding="utf-8") == auto


def test_render_writes_lf_bytes_on_every_platform(adopted_repo):
    raw = _seed_todo(adopted_repo).read_bytes()
    assert b"\r\n" not in raw
    assert raw.endswith(b"\n")
