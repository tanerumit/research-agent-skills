"""Help pages cover the public parser and point argument errors at the right form."""
# covers: skills/todo-board/todoboard/help.py
import argparse

import pytest

from todoboard import cli, help as board_help


def _public_verbs() -> set[str]:
    sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
    return {action.dest for action in sub._choices_actions if action.help != argparse.SUPPRESS}


def test_every_public_verb_has_a_page():
    assert set(board_help.VERBS) == _public_verbs()


@pytest.mark.parametrize("argv", [["--help"], ["-h"], ["help"]])
def test_landing_page(argv, capsys):
    assert cli.main(argv, prog="todo") == 0
    out = capsys.readouterr().out
    assert out.startswith("todo\n") and "Usage" in out and "Examples" in out
    assert 'todo drop <id> --result "<reason>"' in out


@pytest.mark.parametrize("argv", [["drop", "--help"], ["help", "drop"], ["--root", ".", "drop", "-h"]])
def test_command_page(argv, capsys):
    assert cli.main(argv, prog="todo") == 0
    out = capsys.readouterr().out
    assert out.startswith('usage:\n  todo drop <id> --result "<reason>"')
    for section in ("options:", "examples:", "status t029 backlog"):
        assert section in out


def test_new_alias_shows_and_runs_as_add(capsys):
    assert cli.main(["new", "--help"], prog="todo") == 0
    assert capsys.readouterr().out.startswith('usage:\n  todo new "<title>"')
    assert cli.main(["add", "--help"]) == 0
    assert capsys.readouterr().out.startswith('usage:\n  todoboard add "<title>"')


def test_extra_reason_word_points_at_result_flag(capsys):
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["drop", "t029", "deferred"], prog="todo")
    assert exit_info.value.code == 2
    err = capsys.readouterr().err
    assert "unrecognized arguments: deferred" in err
    assert 'todo drop <id> --result "<text>"' in err


def test_missing_argument_names_the_command_page(capsys):
    with pytest.raises(SystemExit):
        cli.main(["status", "t029"], prog="todo")
    assert "todo help status" in capsys.readouterr().err
