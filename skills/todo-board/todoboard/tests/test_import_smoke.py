"""Sanity: the package imports under pytest collection."""
from __future__ import annotations

from todoboard import board, cli, log, paths, render


def test_package_imports():
    assert board and cli and log and paths and render
