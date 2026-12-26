"""Minimal, self-contained terminal formatting.

Plain-string helpers with optional ANSI colour, gated on whether the stream is
a TTY and the ``NO_COLOR`` convention. No third-party dependency and no
coupling to any host formatting module — this file is deliberately standalone.
"""
# mirrors console.py 0.18.0 — a deliberate minimal port of the console-formatting
# conventions (colour wrappers, NO_COLOR/TTY gate, error block), not a vendored copy;
# it has no ASCII-glyph fallback or width helpers. Re-check when that skill's version moves.
from __future__ import annotations

import os
import sys

_RESET = "\033[0m"
_CODES = {
    "cyan": "\033[36m",
    "blue": "\033[94m",
    "green": "\033[32m",
    "red": "\033[31m",
    "yellow": "\033[33m",
    "dim": "\033[2m",
    "bold": "\033[1m",
}


def color_enabled(stream=None) -> bool:
    """True when ANSI colour should be emitted for ``stream`` (default stdout)."""
    if os.environ.get("NO_COLOR"):
        return False
    stream = stream if stream is not None else sys.stdout
    return bool(getattr(stream, "isatty", lambda: False)())


def _wrap(text: str, code: str) -> str:
    if not color_enabled():
        return text
    return f"{_CODES[code]}{text}{_RESET}"


def green(text: str) -> str:
    return _wrap(text, "green")


def cyan(text: str) -> str:
    return _wrap(text, "cyan")


def blue(text: str) -> str:
    return _wrap(text, "blue")


def red(text: str) -> str:
    return _wrap(text, "red")


def yellow(text: str) -> str:
    return _wrap(text, "yellow")


def dim(text: str) -> str:
    return _wrap(text, "dim")


def bold(text: str) -> str:
    return _wrap(text, "bold")


def show_path(path) -> str:
    """Render a path for human output, relative to cwd when possible."""
    from pathlib import Path

    p = Path(path)
    try:
        return p.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def error(title: str, detail: str, hint: str | None = None) -> None:
    """Print a structured error to stderr: a red title, detail, optional hint."""
    print(f"{red('error')} {bold(title)}", file=sys.stderr)
    if detail:
        print(f"  {detail}", file=sys.stderr)
    if hint:
        print(f"  {dim('hint')} {hint}", file=sys.stderr)
