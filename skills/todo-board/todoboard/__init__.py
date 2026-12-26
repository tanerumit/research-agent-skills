"""todoboard — a standalone, project-agnostic TODO board core.

One rich note per item under ``dev/tasks/<id>/`` on an adopted board
(``dev/tasks/.board.yml``, schema 2), closed tasks retained under
``dev/tasks/_completed/``, and a regenerated read-only ``dev/TODO.md`` table.
Commands other than ``adopt`` refuse a board that is not adopted. The package is decoupled
from any host repo: the ``dev/`` root is resolved at runtime by walking up from
the current directory (or an explicit ``--root``), never from ``__file__``.
"""
from __future__ import annotations

__all__ = ["__version__"]

__version__ = "0.1.0"
