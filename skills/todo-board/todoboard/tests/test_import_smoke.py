"""Sanity: the package imports under pytest collection."""
# covers: skills/todo-board/todoboard/__init__.py
from __future__ import annotations

from todoboard import board, cli, paths, persistent, render


def test_package_imports():
    assert board and cli and paths and persistent and render
