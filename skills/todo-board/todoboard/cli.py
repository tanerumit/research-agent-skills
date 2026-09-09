"""``todoboard`` command-line surface: add · next · done · list · render · worktrees.

Argparse dispatch with a shared ``--root`` override and per-command ``--json``
where a machine-readable envelope is useful. The board root is resolved at
runtime (``paths.resolve``); git operations in ``done`` run with ``cwd`` set to
that resolved root, so nothing here depends on this file's location.
"""
from __future__ import annotations

import argparse
import json as jsonlib
import subprocess
import sys
from datetime import date
from pathlib import Path

from . import board, draft_cleanup, log, render, worktrees
from . import console as con
from .paths import BoardPaths, RootNotFound, resolve

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=str(root),
                          capture_output=True, text=True)


def _resolve_paths(args: argparse.Namespace) -> BoardPaths:
    return resolve(args.root)


def _autorender(paths: BoardPaths) -> bool:
    """Regenerate ``dev/TODO.md`` after a mutation, but only if it exists.

    The Markdown table is generated output whose source is the notes, so a
    mutation that does not rewrite it leaves a board that silently disagrees
    with itself — and a stale generated file reads as fact. Rendering here is
    what makes "regenerated on every mutation" true rather than aspirational.

    **Existence is the opt-in.** An Obsidian project has no ``dev/TODO.md``
    (its ``.base`` renders live), so this is a no-op there and such a board
    diffs by zero bytes — the same non-adopter rule the watch-item and origin
    surfaces follow. A project switches views by creating or deleting the file,
    with no flag or config key to keep in sync.
    """
    if not paths.todo.exists():
        return False
    render.render(paths.tasks, paths.todo)
    return True


# ---------------------------------------------------------------------------
# add
# ---------------------------------------------------------------------------

def cmd_add(args: argparse.Namespace) -> int:
    paths = _resolve_paths(args)
    if args.branch:
        check = subprocess.run(
            ["git", "check-ref-format", "--branch", args.branch],
            capture_output=True,
            text=True,
        )
        if check.returncode:
            con.error("invalid branch", f"`{args.branch}` is not a portable Git branch ref",
                      "pass a branch name such as feat/add-export, never a worktree path")
            return 1
    try:
        with board.reservation_lock(paths.root):
            now = board.current_time()
            stamp = board.minute_stamp(now)
            note = board.scaffold_note(
                paths.tasks, args.title,
                effort=args.effort, area=args.area or "",
                queue=args.queue, slug=args.slug, status=args.status,
                branch=args.branch or "", origin=args.origin or "",
                what=args.what or "", why=args.why or "",
                now=now, existing_ids=board.reserved_ids(paths.root, stamp),
                item_type=args.type, trigger=getattr(args, "trigger", "") or "",
            )
            if note.path.exists():
                con.error("note exists", f"{note.path.name} already present",
                          "an item with this id was already created today")
                return 1
            note.path.write_text(note.text, encoding="utf-8")
    except board.ReservationLockTimeout:
        con.error("board ID reservation busy", "another worktree is adding a task",
                  "retry after the other add finishes")
        return 1

    # The new note is left unstaged for the caller to commit by pathspec, so
    # the regenerated table is left unstaged with it — they belong in one
    # commit, and the caller names both.
    rendered = _autorender(paths)

    if args.json:
        print(jsonlib.dumps({
            "id": note.item_id,
            "path": note.path.as_posix(),
            "branch": args.branch or "",
            "rendered": paths.todo.as_posix() if rendered else "",
        }))
    else:
        print(f"  {con.green('created')} {note.item_id}")
        print(f"  {con.dim('note')}    {con.show_path(note.path)}")
        if rendered:
            print(f"  {con.dim('rendered')} {con.show_path(paths.todo)}")
    return 0


# ---------------------------------------------------------------------------
# next
# ---------------------------------------------------------------------------

def cmd_next(args: argparse.Namespace) -> int:
    paths = _resolve_paths(args)
    items = board.load_items(paths.tasks)
    # Blocked items are open but not advanceable — skip them for `next`.
    advanceable = [it for it in items if not it.blocked]
    if not advanceable:
        if args.json:
            print(jsonlib.dumps(None))
        else:
            n_blocked = len(items)
            msg = (f"nothing to advance — {n_blocked} item(s), all blocked"
                   if n_blocked else "board is empty — nothing to advance")
            print(con.dim(msg))
        return 0
    top = advanceable[0]
    if args.json:
        print(jsonlib.dumps({
            "id": top.item_id,
            "title": top.title,
            "path": top.path.as_posix(),
            "queue": top.queue,
            "area": top.area,
            "origin": top.origin,
            "status": top.status,
            "branch": top.branch,
        }))
    else:
        rank = "#" + str(top.queue) if top.queue is not None else "unranked"
        print(f"  {con.bold(top.item_id)} [{rank}] — {top.title}")
        print(f"  {con.dim('note')} {con.show_path(top.path)}")
        if top.branch:
            print(f"  {con.dim('branch')} {top.branch}")
    return 0


# ---------------------------------------------------------------------------
# list
# ---------------------------------------------------------------------------

_STATUS_TAG = {"active": "🔵", "blocked": "⛔", "backlog": "⚪"}


def cmd_list(args: argparse.Namespace) -> int:
    paths = _resolve_paths(args)
    # `--type` defaults to todo-item, so a bare `list` keeps meaning "the work",
    # exactly as it did before watch-items existed.
    items = board.load_items(paths.tasks, item_type=args.type)
    if args.area:
        items = [it for it in items if it.area == args.area]
    if args.origin:
        items = [it for it in items if it.origin == args.origin]
    if args.status:
        items = [it for it in items if it.status == args.status]

    if args.json:
        print(jsonlib.dumps([
            {"id": it.item_id, "title": it.title, "path": it.path.as_posix(),
             "queue": it.queue, "area": it.area, "origin": it.origin,
             "status": it.status,
             "branch": it.branch, "type": it.item_type, "trigger": it.trigger}
            for it in items
        ]))
        return 0

    if not items:
        print(con.dim("no open items"))
        return 0
    for it in items:
        # Where the item came from, shown next to the title so a reader
        # scanning for one bundle's leftovers does not have to open notes.
        origin = f" {con.dim('(' + it.origin + ')')}" if it.origin else ""
        if it.is_watch:
            # No rank and no state to show — the trigger is what a reader acts on.
            trigger = f"  {con.dim('trigger:')} {it.trigger}" if it.trigger else ""
            print(f"  {con.dim('  —')} 👁 {con.bold(it.item_id)}  {it.title}{origin}{trigger}")
            continue
        rank = str(it.queue) if it.queue is not None else "—"
        tag = _STATUS_TAG.get(it.status, "⚪")
        branch = f" [{it.branch}]" if it.branch else ""
        print(f"  {con.dim(rank.rjust(3))} {tag} {con.bold(it.item_id)}  "
              f"{it.title}{origin}{branch}")
    return 0


# ---------------------------------------------------------------------------
# worktrees
# ---------------------------------------------------------------------------

def cmd_worktrees(args: argparse.Namespace) -> int:
    paths = _resolve_paths(args)
    result = worktrees.reconcile(paths.root, board.load_items(paths.tasks))
    has_issues = bool(result["untracked_worktrees"] or result["missing_worktrees"])

    if args.json:
        print(jsonlib.dumps(result))
        return 1 if has_issues else 0

    for row in result["tracked"]:
        tasks = ", ".join(row["tasks"])
        print(f"  {con.green('tracked')} {row['branch']} — {tasks}")
        print(f"  {con.dim('worktree')} {con.show_path(Path(row['worktree']))}")
    for row in result["untracked_worktrees"]:
        branch = row["branch"] or "(detached)"
        print(f"  {con.yellow('untracked')} {branch}")
        print(f"  {con.dim('worktree')} {con.show_path(Path(row['worktree']))}")
    for row in result["missing_worktrees"]:
        print(f"  {con.yellow('missing')} {row['branch']} — {row['task']}")

    if not any(result.values()):
        print(con.dim("no linked task worktrees"))
    return 1 if has_issues else 0


# ---------------------------------------------------------------------------
# render
# ---------------------------------------------------------------------------

def cmd_render(args: argparse.Namespace) -> int:
    paths = _resolve_paths(args)
    render.render(paths.tasks, paths.todo)
    if not args.json:
        print(f"  {con.green('rendered')} {con.show_path(paths.todo)}")
    else:
        print(jsonlib.dumps({"path": paths.todo.as_posix()}))
    return 0


# ---------------------------------------------------------------------------
# done — ported verbatim (order of operations preserved).
# ---------------------------------------------------------------------------

def cmd_done(args: argparse.Namespace) -> int:
    paths = _resolve_paths(args)
    root, tasks, logfile = paths.root, paths.tasks, paths.log

    # Resolve + validate everything before any mutation.
    try:
        note = board.resolve_note(args.id, tasks)
    except FileNotFoundError:
        con.error("no matching note",
                  f"no task note for `{args.id}` under dev/tasks/",
                  "the id is usually t<YYMMDDHHMM>[a-z], e.g. t2607241647a; legacy IDs remain valid")
        return 1
    except ValueError as exc:
        con.error("ambiguous id", str(exc), None)
        return 1

    try:
        meta = board.parse_meta(note.read_text(encoding="utf-8"))
    except ValueError as exc:
        con.error("not a board item", f"{note.name}: {exc}", None)
        return 1

    try:
        cleanup = draft_cleanup.plan(root, tasks, note, meta.get("doc"))
    except FileNotFoundError as exc:
        con.error(
            "linked draft missing",
            f"{note.name}: {exc.args[0]} does not exist",
            "fix or clear the doc field, then retry",
        )
        return 1
    except ValueError as exc:
        con.error(
            "unsafe linked doc",
            f"{note.name}: {exc}",
            "use a basename wikilink or a repo-local dev/drafts/*.md path",
        )
        return 1

    linked_draft = cleanup.target
    if linked_draft is not None and not draft_cleanup.is_tracked(root, linked_draft):
        linked_relative = linked_draft.relative_to(root).as_posix()
        con.error(
            "linked draft is untracked",
            f"{linked_relative} is not recoverable from Git",
            "commit the draft before closing, or clear doc to preserve it",
        )
        return 1

    if not logfile.exists():
        con.error("LOG.md missing", f"expected the ledger at {con.show_path(logfile)}",
                  "create dev/LOG.md with the ledger table header + divider")
        return 1

    row = log.build_row(
        date.today().isoformat(),
        args.id,
        meta.get("title", args.id),
        meta.get("area", ""),
        outcome=args.outcome,
    )
    try:
        new_log = log.insert_row(logfile.read_text(encoding="utf-8"), row)
    except ValueError as exc:
        con.error("malformed LOG.md", str(exc),
                  "restore the `| Closed | ID | ... |` header + `| --- | ... |` divider")
        return 1

    if linked_draft is not None:
        print(f"  {con.dim('cleanup')}  {con.show_path(linked_draft)}")
    elif cleanup.preserved:
        print(f"  {con.dim('preserved')} {cleanup.preserved}")

    # One git rm keeps the tracked note + draft removal atomic. If either file
    # is dirty, Git rejects the command before LOG.md or the queue is touched.
    remove_paths = [note]
    if linked_draft is not None:
        remove_paths.append(linked_draft)
    rm = _git(
        root,
        "rm",
        "--quiet",
        "--",
        *(path.relative_to(root).as_posix() for path in remove_paths),
    )
    if rm.returncode != 0:
        con.error("git rm failed",
                  rm.stderr.strip()
                  or "the note or linked draft may have uncommitted changes",
                  "commit or stash the task files' edits, then retry")
        return 1

    logfile.write_text(new_log, encoding="utf-8")
    _git(root, "add", logfile.relative_to(root).as_posix())

    # Compact the queue: pull every lower-ranked item (higher number) down by
    # one so the gap the closed item leaves is closed. The note is already
    # git-rm'd, so it won't reappear in the glob below.
    #
    # Only when there IS a gap. A rank may hold several items, and closing one
    # of them leaves the rank occupied — shifting the lower ranks up then closes
    # nothing and merges two tiers into one, silently discarding an ordering the
    # board was deliberately carrying. So compaction is conditional on the closed
    # item having been the sole occupant of its rank, and when it was not, the
    # skip is REPORTED rather than passed over in silence.
    closed_q = board.queue_value(meta)
    requeued = 0
    peers = 0
    today = board.current_time().date().isoformat()
    if closed_q is not None:
        ranked: list[tuple[Path, str, int]] = []
        for other in sorted(tasks.glob("t*.md")):
            otext = other.read_text(encoding="utf-8")
            try:
                oq = board.queue_value(board.parse_meta(otext))
            except ValueError:
                continue  # not a todo-item
            if oq is not None:
                ranked.append((other, otext, oq))
        peers = sum(1 for _, _, oq in ranked if oq == closed_q)
        if not peers:
            for other, otext, oq in ranked:
                if oq <= closed_q:
                    continue
                shifted = board.decrement_queue(otext)
                if shifted and shifted != otext:
                    # A requeue is a mutation of this note, so its `updated`
                    # moves with it; leaving the old date behind makes the
                    # field lie.
                    shifted = board.stamp_updated(shifted, today) or shifted
                    other.write_text(shifted, encoding="utf-8")
                    _git(root, "add", other.relative_to(root).as_posix())
                    requeued += 1

    # A close stages every edit it makes so it lands as one commit; the
    # regenerated table is one of those edits.
    rendered = _autorender(paths)
    if rendered:
        _git(root, "add", paths.todo.relative_to(root).as_posix())

    outcome_suffix = "" if args.outcome == "shipped" else f" — {args.outcome}"
    print(f"  {con.green('✓')} closed {args.id}{outcome_suffix}")
    print(f"  {con.dim('logged')}   {con.show_path(logfile)}")
    print(f"  {con.dim('removed')}  {con.show_path(note)}")
    if linked_draft is not None:
        print(f"  {con.dim('removed')}  {con.show_path(linked_draft)}")
    if rendered:
        print(f"  {con.dim('rendered')} {con.show_path(paths.todo)}")
    if requeued:
        print(f"  {con.dim('requeued')} {requeued} item(s) shifted down below #{closed_q}")
    elif peers:
        print(f"  {con.dim('kept rank')} #{closed_q} still holds {peers} item(s); "
              f"nothing requeued")
    return 0


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="todoboard",
        description="A standalone, project-agnostic TODO board core.",
    )
    parser.add_argument(
        "--root", default=None,
        help="project root containing dev/tasks/ (default: walk up from cwd)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="scaffold a new board item")
    p_add.add_argument("title", help="the item's headline title")
    p_add.add_argument("--effort", type=int, choices=(1, 2), default=1,
                       help="1 = small/normal, 2 = large (needs scoping)")
    p_add.add_argument("--area", default="", help="board area / lane")
    p_add.add_argument("--origin", default="",
                       help="bundle / phase / milestone the item came out of (free text)")
    p_add.add_argument("--queue", type=int, default=None,
                       help="queue rank (omit → unranked, sorts last)")
    p_add.add_argument("--slug", default=None,
                       help="kebab-case slug (default: derived from title)")
    p_add.add_argument("--status", choices=board.STATUSES, default=board.DEFAULT_STATUS,
                       help="initial state (default: backlog)")
    p_add.add_argument("--branch", default="",
                       help="portable Git branch ref; worktree path is discovered")
    p_add.add_argument("--type", choices=board.ITEM_TYPES, default=board.DEFAULT_TYPE,
                       help="todo-item (work) or watch-item (visibility, no action)")
    p_add.add_argument("--what", default="", help="Overview: what the change is")
    p_add.add_argument("--why", default="", help="Overview: why it's worth doing")
    p_add.add_argument("--trigger", default="",
                       help="watch-item Overview: the condition that would make it work")
    p_add.add_argument("--json", action="store_true", help="emit a JSON envelope")
    p_add.set_defaults(func=cmd_add)

    p_next = sub.add_parser("next", help="the lowest-queue open item")
    p_next.add_argument("--json", action="store_true", help="emit a JSON envelope")
    p_next.set_defaults(func=cmd_next)

    p_done = sub.add_parser(
        "done",
        help="close an item and its eligible tracked doc draft",
    )
    p_done.add_argument("id", help="the item id, e.g. t2607241647 or legacy t260719a")
    p_done.add_argument(
        "--outcome",
        choices=board.OUTCOMES,
        default="shipped",
        help="exceptional disposition (default: shipped; only exceptions are marked in LOG.md)",
    )
    p_done.set_defaults(func=cmd_done)

    p_list = sub.add_parser("list", help="open items sorted by queue")
    p_list.add_argument("--area", default=None, help="filter to one area")
    p_list.add_argument("--origin", default=None, help="filter to one origin bundle")
    p_list.add_argument("--type", choices=board.ITEM_TYPES, default=board.DEFAULT_TYPE,
                        help="which kind to list (default: todo-item, i.e. the work)")
    p_list.add_argument("--status", choices=board.STATUSES, default=None,
                        help="filter to one status")
    p_list.add_argument("--json", action="store_true", help="emit a JSON envelope")
    p_list.set_defaults(func=cmd_list)

    p_render = sub.add_parser("render", help="regenerate the read-only dev/TODO.md")
    p_render.add_argument("--json", action="store_true", help="emit a JSON envelope")
    p_render.set_defaults(func=cmd_render)

    p_worktrees = sub.add_parser(
        "worktrees", help="reconcile open task branches with linked worktrees")
    p_worktrees.add_argument("--json", action="store_true", help="emit a JSON envelope")
    p_worktrees.set_defaults(func=cmd_worktrees)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except RootNotFound as exc:
        con.error("no board found", str(exc),
                  "pass --root <project> or run inside a project with dev/tasks/")
        return 1


if __name__ == "__main__":
    sys.exit(main())
