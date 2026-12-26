"""Human help pages for the board CLI.

The landing page and per-command pages follow the `gw` help layout: a bold title,
a Usage list of syntax lines with indented summaries, and Examples. Each page
documents how values are passed (positional ID, quoted text after a flag), because
argparse's generated help hides that in metavariables.
"""
from __future__ import annotations

import os
import shutil
import textwrap
from dataclasses import dataclass

from . import console as con


@dataclass(frozen=True)
class Verb:
    syntax: str
    summary: str
    description: str
    args: tuple[tuple[str, str], ...] = ()
    options: tuple[tuple[str, str], ...] = ()
    examples: tuple[tuple[str, str], ...] = ()


_ID = ("<id>", "Task ID from `{prog} list`, e.g. t029.")
_JSON = ("--json", "Print a machine-readable JSON envelope instead of the table or summary.")

# Public verbs in landing-page order: everyday work first, then maintenance.
VERBS: dict[str, Verb] = {
    "list": Verb(
        "list [--status <state>] [--area <area>] [--waiting-on <who>] [--autonomous] [--view <view>] [--summary] [--json]",
        "show open items (the Work view)",
        "Show open items in a table. Filters combine; the closed and all views "
        "show the other records.",
        options=(
            ("--status <state>", "Only items in this state: backlog, active, blocked or closed."),
            ("--area <area>", "Only items in this area."),
            ("--origin <origin>", "Only items from this origin bundle."),
            ("--waiting-on <who>", "Only items waiting on owner, agent, others or time."),
            ("--autonomous", "Only items marked safe for an agent to start and finish alone."),
            ("--view <view>", "work (default), closed or all."),
            ("--summary", "End with item counts by status."),
            _JSON,
        ),
        examples=(
            ("{prog} list", "Show open work."),
            ("{prog} list --status active --summary", "Show active items with counts."),
            ("{prog} list --view closed", "Show closed items."),
        ),
    ),
    "next": Verb(
        "next [--autonomous] [--json]",
        "show the lowest-queue item and its restart cues",
        "Show the lowest-queue ranked item with its next action, skipping blocked and unranked work.",
        options=(
            ("--autonomous", "Only items marked safe for an agent to start and finish alone."),
            _JSON,
        ),
        examples=(
            ("{prog} next", "Show what to work on next."),
            ("{prog} next --autonomous", "Show what an agent can finish next without the owner."),
        ),
    ),
    "add": Verb(
        'add "<title>" [--area <area>] [--queue <n>] [--status <state>] [options]',
        "create a task note under dev/tasks/",
        "Create a task note and regenerate dev/TODO.md. Quote the title. Overview fields can be "
        "filled now or edited in the note afterwards.",
        args=(("<title>", "Short headline for the task, in quotes."),),
        options=(
            ("--area <area>", "One of the board areas, e.g. docs or pipeline."),
            ("--queue <n>", "Queue rank; lower runs first. Omit to leave the item unranked."),
            ("--status <state>", "Starting state: backlog (default) or active."),
            ("--waiting-on <who>", "Whose move is next: owner, agent, others or time."),
            ("--waiting-for \"<text>\"", "What is needed from them, in a few words."),
            ("--idea \"<text>\"", "Capture an idea in one sentence; plan it later, before it starts."),
            ("--problem \"<text>\"", "Overview Problem: what is wrong or missing now."),
            ("--outcome \"<text>\"", "Overview Outcome: what is true once this is done."),
            ("--effort \"<text>\"", "Overview Effort: Low, Medium or High, then the work left."),
            ("--risk \"<text>\"", "Overview Risk: Low, Medium or High, then what could go wrong or is unknown."),
            ("--step \"<text>\"", "Progress checklist step; repeat in order. Steps get IDs S1, S2, ..."),
            ("--next \"<text>\"", "One-line next action under Progress."),
            ("--origin <origin>", "Bundle, phase or milestone the item came from."),
            ("--slug <slug>", "Filename slug; defaults to one derived from the title."),
            ("--branch <ref>", "Git branch that carries the work."),
            _JSON,
        ),
        examples=(
            ('{prog} {verb} "Review basin results" --area docs', "Create a backlog item."),
            ('{prog} {verb} "Fix import" --queue 1 --effort "Low. One call site"', "Create a ranked item."),
            ('{prog} {verb} "Package the plots" --idea "The plots cannot be reused outside the toolbox"',
             "Capture an idea."),
        ),
    ),
    "status": Verb(
        "status <id> <state> [--reason \"<text>\"]",
        "move an item to backlog, active or blocked",
        "Change an open item's state. Use backlog to set work aside; use done or "
        "drop to close.",
        args=(_ID, ("<state>", "backlog, active or blocked (closed: prefer done or drop).")),
        options=(
            ("--reason \"<text>\"", "Required for blocked: what must clear first."),
            ("--result \"<text>\"", "Required only when the state is closed."),
            ("--outcome <outcome>", "With closed: shipped (default), dropped or superseded."),
            _JSON,
        ),
        examples=(
            ("{prog} status t029 active", "Start an item."),
            ('{prog} status t029 blocked --reason "Waiting for data access"', "Record a blocker."),
            ("{prog} status t029 backlog", "Set an item aside without closing it."),
        ),
    ),
    "done": Verb(
        'done <id> --result "<text>" [--outcome <outcome>]',
        "close a finished item and record its result",
        "Close an item. The result is a short sentence, passed after --result; it is required, "
        "and the task folder is kept under dev/tasks/_completed/.",
        args=(_ID,),
        options=(
            ("--result \"<text>\"", "What was delivered, in quotes; link evidence if useful."),
            ("--outcome <outcome>", "shipped (default), dropped or superseded."),
            _JSON,
        ),
        examples=(
            ('{prog} done t029 --result "Sample bundle published in v1.4"', "Close a shipped item."),
            ('{prog} done t029 --outcome superseded --result "Replaced by t941"', "Close as superseded."),
        ),
    ),
    "drop": Verb(
        'drop <id> --result "<reason>"',
        "close an item you are abandoning",
        "Close an item as dropped. Give the reason after --result, not as a second word. "
        "The task folder is kept under dev/tasks/_completed/. To set work aside without closing "
        "it, use status <id> backlog.",
        args=(_ID,),
        options=(("--result \"<reason>\"", "Why the item is dropped, in quotes."), _JSON),
        examples=(
            ('{prog} drop t029 --result "Out of scope for this release"', "Drop an item."),
            ("{prog} status t029 backlog", "Set it aside instead, keeping it open."),
        ),
    ),
    "reopen": Verb(
        'reopen <id> --reason "<text>"',
        "reopen a closed item",
        "Reopen a retained closed item in the backlog.",
        args=(_ID,),
        options=(("--reason \"<text>\"", "Why the item is reopened; required."), _JSON),
        examples=(('{prog} reopen t029 --reason "Follow-up needed"', "Reopen an item."),),
    ),
    "correct-close": Verb(
        'correct-close <id> --result "<text>"',
        "correct a closed item's result",
        "Append a correction to the latest closure result without rewriting history.",
        args=(_ID,),
        options=(("--result \"<text>\"", "The corrected result; required."), _JSON),
        examples=(('{prog} correct-close t029 --result "Published in v1.5"', "Fix a result."),),
    ),
    "render": Verb(
        "render [--base]",
        "regenerate dev/TODO.md after editing notes",
        "Regenerate the derived dev/TODO.md from the task notes.",
        options=(("--base", "Also provision the optional Obsidian views."), _JSON),
        examples=(("{prog} render", "Refresh the board view."),),
    ),
    "check": Verb(
        "check [--json]",
        "inspect every note for errors and warnings",
        "Inspect task notes, and whether dev/TODO.md matches them, without changing files. "
        "A note that cannot be read stops this and every other board command; other errors make only "
        "check fail, and warnings are advice.",
        options=(("--json", "List every finding with its file and line; not printed when a note cannot be read."),),
        examples=(("{prog} check", "List errors and warnings."), ("{prog} check --json", "Get each finding with its line and code.")),
    ),
    "worktrees": Verb(
        "worktrees [--json]",
        "reconcile task branches with Git worktrees",
        "Compare task branch fields with registered worktrees.",
        options=(_JSON,),
        examples=(("{prog} worktrees", "Check task branch links."),),
    ),
    "relocate-closed": Verb(
        "relocate-closed [--json]",
        "move closed tasks under dev/tasks/_completed/",
        "Move closed task folders under dev/tasks/_completed/ and rewrite links into them.",
        options=(_JSON,),
        examples=(("{prog} relocate-closed", "Migrate closed tasks."),),
    ),
    "adopt": Verb(
        'adopt [--apply --reason "<text>" --evidence <file>]',
        "preview or apply retained-record board adoption",
        "Preview adoption without writes; --apply migrates the board after review. Every other "
        "board command refuses a board that is not adopted.",
        options=(
            ("--apply", "Apply the migration."),
            ("--reason \"<text>\"", "Why adoption is approved."),
            ("--evidence <file>", "Verification record; required with --apply."),
        ),
        examples=(("{prog} adopt", "Preview adoption."),),
    ),
    "init-fence": Verb(
        'init-fence --new-clone --reason "<text>"',
        "initialize ID reservation for a new clone",
        "Initialize the ID fence for an explicitly confirmed new clone of a retained-record board.",
        options=(("--new-clone", "Confirm this is a genuine new clone; required."),
                 ("--reason \"<text>\"", "Why the fence is initialized; required.")),
        examples=(('{prog} init-fence --new-clone --reason "Fresh clone"', "Initialize the fence."),),
    ),
}

HELP_FLAGS = ("-h", "--help")


def _shown(verb: str, prog: str) -> str:
    """The `todo` shell command spells `add` as `new`; both entry points accept it."""
    return "new" if verb == "add" and prog == "todo" else verb


def canonical(verb: str) -> str:
    return "add" if verb == "new" else verb


def _width() -> int:
    cap = 92
    try:
        cap = int(os.environ.get("CONSOLE_MAX_WIDTH") or cap)
    except ValueError:
        pass
    return max(40, min(shutil.get_terminal_size((100, 24)).columns, cap))


def _blue(text: str) -> str:
    return con.blue(text)


def _lines(text: str, indent: str, paint=lambda s: s) -> list[str]:
    width = max(20, _width() - len(indent))
    return [indent + paint(line) for line in
            textwrap.wrap(text, width, break_long_words=True, break_on_hyphens=False)]


def _rows(rows, prog: str, verb: str = "") -> list[str]:
    out: list[str] = []
    for head, body in rows:
        out += _lines(head.format(prog=prog, verb=_shown(verb, prog)), "  ", _blue)
        if body:
            out += _lines(body.format(prog=prog, verb=_shown(verb, prog)), "    ", con.dim)
    return out


def landing(prog: str) -> str:
    """The command summary shown by ``--help`` and ``help``."""
    out = [con.bold(prog), *_lines("Project TODO board: capture, advance and close tasks.", "  ", con.dim),
           "", con.bold("Usage")]
    if prog == "todo":
        out += _rows([("todo", "show open items with counts (same as list --summary)")], prog)
    out += _rows([(f"{prog} {_shown(name, prog)} {verb.syntax.split(' ', 1)[1]}"
                   if " " in verb.syntax else f"{prog} {_shown(name, prog)}", verb.summary)
                  for name, verb in VERBS.items()], prog)
    out += _rows([(f"{prog} help [<command>]", "show this summary or detailed help for one command")], prog)
    out += ["", con.bold("Examples")]
    for example in (f"{prog} list", f'{prog} {_shown("add", prog)} "Review basin results" --area docs',
                    f"{prog} status t029 active", f'{prog} done t029 --result "Merged and documented"',
                    f'{prog} drop t029 --result "No longer needed"', f"{prog} help drop"):
        out += _lines(example, "  ", _blue)
    return "\n".join(out)


def page(prog: str, name: str) -> str:
    """Detailed help for one public verb."""
    name = canonical(name)
    verb = VERBS[name]
    rest = verb.syntax.split(" ", 1)[1] if " " in verb.syntax else ""
    out = ["usage:", *_lines(f"{prog} {_shown(name, prog)} {rest}".rstrip(), "  ", _blue), ""]
    out += _lines(verb.description, "")
    if verb.args:
        out += ["", "arguments:", *_rows(verb.args, prog, name)]
    out += ["", "options:", *_rows((("-h, --help", "Show this help page and exit."), *verb.options), prog, name)]
    out += ["", "examples:", *_rows(verb.examples, prog, name)]
    return "\n".join(out)


def request(argv: list[str]) -> tuple[bool, str | None]:
    """Classify ``argv`` (after any ``--root``) as a help request.

    Returns ``(True, verb)`` for a help request, with ``verb`` None for the landing
    page, or ``(False, None)`` otherwise. Hidden or unknown verbs fall through to
    argparse so their own help and errors still apply.
    """
    if not argv:
        return False, None
    head = argv[0]
    if head in HELP_FLAGS:
        return True, None
    if head == "help":
        target = canonical(argv[1]) if len(argv) > 1 else None
        return True, target if target in VERBS else None
    if canonical(head) in VERBS and any(token in HELP_FLAGS for token in argv[1:]):
        return True, canonical(head)
    return False, None


def show(argv: list[str], prog: str) -> bool:
    """Print help for a help request and return True; otherwise return False."""
    wanted, verb = request(argv)
    if not wanted:
        return False
    print(page(prog, verb) if verb else landing(prog))
    return True


def error_hint(prog: str, verb: str | None, message: str) -> str:
    """Point an argument error at the page that shows the right form."""
    if verb in {"done", "drop", "correct-close"} and message.startswith("unrecognized arguments"):
        return f'pass text after --result, e.g. {prog} {verb} <id> --result "<text>"'
    if verb and canonical(verb) in VERBS:
        return f"{prog} help {_shown(canonical(verb), prog)}"
    return f"{prog} help"
