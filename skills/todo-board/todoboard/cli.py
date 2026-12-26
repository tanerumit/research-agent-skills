"""``todoboard`` command-line surface: add · next · status · done · drop · list · render · worktrees · check.

Argparse dispatch with a shared ``--root`` override and per-command ``--json``
where a machine-readable envelope is useful. The board root is resolved at
runtime (``paths.resolve``), so nothing here depends on this file's location.
Board commands run only on an adopted board (``persistent.execute``); on any
other board every command except ``adopt`` and ``help`` is refused unchanged.
"""
from __future__ import annotations

import argparse
import json as jsonlib
import sys
from pathlib import Path

from . import board, lifecycle, records
from .paths import dev_directory
from . import adoption, persistent, projection, storage
from . import console as con
from . import help as board_help
from .paths import RootNotFound, resolve

NOT_ADOPTED = ("This board is not adopted; run `adopt` to inventory it and `adopt --apply` "
               "to cut over (see the todo-board skill's references/persistent-adoption.md)")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

class _Parser(argparse.ArgumentParser):
    """Report argument errors as a short block that names the right help page."""

    def error(self, message: str):  # type: ignore[override]
        words = self.prog.split()
        verb = words[1] if len(words) > 1 else None
        con.error("invalid arguments", message, board_help.error_hint(words[0], verb, message))
        raise SystemExit(2)

    def parse_args(self, args=None, namespace=None):  # type: ignore[override]
        # Leftover words surface at the top level; report them against the verb.
        parsed, extra = self.parse_known_args(args, namespace)
        if extra:
            message = "unrecognized arguments: " + " ".join(extra)
            verb = getattr(parsed, "command", None)
            con.error("invalid arguments", message, board_help.error_hint(self.prog.split()[0], verb, message))
            raise SystemExit(2)
        return parsed


def build_parser(prog: str = "todoboard") -> argparse.ArgumentParser:
    parser = _Parser(
        prog=prog,
        description="A standalone, project-agnostic TODO board core.",
    )
    parser.add_argument(
        "--root", default=None,
        help="project root containing dev/tasks/ (default: walk up from cwd)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="scaffold a new board item")
    p_add.add_argument("title", help="the item's headline title")
    # Refused on adopted boards (IDs come from the sequence); kept so the refusal stays exit 1.
    p_add.add_argument("--id", default=None, help=argparse.SUPPRESS)
    p_add.add_argument("--area", default="", help="board area / lane")
    p_add.add_argument("--waiting-on", choices=tuple(board.WAITING_ON), default="",
                       help="whose move is next")
    p_add.add_argument("--waiting-for", default="", help="what is needed from them, in a few words")
    p_add.add_argument("--origin", default="",
                       help="bundle / phase / milestone the item came out of (free text)")
    p_add.add_argument("--queue", type=int, default=None,
                       help="queue rank (omit → unranked, sorts last)")
    p_add.add_argument("--slug", default=None,
                       help="kebab-case slug (default: derived from title)")
    p_add.add_argument("--status", choices=lifecycle.OPEN_STATES, default=board.DEFAULT_STATUS,
                       help="initial state (default: backlog)")
    p_add.add_argument("--branch", default="",
                       help="portable Git branch ref; worktree path is discovered")
    p_add.add_argument("--problem", "--why", dest="problem", default="",
                       help="Overview 'Problem': what is wrong or missing now")
    p_add.add_argument("--outcome", "--what", dest="outcome", default="",
                       help="Overview 'Outcome': what is true once this is done")
    p_add.add_argument("--effort", default="",
                       help="Overview 'Effort': Low, Medium or High, then the work left")
    p_add.add_argument("--risk", default="",
                       help="Overview 'Risk': Low, Medium or High, then what could go wrong or is unknown")
    p_add.add_argument("--json", action="store_true", help="emit a JSON envelope")
    p_add.add_argument("--step", action="append", help="Progress step (repeat in checklist order)")
    p_add.add_argument("--next", dest="next_action", help="single-line next action under Progress")
    p_add.add_argument("--idea", default="", help="capture a backlog idea: one sentence on what is wrong or missing")

    p_next = sub.add_parser("next", help="the lowest-queue ranked item, skipping blocked work")
    p_next.add_argument("--autonomous", action="store_true",
                        help="only work marked safe for an agent to finish alone")
    p_next.add_argument("--json", action="store_true", help="emit a JSON envelope")

    p_status = sub.add_parser(
        "status", help="move an item between backlog, active and blocked")
    p_status.add_argument("id", help="the item id, e.g. t943")
    p_status.add_argument("state", choices=lifecycle.STATES, help="the new status")
    p_status.add_argument("--result", default="", help="required when closing a task")
    p_status.add_argument("--outcome", choices=board.OUTCOMES, default="shipped")
    p_status.add_argument("--reason", default="",
                          help="blocked only: what must clear first (written under ## Progress)")
    p_status.add_argument("--json", action="store_true", help="emit a JSON envelope")

    p_done = sub.add_parser(
        "done",
        help="close an item, retaining its note and evidence",
    )
    p_done.add_argument("id", help="the item id, e.g. t943")
    p_done.add_argument("--result", default="", help="short result; retains all evidence")
    p_done.add_argument("--json", action="store_true")
    # Refused: closure retains evidence. Kept so the refusal stays exit 1.
    p_done.add_argument("--discard-scratch", action="store_true", help=argparse.SUPPRESS)
    p_done.add_argument(
        "--outcome",
        choices=board.OUTCOMES,
        default="shipped",
        help="exceptional disposition (default: shipped)",
    )

    p_drop = sub.add_parser(
        "drop", help="close an item as dropped, retaining its note and evidence",
    )
    p_drop.add_argument("id", help="the item id, e.g. t943")
    p_drop.add_argument("--result", default="", help="the disposition; retains task contents")
    p_drop.add_argument("--json", action="store_true")
    p_drop.set_defaults(outcome="dropped")

    p_list = sub.add_parser("list", help="open items in a terminal table")
    p_list.add_argument("--area", default=None, help="filter to one area")
    p_list.add_argument("--origin", default=None, help="filter to one origin bundle")
    p_list.add_argument("--waiting-on", choices=tuple(board.WAITING_ON), default=None,
                        help="filter to tasks waiting on one party")
    p_list.add_argument("--autonomous", action="store_true",
                        help="only tasks marked safe for an agent to start and finish alone")
    p_list.add_argument("--status", choices=lifecycle.STATES, default=None,
                        help="filter to one status")
    p_list.add_argument("--json", action="store_true", help="emit a JSON envelope")
    p_list.add_argument("--summary", action="store_true",
                        help="end with item counts by status")
    p_list.add_argument("--view", choices=records.VIEWS, default=None,
                        help="persistent board view (default: work)")

    p_render = sub.add_parser("render", help="regenerate the read-only dev/TODO.md")
    p_render.add_argument("--json", action="store_true", help="emit a JSON envelope")
    p_render.add_argument("--base", action="store_true", help="provision optional persistent Obsidian views")

    p_check = sub.add_parser("check", help="inspect every board note without changing files")
    p_check.add_argument("--json", action="store_true", help="emit a JSON report")

    p_worktrees = sub.add_parser(
        "worktrees", help="reconcile open task branches with linked worktrees")
    p_worktrees.add_argument("--json", action="store_true", help="emit a JSON envelope")

    for command, description in (("reopen", "reopen a retained closed task"),
                                 ("correct-close", "append a closure-result correction")):
        child = sub.add_parser(command, help=description)
        child.add_argument("id")
        child.add_argument("--reason" if command == "reopen" else "--result", required=True)
        child.add_argument("--json", action="store_true")
    relocate_parser = sub.add_parser(
        "relocate-closed", help="move closed tasks under dev/tasks/_completed/ and rewrite their links")
    relocate_parser.add_argument("--json", action="store_true")
    fence = sub.add_parser("init-fence", help="explicitly initialize a genuine new clone's ID fence")
    fence.add_argument("--new-clone", action="store_true", required=True)
    fence.add_argument("--reason", required=True)
    adopt = sub.add_parser("adopt", help="preview or apply persistent-board adoption")
    adopt.add_argument("--apply", action="store_true")
    adopt.add_argument("--reason", default="")
    adopt.add_argument("--evidence", type=Path)
    for name in ("projection-preflight", "project-worktree", "check-landing", "check-reservation",
                 "runtime-access"):
        operation = sub.add_parser(name, help=argparse.SUPPRESS)
        if name == "project-worktree":
            operation.add_argument("target", type=Path)
        elif name == "check-landing":
            operation.add_argument("source")
            operation.add_argument("--candidate")
        elif name == "check-reservation":
            operation.add_argument("id")

    return parser


def main(argv: list[str] | None = None, *, prog: str = "todoboard") -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    rest = argv[2:] if argv[:1] == ["--root"] else argv
    if board_help.show(rest, prog):
        return 0
    if rest[:1] == ["new"]:
        argv[len(argv) - len(rest)] = "add"
    parser = build_parser(prog)
    args = parser.parse_args(argv)
    try:
        if args.command == "add":
            board.validate_progress(args.step, args.next_action)
        paths = resolve(args.root)
        if args.command == "runtime-access":
            from .runtime import codex_arguments
            print(jsonlib.dumps(codex_arguments(paths.root)))
            return 0
        if args.command == "adopt":
            if args.apply:
                if args.evidence is None:
                    raise ValueError("Adoption requires --evidence")
                result = adoption.apply(paths.root, reason=args.reason, evidence=args.evidence)
                persistent.render_work(paths.root)
            else:
                result = adoption.inventory(paths.root)
            print(jsonlib.dumps(result))
            return 0
        if args.command in {"projection-preflight", "project-worktree", "check-landing", "check-reservation"}:
            if args.command == "projection-preflight":
                projection.preflight(paths.root)
            elif args.command == "project-worktree":
                projection.prepare(paths.root, args.target)
            elif args.command == "check-landing":
                projection.check_landing(paths.root, args.source, args.candidate)
            else:
                primary = storage.canonical_root(paths.root)
                with storage.locked(primary):
                    item = next((item for item in records.load(dev_directory(primary) / "tasks") if item.item_id == args.id), None)
                    if item is None or item.status == "closed":
                        raise ValueError("Task start needs an open canonical task")
                    storage.require_committed(primary, item.path)
            return 0
        # The one gate for every board command: an unadopted board changes no file.
        if not persistent.adopted(paths.root):
            raise ValueError(NOT_ADOPTED)
        return persistent.execute(args, paths.root)
    except board.ReservationLockTimeout:
        con.error("board reservation busy", "another board mutation holds the local lock", "retry later")
        return 1
    except RootNotFound as exc:
        con.error("no board found", str(exc),
                  "pass --root <project> or run inside a project with dev/tasks/")
        return 1
    except (ValueError, OSError) as exc:
        con.error("board operation refused", str(exc), None)
        return 1


if __name__ == "__main__":
    sys.exit(main())
