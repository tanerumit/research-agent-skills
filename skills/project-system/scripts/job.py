#!/usr/bin/env python3
"""Start, inspect and end a taskless job: one rotating scratch folder per checkout, plus Git placement.

``start <purpose>`` prepares ``<checkout>/.tmp/job/`` for a new job. The previous job's files
move to ``previous/`` and the job before that is deleted, so a checkout never holds more than
two jobs. It writes an ownership marker (``.job.json``) and places the work in Git:

- in a clean, detached configured session, it claims that session and creates ``<type>/<slug>``;
- on a session already holding a task branch, it continues that branch;
- in the primary checkout, it stays on the current branch, unless another live agent holds the
  primary's job folder or ``--lane`` is given, in which case it claims a free session.

It never lands, merges or pushes; landing stays with git-workflow. ``end`` marks the job ended
(its files stay until the next start, or are removed with ``--clean``); ``status`` shows it.

New jobs clear idle ignored units in the selected checkout's .tmp/cache when psutil is available.

Requires Python 3.9+ and Git. Session claims call git-workflow's ``worktree-session.py``,
found beside this skill or given with ``--worktree-session``. Herdr's ``hc`` is optional and
tells whether the terminal recorded in a marker is still live.
"""
from __future__ import annotations

import argparse
import datetime as dt
import functools
import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path

MARKER = ".job.json"
PREVIOUS = "previous"
STALE_HOURS = 12
# Where a repository can keep its board; todo-board's BOARD_DIRS is the source.
BOARD_DIRS = ("dev", "99-system/dev", "99-system")


class JobError(Exception):
    """A refusal or failure with an actionable message."""


def git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    # Drop repository-pinning variables (set inside Git hooks) so -C alone selects the checkout.
    env = {key: value for key, value in os.environ.items()
           if key not in {"GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_PREFIX"}}
    result = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                            encoding="utf-8", check=False, env=env)
    if check and result.returncode:
        raise JobError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result


def toplevel(cwd: Path) -> Path:
    return Path(git(cwd, "rev-parse", "--show-toplevel").stdout.strip()).resolve()


def primary_of(checkout: Path) -> Path:
    first = git(checkout, "worktree", "list", "--porcelain").stdout.splitlines()[0]
    return Path(first.removeprefix("worktree ")).resolve()


def session_slots(primary: Path) -> list[str]:
    config = primary / ".git-workflow.yml"
    if not config.exists():
        return []
    text = config.read_text(encoding="utf-8")
    inline = re.search(r"^session_slots:\s*\[([^\]]*)\]", text, re.MULTILINE)
    if inline:
        return [item.strip().strip("'\"") for item in inline.group(1).split(",") if item.strip()]
    block = re.search(r"^session_slots:\s*\n((?:[ \t]+-[^\n]*\n?)+)", text, re.MULTILINE)
    return [line.split("-", 1)[1].strip().strip("'\"") for line in block.group(1).splitlines()] if block else []


def session_root(primary: Path) -> Path:
    return primary.parent / ".worktrees" / primary.name


def session_name(checkout: Path, primary: Path, slots: list[str]) -> str | None:
    if checkout.name in slots and checkout.parent == session_root(primary).resolve():
        return checkout.name
    return None


def branch_of(checkout: Path) -> str:
    return git(checkout, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()


def slugify(purpose: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", purpose.lower()).strip("-")
    if not slug:
        raise JobError("purpose must contain letters or digits")
    return slug[:48].rstrip("-")


def terminal_live(terminal: str) -> bool | None:
    """True or False from Herdr's ``hc``; None when ``hc`` cannot answer."""
    try:
        result = subprocess.run(["hc", "get", terminal], capture_output=True, text=True,
                                encoding="utf-8", timeout=10, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode:
        return False if "not_found" in result.stdout + result.stderr else None
    try:
        return json.loads(result.stdout).get("state") == "live"
    except json.JSONDecodeError:
        return None


def read_marker(job: Path) -> dict | None:
    try:
        return json.loads((job / MARKER).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, json.JSONDecodeError):
        return {"unreadable": True}


def ownership(marker: dict | None, now: float) -> str:
    """Classify a job folder's marker: none, ended, own, live, stale or unknown."""
    if marker is None:
        return "none"
    if marker.get("ended"):
        return "ended"
    mine, theirs = os.environ.get("HC_TERMINAL_ID"), marker.get("terminal")
    if theirs and theirs == mine:
        return "own"
    if theirs:
        live = terminal_live(theirs)
        if live is not None:
            return "live" if live else "stale"
    age = now - float(marker.get("started_ts", 0))
    return "stale" if age > STALE_HOURS * 3600 else "unknown"


def check_job_contents(job: Path) -> None:
    """Refuse rotation or deletion of misplaced board scratch in either generation."""
    boards = [job.parent.parent / folder / "tasks" for folder in BOARD_DIRS]
    for generation in (job, job / PREVIOUS):
        if generation.is_symlink() or (generation.exists() and
                getattr(generation.lstat(), "st_file_attributes", 0) & 0x400):
            raise JobError(f"refusing linked job directory: {generation}")
        if not generation.is_dir():
            continue
        for child in generation.iterdir():
            match = re.match(r"^(t[0-9]+)(?:$|[-_])", child.name, re.IGNORECASE)
            if match and child.is_dir():
                task = match.group(1).lower()
                if any((board / state / task).is_dir() for board in boards for state in ("", "_completed")):
                    raise JobError(f"review misplaced board scratch {child} before rotating or cleaning this job")


def remove_tree(path: Path) -> None:
    """Delete a folder, including the read-only files Git writes; files in use still refuse."""
    def retry(_function, name: str, _error) -> None:
        if os.name != "nt" or not os.lstat(name).st_file_attributes & stat.FILE_ATTRIBUTE_READONLY:
            raise  # the error rmtree is handling
        windows_delete_read_only(name)

    shutil.rmtree(path, onerror=retry)


def windows_delete_read_only(name: str) -> None:
    """Delete one entry without clearing its attribute, which other hard links share."""
    import ctypes

    create, close, invalid = windows_handle_api()
    # DELETE access; open the entry itself, never a link target.
    handle = create(name, 0x10000, 7, None, 3, 0x02200000, None)
    if handle == invalid:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        dispose = ctypes.WinDLL("kernel32", use_last_error=True).SetFileInformationByHandle
        dispose.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
        # FileDispositionInfoEx: delete, POSIX semantics, ignore read-only.
        flags = ctypes.c_uint32(0x1 | 0x2 | 0x10)
        if not dispose(handle, 21, ctypes.byref(flags), ctypes.sizeof(flags)):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        close(handle)


def rotate(job: Path) -> Path | None:
    """Move the current job's files to ``previous/``, deleting the older previous job."""
    previous = job / PREVIOUS
    entries = [p for p in job.iterdir() if p.name not in {MARKER, PREVIOUS}] if job.is_dir() else []
    if not entries:
        (job / MARKER).unlink(missing_ok=True)
        return previous if previous.exists() else None
    staging = job.with_name(job.name + ".rotating")
    if staging.exists():
        raise JobError(f"an interrupted rotation left {staging.as_posix()}; inspect it, then remove it")
    try:
        # Windows refuses this while anything inside is in use, before a file is lost.
        job.rename(staging)
    except PermissionError as exc:
        raise JobError(f"cannot rotate {job.as_posix()}: a process holds it or a file in it; "
                       "stop it (a running local-preview?) and rerun") from exc
    try:
        if (staging / PREVIOUS).exists():
            remove_tree(staging / PREVIOUS)
        job.mkdir()
        staging.rename(previous)
    except OSError as exc:
        if not job.exists():
            staging.rename(job)
        raise JobError(f"cannot rotate {job.as_posix()}: {exc}") from exc
    return previous


def ensure_ignored(checkout: Path) -> bool:
    """Make ``.tmp/`` ignored through the repository's local exclude file; True if added."""
    if git(checkout, "check-ignore", "-q", ".tmp/job/probe", check=False).returncode == 0:
        return False
    exclude = Path(git(checkout, "rev-parse", "--path-format=absolute", "--git-path",
                       "info/exclude").stdout.strip())
    exclude.parent.mkdir(parents=True, exist_ok=True)
    text = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
    exclude.write_text(text + ("" if text.endswith("\n") or not text else "\n") + ".tmp/\n",
                       encoding="utf-8")
    return True


def worktree_session(explicit: str | None) -> Path:
    script = Path(explicit) if explicit else (
        Path(__file__).resolve().parents[2] / "git-workflow" / "scripts" / "worktree-session.py")
    if not script.is_file():
        raise JobError(f"git-workflow's worktree-session.py was not found at {script.as_posix()}; "
                       "pass --worktree-session PATH")
    return script


def claim(cwd: Path, slug: str, args: argparse.Namespace, session: str | None, dry_run: bool) -> dict:
    """Claim a configured session through git-workflow's task-start; returns its JSON report."""
    command = [sys.executable, str(worktree_session(args.worktree_session)), "--cwd", str(cwd),
               "task-start", "--task", slug, "--type", args.type, "--no-launch"]
    if args.base:
        command += ["--base", args.base]
    if session:
        command += ["--session", session]
    if dry_run:
        command.append("--dry-run")
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", check=False)
    if result.returncode:
        raise JobError("task-start refused: " + (result.stderr or result.stdout).strip())
    try:
        return json.loads(result.stdout[result.stdout.index("{"):])
    except (ValueError, json.JSONDecodeError) as exc:
        raise JobError(f"task-start returned no JSON report: {result.stdout.strip()}") from exc


def check_rotatable(job: Path, state: str, force: bool) -> None:
    if state == "live":
        raise JobError(f"{job.as_posix()} belongs to another live agent; "
                       "use --lane to work in a session instead")
    if state == "unknown" and not force:
        raise JobError(f"{job.as_posix()} holds a recent job whose owner cannot be checked; "
                       "rerun with --force if it is yours or abandoned, or use --lane")


def locate(here: Path, primary: Path, slots: list[str]) -> Path:
    """The checkout holding this agent's open job: here, or a session it claimed from the primary."""
    mine = os.environ.get("HC_TERMINAL_ID")
    marker = read_marker(here / ".tmp" / "job")
    if here != primary or not mine or (marker and not marker.get("ended") and marker.get("terminal") == mine):
        return here
    for name in slots:
        candidate = session_root(primary) / name
        other = read_marker(candidate / ".tmp" / "job")
        if other and not other.get("ended") and other.get("terminal") == mine:
            return candidate.resolve()
    return here


def trunk_name(checkout: Path, backend: Path) -> str:
    """Resolve the trunk through git-workflow's backend; ``main`` when it is unavailable."""
    try:
        spec = importlib.util.spec_from_file_location("job_git_workflow_backend", backend)
        if spec is None or spec.loader is None:
            return "main"
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module.resolve_trunk_name(checkout)
    except (OSError, ImportError):
        return "main"


def landing_hint(checkout: Path, branch: str) -> str | None:
    script = Path(__file__).resolve().parents[2] / "git-workflow" / "scripts" / "worktree-session.py"
    if branch == "HEAD" or branch == trunk_name(checkout, script):
        return None
    return (f"commit, then land through git-workflow: python {script.as_posix()} "
            f"--cwd {checkout.as_posix()} task-land {branch} --verify \"<check>\"")


def cache_user(checkout: Path) -> str | None:
    """Check for consumers before touching a checkout-local cache."""
    try:
        import psutil
    except ImportError:
        # A project may use the shared helper without installing psutil itself.
        infra = os.environ.get("BRAIN_INFRA_ROOT")
        if infra:
            python = Path(infra) / ".pixi/envs/default" / ("python.exe" if os.name == "nt" else "bin/python")
            if python.is_file() and not python.samefile(sys.executable):
                probe = subprocess.run(
                    [str(python), "-I", "-X", "utf8", "-B", "-c",
                     "import psutil, runpy, sys; from pathlib import Path; "
                     "print(runpy.run_path(sys.argv[1])['cache_user'](Path(sys.argv[2])) or '')",
                     str(Path(__file__).resolve()), str(checkout)],
                    capture_output=True, text=True, encoding="utf-8", check=False,
                )
                if probe.returncode == 0:
                    return probe.stdout.strip() or None
        return "process inspection unavailable (psutil)"

    me = psutil.Process()
    ancestors = {p.pid for p in me.parents()}
    user = me.username()
    cache = checkout / ".tmp/cache"
    prefix = os.path.normcase(str(checkout)) + os.sep
    cache_prefix = os.path.normcase(str(cache))
    tools = {"pytest", "ruff", "julia", "r", "rscript", "quarto", "snakemake", "cargo", "go", "mypy", "deno"}
    for proc in psutil.process_iter(["pid", "username"]):
        if proc.pid == me.pid or proc.info["username"] != user:
            continue
        try:
            if proc.pid not in ancestors:
                args = proc.cmdline()
                cwd = Path(proc.cwd())
                command = [os.path.normcase(arg) for arg in args]
                if cwd.is_relative_to(cache) or any(cache_prefix in arg for arg in command):
                    return f"cache in use by PID {proc.pid}"
                executable = Path(proc.name()).stem.lower()
                worker = executable.startswith("python") or executable in tools
                in_checkout = cwd.is_relative_to(checkout) or any(
                    prefix in arg or arg == prefix[:-1] for arg in command
                )
                if worker and not in_checkout:
                    in_checkout = any(
                        os.path.normcase(value).startswith(cache_prefix + os.sep)
                        or os.path.normcase(value) == cache_prefix for value in proc.environ().values()
                    )
                if worker and in_checkout:
                    return f"checkout worker PID {proc.pid}"
            if os.name != "nt" and any(Path(f.path).is_relative_to(cache) for f in proc.open_files()):
                return f"cache file open by PID {proc.pid}"
        except psutil.NoSuchProcess:
            continue
        except (psutil.AccessDenied, OSError):
            if os.name != "nt":
                return f"cannot inspect PID {proc.pid}"
            # Windows protects some unrelated desktop services. Check the actual
            # cache files and directories for open handles before removing a unit.
    return None


def windows_cache_idle(path: Path) -> bool:
    """Request exclusive access without modifying the file or directory."""
    create, close, invalid = windows_handle_api()
    # Read and delete access: Windows checks sharing only when some access is requested.
    # OPEN_EXISTING, BACKUP_SEMANTICS.
    handle = create(str(path), 0x80010000, 0, None, 3, 0x02000000, None)
    if handle == invalid:
        return False
    close(handle)
    return True


@functools.lru_cache(maxsize=1)
def windows_handle_api():
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                       wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    create.restype = wintypes.HANDLE
    close = kernel.CloseHandle
    close.argtypes = [wintypes.HANDLE]
    return create, close, wintypes.HANDLE(-1).value


def cache_unit_idle(path: Path) -> bool:
    """Inspect one unit without following mounts, symlinks or Windows reparse points."""
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        return False
    if os.name == "nt" and not windows_cache_idle(path):
        return False
    if not stat.S_ISDIR(info.st_mode):
        return stat.S_ISREG(info.st_mode)
    if os.path.ismount(path):
        return False
    return all(cache_unit_idle(child) for child in path.iterdir())


def clear_idle_cache(checkout: Path) -> str:
    """Clear ignored cache units in the selected checkout. Busy or ambiguous state survives."""
    cache = checkout / ".tmp/cache"
    try:
        if cache.resolve() != cache or os.path.ismount(cache.parent) or os.path.ismount(cache):
            return "retained: redirected cache root"
        if not cache.is_dir():
            return "absent"
        if git(checkout, "check-ignore", "--no-index", "-q", ".tmp/cache/", check=False).returncode:
            return "retained: cache is not ignored"
        if git(checkout, "ls-files", "--cached", "--others", "--exclude-standard", "--", ".tmp/cache").stdout:
            return "retained: tracked or nonignored contents"
        busy = cache_user(checkout)
        if busy:
            return f"retained: {busy}"
        retained = []
        cleared = 0
        for unit in cache.iterdir():
            try:
                initial = unit.lstat()
                if not cache_unit_idle(unit):
                    retained.append(unit.name)
                    continue
                current = unit.lstat()
                if not os.path.samestat(initial, current) or current.st_mtime_ns != initial.st_mtime_ns:
                    retained.append(unit.name)
                    continue
                if unit.is_dir():
                    remove_tree(unit)
                else:
                    unit.unlink()
                cleared += 1
            except OSError:
                retained.append(unit.name)
        summary = f"cleared {cleared} cache units"
        if retained:
            summary += "; retained busy, linked or inaccessible: " + ", ".join(sorted(retained))
        return summary
    except (OSError, subprocess.SubprocessError, JobError) as error:
        return f"retained: {error}"


def start(args: argparse.Namespace) -> dict:
    here = toplevel(Path(args.cwd))
    primary = primary_of(here)
    slots = session_slots(primary)
    slug = slugify(args.purpose)
    now = time.time()
    home = locate(here, primary, slots)
    marker = read_marker(home / ".tmp" / "job")
    state = ownership(marker, now)
    if marker and marker.get("job") == slug and state not in {"ended", "live", "stale"}:
        # A follow-up to the same job continues it: rotating would move files the user may be viewing.
        return {"job": slug, "folder": (home / ".tmp" / "job").as_posix(), "checkout": home.as_posix(),
                "session": marker.get("session"), "branch": branch_of(home), "git": "continued job",
                "dry_run": args.dry_run}
    if home != here:
        # The folder rotated below is this checkout's, not the one the caller's open job is in.
        state = ownership(read_marker(here / ".tmp" / "job"), now)
    session = session_name(here, primary, slots)
    target, branch, git_action = here, branch_of(here), "stayed"

    if session:
        if args.lane:
            raise JobError(f"already in session {session}; drop --lane")
        check_rotatable(here / ".tmp" / "job", state, args.force)
        check_job_contents(here / ".tmp" / "job")
        if branch == "HEAD":
            if git(here, "status", "--porcelain").stdout.strip():
                raise JobError(f"session {session} is detached with uncommitted changes; "
                               "recover it through git-workflow first")
            report = claim(here, slug, args, session, args.dry_run)
            branch, git_action = report["branch"], "claimed"
        else:
            git_action = "continued"
    elif args.lane or (here == primary and state == "live"):
        if here != primary:
            raise JobError("--lane runs from the primary checkout")
        if not slots:
            raise JobError("this repository configures no session lanes (session_slots)")
        plan = claim(primary, slug, args, None, dry_run=True)
        session = plan["session"]
        target = session_root(primary) / session
        state = ownership(read_marker(target / ".tmp" / "job"), now)
        if state == "live":
            raise JobError(f"session {session} has a live job; resolve it first")
        check_job_contents(target / ".tmp" / "job")
        if not args.dry_run:
            report = claim(primary, slug, args, session, dry_run=False)
            target = Path(report["worktree"]).resolve()
        branch, git_action = plan["branch"], "claimed"
    else:
        check_rotatable(here / ".tmp" / "job", state, args.force)
        check_job_contents(here / ".tmp" / "job")

    job = target / ".tmp" / "job"
    result = {"job": slug, "folder": job.as_posix(), "checkout": target.as_posix(),
              "session": session, "branch": branch, "git": git_action, "dry_run": args.dry_run}
    if args.dry_run:
        return result
    result["exclude_added"] = ensure_ignored(target)
    previous = rotate(job)
    job.mkdir(parents=True, exist_ok=True)
    marker = {"purpose": args.purpose, "job": slug, "terminal": os.environ.get("HC_TERMINAL_ID"),
              "started": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
              "started_ts": now, "checkout": target.as_posix(), "session": session, "branch": branch}
    (job / MARKER).write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
    result["cache"] = clear_idle_cache(target)
    result["previous"] = previous.as_posix() if previous else None
    return result


def own_checkout(args: argparse.Namespace) -> Path:
    here = toplevel(Path(args.cwd))
    primary = primary_of(here)
    return locate(here, primary, session_slots(primary))


def status(args: argparse.Namespace) -> dict:
    here = own_checkout(args)
    job = here / ".tmp" / "job"
    marker = read_marker(job)
    return {"folder": job.as_posix(), "state": ownership(marker, time.time()),
            "branch": branch_of(here), "marker": marker}


def end(args: argparse.Namespace) -> dict:
    here = own_checkout(args)
    job = here / ".tmp" / "job"
    marker = read_marker(job)
    state = ownership(marker, time.time())
    if state == "live" and not args.force:
        raise JobError(f"{job.as_posix()} belongs to another live agent; rerun with --force if it is yours")
    if args.clean:
        check_job_contents(job)
        if job.exists():
            try:
                remove_tree(job)
            except OSError as exc:
                raise JobError(f"cannot remove {job.as_posix()}: a process holds {exc.filename or 'a file in it'}; "
                               "stop it (a running local-preview?) and rerun") from exc
    elif marker is not None:
        marker["ended"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        (job / MARKER).write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
    branch = branch_of(here)
    return {"folder": job.as_posix(), "cleaned": args.clean, "branch": branch,
            "landing": landing_hint(here, branch)}


def print_report(report: dict) -> None:
    for key, value in report.items():
        if value not in (None, False, "") and key != "marker":
            print(f"{key}: {value}")
    if report.get("marker"):
        print("marker: " + json.dumps(report["marker"]))
    if report.get("git") == "claimed" and not report.get("dry_run"):
        checkout = report["checkout"]
        print(f"work in {checkout}: edit by absolute path and run commands from it")
        print(f"when done: {landing_hint(Path(checkout), report['branch'])}; "
              f"then job.py --cwd {checkout} end")


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    root.add_argument("--cwd", default=".", help="checkout to act on (default: current directory)")
    root.add_argument("--json", action="store_true", help="print the report as JSON")
    commands = root.add_subparsers(dest="command", required=True)
    begin = commands.add_parser("start", help="rotate the job folder and place the work in Git")
    begin.add_argument("purpose", help="short purpose; its slug names the job and any branch")
    begin.add_argument("--lane", action="store_true", help="claim a free session lane from the primary")
    begin.add_argument("--type", default="chore", choices=["fix", "feat", "refactor", "docs", "test", "chore"],
                       help="branch type for a claimed session (default: chore)")
    begin.add_argument("--base", help="revision a claimed session branches from (default: trunk)")
    begin.add_argument("--force", action="store_true", help="rotate a job folder whose owner cannot be checked")
    begin.add_argument("--dry-run", action="store_true", help="report the plan without writing")
    begin.add_argument("--worktree-session", help="path to git-workflow's worktree-session.py")
    commands.add_parser("status", help="show this checkout's job folder and owner")
    finish = commands.add_parser("end", help="mark this checkout's job ended")
    finish.add_argument("--clean", action="store_true", help="also remove the job folder")
    finish.add_argument("--force", action="store_true", help="end a job this agent cannot prove it owns")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        report = {"start": start, "status": status, "end": end}[args.command](args)
    except JobError as exc:
        print(f"job: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
