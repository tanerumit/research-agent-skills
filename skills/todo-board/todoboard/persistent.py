"""Command execution for schema-2 boards, the only board contract the CLI operates on."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import board, check, lifecycle, records, relocate, render, storage, table, worktrees
from . import console as con
from .paths import BOARD_METADATA_PATHS, dev_directory


def adopted(root: Path) -> bool:
    """Detect explicit adoption in primary even when a worktree projection is broken."""
    roots = board.worktree_roots(root)
    if ((dev_directory(roots[0]) / "tasks").is_symlink()
            or any((base / storage.OWNER_BINDING).exists() or (base / storage.OWNER_BINDING).is_symlink()
                   for base in (root, roots[0]))):
        return True
    if (dev_directory(roots[0]) / "tasks/.board.yml").exists():
        return True
    try:
        return (storage.state_dir(roots[0]).exists()
                or bool(storage.git(roots[0], "ls-tree", "--name-only", "HEAD", "--",
                                    *BOARD_METADATA_PATHS)))
    except ValueError:
        return False


def _work_view(root: Path, destination: Path, loaded: list[board.Item]) -> str:
    """The Work rows; closed stays out."""
    items = records.select(loaded)
    tasks_path = (destination.parent / "tasks").relative_to(root).as_posix()
    banner = render.BANNER.replace("dev/tasks/", f"{tasks_path}/")
    lines = [render.PAGE_FRONTMATTER, banner, "", "# TODO", ""]
    lines.extend(render._item_table(items, destination.parent))
    definitions = render._link_definitions(items, destination.parent)
    if definitions:
        lines.extend(["", *definitions])
    return "\n".join(lines) + "\n"


def stale_view(root: Path, loaded: list[board.Item]) -> dict | None:
    """Warn when an existing TODO.md differs from what the notes would render; never writes."""
    destination = dev_directory(root) / "TODO.md"
    # Text mode ignores CRLF, which a Git checkout may add to the LF render.
    if (not destination.is_file()
            or destination.read_text(encoding="utf-8", errors="replace") == _work_view(root, destination, loaded)):
        return None
    return {"path": destination.relative_to(root).as_posix(), "line": 1, "severity": "warning",
            "code": "stale-view", "message": "view is out of date with the task notes; run render"}


def render_work(root: Path, *, force: bool = False) -> bool:
    """Write the canonical Work view, only refreshing an existing file unless forced."""
    destination = dev_directory(root) / "TODO.md"
    if not force and not destination.exists():
        return False
    text = _work_view(root, destination, records.load(dev_directory(root) / "tasks"))
    if destination.is_symlink():
        raise ValueError("Canonical TODO.md must not be a symlink")
    # Exact-file sandbox grants permit writes but not replacing the directory entry.
    # This derived view is repairable with render; task authorities remain atomic.
    destination.write_bytes(text.encode("utf-8"))
    return True


def _envelope(item: board.Item) -> dict:
    # YAML loads a bare `updated: 2026-11-28` as a date; JSON carries its ISO text.
    updated = item.meta.get("updated")
    levels = item.levels
    return {"id": item.item_id, "title": item.title, "path": item.path.as_posix(),
            "queue": item.queue, "area": item.area, "origin": item.origin,
            "waiting_on": item.waiting_on, "waiting_for": item.waiting_for,
            "waiting_label": item.waiting_label, "autonomous": item.autonomous,
            "effort": levels.get("effort"), "risk": levels.get("risk"),
            "status": item.status, "branch": item.branch, "type": item.item_type,
            "sequence": item.meta.get("sequence"), "outcome": item.meta.get("outcome"),
            "updated": updated.isoformat() if hasattr(updated, "isoformat") else updated,
            "closed_at": item.meta.get("closed_at"), "result": item.meta.get("result"),
            **item.progress_fields()}


def _print_items(items: list[board.Item], root: Path, view: str) -> None:
    if not items:
        print(f"  No items in {view} view")
    elif view == "work":
        print(table.format_items(items, heading=table.title(root.name, None)))
    else:
        print(table.format_items(items, heading=f"TODO · {root.name} · {view.title()}", view=view))


def _status_summary(items: list[board.Item]) -> str:
    """Count items by status; open states always show, others only when present."""
    counts = dict.fromkeys(("backlog", "blocked", "active"), 0)
    for item in items:
        counts[item.status] = counts.get(item.status, 0) + 1
    return con.dim(" · ".join([f"{len(items)} notes", *(f"{n} {status}" for status, n in counts.items())]))


def execute(args: argparse.Namespace, root: Path) -> int:
    """Execute reads or locked mutations against canonical storage."""
    code_root = root
    root = storage.canonical_root(root)
    storage.require_trunk(root)
    storage.metadata(root)
    command = args.command
    tasks = dev_directory(root) / "tasks"
    if command in {"list", "next", "check", "worktrees"}:
        items = records.load(tasks)
        if command == "list":
            selected = records.select(items, view=args.view, status=args.status,
                                      area=args.area, origin=args.origin, waiting_on=args.waiting_on,
                                      autonomous=args.autonomous)
            if args.json:
                print(json.dumps([_envelope(item) for item in selected]))
            else:
                _print_items(selected, root, args.view or ("all" if args.status else "work"))
                if args.summary:
                    print("\n" + _status_summary(selected))
            return 0
        if command == "next":
            work = records.select(items, autonomous=args.autonomous)
            selected = [item for item in work if item.queue is not None and not item.blocked]
            result = _envelope(selected[0]) if selected else None
            if result:
                result.update(board.resume_fields(selected[0].path.read_text(encoding="utf-8")))
            if args.json:
                print(json.dumps(result))
            elif result:
                print(table.format_next(selected[0], result))
            elif args.autonomous and not work:
                print("  No autonomous item to suggest · no open item is marked autonomous and ready for an agent")
            elif unranked := sum(not item.blocked for item in work):
                print(f"  No ranked item to suggest · {unranked} open without a queue rank; set queue: in a note")
            elif work:
                print(f"  No item to suggest · all {len(work)} open items are blocked")
            else:
                _print_items([], root, "work")
            return 0
        if command == "worktrees":
            result = worktrees.reconcile(code_root, [item for item in items if item.status != "closed"])
            print(json.dumps(result, indent=None if args.json else 2))
            return int(bool(result["untracked_worktrees"] or result["missing_worktrees"]))
        tasks_path = tasks.relative_to(root).as_posix()
        _, ordinary_issues = check.scan(tasks, tasks_path=tasks_path, notes=[
            item.path for item in items if item.status != "closed" and not item.idea])
        issues = [issue.as_dict() for issue in ordinary_issues]
        for item in items:
            text = item.path.read_text(encoding="utf-8")
            if item.idea:
                relative = item.path.relative_to(root).as_posix()
                issues.extend(issue.as_dict() for issue in check.waiting_issues(item.meta, relative, idea=True))
            if item.status == "closed":
                relative = item.path.relative_to(root).as_posix()
                issues.extend(issue.as_dict() for issue in check.closure_issues(text, relative))
                if item.path.parent.parent.name != records.COMPLETED:
                    issues.append({"path": relative, "line": 1, "severity": "warning",
                                   "code": "closed-outside-completed",
                                   "message": f"closed task is outside {tasks_path}/{records.COMPLETED}/; "
                                              "run relocate-closed"})
        stale = stale_view(root, items)
        if stale:
            issues.append(stale)
        errors = sum(issue["severity"] == "error" for issue in issues)
        warnings = sum(issue["severity"] == "warning" for issue in issues)
        result = {"files": len(items), "errors": errors, "warnings": warnings, "issues": issues}
        if args.json:
            print(json.dumps(result))
        else:
            print(f"  {len(items)} notes · {errors} errors · {warnings} warnings")
            for issue in sorted(issues, key=lambda issue: issue["severity"]):
                print(f"  {issue['severity']}: {issue.get('path') or issue.get('id')} · {issue['message']}")
        return int(bool(errors))
    with storage.locked(root):
        if command == "init-fence":
            storage.initialize_fence(root, new_clone=args.new_clone, reason=args.reason)
            print("  Initialized new-clone ID fence")
            return 0
        if command == "relocate-closed":
            moved: dict[str, list[str]] = {}
            for item in records.load(tasks):
                if item.status == "closed" and item.path.parent.parent.name != records.COMPLETED:
                    moved[item.item_id] = relocate.move(root, item.item_id, closed=True)[1]
            render_work(root)
            if args.json:
                print(json.dumps({"moved": moved}))
            else:
                completed = (tasks / records.COMPLETED).relative_to(root).as_posix()
                print(f"  {len(moved)} closed tasks moved to {completed}/")
                for identifier, files in moved.items():
                    print(f"  {identifier} · {len(files)} files rewritten")
            return 0
        if command == "render":
            if args.base:
                from . import obsidian
                obsidian.render(root, force=True)
                result = {"path": (dev_directory(root) / "TODO.base").as_posix()}
            else:
                render_work(root, force=True)
                result = {"path": (dev_directory(root) / "TODO.md").as_posix()}
        elif command == "add":
            if args.id:
                raise ValueError("Explicit IDs require recovery; capture allocates a new sequence")
            note = records.create(root, args.title, status=args.status, idea=args.idea,
                                  problem=args.problem, outcome=args.outcome, effort=args.effort, risk=args.risk,
                                  area=args.area, queue=args.queue, origin=args.origin,
                                  branch=args.branch, slug=args.slug,
                                  steps=args.step, next_action=args.next_action,
                                  waiting_on=args.waiting_on, waiting_for=args.waiting_for)
            render_work(root)
            result = {"id": note.name.split("-", 1)[0], "path": note.as_posix(), "pending": True}
        else:
            items = records.load(tasks)
            item = next((item for item in items if item.item_id == args.id), None)
            if item is None:
                raise ValueError(f"No task {args.id}")
            if command != "drop" and getattr(args, "discard_scratch", False):
                raise ValueError("Closure retains evidence; use project-system's explicit scratch cleanup")
            if command == "status" and args.reason.strip() and args.state != "blocked":
                raise ValueError("--reason applies only to blocked; record other notes under Progress")
            before = item.path.read_text(encoding="utf-8")
            rewritten: list[str] = []
            if command == "status" and args.state != "closed":
                changed = records.set_state(item.path, args.state, reason=args.reason)
            else:
                action = {"done": "close", "drop": "close", "status": "close",
                          "reopen": "reopen", "correct-close": "correct"}.get(command)
                if action is None:
                    raise ValueError(f"Unsupported command: {command}")
                result_text = args.reason if command == "reopen" else args.result
                if action == "reopen" and item.status == "closed" and result_text.strip():
                    # Move first: every command accepts a closed task outside _completed/, so a rerun
                    # finishes an interrupted reopen. An open note inside it would lock the whole board.
                    _, rewritten = relocate.move(root, item.item_id, closed=False)
                    item = next(found for found in records.load(tasks) if found.item_id == item.item_id)
                changed = lifecycle.transition(item.path, action, result=result_text,
                                               outcome=getattr(args, "outcome", "shipped"))
            status = board.parse_meta(item.path.read_text(encoding="utf-8"))["status"]
            if status == "closed" and command != "correct-close":
                # Also on retry: a prior transition may have stopped before its move.
                try:
                    _, rewritten = relocate.move(root, item.item_id, closed=True)
                except (ValueError, OSError):
                    # A note must not record a state its folder does not match: undo the transition.
                    if changed and item.path.is_file():
                        lifecycle.atomic_write(item.path, before)
                    raise
                item = next(found for found in records.load(tasks)
                            if found.item_id == item.item_id)
            # Render also on retry: a prior successful transition may have failed rendering.
            render_work(root)
            text = item.path.read_text(encoding="utf-8")
            result = {"id": item.item_id, "path": item.path.as_posix(), "changed": changed,
                      "status": status, "rewritten": rewritten}
            if result["status"] == "closed":
                relative = item.path.relative_to(root).as_posix()
                result["warnings"] = [issue.message for issue in (
                    *check.closure_issues(text, relative, at_close=True),
                    *check.reference_issues(text, item.path, relative))]
    if getattr(args, "json", False):
        print(json.dumps(result))
    else:
        label = result.get("id", "Work view")
        print(f"  {label} · {result.get('status', command)}")
        for path in result.get("rewritten", []):
            print(f"  links updated: {path}")
        for warning in result.get("warnings", []):
            print(f"  warning: {warning}")
        if result.get("pending"):
            print("  Commit the task note and allocation floor before using its ID outside the board")
    return 0
