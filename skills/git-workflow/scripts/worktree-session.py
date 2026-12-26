#!/usr/bin/env python3
"""Bootstrap and guard modifying sessions that require Git worktree isolation.

The helper is intentionally repository-agnostic and uses only the Python
standard library plus Git. It reads the worktree and task-lane keys from
``.git-workflow.yml``. ``worktree_policy`` selects the isolation floor:

- ``concurrent`` (default): worktree creation remains context-driven.
- ``always``: modifying sessions are isolated, except configured primary maintenance.

``worktree_seed``, a list of repo-relative paths COPIED into each new worktree.
Untracked-but-required trees do not follow ``git worktree add``, and a suite
that skips on their absence then reports green without having run the affected
layer.

And ``worktree_link``, a list of repo-relative paths SYMLINKED into each new
worktree. Untracked agent/editor configuration is read, not written, and its
value is that every checkout sees ONE definition of it.

And ``worktree_provision``, a list of shell commands RUN in each new worktree
after seeding and linking. Environments that embed absolute paths -- a pixi or
conda prefix, a virtualenv, ``node_modules`` -- can be neither copied nor
shared, only built, and their absence is invisible to ``git status``.

Use ``start`` as the enforcement floor: it creates or reuses a task worktree
and launches the requested command with that worktree as its current directory.
Repositories with expensive environments may instead keep detached reusable
sessions. Both registry modes use ``task-*``: advisory mode selects configured
capacity cooperatively, while atomic mode selects it atomically and governs a
fresh task session through scope, readiness, exclusive integration, and
cleanup. New advisory allocations and atomic claims never expire by age.
``session-check`` diagnoses current advisory identity and local-trunk drift
without writes; ``task-adopt --confirm`` records an existing branch explicitly.
``slot-*`` remains compatibility
and administrative syntax.
``sync`` reapplies both lists to a worktree that already exists.
``guard-hook`` additionally blocks native edit tools in an always-isolated
primary checkout or any noncanonical linked checkout, but cannot detect
arbitrary writes hidden inside shell commands. Its tool table and both guards'
deny payloads are runtime-neutral: names are matched case-insensitively across
Claude, Codex and Copilot spellings, and every decision is emitted in both the
nested Claude shape and the top-level Copilot shape.
``lane-banner-hook`` prints the current atomic task identity at prompt time and
adds a bounded worktree roster at session start.
"""
from __future__ import annotations

import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import subprocess
import sys
from typing import TYPE_CHECKING, Any, Sequence

if TYPE_CHECKING:
    import argparse


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from task_lane_registry import (  # noqa: E402
    Registry,
    RegistryError,
    normalize_expected_paths,
    path_is_scoped,
    validate_relative_path,
    write_json_atomic,
)

# "lane" is the standing-lane namespace (references/standing-lanes.md), not a
# change type: `--type lane --task <territory> --base <trunk>`. It is here so the
# documented namespace can be created by the documented tool.
TASK_BRANCH_TYPES = ("fix", "feat", "refactor", "docs", "test", "chore")
ALLOWED_BRANCH_TYPES = (*TASK_BRANCH_TYPES, "lane")
ALLOWED_POLICIES = ("concurrent", "always", "none")
ALLOWED_SLOT_REGISTRIES = ("advisory", "atomic")
ALLOWED_INTEGRATION_MODES = ("approval", "hybrid", "self")
ATOMIC_CLAIM_ENV = "GIT_TASK_CLAIM"
#: Native write tools across every runtime that registers these hooks,
#: compared LOWER-CASED so a runtime's own capitalization cannot slip past.
#: Claude Code spells them PascalCase (`Edit`, `Write`, `MultiEdit`,
#: `NotebookEdit`, `ApplyPatch`), Codex sends `apply_patch`, and Copilot CLI
#: documents `create`, `edit` and `str_replace_editor` in lowercase. A table
#: pinned to one runtime's spelling makes the guard fail OPEN on the others --
#: it silently allows the native edits it exists to gate.
#: Both `applypatch` and `apply_patch` are listed: lower-casing `ApplyPatch`
#: yields the former, which is not the latter.
NATIVE_WRITE_TOOLS = {
    "applypatch",
    "apply_patch",
    "create",
    "edit",
    "multiedit",
    "notebookedit",
    "str_replace_editor",
    "write",
}

#: The subset whose payload carries a patch body rather than a path argument.
PATCH_TOOLS = {"applypatch", "apply_patch"}

#: tool_input keys that are never a write target. Used only by the fallback
#: scan in :func:`write_targets`, which runs when no documented path key is
#: present -- Copilot does not publish the argument keys of `create` / `edit` /
#: `str_replace_editor`, so the shape has to be discovered defensively.
NON_PATH_KEYS = {
    "content",
    "text",
    "new_string",
    "old_string",
    "new_str",
    "old_str",
    "patch",
    "input",
    "command",
    "description",
    "instructions",
    "explanation",
}
TASK_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
#: `git` where a shell starts a command (a new line, a separator, an opening
#: bracket, a compound-command keyword), with any global options before the verb.
#: An option that takes a separate value is spelled out, so that a value such as
#: a folder named `branch` is never read as the verb.
_GIT_VALUE = r"(?:\"[^\"]*\"|'[^']*'|[^\s\"'])+"
_GIT_VALUE_OPTION = r"(?:-C|--git-dir|--work-tree|--namespace)\s+"
_GIT_COMMAND = (
    r"(?i)(?:^|[;&|({\n]|\b(?:then|do|else)[ \t])[ \t]*git(?:\.exe)?"
    rf"(?:\s+(?:{_GIT_VALUE_OPTION}{_GIT_VALUE}|(?!{_GIT_VALUE_OPTION})-{_GIT_VALUE}))*\s+"
)
#: Forms of `branch` and `worktree` that only list. A plain name after `branch`
#: or `branch -v` creates a branch, so only a listing option may take one.
_READ_ONLY_GIT = (
    r"(?:worktree\s+list(?:\s+(?:--porcelain|--verbose|-[vz]))*"
    r"|branch(?:\s+(?:--show-current|--all|--remotes|--verbose|-[arv]+"
    rf"|--(?:list|(?:no-)?(?:contains|merged))(?:\s+(?!-){_GIT_VALUE})*))*)"
    rf"(?:\s*\d?>\s*(?:&\d|{_GIT_VALUE}))*[ \t]*(?:$|[;&|)}}\r\n])"
)
TOPOLOGY_GIT_RE = re.compile(
    _GIT_COMMAND + rf"(?!{_READ_ONLY_GIT})"
    r"(switch|checkout|merge|rebase|worktree|reset|branch|cherry-pick|revert|clean|push|tag)(?![\w-])"
)
#: The branch-pinning subset of :data:`TOPOLOGY_GIT_RE`. A persistent session
#: worktree holds ONE branch for the life of its task, and occupancy is derived
#: from that branch rather than from a process -- so these four verbs, the only
#: ones that can move a worktree off its branch or restructure the worktree set,
#: are denied inside a session worktree under `worktree_policy: always` in BOTH
#: registry modes. The wider set stays atomic-only on purpose: `merge`, `rebase`,
#: `reset` and friends do not change which branch is checked out, and
#: `branching.md` treats rebasing an unpushed single-owner branch onto the trunk
#: as standard synchronization an advisory session may legitimately run in place.
BRANCH_PINNING_GIT_RE = re.compile(
    _GIT_COMMAND + rf"(?!{_READ_ONLY_GIT})"
    r"(switch|checkout|branch|worktree)(?![\w-])"
)

#: Reads the `-C` chain back out of one matched invocation. TOPOLOGY_GIT_RE
#: swallows the chain so that adding `-C` cannot hide a command from the guard;
#: this pattern recovers it afterwards, once the invocation is already matched.
TOPOLOGY_DASH_C_RE = re.compile(r"-C\s+(\"[^\"]+\"|'[^']+'|\S+)")

#: Filename of the session claim, written INSIDE the slot's per-worktree Git
#: directory (`.git/worktrees/<slot>/`) rather than in the working tree. That
#: location is deliberate: a file there never appears in `git status`, so it
#: cannot trip the dirty guard the claim itself relies on, needs no ignore rule
#: in any consuming repository, and is removed by `git worktree remove` along
#: with the slot it describes.
SESSION_CLAIM_NAME = "session-claim"

#: Lifetime of legacy advisory hints only. Persistent allocations retain branch
#: identity until explicit parking or release; they never expire by age. Legacy
#: records use age because portable process-liveness probes are unavailable
#: (on Windows `os.kill` terminates rather than tests).
SESSION_CLAIM_TTL_SECONDS = 12 * 60 * 60
MAX_BANNER_WORKTREES = 12


class WorkflowError(RuntimeError):
    """Actionable user-facing workflow failure."""


def read_top_level_scalar(repo_root: Path, key: str, default: str) -> str:
    """Read one unindented scalar from the deliberately small YAML surface."""
    config_path = repo_root / ".git-workflow.yml"
    if not config_path.exists():
        return default
    values: list[str] = []
    for raw_line in config_path.read_text(encoding="utf-8").splitlines():
        if not raw_line or raw_line[0].isspace():
            continue
        content = raw_line.split("#", 1)[0].strip()
        if not content or ":" not in content:
            continue
        found, value = (part.strip() for part in content.split(":", 1))
        if found == key:
            values.append(value.strip("'\""))
    if len(values) > 1:
        raise WorkflowError(f"{config_path} defines {key} more than once")
    return values[0] if values else default


def run_git(
    args: Sequence[str],
    *,
    cwd: Path,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        env={**os.environ, "GIT_WORKFLOW_MANAGED": "1", "GIT_OPTIONAL_LOCKS": "0"},
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        # Git writes UTF-8 whatever the locale; undecodable bytes in a path or a
        # diff must neither raise nor change.
        encoding="utf-8",
        errors="surrogateescape",
    )
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "unknown Git error"
        raise WorkflowError(f"git {' '.join(args)} failed: {detail}")
    return result


def repository_root(cwd: Path) -> Path:
    result = run_git(["rev-parse", "--show-toplevel"], cwd=cwd)
    return Path(result.stdout.strip()).resolve()


def read_mode(repo_root: Path) -> str:
    """Return the repository's canonical configured mode name."""
    from versioning_policy import DEFAULT_MODE, PRESETS, canonical_mode

    declared = read_top_level_scalar(repo_root, "mode", DEFAULT_MODE)
    mode = canonical_mode(declared)
    if mode is None:
        choices = " | ".join(sorted(PRESETS))
        raise WorkflowError(
            f"{repo_root / '.git-workflow.yml'}: mode must be {choices}, got {declared!r}"
        )
    return mode


def read_preset(repo_root: Path) -> dict[str, object]:
    """The preset backing this repo's declared mode.

    Every toggle default comes from here rather than a literal, so widening a
    preset changes the launcher, the guards, and the validator together.
    """
    from versioning_policy import PRESETS

    return PRESETS[read_mode(repo_root)]


def preset_default(repo_root: Path, key: str) -> str:
    return str(read_preset(repo_root)[key])


def read_worktree_policy(repo_root: Path) -> str:
    config_path = repo_root / ".git-workflow.yml"
    policy = read_top_level_scalar(
        repo_root, "worktree_policy", preset_default(repo_root, "worktree_policy")
    )
    if policy not in ALLOWED_POLICIES:
        choices = " | ".join(ALLOWED_POLICIES)
        raise WorkflowError(
            f"{config_path}: worktree_policy must be {choices}, got {policy!r}"
        )
    return policy


def read_slot_registry(repo_root: Path) -> str:
    value = read_top_level_scalar(
        repo_root, "slot_registry", preset_default(repo_root, "slot_registry")
    )
    if value not in ALLOWED_SLOT_REGISTRIES:
        choices = " | ".join(ALLOWED_SLOT_REGISTRIES)
        raise WorkflowError(
            f"{repo_root / '.git-workflow.yml'}: slot_registry must be {choices}, got {value!r}"
        )
    return value


def read_integration_mode(repo_root: Path) -> str:
    value = read_top_level_scalar(
        repo_root, "integration_mode", preset_default(repo_root, "integration_mode")
    )
    if value not in ALLOWED_INTEGRATION_MODES:
        choices = " | ".join(ALLOWED_INTEGRATION_MODES)
        raise WorkflowError(
            f"{repo_root / '.git-workflow.yml'}: integration_mode must be {choices}, got {value!r}"
        )
    return value


def read_trunk(repo_root: Path) -> str:
    """The repository's trunk branch from an optional ``trunk:`` key."""
    return read_top_level_scalar(repo_root, "trunk", "").strip()


def _known_trunk(repo_root: Path) -> str:
    """``trunk:`` from ``.git-workflow.yml``, else the branch ``origin/HEAD`` names, else ``""``."""
    configured = read_trunk(repo_root)
    if configured:
        return configured
    resolved = run_git(
        ["symbolic-ref", "--short", "refs/remotes/origin/HEAD"],
        cwd=repo_root,
        check=False,
    )
    ref = resolved.stdout.strip() if resolved.returncode == 0 else ""
    # `origin/main` -> `main`; a branch containing `/` keeps its own slashes.
    _, separator, branch = ref.partition("/")
    return branch if separator and branch else ref


def resolve_trunk_name(repo_root: Path) -> str:
    """The trunk name for repository tooling: ``trunk:``, then ``origin/HEAD``, then ``main``.

    Unlike :func:`resolve_trunk_base`, this never refuses; tooling that only
    needs to recognise the trunk (hooks, state checks, hints) defaults to ``main``.
    """
    return _known_trunk(repo_root) or "main"


def resolve_trunk_base(primary: Path, base: str | None) -> str:
    """Resolve what a new task lane branches from, never guessing ``main``.

    Order: explicit ``--base``, then ``trunk:`` in ``.git-workflow.yml``, then
    ``origin/HEAD``, then an error naming the fix.

    Deliberately not ``HEAD``. ``landing-merge.md`` documents that the primary
    checkout can be left detached at a branch tip, and ``--base HEAD`` then
    bases the lane on whatever happens to be checked out -- or on the right sha
    by luck, which hides the bug instead of surfacing it. A hardcoded ``main``
    fails the same way in a ``master`` repository, so the last rung asks rather
    than assumes.
    """
    if base is not None:
        return base
    known = _known_trunk(primary)
    if known:
        return known
    raise WorkflowError(
        "cannot resolve the trunk to branch from: set `trunk: <branch>` in "
        f"{primary / '.git-workflow.yml'}, or pass --base explicitly"
    )


def read_session_slots(repo_root: Path) -> list[str]:
    slots = read_raw_list(repo_root, "session_slots")
    if not slots:
        # A preset that implies `atomic` also supplies its default capacity;
        # without this the launcher would find no pool where the validator
        # reports one.
        slots = [str(slot) for slot in read_preset(repo_root)["session_slots"]]
    for slot in slots:
        validate_task(slot)
    if len(slots) != len(set(slots)):
        raise WorkflowError(
            f"{repo_root / '.git-workflow.yml'}: session_slots contains duplicates"
        )
    return slots


def list_entry(text: str) -> str:
    """Read one entry as YAML does: `#` after a space is a comment, outer quotes go."""
    text = text.strip()
    quoted = re.fullmatch(r"""(["'])((?:(?!\1).)*)\1(?:\s+#.*)?""", text)
    return quoted.group(2) if quoted else re.split(r"(?:^|\s+)#", text, maxsplit=1)[0]


def read_raw_list(repo_root: Path, key: str) -> list[str]:
    """Entries under a top-level sequence ``key``, with no path validation.

    Accepts a block sequence or an inline flow list::

        worktree_seed:
          - test_case/test_local
        worktree_seed: [test_case/test_local, test_case/basin_map_fixture]

    Separated from ``read_path_list`` because not every list is a list of paths:
    ``worktree_provision`` holds shell commands, which the repo-relative-path
    rules would reject or silently mangle.
    """
    config_path = repo_root / ".git-workflow.yml"
    if not config_path.exists():
        return []

    entries: list[str] = []
    in_block = False
    for raw_line in config_path.read_text(encoding="utf-8").splitlines():
        content = raw_line.rstrip()
        if not content or content.lstrip().startswith("#"):
            continue
        if in_block:
            stripped = content.strip()
            # A block item is indented and starts with "- "; anything else at
            # column 0 ends the sequence.
            if content[0].isspace() and stripped.startswith("-"):
                item = list_entry(stripped[1:])
                if item:
                    entries.append(item)
                continue
            if content[0].isspace():
                continue
            in_block = False
        if content[0].isspace() or ":" not in content:
            continue
        found, value = (part.strip() for part in content.split(":", 1))
        if found != key:
            continue
        flow = re.fullmatch(r"\[(.*?)\](?:\s+#.*)?", value)
        if flow:
            entries.extend(
                list_entry(item) for item in flow.group(1).split(",") if item.strip()
            )
            continue
        value = list_entry(value)
        if not value:
            in_block = True
            continue
        entries.append(value)

    return entries


def read_path_list(repo_root: Path, key: str) -> list[str]:
    """Repo-relative paths listed under a top-level sequence ``key``."""
    entries = read_raw_list(repo_root, key)
    config_path = repo_root / ".git-workflow.yml"
    for entry in entries:
        pure = PurePosixPath(entry)
        if pure.is_absolute() or ".." in pure.parts or Path(entry).is_absolute():
            raise WorkflowError(
                f"{config_path}: {key} entries must be repo-relative "
                f"paths without '..', got {entry!r}"
            )
    return entries


def read_worktree_seed(repo_root: Path) -> list[str]:
    """Repo-relative paths to copy into a new worktree, from ``worktree_seed:``.

    Untracked-but-required trees -- test fixtures, sample corpora, vendored data
    kept out of history -- do not follow ``git worktree add``. Where the test
    suite SKIPS on their absence rather than failing, the worktree reports a
    green suite that never ran the affected layer, which is worse than a red one.
    """
    return read_path_list(repo_root, "worktree_seed")


def read_worktree_link(repo_root: Path) -> list[str]:
    """Repo-relative paths to symlink into a new worktree, from ``worktree_link:``.

    The counterpart to ``worktree_seed`` for untracked state that is READ rather
    than written: per-user agent and editor configuration (``.claude/``,
    ``.codex/``, ``.agents/``) whose absence silently shrinks what a session in
    that worktree can do -- project skills and personas drop out of the
    catalog, and nothing reports it.
    """
    return read_path_list(repo_root, "worktree_link")


def read_worktree_provision(repo_root: Path) -> list[str]:
    """Shell commands that BUILD a new worktree's environment.

    The third failure mode after ``worktree_seed`` and ``worktree_link``: state
    that can be neither copied nor shared, only built. A conda/pixi prefix, a
    virtualenv, and ``node_modules`` all embed absolute paths, so copying one
    into a second worktree yields a subtly broken environment, and symlinking
    one points two checkouts at a single mutable prefix -- the shared state
    worktrees exist to prevent.

    Nothing else in the lifecycle notices the gap: ``git status`` cannot see a
    gitignored env, so a fresh worktree looks healthy and fails only when a run
    reaches the missing layer.
    """
    return read_raw_list(repo_root, "worktree_provision")


def provision_worktree(
    target: Path, commands: Sequence[str], *, dry_run: bool = False
) -> list[tuple[str, int]]:
    """Run each provisioning command inside ``target``; report every result.

    Failures are REPORTED, not raised. Provisioning is typically a long network
    build, and a half-provisioned worktree the caller knows about is more useful
    than a create that unwinds -- the checkout, its seeds, and its links are all
    still correct. The exit codes come back so the caller can say plainly which
    step failed and what to re-run.
    """
    results: list[tuple[str, int]] = []
    for command in commands:
        if dry_run:
            print(f"worktree_provision: would run {command!r} in {target}")
            results.append((command, 0))
            continue
        print(f"worktree_provision: running {command!r}")
        code = subprocess.run(command, cwd=target, shell=True, check=False).returncode
        results.append((command, code))
        if code != 0:
            print(
                f"worktree_provision: {command!r} exited {code}; the worktree is "
                "usable but its environment is INCOMPLETE -- rerun this command "
                f"in {target}"
            )
    return results


def seed_worktree(repo_root: Path, target: Path, seeds: Sequence[str]) -> list[str]:
    """COPY each seed path from the primary checkout into a new worktree.

    Copied, never symlinked. A seed is typically a working directory some tool
    writes into -- a test that runs a real build against its fixture is the
    normal case -- and a link would point two checkouts at ONE directory, which
    is the shared-state corruption worktrees exist to prevent. A copy gives the
    worktree its own.

    Missing sources are reported, not fatal: a seed is a convenience, and a
    half-seeded worktree is more useful than none.
    """
    source_root = primary_worktree_root(repo_root)
    copied: list[str] = []
    for seed in seeds:
        source = source_root / seed
        if not source.exists():
            print(f"worktree_seed: skipped {seed} (not present at {source})")
            continue
        destination = target / seed
        if destination.exists():
            continue
        copy_seed(source, destination)
        copied.append(seed)
    return copied


def _clear_readonly_and_retry(function, path, _exc) -> None:
    """Retry a failed removal after clearing the read-only bit.

    On Windows a read-only file cannot be unlinked, and seeds may hold
    deliberately read-only snapshots; the failure is otherwise re-raised.
    """
    import stat

    os.chmod(path, stat.S_IWRITE)
    function(path)


def _remove_seed(path: Path) -> None:
    """Delete a seed file, link, or tree, including read-only entries."""
    import shutil

    if path.is_symlink() or path.is_file():
        try:
            path.unlink()
        except PermissionError:
            _clear_readonly_and_retry(os.unlink, path, None)
    elif sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=_clear_readonly_and_retry)
    else:
        shutil.rmtree(path, onerror=_clear_readonly_and_retry)


def copy_seed(source: Path, destination: Path) -> None:
    """Replace ``destination`` with a fresh copy of ``source``."""
    import shutil

    if destination.is_symlink() or destination.exists():
        _remove_seed(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.is_dir():
        shutil.copytree(source, destination, symlinks=False)
    else:
        shutil.copy2(source, destination)


def newest_mtime(path: Path) -> float:
    """Newest modification time in a file, or anywhere inside a directory."""
    newest = path.lstat().st_mtime
    if not path.is_dir():
        return newest
    for root, dirs, files in os.walk(path):
        for name in dirs + files:
            try:
                newest = max(newest, (Path(root) / name).lstat().st_mtime)
            except OSError:
                continue
    return newest


def seed_drift(
    repo_root: Path, target: Path, seeds: Sequence[str]
) -> list[tuple[str, str]]:
    """Classify each existing seed copy against its source in the primary.

    Returns ``(seed, state)`` pairs where state is ``stale`` -- the source moved
    on and this copy did not -- or ``ahead``, meaning the copy inside the
    worktree is NEWER than the primary's.

    Both directions matter and they call for opposite responses. A stale copy is
    a fixture that has silently fallen behind, and a suite run against it fails
    in a way that reads exactly like a regression. An ``ahead`` copy is a fixture
    regenerated inside the worktree: it never travels back, so it is the PRIMARY
    that is now the stale one, and clobbering it would destroy the only current
    version. Report that; never overwrite it.
    """
    source_root = primary_worktree_root(repo_root)
    drift: list[tuple[str, str]] = []
    for seed in seeds:
        source = source_root / seed
        destination = target / seed
        if not source.exists() or not destination.exists():
            continue
        if source_root.resolve() == target.resolve():
            continue
        source_mtime = newest_mtime(source)
        destination_mtime = newest_mtime(destination)
        if source_mtime > destination_mtime:
            drift.append((seed, "stale"))
        elif destination_mtime > source_mtime:
            drift.append((seed, "ahead"))
    return drift


def refresh_stale_seeds(
    repo_root: Path, target: Path, seeds: Sequence[str]
) -> tuple[list[str], list[str]]:
    """Re-copy seeds the primary has moved past; report the ones that lead it.

    Called at slot CLAIM, which is the only safe moment: the slot is idle and
    verified clean, so no task owns the fixture yet. Seeds are usually
    gitignored, so ``git status`` cannot see their drift -- persistence
    preserves a stale copy indefinitely and nothing else in the lifecycle
    notices.
    """
    refreshed: list[str] = []
    ahead: list[str] = []
    source_root = primary_worktree_root(repo_root)
    for seed, state in seed_drift(repo_root, target, seeds):
        if state == "ahead":
            ahead.append(seed)
            print(
                f"worktree_seed: {seed} in the slot is NEWER than {source_root / seed}; "
                "left untouched -- the primary may be the stale copy"
            )
            continue
        copy_seed(source_root / seed, target / seed)
        refreshed.append(seed)
        print(f"worktree_seed: refreshed {seed} (source had moved on)")
    return refreshed, ahead


def create_link(source: Path, destination: Path) -> str:
    """Point ``destination`` at ``source``; return the link kind created.

    Falls back to a Windows directory junction when the process may not create
    symlinks (no Developer Mode, no ``SeCreateSymbolicLinkPrivilege``), which
    would otherwise make linking an owner-privilege feature on the one platform
    where it usually is not granted.
    """
    try:
        os.symlink(source, destination, target_is_directory=source.is_dir())
        return "symlink"
    except OSError:
        if os.name != "nt" or not source.is_dir():
            raise
        result = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(destination), str(source)],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="oem",  # the code page that cmd prints in
            errors="replace",
        )
        if result.returncode != 0:
            raise WorkflowError(
                f"could not link {destination} -> {source}: "
                f"{result.stdout.strip() or 'mklink failed'}"
            ) from None
        return "junction"


def link_worktree(repo_root: Path, target: Path, links: Sequence[str]) -> list[str]:
    """SYMLINK each path from the primary checkout into a worktree.

    Linked, never copied -- the inverse of ``seed_worktree``, and for the
    inverse reason. A seed is a working directory a tool WRITES into, so two
    checkouts must not share one. A link is per-user configuration a tool READS
    -- agent skills, personas, editor settings -- where sharing is the whole
    point: one definition, edited once, seen by every checkout. Copying it
    instead forks it, and a fork of a configuration directory is worse than its
    absence, because it keeps answering with last week's version.

    Copying is also lossy here: the primary's own entries are frequently
    symlinks into a separate artifact repository, and ``shutil.copytree``
    dereferences them.

    Missing sources are reported, not fatal, as with seeds.
    """
    source_root = primary_worktree_root(repo_root)
    linked: list[str] = []
    for link in links:
        source = source_root / link
        if not source.exists():
            print(f"worktree_link: skipped {link} (not present at {source})")
            continue
        destination = target / link
        # A broken link is absent to exists() yet still occupies the path.
        if destination.exists() or destination.is_symlink():
            if destination.resolve() == source.resolve():
                continue
            raise WorkflowError(
                f"worktree_link conflict at {destination}; expected a link to {source}. "
                "Preserve local content and migrate tracked configuration before sync."
            )
        destination.parent.mkdir(parents=True, exist_ok=True)
        kind = create_link(source, destination)
        warn_if_not_ignored(target, link)
        linked.append(f"{link} ({kind})")
    return linked


def warn_if_not_ignored(target: Path, link: str) -> None:
    """Warn when the new link is not gitignored in the worktree.

    A ``worktree_link`` entry is per-user state that must never be committed,
    and it is normally already ignored -- as a DIRECTORY in the primary. The
    trap is that a ``dir/`` pattern stops matching once the entry is a link,
    because Git sees a symlink as a file: the link then shows up as untracked
    in every ``git status``, one ``git add -A`` from committing an absolute
    path that is meaningless on any other machine. Dropping the trailing slash
    fixes it. Silence here would make linking the thing that broke `status`.
    """
    ignored = run_git(
        ["check-ignore", "-q", link],
        cwd=target,
        check=False,
    ).returncode
    if ignored == 0:
        return
    print(
        f"worktree_link: {link} is NOT gitignored in {target.name}; it will "
        "show as untracked. If .gitignore lists it as "
        f"'{link}/', drop the trailing slash -- Git reads a symlink as a file."
    )


def is_linked_worktree(repo_root: Path) -> bool:
    git_dir = run_git(
        ["rev-parse", "--path-format=absolute", "--git-dir"],
        cwd=repo_root,
    ).stdout.strip()
    common_dir = run_git(
        ["rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=repo_root,
    ).stdout.strip()
    return os.path.normcase(os.path.realpath(git_dir)) != os.path.normcase(
        os.path.realpath(common_dir)
    )


def worktree_entries(repo_root: Path) -> list[dict[str, str]]:
    output = run_git(
        ["worktree", "list", "--porcelain"],
        cwd=repo_root,
    ).stdout
    entries: list[dict[str, str]] = []
    current: dict[str, str] = {}
    for line in output.splitlines():
        if not line.strip():
            if current:
                entries.append(current)
                current = {}
            continue
        key, _, value = line.partition(" ")
        current[key] = value
    if current:
        entries.append(current)
    return entries


def validate_task(task: str) -> None:
    if not TASK_RE.fullmatch(task):
        raise WorkflowError(
            "--task must be a lowercase kebab-case slug "
            "(letters, digits, and single hyphens)"
        )


def canonical_worktree_path(repo_root: Path, task: str) -> Path:
    """Linked worktrees live *outside* the repository, in a sibling
    `.worktrees/<repo>/<task-or-slot>`.

    A worktree placed inside the repo is a second full checkout that every
    tool walking the tree then has to reason about — size scanners count its
    bytes as the repo's own, search and lint pick up duplicate hits, and a
    worktree of one repo created while the shell sits in another lands inside
    an unrelated project (observed: a brain branch checked out under
    `blueearth_cst/`). Hosting them one level up removes the whole class:
    the dot-prefix keeps them out of workspace project listings, and each
    repo's trees stay grouped under its own name.

    Derived from `repo_root` rather than a fixed path so a skill vendored
    into any project resolves correctly and no absolute path is baked in.
    """
    return repo_root.parent / ".worktrees" / repo_root.name / task


def primary_worktree_root(repo_root: Path) -> Path:
    """Return the main worktree registered for the repository."""
    entries = worktree_entries(repo_root)
    if not entries:
        raise WorkflowError("Git reported no registered worktrees")
    return Path(entries[0]["worktree"]).resolve()


def common_git_dir(repo_root: Path) -> Path:
    result = run_git(
        ["rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=repo_root,
    )
    return Path(result.stdout.strip()).resolve()


def atomic_registry(repo_root: Path) -> Registry:
    if read_slot_registry(primary_worktree_root(repo_root)) != "atomic":
        raise WorkflowError(
            "task-oriented lane commands require slot_registry: atomic"
        )
    return Registry(common_git_dir(repo_root) / "agent-slots" / "v1")


def current_branch(cwd: Path) -> str:
    result = run_git(
        ["symbolic-ref", "--quiet", "--short", "HEAD"],
        cwd=cwd,
        check=False,
    )
    if result.returncode != 0 or not result.stdout.strip():
        raise WorkflowError(f"{cwd} is detached; a task branch is required")
    return result.stdout.strip()


def head_sha(cwd: Path, revision: str = "HEAD") -> str:
    return run_git(["rev-parse", revision], cwd=cwd).stdout.strip()


def require_primary_checkout(repo_root: Path) -> Path:
    primary = primary_worktree_root(repo_root)
    if repo_root.resolve() != primary:
        raise WorkflowError(
            f"this command runs only from the primary integration checkout: {primary}"
        )
    return primary


def require_claim_context(
    *, cwd: Path, registry: Registry, claim_id: str, states: Sequence[str]
) -> dict[str, object]:
    repo_root = repository_root(cwd)
    _, payload = registry.find(claim_id)
    state = str(payload["state"])
    if state not in states:
        choices = ", ".join(states)
        raise WorkflowError(f"task lane is {state}; expected {choices}")
    expected_worktree = Path(str(payload["worktree"])).resolve()
    if repo_root != expected_worktree:
        raise WorkflowError(
            f"claim belongs to {expected_worktree}, not the current checkout {repo_root}"
        )
    branch = current_branch(repo_root)
    if branch != payload["branch"]:
        raise WorkflowError(
            f"claim expects branch {payload['branch']!r}, current branch is {branch!r}"
        )
    return payload


def is_canonical_linked_worktree(repo_root: Path) -> bool:
    """Return whether a linked checkout uses the canonical task path."""
    task = repo_root.name
    if not TASK_RE.fullmatch(task):
        return False
    primary_root = primary_worktree_root(repo_root)
    expected = canonical_worktree_path(primary_root, task)
    return os.path.normcase(os.path.realpath(repo_root)) == os.path.normcase(
        os.path.realpath(expected)
    )


def read_primary_maintenance_paths(
    repo_root: Path, key: str = "primary_maintenance_paths",
) -> tuple[str, ...]:
    """Read the opt-in scope with the same validation as the config checker."""
    config = repo_root / ".git-workflow.yml"
    if not config.exists():
        return ()
    entries: list[str] = []
    active = False
    found = False
    for raw in config.read_text(encoding="utf-8").splitlines():
        # Only whitespace-prefixed comments are accepted; embedded # must
        # never silently shorten a permission to a broader directory.
        line = re.split(r"\s+#", raw, maxsplit=1)[0].rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith(f"{key}:"):
            if found:
                raise WorkflowError(f"duplicate {key}")
            found = True
            value = line.split(":", 1)[1].strip()
            active = not value
            if value:
                if not (value.startswith("[") and value.endswith("]")):
                    raise WorkflowError(f"{key} must be a list")
                entries.extend(value[1:-1].split(",") if value[1:-1].strip() else [])
        elif active and line[0].isspace():
            if not line.strip().startswith("- "):
                raise WorkflowError(f"invalid {key} list item")
            entries.append(line.strip()[2:])
        else:
            active = False
    result = []
    for entry in entries:
        item = entry.strip()
        if len(item) >= 2 and item[0] == item[-1] and item[0] in "\"'":
            item = item[1:-1]
        result.append(item)
    if not result:
        return ()
    from versioning_policy import maintenance_paths

    return maintenance_paths(result)


def central_board(primary: Path):
    """Load the optional sibling board capability only for explicitly adopted boards."""
    common = Path(run_git(["rev-parse", "--path-format=absolute", "--git-common-dir"],
                          cwd=primary).stdout.strip())
    # Detect adoption before importing the optional todo-board package.
    task_paths = ("dev/tasks", "99-system/dev/tasks", "99-system/tasks")
    board_metadata = [f"{tasks}/.board.yml" for tasks in task_paths]
    if not (any((primary / path).exists() for path in board_metadata)
              or any((primary / path).is_symlink() for path in task_paths)
              or (primary / "dev/reference/private/board-owner.json").exists()
              or (primary / "dev/reference/private/board-owner.json").is_symlink()
              or (common / "todoboard").exists()
              or run_git(["ls-tree", "--name-only", "HEAD", "--",
                          *board_metadata],
                         cwd=primary).stdout.strip()):
        return None
    bundle = Path(__file__).resolve().parents[2] / "todo-board"
    if not (bundle / "todoboard/projection.py").is_file():
        raise WorkflowError("Adopted central board requires the sibling todo-board capability")
    if str(bundle) not in sys.path:
        sys.path.insert(0, str(bundle))
    try:
        from todoboard import projection
    except ImportError as exc:
        raise WorkflowError(
            f"Adopted central board needs Python module {exc.name!r}, missing from "
            f"{sys.executable}; rerun with the repository's project environment"
        ) from exc
    return projection


def check_board_provisioning(contract, primary: Path, seeds: list[str], links: list[str]) -> None:
    """Canonical paths are provisioned only by the board's verified projection."""
    from todoboard.paths import dev_directory

    board_files = contract.storage.board_files(dev_directory(primary).relative_to(primary).as_posix())
    for path in [*seeds, *links]:
        name = path.replace("\\", "/").strip("/")
        if any(name == item or name.startswith(item + "/") or item.startswith(name + "/")
               for item in board_files):
            raise WorkflowError(f"Remove {path!r} from worktree seed/link rules; board projection owns it")


def check_board_task(primary: Path, task: str) -> None:
    contract = central_board(primary)
    if contract is None or not re.match(r"^t\d", task):
        return
    from todoboard import records
    from todoboard.paths import dev_directory

    with contract.storage.locked(primary) as owner:
        item = next((item for item in records.load(dev_directory(owner) / "tasks") if item.item_id == task), None)
        if item is None or item.status == "closed":
            raise WorkflowError("Task start requires an open canonical task identity")
        contract.storage.require_committed(owner, item.path)


def merge_with_board_guard(primary: Path, source: str, *, maintenance_record: Path | None = None,
                          verify: str = ""):
    """Serialize landing with board writes and check the actual candidate tree."""
    contract = central_board(primary)
    if maintenance_record is not None:
        from maintenance_landing import validate
        config = (primary / ".git-workflow.yml").read_text(encoding="utf-8")
        if not re.search(r"(?m)^maintenance_landing:\s*bounded\s*(?:#.*)?$", config):
            raise WorkflowError("Bounded maintenance landing is not enabled by repository policy")
        source_sha, target_sha = head_sha(primary, source), head_sha(primary)
        base = run_git(["merge-base", target_sha, source_sha], cwd=primary).stdout.strip()
        paths = run_git(["diff", "--name-only", "--no-renames", base, source_sha], cwd=primary).stdout.splitlines()
        validate(maintenance_record, source=source_sha, target=target_sha, paths=paths, verify=verify)
    arguments = ["-c", "merge.autoStash=false", "merge", "--no-ff", "--no-edit", source]
    if contract is None:
        return run_git(arguments, cwd=primary, check=False)
    with contract.storage.locked(primary):
        if contract.storage.git(primary, "diff", "--cached", "--name-only"):
            raise WorkflowError("Primary index has staged changes; preserve them before guarded landing")
        source_sha = head_sha(primary, source)
        trunk_sha = head_sha(primary)
        if maintenance_record is not None:
            validate(maintenance_record, source=source_sha, target=trunk_sha, paths=paths, verify=verify)
        candidate = run_git(["merge-tree", "--write-tree", trunk_sha, source_sha], cwd=primary)
        candidate_tree = candidate.stdout.splitlines()[0]
        contract.check_landing(primary, source_sha, candidate_tree)
        if head_sha(primary) != trunk_sha or head_sha(primary, source) != source_sha:
            raise WorkflowError("Landing identities changed while checking the board")
        arguments[-1] = source_sha
        return run_git(arguments, cwd=primary, check=False)


def primary_spelling(repo_root: Path, target: Path) -> Path:
    """Read a write through a session worktree's link as the primary write it is.

    Session worktrees may link a maintenance directory (``dev/tasks``) to the
    primary's. Such a target counts as its primary spelling only when it sits
    in a canonical linked worktree of this primary at the same relative path
    as its resolved destination. Any other link keeps its lexical location and
    therefore still fails the scope check.
    """
    resolved = target.resolve()
    if target.is_relative_to(repo_root) or not resolved.is_relative_to(repo_root):
        return target
    relative = resolved.relative_to(repo_root)
    depth = len(target.parts) - len(relative.parts)
    if depth < 1:
        return target
    if [os.path.normcase(part) for part in target.parts[depth:]] != [
        os.path.normcase(part) for part in relative.parts
    ]:
        return target
    session = Path(*target.parts[:depth])
    try:
        linked = (
            is_linked_worktree(session)
            and is_canonical_linked_worktree(session)
            and primary_worktree_root(session) == repo_root
        )
    except (WorkflowError, OSError):
        return target
    return repo_root / relative if linked else target


def primary_maintenance_permitted(repo_root: Path, targets: Sequence[Path]) -> bool:
    """Require every lexical and resolved target to stay in a permitted subtree.

    A session worktree's same-path link to the primary is read through
    :func:`primary_spelling`; it never widens the permitted subtrees.
    """
    if not targets or is_linked_worktree(repo_root):
        return False
    scopes = read_primary_maintenance_paths(repo_root)
    if not scopes:
        return False
    excludes = read_primary_maintenance_paths(repo_root, "primary_maintenance_excludes")
    if read_slot_registry(repo_root) == "atomic":
        snapshot = atomic_registry(repo_root).snapshot()
        if snapshot.get("integration_hold") or snapshot.get("integration_claim"):
            return False
    for target in targets:
        if ".." in target.parts:
            return False
        resolved = target.resolve()
        lexical = primary_spelling(repo_root, target)
        if any(lexical.is_relative_to(repo_root / scope)
               or resolved.is_relative_to(repo_root / scope) for scope in excludes):
            return False
        if not any(
            lexical.is_relative_to(repo_root / scope)
            and resolved.is_relative_to(repo_root / scope)
            and (repo_root / scope).resolve() == repo_root / scope
            for scope in scopes
        ):
            return False
    return True


def maintenance_banner(repo_root: Path) -> str | None:
    if read_worktree_policy(repo_root) != "always":
        return None
    scopes = tuple(path for path in read_primary_maintenance_paths(repo_root)
                   if (repo_root / path).resolve() == repo_root / path)
    if not scopes:
        return None
    paths = ", ".join(f"{path}/" for path in scopes)
    exclusions = read_primary_maintenance_paths(repo_root, "primary_maintenance_excludes")
    excluded = " Excluded: " + ", ".join(f"{path}/" for path in exclusions) + "." if exclusions else ""
    return (
        f"  Direct maintenance under {paths} is permitted on the primary checkout "
        f"without session allocation. Outside {paths}, this checkout remains "
        "read-only except for authorized integration operations; other modifying "
        "tasks require a session. For an authorized change, run task-start to claim an idle session." + excluded
    )


def worktree_contract_violation(
    repo_root: Path, policy: str, targets: Sequence[Path] = (),
) -> str | None:
    """Describe why the current checkout cannot modify the repository."""
    is_linked = is_linked_worktree(repo_root)
    if is_linked and not is_canonical_linked_worktree(repo_root):
        return (
            "linked checkout is outside the canonical worktree root "
            "<workspace>/.worktrees/<repo>/<task-or-slot>; start this modifying task "
            "with worktree-session.py start"
        )
    if policy == "always" and not is_linked:
        if primary_maintenance_permitted(repo_root, targets):
            return None
        return (
            "worktree_policy=always: the primary checkout is integration-only; "
            "start this modifying task with worktree-session.py start"
        )
    return None


def existing_worktree(
    repo_root: Path,
    *,
    branch: str,
    target: Path,
) -> Path | None:
    expected_ref = f"refs/heads/{branch}"
    normalized_target = os.path.normcase(os.path.realpath(target))
    for entry in worktree_entries(repo_root):
        entry_path = Path(entry["worktree"])
        same_path = (
            os.path.normcase(os.path.realpath(entry_path)) == normalized_target
        )
        same_branch = entry.get("branch") == expected_ref
        if same_path and same_branch:
            return entry_path.resolve()
        if same_path or same_branch:
            raise WorkflowError(
                "existing worktree registration conflicts with the requested "
                f"path or branch: {entry}"
            )
    return None


def create_worktree(
    *,
    cwd: Path,
    task: str,
    branch_type: str,
    base: str,
    dry_run: bool,
    provision_env: bool = True,
) -> Path:
    validate_task(task)
    repo_root = repository_root(cwd)
    branch = f"{branch_type}/{task}"
    target = canonical_worktree_path(primary_worktree_root(repo_root), task)

    registered = existing_worktree(repo_root, branch=branch, target=target)
    if registered is not None:
        contract = central_board(primary_worktree_root(repo_root))
        if contract is not None:
            contract.prepare(primary_worktree_root(repo_root), registered)
            check_board_task(primary_worktree_root(repo_root), task)
        return registered
    if target.exists():
        raise WorkflowError(
            f"target exists but is not the requested registered worktree: {target}"
        )

    branch_exists = run_git(
        ["show-ref", "--verify", "--quiet", f"refs/heads/{branch}"],
        cwd=repo_root,
        check=False,
    ).returncode == 0
    if branch_exists:
        raise WorkflowError(
            f"branch {branch!r} already exists without the requested worktree; "
            "choose a different task slug or attach it manually after inspection"
        )

    seeds = read_worktree_seed(repo_root)
    links = read_worktree_link(repo_root)
    provision = read_worktree_provision(repo_root) if provision_env else []

    if dry_run:
        print(f"would create {target} on new branch {branch} from {base}")
        for seed in seeds:
            print(f"would seed {seed}")
        for link in links:
            print(f"would link {link}")
        provision_worktree(target, provision, dry_run=True)
        return target

    primary = primary_worktree_root(repo_root)
    contract = central_board(primary)
    if contract is not None:
        check_board_provisioning(contract, primary, seeds, links)
        contract.preflight(primary_worktree_root(repo_root))
        check_board_task(primary_worktree_root(repo_root), task)
    target.parent.mkdir(parents=True, exist_ok=True)
    run_git(
        ["worktree", "add", *(["--no-checkout"] if contract else []), str(target), "-b", branch, base],
        cwd=repo_root,
    )
    if contract is not None:
        contract.prepare(primary_worktree_root(repo_root), target)
    run_git(
        ["config", f"branch.{branch}.description", task.replace("-", " ")],
        cwd=repo_root,
    )
    for seed in seed_worktree(repo_root, target, seeds):
        print(f"seeded {seed}")
    for link in link_worktree(repo_root, target, links):
        print(f"linked {link}")
    provision_worktree(target, provision)
    return target


def worktree_at_path(repo_root: Path, target: Path) -> dict[str, str] | None:
    """Return the registered worktree at ``target``, if one exists."""
    normalized_target = os.path.normcase(os.path.realpath(target))
    for entry in worktree_entries(repo_root):
        entry_path = Path(entry["worktree"])
        if os.path.normcase(os.path.realpath(entry_path)) == normalized_target:
            return entry
    return None


def slot_target(repo_root: Path, slot: str) -> Path:
    """Return the canonical path for a named reusable session slot."""
    validate_task(slot)
    primary_root = primary_worktree_root(repo_root)
    return canonical_worktree_path(primary_root, slot)


def session_claim_path(target: Path) -> Path | None:
    """Return the claim file's path inside ``target``'s per-worktree Git dir."""
    result = run_git(
        ["rev-parse", "--path-format=absolute", "--git-dir"],
        cwd=target,
        check=False,
    )
    if result.returncode != 0:
        return None
    git_dir = result.stdout.strip()
    if not git_dir:
        return None
    return Path(git_dir) / SESSION_CLAIM_NAME


def read_session_claim(target: Path) -> dict[str, str] | None:
    """Read a persistent allocation or a live legacy claim without removing it.

    Legacy records retain their age-based lifetime. Persistent records never
    expire; invalid persistent content refuses reuse and is retained for recovery.
    """
    path = session_claim_path(target)
    if path is None or not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        import time

        age = time.time() - path.stat().st_mtime
    except (OSError, ValueError) as exc:
        raise WorkflowError(f"cannot read session claim {path}: {exc}; inspect or adopt explicitly") from exc
    if not isinstance(payload, dict):
        raise WorkflowError(f"corrupt session claim {path}; inspect or adopt explicitly")
    persistent = "persistent" in payload or "base_sha" in payload
    if persistent:
        if (payload.get("persistent") is not True
                or not all(isinstance(payload.get(key), str) and payload[key]
                           for key in ("branch", "base", "base_sha", "claimed_at"))
                or not re.fullmatch(r"[0-9a-f]{40,64}", payload["base_sha"])):
            raise WorkflowError(f"corrupt persistent session claim {path}; adopt explicitly to replace it")
    elif age > SESSION_CLAIM_TTL_SECONDS:
        return None
    return {str(k): str(v) for k, v in payload.items()}


def write_session_claim(
    target: Path, *, slot: str, task: str, branch: str,
    base: str | None = None, base_sha: str | None = None,
) -> None:
    """Record a claim; persistent allocation writes must succeed or raise.

    Calls without a base retain legacy advisory behavior for compatibility.
    """
    import socket
    from datetime import datetime

    path = session_claim_path(target)
    if path is None:
        if base is not None:
            raise WorkflowError(f"cannot register branch {branch!r}: Git directory unavailable; use task-adopt --confirm")
        return
    payload = {
        "slot": slot, "task": task, "branch": branch,
        "pid": str(os.getpid()), "host": socket.gethostname(),
        "claimed_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    if base is not None:
        payload.update(persistent=True, base=base, base_sha=base_sha or head_sha(target, base))
    try:
        write_json_atomic(path, payload)
    except OSError as exc:
        if base is not None:
            raise WorkflowError(
                f"branch {branch!r} is preserved but allocation could not be registered at {path}: "
                f"{exc}; fix permissions and use task-adopt --confirm"
            ) from exc


def clear_session_claim(target: Path) -> None:
    """Drop the claim on ``target``, if any. Never fatal."""
    path = session_claim_path(target)
    if path is None:
        return
    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass


def describe_session_claim(claim: dict[str, str], path: Path | None) -> str:
    """A refusal a human can act on: who holds it, since when, how to release."""
    held = ", ".join(
        f"{key}={claim[key]}"
        for key in ("task", "branch", "pid", "host", "claimed_at")
        if claim.get(key)
    )
    where = f"\n  claim file: {path}" if path else ""
    recovery = (
        "  Inspect task-status; preserve work, then explicitly adopt or release the allocation."
        if "base_sha" in claim
        else "  If that session is gone, delete the legacy claim file and retry."
    )
    return (
        f"a session already claims this slot ({held}).{where}\n"
        + recovery
    )


def advisory_current_session(cwd: Path) -> tuple[Path, Path, str] | None:
    """Resolve only the configured advisory session containing the current cwd."""
    probe = run_git(["rev-parse", "--show-toplevel"], cwd=cwd, check=False)
    if probe.returncode:
        return None
    root = Path(probe.stdout.strip()).resolve()
    primary = primary_worktree_root(root)
    if same_worktree(root, primary) or read_slot_registry(primary) != "advisory":
        return None
    for session in read_session_slots(primary):
        if same_worktree(root, slot_target(primary, session)):
            return primary, root, session
    return None


def session_identity(cwd: Path) -> dict[str, object]:
    """Report identity and local-trunk drift without mutating Git or claims."""
    report: dict[str, object] = {
        "status": "not-applicable", "warnings": [], "problem": None,
        "branch": None, "recorded_branch": None, "base_sha": None,
        "trunk": None, "ahead": None, "behind": None, "dirty": False,
    }
    try:
        context = advisory_current_session(cwd)
    except WorkflowError as exc:
        report.update(status="error", problem=str(exc))
        return report
    if context is None:
        return report
    primary, root, _ = context
    branch = run_git(["symbolic-ref", "--quiet", "--short", "HEAD"], cwd=root, check=False).stdout.strip() or None
    report.update(branch=branch, dirty=bool(run_git(["status", "--porcelain"], cwd=root).stdout.strip()))
    warnings: list[str] = []
    problem = None
    try:
        claim = read_session_claim(root)
    except WorkflowError as exc:
        claim = None
        problem = str(exc)
    if claim:
        report.update(recorded_branch=claim.get("branch"), base_sha=claim.get("base_sha"))
        if not claim.get("branch"):
            problem = "session claim has no recorded branch; use task-adopt --confirm"
        elif claim["branch"] != branch:
            problem = f"session identity mismatch: recorded {claim['branch']!r}, current {branch or 'detached'!r}; inspect and adopt explicitly"
        elif "base_sha" not in claim:
            warnings.append("legacy claim: use task-adopt --confirm to record a persistent allocation")
    elif branch and problem is None:
        problem = "unrecorded session branch; use task-adopt --confirm after inspection"
    elif problem is None:
        problem = unsaved_head(root)
    try:
        trunk = resolve_trunk_base(primary, None)
        report["trunk"] = trunk
        counts = run_git(["rev-list", "--left-right", "--count", f"HEAD...refs/heads/{trunk}"], cwd=root, check=False)
        if counts.returncode:
            warnings.append(f"cannot compare with local trunk {trunk!r}")
        else:
            ahead, behind = map(int, counts.stdout.split())
            report.update(ahead=ahead, behind=behind)
            if behind:
                warnings.append(f"current HEAD is behind local {trunk} by {behind} commit(s); inspect before synchronizing")
    except WorkflowError as exc:
        warnings.append(str(exc))
    report.update(problem=problem, warnings=warnings,
                  status="error" if problem else "warning" if warnings else "ok")
    return report


def command_session_check(cwd: Path, *, warn_only: bool, json_output: bool) -> int:
    """Print the read-only session diagnostic and enforce identity unless warned."""
    report = session_identity(cwd)
    if json_output:
        print(json.dumps(report))
    elif report["status"] != "not-applicable":
        print(f"Session {report['status']}: branch={report['branch'] or 'detached'} "
              f"recorded={report['recorded_branch'] or 'none'} trunk={report['trunk'] or 'unknown'} "
              f"base_sha={report['base_sha'] or 'unknown'} ahead={report['ahead']} "
              f"behind={report['behind']} dirty={report['dirty']}")
        if report["problem"]:
            print(f"ERROR: {report['problem']}")
        for warning in report["warnings"]:
            print(f"WARNING: {warning}")
    return 2 if report["problem"] and not warn_only else 0


def command_task_adopt(cwd: Path, *, confirm: bool) -> int:
    """Preview or explicitly replace the current advisory session allocation."""
    context = advisory_current_session(cwd)
    if context is None:
        raise WorkflowError("task-adopt requires the current configured advisory session")
    primary, root, session = context
    trunk = resolve_trunk_base(primary, None)
    branch = current_branch(root)
    if branch == trunk:
        raise WorkflowError("task-adopt refuses the trunk branch")
    base_sha = run_git(["merge-base", "HEAD", f"refs/heads/{trunk}"], cwd=root).stdout.strip()
    previous = session_identity(root)["recorded_branch"]
    print(f"{'Adopting' if confirm else 'Would adopt'} {branch!r}; previous recorded branch: "
          f"{previous or 'none'}; base={trunk} base_sha={base_sha}")
    if confirm:
        write_session_claim(root, slot=session, task=branch.partition('/')[2] or branch,
                            branch=branch, base=trunk, base_sha=base_sha)
    else:
        print("Preview only; run task-adopt --confirm to register this branch")
    return 0


def create_slot(
    *,
    cwd: Path,
    slot: str,
    base: str,
    dry_run: bool,
    provision_env: bool = True,
) -> Path:
    """Create or locate a persistent detached worktree slot."""
    repo_root = repository_root(cwd)
    target = slot_target(repo_root, slot)
    registered = worktree_at_path(repo_root, target)
    if registered is not None:
        contract = central_board(primary_worktree_root(repo_root))
        if contract is not None:
            contract.prepare(primary_worktree_root(repo_root), target)
        return target.resolve()
    if target.exists():
        raise WorkflowError(
            f"target exists but is not a registered session slot: {target}"
        )

    seeds = read_worktree_seed(repo_root)
    links = read_worktree_link(repo_root)
    provision = read_worktree_provision(repo_root) if provision_env else []
    if dry_run:
        print(f"would create detached slot {target} from {base}")
        for seed in seeds:
            print(f"would seed {seed}")
        for link in links:
            print(f"would link {link}")
        provision_worktree(target, provision, dry_run=True)
        return target

    primary = primary_worktree_root(repo_root)
    contract = central_board(primary)
    if contract is not None:
        check_board_provisioning(contract, primary, seeds, links)
        contract.preflight(primary_worktree_root(repo_root))
    target.parent.mkdir(parents=True, exist_ok=True)
    run_git(
        ["worktree", "add", *(["--no-checkout"] if contract else []), "--detach", str(target), base],
        cwd=repo_root,
    )
    if contract is not None:
        contract.prepare(primary_worktree_root(repo_root), target)
    for seed in seed_worktree(repo_root, target, seeds):
        print(f"seeded {seed}")
    for link in link_worktree(repo_root, target, links):
        print(f"linked {link}")
    provision_worktree(target, provision)
    return target


# How the reflog words a move of the trunk that puts a new version of its commits in place.
TRUNK_REWRITE = re.compile(r"commit \(amend\)|(?:rebase|pull)\b.*\bfinish")


def replaced_on_trunk(target: Path, sha: str) -> bool:
    """Whether the trunk once held this commit and holds a new version of it now.

    An amend or a rebase leaves one there. A reset does not, nor does a rebase that
    drops the commit.
    """
    def lost(commit: str, tip: str) -> bool:
        command = ["merge-base", "--is-ancestor", commit, tip]
        return run_git(command, cwd=target, check=False).returncode != 0

    trunk = f"refs/heads/{resolve_trunk_name(target)}"
    moves = run_git(
        ["reflog", "show", "--format=%H %gs", trunk], cwd=target, check=False
    ).stdout.splitlines()
    at = next((i for i, move in enumerate(moves) if move.startswith(sha)), 0)
    for move in reversed(moves[max(0, at - 50):at]):  # the moves after it, oldest first
        tip, _, action = move.partition(" ")
        if not lost(sha, tip):
            continue
        if not TRUNK_REWRITE.match(action):
            return False
        if not action.startswith("commit"):  # a rebase keeps the changes of what it keeps
            missing = ["rev-list", "--count", "--cherry-pick", "--right-only", "--no-merges"]
            if run_git([*missing, f"{tip}...{sha}", "--"], cwd=target).stdout.strip() != "0":
                return False
        if not lost(tip, trunk):
            return True
        sha = tip
    return False


def unsaved_head(target: Path) -> str | None:
    """Explain a detached HEAD that no branch or tag contains, else return None.

    Switching such a checkout away leaves its commits only in that worktree's
    reflog. A former trunk commit, since amended or rebased, is no work of the
    checkout. Call it for a detached checkout; it does not test for detachment.
    """
    saved = run_git(
        ["for-each-ref", "--count=1", "--contains", "HEAD",
         "refs/heads", "refs/remotes", "refs/tags"],
        cwd=target,
    ).stdout.strip()
    if saved:
        return None
    sha = head_sha(target)
    if replaced_on_trunk(target, sha):
        return None
    return (
        f"detached HEAD {sha[:12]} is in no branch or tag; keep it with "
        f"`git branch <name> {sha[:12]}` from the primary checkout"
    )


def claim_slot(
    *,
    cwd: Path,
    slot: str,
    task: str,
    branch_type: str,
    base: str,
    dry_run: bool,
    reseed: bool = True,
    recorded_base: str | None = None,
) -> Path:
    """Claim an idle slot by checking out a new task branch in it."""
    validate_task(task)
    repo_root = repository_root(cwd)
    if not dry_run:
        check_board_task(primary_worktree_root(repo_root), task)
    target = create_slot(cwd=cwd, slot=slot, base=base, dry_run=dry_run)
    if dry_run:
        print(f"would claim {slot} on new branch {branch_type}/{task} from {base}")
        return target

    current = run_git(
        ["symbolic-ref", "--quiet", "--short", "HEAD"],
        cwd=target,
        check=False,
    )
    if current.returncode == 0:
        raise WorkflowError(
            f"session slot {slot!r} is occupied by {current.stdout.strip()}"
        )
    status = run_git(["status", "--porcelain"], cwd=target).stdout.strip()
    if status:
        raise WorkflowError(
            f"session slot {slot!r} is dirty; inspect it before reuse"
        )
    unsaved = unsaved_head(target)
    if unsaved:
        raise WorkflowError(f"session slot {slot!r}: {unsaved}")

    # The two checks above read GIT state, which is a proxy for a session rather
    # than a record of one: a session that is live but has not yet branched or
    # written leaves both of them clean. Observed 2026-08-19, when a second
    # session claimed an occupied slot and later committed onto the first
    # session's branch. The claim below is what carries that liveness, and it
    # covers only sessions launched THROUGH this command -- a session that
    # entered the slot some other way still leaves no trace here.
    claim = read_session_claim(target)
    if claim is not None:
        raise WorkflowError(
            f"session slot {slot!r}: "
            + describe_session_claim(claim, session_claim_path(target))
        )

    branch = f"{branch_type}/{task}"
    branch_exists = run_git(
        ["show-ref", "--verify", "--quiet", f"refs/heads/{branch}"],
        cwd=repo_root,
        check=False,
    ).returncode == 0
    if branch_exists:
        raise WorkflowError(
            f"branch {branch!r} already exists; attach or resolve it before "
            "claiming a slot"
        )

    # Load the board before changing the slot: a failed load must leave it as found.
    contract = central_board(primary_worktree_root(repo_root))
    if reseed:
        refresh_stale_seeds(repo_root, target, read_worktree_seed(repo_root))

    run_git(["switch", "--detach", base], cwd=target)
    run_git(["switch", "-c", branch, base], cwd=target)
    if contract is not None:
        contract.prepare(primary_worktree_root(repo_root), target)
    # Reused slots may predate newly declared seeds and runtime links. Provision
    # after checkout, which may add or remove tracked files at the same paths.
    if reseed:
        for seed in seed_worktree(repo_root, target, read_worktree_seed(repo_root)):
            print(f"seeded {seed}")
    for link in link_worktree(repo_root, target, read_worktree_link(repo_root)):
        print(f"linked {link}")
    run_git(
        ["config", f"branch.{branch}.description", task.replace("-", " ")],
        cwd=repo_root,
    )
    write_session_claim(target, slot=slot, task=task, branch=branch,
                        base=recorded_base or base, base_sha=head_sha(target))
    return target


def park_slot(*, cwd: Path, slot: str, base: str) -> Path:
    """Detach a clean slot after its task branch has reached ``base``."""
    repo_root = repository_root(cwd)
    target = slot_target(repo_root, slot)
    if worktree_at_path(repo_root, target) is None:
        raise WorkflowError(f"session slot {slot!r} is not registered")
    status = run_git(["status", "--porcelain"], cwd=target).stdout.strip()
    if status:
        raise WorkflowError(f"session slot {slot!r} is dirty; it cannot be parked")

    current = run_git(
        ["symbolic-ref", "--quiet", "--short", "HEAD"],
        cwd=target,
        check=False,
    )
    if current.returncode == 0:
        branch = current.stdout.strip()
    else:
        unsaved = unsaved_head(target)
        if unsaved:
            raise WorkflowError(f"session slot {slot!r} cannot be parked: {unsaved}")
        # The claim still names the task's branch when HEAD has left it.
        branch = (read_session_claim(target) or {}).get("branch", "")
        if branch and run_git(
            ["show-ref", "--verify", "--quiet", f"refs/heads/{branch}"],
            cwd=target,
            check=False,
        ).returncode != 0:
            branch = ""
    if branch:
        landed = run_git(
            ["merge-base", "--is-ancestor", branch, base],
            cwd=target,
            check=False,
        ).returncode == 0
        if not landed:
            raise WorkflowError(
                f"session slot {slot!r} branch {branch!r} has not reached {base}; "
                "land or preserve it before parking"
            )
    # Load the board before moving the slot: a failed load must leave it as found.
    contract = central_board(primary_worktree_root(repo_root))
    run_git(["switch", "--detach", base], cwd=target)
    if contract is not None:
        contract.prepare(primary_worktree_root(repo_root), target)
    # Released LAST, after the dirty and landed checks have both passed. A park
    # that raises must leave the claim standing: the slot is still someone's.
    clear_session_claim(target)
    return target


def resolve_claim_token(value: str | None) -> str:
    token = value or os.environ.get(ATOMIC_CLAIM_ENV, "")
    if not token:
        raise WorkflowError(
            f"a claim token is required via --claim or {ATOMIC_CLAIM_ENV}"
        )
    return token


def resolve_lane_claim(
    registry: Registry,
    *,
    selector: str | None,
    claim: str | None,
) -> str:
    """Resolve one lane to its claim token from a positional or ``--claim``.

    ``--claim`` is kept because it is the fencing path: a scripted caller holds
    a token that ``task-recover --action reopen`` deliberately rotates, and a
    stale token must keep failing rather than quietly re-resolving to whatever
    lane now wears that task name. Both forms go through
    :meth:`Registry.resolve`, so a rotated token still raises "claim token is
    unknown" -- the positional adds a human-typable key, it does not soften the
    token's meaning.
    """
    if selector and claim:
        raise WorkflowError(
            "name the lane once: pass a task selector or --claim, not both"
        )
    chosen = claim or selector
    if not chosen:
        raise WorkflowError("a task name, branch, or claim token is required")
    _, payload = registry.resolve(chosen)
    return str(payload["claim_id"])


def resolve_integration_target(primary: Path, target: str | None) -> str:
    """Default ``--target`` to whatever the primary checkout has checked out.

    ``integration-start`` already refuses unless ``current_branch(primary)``
    equals the target, so passing it was restating a precondition the command
    enforces anyway. Defaulting keeps the flag available for the explicit case
    without making every caller retype the trunk's name.
    """
    if target is not None:
        return target
    try:
        return current_branch(primary)
    except WorkflowError as exc:
        raise WorkflowError(
            f"{primary} is detached, so --target cannot be inferred; pass it explicitly"
        ) from exc


def task_backend(primary: Path) -> str:
    """Return the task facade's enforcement backend for this repository."""
    return "atomic" if read_slot_registry(primary) == "atomic" else "advisory"


def advisory_session_records(primary: Path) -> list[dict[str, object]]:
    """Describe configured advisory session capacity from Git and claim hints."""
    records: list[dict[str, object]] = []
    for session in read_session_slots(primary):
        target = slot_target(primary, session)
        registered = worktree_at_path(primary, target) is not None
        claim, claim_error = None, None
        try:
            claim = read_session_claim(target) if registered else None
        except WorkflowError as exc:
            claim_error = str(exc)
        branch = ""
        is_dirty = False
        if registered:
            branch_result = run_git(
                ["symbolic-ref", "--quiet", "--short", "HEAD"],
                cwd=target,
                check=False,
            )
            branch = branch_result.stdout.strip() if branch_result.returncode == 0 else ""
            is_dirty = bool(run_git(["status", "--porcelain"], cwd=target).stdout.strip())

        task = str(claim.get("task", "")) if claim else ""
        claim_branch = str(claim.get("branch", "")) if claim else ""
        if not task and branch and "/" in branch:
            task = branch.split("/", 1)[1]
        if not registered and target.exists():
            state = "QUARANTINED"
            reason = "canonical session path exists but is not a registered worktree"
        elif claim_error:
            state = "QUARANTINED"
            reason = claim_error
        elif claim and branch and claim_branch and claim_branch != branch:
            state = "QUARANTINED"
            reason = (
                f"advisory claim names {claim_branch!r} but the session has "
                f"{branch!r} checked out"
            )
        elif claim or branch:
            state = "OCCUPIED"
            reason = None
        elif is_dirty:
            state = "QUARANTINED"
            reason = "detached session worktree is dirty"
        else:
            reason = unsaved_head(target) if registered else None
            state = "QUARANTINED" if reason else "EMPTY"
        records.append(
            {
                "session": session,
                "slot": session,
                "state": state,
                "task": task or None,
                "branch": branch or claim_branch or None,
                "worktree": str(target),
                "registered": registered,
                "available": state == "EMPTY",
                "reason": reason,
                "claim": claim,
            }
        )
    return records


def resolve_advisory_session(
    primary: Path,
    *,
    cwd: Path,
    selector: str | None,
) -> dict[str, object]:
    """Resolve one active advisory task by session, task, branch, or cwd."""
    records = [
        record
        for record in advisory_session_records(primary)
        if record["state"] != "EMPTY"
    ]
    if selector:
        matches = [
            record
            for record in records
            if selector
            in {
                str(record.get("session") or ""),
                str(record.get("task") or ""),
                str(record.get("branch") or ""),
            }
        ]
    else:
        repo_root = repository_root(cwd)
        matches = [
            record
            for record in records
            if same_worktree(str(record["worktree"]), repo_root)
        ]
    if not matches:
        chosen = selector or str(repository_root(cwd))
        raise WorkflowError(
            f"no active advisory task/session matches {chosen!r}; run task-status"
        )
    if len(matches) > 1:
        raise WorkflowError(
            f"more than one advisory task/session matches {selector!r}; "
            "select the session name explicitly"
        )
    record = matches[0]
    if record["state"] == "QUARANTINED":
        raise WorkflowError(
            f"session {record['session']!r} is quarantined: {record['reason']}"
        )
    return record


def command_advisory_task_start(
    *,
    primary: Path,
    caller: Path,
    task: str,
    branch_type: str,
    base: str | None,
    session: str | None,
    paths: Sequence[str],
    resources: Sequence[str],
    dry_run: bool,
    reseed: bool,
    launch: bool,
    session_command: Sequence[str],
) -> int:
    """Start a task through advisory session claims and ordinary Git checks."""
    if paths or resources:
        raise WorkflowError(
            "task-start --path/--resource require mode: lane; mode: slot "
            "does not enforce task scope or runtime-resource locks"
        )
    # Both checks run BEFORE the claim. `claim_slot` checks out the task branch
    # and writes the session claim, so a launch error raised after it left the
    # session occupied by a process that never started -- and the nonzero exit
    # reads as "nothing happened", so the next claim is refused for a reason
    # nobody connects to the earlier typo.
    if not dry_run and launch and not session_command:
        raise WorkflowError(
            "task-start requires a fresh session command after --, or "
            "--no-launch to claim the session for the process already running"
        )
    if not launch and session_command:
        raise WorkflowError(
            "task-start --no-launch takes no command after --; drop one or the other"
        )
    resolved_base = resolve_trunk_base(primary, base)
    sessions = read_session_slots(primary)
    if session is not None and session not in sessions:
        configured = ", ".join(sessions)
        raise WorkflowError(
            f"requested session {session!r} is not configured; choose one of: {configured}"
        )
    records = advisory_session_records(primary)
    candidates = (
        [record for record in records if record["session"] == session]
        if session is not None
        else records
    )
    selected = next((record for record in candidates if record["available"]), None)
    if selected is None:
        if session is not None:
            record = candidates[0]
            # Name the holder and the claim file. A bare "unavailable
            # (OCCUPIED)" tells you the session is taken but not by whom, and
            # the whole point of the claim is that Git cannot see the holder:
            # a landed-and-parked session looks idle while still being worked.
            claim = record.get("claim")
            detail = f"; {record['reason']}" if record["reason"] else ""
            if claim:
                detail += "; " + describe_session_claim(
                    claim, session_claim_path(Path(str(record["worktree"])))
                )
            raise WorkflowError(
                f"requested session {session!r} is unavailable ({record['state']}); "
                f"no other session was selected{detail}"
            )
        raise WorkflowError("no EMPTY advisory session is available")
    if caller != primary and not same_worktree(str(selected["worktree"]), caller):
        raise WorkflowError(
            "task-start from a linked checkout may claim only that same configured session"
        )

    branch = f"{branch_type}/{task}"
    if run_git(
        ["show-ref", "--verify", "--quiet", f"refs/heads/{branch}"],
        cwd=primary,
        check=False,
    ).returncode == 0:
        raise WorkflowError(
            f"branch {branch!r} already exists; recover that task instead of allocating another"
        )
    base_sha = head_sha(primary, resolved_base)
    chosen = str(selected["session"])
    target = Path(str(selected["worktree"]))
    if dry_run:
        print(
            json.dumps(
                {
                    "action": "would_allocate",
                    "mode": "slot",
                    "backend": "advisory",
                    "task": task,
                    "session": chosen,
                    "slot": chosen,
                    "branch": branch,
                    "base": resolved_base,
                    "base_sha": base_sha,
                    "candidate_sessions": [str(record["session"]) for record in candidates],
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0

    target = claim_slot(
        cwd=primary,
        slot=chosen,
        task=task,
        branch_type=branch_type,
        base=base_sha,
        dry_run=False,
        reseed=reseed,
        recorded_base=resolved_base,
    )
    print(
        json.dumps(
            {
                "status": "OCCUPIED",
                "mode": "slot",
                "backend": "advisory",
                "guarantees": "advisory",
                "task": task,
                "session": chosen,
                "slot": chosen,
                "branch": branch,
                "worktree": str(target),
            },
            indent=2,
            sort_keys=True,
        ),
        flush=True,
    )
    if not launch:
        return 0
    child_env = os.environ.copy()
    child_env["GIT_TASK_SLOT"] = chosen
    child_env["GIT_TASK_ID"] = task
    return subprocess.run(
        list(session_command), cwd=target, env=child_env, check=False
    ).returncode


def command_task_start(
    *,
    cwd: Path,
    task: str,
    branch_type: str,
    base: str | None,
    slot: str | None,
    paths: Sequence[str],
    resources: Sequence[str],
    dry_run: bool,
    reseed: bool,
    launch: bool,
    session_command: Sequence[str],
) -> int:
    """Start a task using the repository-selected session backend."""
    validate_task(task)
    repo_root = repository_root(cwd)
    primary = primary_worktree_root(repo_root)
    if repo_root != primary:
        if task_backend(primary) != "advisory" or launch:
            raise WorkflowError(
                "task-start from a linked checkout requires advisory mode and --no-launch"
            )
        if slot is None:
            raise WorkflowError(
                "task-start from a linked checkout requires --session naming this session"
            )
    if not dry_run:
        missing = [link for link in read_worktree_link(primary) if not (primary / link).exists()]
        if missing:
            raise WorkflowError(
                "missing worktree_link source in primary checkout: " + ", ".join(missing)
                + "; generate/refresh the primary runtime before task-start"
            )
    if task_backend(primary) == "advisory":
        return command_advisory_task_start(
            primary=primary,
            caller=repo_root,
            task=task,
            branch_type=branch_type,
            base=base,
            session=slot,
            paths=paths,
            resources=resources,
            dry_run=dry_run,
            reseed=reseed,
            launch=launch,
            session_command=session_command,
        )
    # Refused under atomic: claiming a lane for the conversation that is already
    # running cannot work, because the write guard honors only the token
    # `task-start` injects into the session it launches. --no-launch would leave
    # a branch checked out with no claim -- an UNCLAIMED lane task-start then
    # refuses to reallocate.
    if not launch:
        raise WorkflowError(
            "mode: lane: --no-launch cannot claim a lane for a running session "
            "-- the write guard honors only the claim token task-start injects "
            "into the fresh session it launches; run task-start from the "
            "primary checkout"
        )
    if not reseed:
        raise WorkflowError(
            "task-start --no-reseed requires mode: slot; mode: lane seeds each "
            "fresh lane as part of allocation"
        )
    base = resolve_trunk_base(primary, base)
    registry = atomic_registry(primary)
    slots = read_session_slots(primary)
    if slot is not None:
        if slot not in slots:
            configured = ", ".join(slots)
            raise WorkflowError(
                f"requested slot {slot!r} is not configured; choose one of: {configured}"
            )
        candidate_slots = [slot]
    else:
        candidate_slots = slots
    branch = f"{branch_type}/{task}"
    if not dry_run and not session_command:
        raise WorkflowError("task-start requires a fresh session command after --")
    # Validate the declaration BEFORE claim_first. The failure path below
    # quarantines rather than rolling back, so a mistyped or overlapping path
    # discovered after allocation would cost a slot and a manual recovery.
    declared = normalize_expected_paths(paths, label="task-start --path") if paths else []
    if declared:
        registry.assert_scope_available(declared)
    if run_git(
        ["show-ref", "--verify", "--quiet", f"refs/heads/{branch}"],
        cwd=primary,
        check=False,
    ).returncode == 0:
        raise WorkflowError(
            f"branch {branch!r} already exists; recover that task instead of allocating another"
        )
    base_sha = head_sha(primary, base)
    worktrees = {slot: str(slot_target(primary, slot)) for slot in slots}
    if dry_run:
        print(
            json.dumps(
                {
                    "action": "would_allocate",
                    "mode": "lane",
                    "backend": "atomic",
                    "guarantees": "atomic",
                    "task": task,
                    "branch": branch,
                    "base": base,
                    "base_sha": base_sha,
                    "candidate_slots": candidate_slots,
                    "candidate_sessions": candidate_slots,
                    "expected_paths": declared,
                    "runtime_resources": sorted(set(resources)),
                },
                indent=2,
            )
        )
        return 0

    check_board_task(primary, task)
    claim = registry.claim_first(
        candidate_slots,
        task=task,
        branch=branch,
        base=base,
        base_sha=base_sha,
        worktrees=worktrees,
    )
    token = str(claim["claim_id"])
    slot = str(claim["slot"])
    target = Path(str(claim["worktree"]))
    try:
        create_slot(cwd=primary, slot=slot, base=base_sha, dry_run=False)
        checked_out = run_git(
            ["symbolic-ref", "--quiet", "--short", "HEAD"],
            cwd=target,
            check=False,
        )
        if checked_out.returncode == 0:
            raise WorkflowError(
                f"allocated slot {slot!r} is unexpectedly occupied by {checked_out.stdout.strip()}"
            )
        if run_git(["status", "--porcelain"], cwd=target).stdout.strip():
            raise WorkflowError(
                f"allocated slot {slot!r} is dirty; it has been quarantined"
            )
        unsaved = unsaved_head(target)
        if unsaved:
            raise WorkflowError(f"allocated slot {slot!r}: {unsaved}")
        contract = central_board(primary)
        refresh_stale_seeds(primary, target, read_worktree_seed(primary))
        run_git(["switch", "--detach", base_sha], cwd=target)
        run_git(["switch", "-c", branch, base_sha], cwd=target)
        if contract is not None:
            contract.prepare(primary, target)
        for seed in seed_worktree(primary, target, read_worktree_seed(primary)):
            print(f"seeded {seed}")
        for link in link_worktree(primary, target, read_worktree_link(primary)):
            print(f"linked {link}")
        run_git(
            ["config", f"branch.{branch}.description", task.replace("-", " ")],
            cwd=primary,
        )
        # Inside the same guarded block: a scope failure here has already
        # created the branch, so it must quarantine like any other late failure
        # rather than leave a CLAIMED lane nobody is driving.
        if declared:
            registry.scope(
                token,
                expected_paths=declared,
                runtime_resources=resources,
            )
    except Exception as exc:
        registry.transition(
            token,
            expected=("CLAIMED",),
            new_state="QUARANTINED",
            updates={"quarantine_reason": str(exc)},
        )
        raise

    print(
        json.dumps(
            {
                "status": "OCCUPIED" if declared else "CLAIMED",
                "mode": "lane",
                "backend": "atomic",
                "guarantees": "atomic",
                "task": task,
                "session": slot,
                "slot": slot,
                "branch": branch,
                "worktree": str(target),
                "claim_id": token,
                "expected_paths": declared,
            },
            indent=2,
        ),
        flush=True,
    )
    child_env = os.environ.copy()
    child_env[ATOMIC_CLAIM_ENV] = token
    child_env["GIT_TASK_SLOT"] = slot
    child_env["GIT_TASK_ID"] = task
    return subprocess.run(
        list(session_command),
        cwd=target,
        env=child_env,
        check=False,
    ).returncode


def command_task_resume(
    *,
    cwd: Path,
    selector: str | None,
    claim: str | None,
    session_command: Sequence[str],
) -> int:
    """Launch a fresh session back into a lane that is still mid-task.

    Writes NOTHING to the registry, deliberately. ``task-recover --action
    reopen`` already covers the case that needs new authority: it rotates the
    token precisely so the previous session goes read-only. Resuming is the
    opposite situation -- the same task continuing, its claim intact -- and
    rotating here would silently invalidate a session that may still be alive.
    The claim, its state, and its scope are read and handed straight to the
    child.

    A session command is mandatory rather than convenient. Printing the token
    would let a running conversation adopt a lane, which ``session-slots.md``
    refuses: the write guard honors the token ``task-start`` injects into the
    session it launched, so a lane is entered by being launched into, never by
    being told a secret.

    Runs from anywhere in the repository -- a lane is resumed from wherever the
    operator noticed it needed resuming, not only from the primary checkout.
    """
    if not session_command:
        raise WorkflowError("task-resume requires a fresh session command after --")
    repo_root = repository_root(cwd)
    primary = primary_worktree_root(repo_root)
    if task_backend(primary) == "advisory":
        if claim:
            raise WorkflowError(
                "task-resume --claim requires mode: lane; select an advisory "
                "task by task, branch, or session name"
            )
        record = resolve_advisory_session(
            primary, cwd=cwd, selector=selector
        )
        target = Path(str(record["worktree"]))
        contract = central_board(primary)
        if contract is not None:
            contract.storage.canonical_root(target)
        branch = str(record["branch"])
        task = str(record["task"] or branch)
        identity = session_identity(target)
        if identity["problem"]:
            raise WorkflowError(str(identity["problem"]))
        for warning in identity["warnings"]:
            print(f"WARNING: {warning}", file=sys.stderr)
        existing = read_session_claim(target)
        if not existing or "base_sha" not in existing:
            write_session_claim(
                target, slot=str(record["session"]), task=task, branch=branch,
            )
        print(
            json.dumps(
                {
                    "status": "OCCUPIED",
                    "mode": "slot",
                    "backend": "advisory",
                    "guarantees": "advisory",
                    "task": task,
                    "session": str(record["session"]),
                    "slot": str(record["session"]),
                    "branch": branch,
                    "worktree": str(target),
                },
                indent=2,
                sort_keys=True,
            ),
            flush=True,
        )
        child_env = os.environ.copy()
        child_env["GIT_TASK_SLOT"] = str(record["session"])
        child_env["GIT_TASK_ID"] = task
        return subprocess.run(
            list(session_command), cwd=target, env=child_env, check=False
        ).returncode
    registry = atomic_registry(primary)
    claim_id = resolve_lane_claim(registry, selector=selector, claim=claim)
    _, payload = registry.find(claim_id)
    state = str(payload["state"])
    if state == "READY":
        raise WorkflowError(
            "task lane is READY and its write lease is revoked; reopening a "
            "frozen lane is `task-recover <sel> --action reopen`, which rotates "
            "the token so the session that froze it cannot amend the branch"
        )
    if state not in {"CLAIMED", "OCCUPIED"}:
        raise WorkflowError(
            f"task lane is {state}; task-resume requires CLAIMED or OCCUPIED"
        )
    target = Path(str(payload["worktree"]))
    contract = central_board(primary)
    if contract is not None:
        contract.storage.canonical_root(target)
    registered = {
        str(Path(entry["worktree"]).resolve())
        for entry in worktree_entries(primary)
        if entry.get("worktree")
    }
    if str(target.resolve()) not in registered:
        raise WorkflowError(
            f"the claim points at {target}, which is no longer a registered "
            "worktree of this repository; recover the lane rather than resuming it"
        )
    print(
        json.dumps(
            {
                "status": state,
                "mode": "lane",
                "backend": "atomic",
                "guarantees": "atomic",
                "task": str(payload["task"]),
                "session": str(payload["slot"]),
                "slot": str(payload["slot"]),
                "branch": str(payload["branch"]),
                "worktree": str(target),
                "expected_paths": list(payload.get("expected_paths", [])),
            },
            indent=2,
            sort_keys=True,
        ),
        flush=True,
    )
    child_env = os.environ.copy()
    child_env[ATOMIC_CLAIM_ENV] = claim_id
    child_env["GIT_TASK_SLOT"] = str(payload["slot"])
    child_env["GIT_TASK_ID"] = str(payload["task"])
    return subprocess.run(
        list(session_command),
        cwd=target,
        env=child_env,
        check=False,
    ).returncode


def command_task_scope(
    *,
    cwd: Path,
    claim_id: str,
    paths: Sequence[str],
    resources: Sequence[str],
) -> int:
    repo_root = repository_root(cwd)
    registry = atomic_registry(repo_root)
    require_claim_context(
        cwd=repo_root,
        registry=registry,
        claim_id=claim_id,
        states=("CLAIMED",),
    )
    payload = registry.scope(
        claim_id,
        expected_paths=paths,
        runtime_resources=resources,
    )
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def command_task_done(
    *,
    cwd: Path,
    claim_id: str | None,
    risk_flags: Sequence[str],
    validation: str,
) -> int:
    repo_root = repository_root(cwd)
    primary = primary_worktree_root(repo_root)
    if task_backend(primary) == "advisory":
        if claim_id:
            raise WorkflowError("task-done --claim requires mode: lane")
        if risk_flags:
            raise WorkflowError(
                "task-done --risk requires mode: lane; mode: slot cannot "
                "persist an approval gate safely"
            )
        record = resolve_advisory_session(primary, cwd=cwd, selector=None)
        target = Path(str(record["worktree"]))
        branch = current_branch(target)
        if branch != record["branch"]:
            raise WorkflowError(
                f"session branch moved from {record['branch']!r} to {branch!r}; "
                "inspect it before marking the task ready"
            )
        status = run_git(["status", "--porcelain"], cwd=target).stdout.strip()
        if status:
            raise WorkflowError(
                "task-done requires a clean worktree; commit or preserve every change first"
            )
        print(
            json.dumps(
                {
                    "status": "READY",
                    "state": "READY",
                    "mode": "slot",
                    "backend": "advisory",
                    "guarantees": "derived; no frozen SHA or write-lease revocation",
                    "task": str(record["task"] or branch),
                    "session": str(record["session"]),
                    "slot": str(record["session"]),
                    "branch": branch,
                    "worktree": str(target),
                    "ready_sha": head_sha(target),
                    "validation_summary": validation,
                    "integration_disposition": "SELF_INTEGRATE",
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0
    claim_id = resolve_claim_token(claim_id)
    registry = atomic_registry(repo_root)
    require_claim_context(
        cwd=repo_root,
        registry=registry,
        claim_id=claim_id,
        states=("OCCUPIED",),
    )
    status = run_git(["status", "--porcelain"], cwd=repo_root).stdout.strip()
    if status:
        raise WorkflowError(
            "task-done requires a clean worktree; commit or preserve every change first"
        )
    ready_sha = head_sha(repo_root)
    payload = registry.transition(
        claim_id,
        expected=("OCCUPIED",),
        new_state="READY",
        updates={
            "ready_sha": ready_sha,
            "risk_flags": sorted(set(risk_flags)),
            "validation_summary": validation,
        },
    )
    mode = read_integration_mode(primary_worktree_root(repo_root))
    # A risk flag outranks the mode in every mode: `self` removes the separate
    # reviewer, not the human gate, so flagged work still waits for approval.
    if risk_flags:
        disposition = "AWAIT_HUMAN_APPROVAL"
    elif mode == "self":
        disposition = "SELF_INTEGRATE"
    elif mode == "hybrid":
        disposition = "AUTO_TRIGGER_GIT_INTEGRATOR"
    else:
        disposition = "AWAIT_HUMAN_APPROVAL"
    print(
        json.dumps(
            {
                **payload,
                "status": "READY",
                "mode": "lane",
                "backend": "atomic",
                "guarantees": "atomic",
                "session": str(payload["slot"]),
                "integration_disposition": disposition,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def command_task_status(*, cwd: Path, current_only: bool) -> int:
    repo_root = repository_root(cwd)
    primary = primary_worktree_root(repo_root)
    if task_backend(primary) == "advisory":
        records = advisory_session_records(primary)
        if current_only:
            records = [
                record
                for record in records
                if same_worktree(str(record["worktree"]), repo_root)
            ]
        sessions = [
            {key: value for key, value in record.items() if key != "claim"}
            for record in records
        ]
        active = [record for record in sessions if record["state"] != "EMPTY"]
        print(
            json.dumps(
                {
                    "mode": "slot",
                    "backend": "advisory",
                    "guarantees": "advisory",
                    "sessions": sessions,
                    "slots": active,
                    "integration_hold": None,
                    "integration_claim": None,
                    "locks": [],
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0
    registry = atomic_registry(repo_root)
    snapshot = registry.snapshot()
    if current_only:
        here = str(repo_root.resolve())
        snapshot["slots"] = [
            claim for claim in snapshot["slots"] if claim.get("worktree") == here
        ]
    claims = {str(claim["slot"]): claim for claim in snapshot["slots"]}
    sessions = []
    for session in read_session_slots(primary):
        claim = claims.get(session)
        sessions.append(
            {
                "session": session,
                "slot": session,
                "state": str(claim["state"]) if claim else "EMPTY",
                "task": str(claim["task"]) if claim else None,
                "branch": str(claim["branch"]) if claim else None,
                "worktree": str(slot_target(primary, session)),
                "available": claim is None,
            }
        )
    if current_only:
        sessions = [
            session
            for session in sessions
            if same_worktree(str(session["worktree"]), repo_root)
        ]
    snapshot.update(
        {
            "mode": "lane",
            "backend": "atomic",
            "guarantees": "atomic",
            "sessions": sessions,
        }
    )
    print(json.dumps(snapshot, indent=2, sort_keys=True))
    return 0


def same_worktree(left: Path | str, right: Path | str) -> bool:
    """Compare worktree paths using the host filesystem's path semantics."""
    return os.path.normcase(os.path.realpath(left)) == os.path.normcase(
        os.path.realpath(right)
    )


def branch_or_detached(cwd: Path) -> str:
    result = run_git(
        ["symbolic-ref", "--quiet", "--short", "HEAD"],
        cwd=cwd,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else "(detached)"


def command_lane_banner_hook(*, cwd: Path, current_only: bool) -> int:
    """Print portable prompt-time task identity and session-start orientation."""
    try:
        repo_root = repository_root(cwd)
        primary = primary_worktree_root(repo_root)
        lines: list[str] = []

        if read_slot_registry(primary) == "atomic":
            try:
                snapshot = atomic_registry(repo_root).snapshot()
                matching = [
                    claim
                    for claim in snapshot["slots"]
                    if same_worktree(str(claim.get("worktree", "")), repo_root)
                ]
                if len(matching) > 1:
                    raise WorkflowError(
                        "more than one atomic claim names the current worktree"
                    )
                if matching:
                    claim = matching[0]
                    paths = ", ".join(
                        str(path) for path in claim.get("expected_paths", [])
                    ) or "inspection only"
                    lines.extend(
                        [
                            "TASK LANE: "
                            f"{claim.get('slot', '?')} | {claim.get('task', '?')} | "
                            f"{claim.get('branch', '?')} | {claim.get('state', '?')} | "
                            f"scope: {paths}",
                            "  If this prompt names a different task, stop and allocate "
                            "a fresh session; do not switch or create a branch here.",
                        ]
                    )
                elif same_worktree(repo_root, primary):
                    hold = snapshot.get("integration_hold")
                    integration = snapshot.get("integration_claim")
                    if hold:
                        condition = "INTEGRATION_HOLD"
                    elif integration:
                        owner = next(
                            (
                                claim
                                for claim in snapshot["slots"]
                                if claim.get("claim_id")
                                == integration.get("claim_id")
                            ),
                            None,
                        )
                        condition = (
                            f"integrating {owner.get('task', '?')}"
                            if owner
                            else "integration owner active"
                        )
                    else:
                        condition = "no active integration"
                    lines.extend(
                        [
                            f"INTEGRATION CHECKOUT: primary | {condition}",
                            (maintenance_banner(primary) if not hold and not integration else None)
                            or "  Normal modifying tasks start with task-start; this "
                            "checkout is for integration and read-only work.",
                        ]
                    )
                else:
                    lines.extend(
                        [
                            "UNCLAIMED TASK LANE: "
                            f"{repo_root.name} | {branch_or_detached(repo_root)} | "
                            "no atomic claim",
                            "  Stop before modifying; recover the lane or allocate a "
                            "fresh task session from the primary checkout.",
                        ]
                    )
            except (RegistryError, WorkflowError, OSError, ValueError) as exc:
                lines.extend(
                    [
                        f"TASK LANE STATUS UNAVAILABLE: {exc}",
                        "  Stop before modifying until the atomic registry is inspected.",
                    ]
                )
        else:
            # Advisory sessions are re-entered by `cd`, with no launcher output
            # to say where you landed. Without this line the prompt-time banner
            # is silent in exactly the mode that has no other identity signal --
            # and "confirm you're in the right one" is the whole contract. A
            # registered session slot speaks under every worktree policy; only
            # the primary's integration notice depends on `always`.
            try:
                record = next(
                    (
                        entry
                        for entry in advisory_session_records(primary)
                        if same_worktree(str(entry.get("worktree", "")), repo_root)
                    ),
                    None,
                )
                if record is not None:
                    state = str(record.get("state", "?"))
                    session = record.get("session", "?")
                    if state == "EMPTY":
                        trunk = read_top_level_scalar(primary, "trunk", "<trunk>")
                        # `task-start` is a verb of this script, not a command
                        # on PATH; print the runnable form.
                        script = Path(__file__).resolve().as_posix()
                        lines.extend(
                            [
                                f"FREE TASK SESSION: {session} | parked, no branch",
                                "  A modifying request authorizes this session to claim itself "
                                f'with python "{script}" task-start --task <task> '
                                f"--type <type> --session {session} "
                                f"--base {trunk} --no-launch before any edit. "
                                "Do not create the branch by hand.",
                            ]
                        )
                    elif state == "QUARANTINED":
                        status = run_git(["status", "--short"], cwd=repo_root, check=False)
                        dirty = [line for line in status.stdout.splitlines() if line.strip()]
                        shown = "; ".join(dirty[:5]) + (
                            f"; +{len(dirty) - 5} more" if len(dirty) > 5 else ""
                        )
                        lines.extend(
                            [
                                (f"BLOCKED TASK SESSION: {session} | "
                                 f"{record.get('reason') or 'quarantined'}"),
                                *([f"  Uncommitted: {shown}"] if dirty else []),
                                ("  STOP before modifying: report this state to the user and "
                                 "wait for direction. Do not claim, stash, reset, discard, or "
                                 "commit here."),
                            ]
                        )
                    else:
                        lines.extend(
                            [
                                "TASK SESSION: "
                                f"{record.get('session', '?')} | "
                                f"{record.get('task') or 'no task'} | "
                                f"{branch_or_detached(repo_root)} | {state} | pinned",
                                "  Stay in this session and branch for follow-up tasks "
                                "until the user asks to switch or land. Commit each "
                                "completed task separately; do not implicitly land or push.",
                            ]
                        )
                elif (same_worktree(repo_root, primary)
                      and read_worktree_policy(primary) == "always"):
                    lines.extend(
                        [
                            "INTEGRATION CHECKOUT: primary",
                            maintenance_banner(primary) or "  For an authorized change, run task-start to claim an idle session. "
                            "The primary checkout "
                            "is for integration and read-only work.",
                        ]
                    )
            except (WorkflowError, OSError, ValueError) as exc:
                lines.append(f"TASK SESSION STATUS UNAVAILABLE: {exc}")

        if lines:
            print("\n".join(lines))
        if current_only:
            return 0

        entries = worktree_entries(primary)
        if len(entries) <= 1:
            return 0
        if lines:
            print()
        print(f"Worktrees ({len(entries)}) - confirm you're in the right one:")
        for entry in entries[:MAX_BANNER_WORKTREES]:
            path = Path(entry.get("worktree", "?"))
            name = path.name or str(path)
            branch_ref = entry.get("branch")
            branch = (
                branch_ref.removeprefix("refs/heads/")
                if branch_ref
                else "(detached)" if "detached" in entry else "?"
            )
            description = ""
            if branch not in {"(detached)", "?"}:
                result = run_git(
                    ["config", f"branch.{branch}.description"],
                    cwd=primary,
                    check=False,
                )
                if result.returncode == 0 and result.stdout.strip():
                    description = result.stdout.strip().splitlines()[0]
            print(
                f"  {name}  [{branch}]"
                + (f" - {description}" if description else "")
            )
        remaining = len(entries) - MAX_BANNER_WORKTREES
        if remaining > 0:
            print(f"  ... {remaining} more worktree(s)")
        print('  (set a purpose: git config branch.<name>.description "...")')
    except Exception:
        # Orientation hooks are informational. Enforcement remains with the
        # allocator and write/topology guards, so unrelated sessions stay usable.
        return 0
    return 0


def start_integration(
    *, primary: Path, registry: Registry, claim_id: str, target: str
) -> dict[str, Any]:
    """READY -> INTEGRATING: verify the frozen SHA and take the one lock.

    Extracted so ``task-land`` collapses the integration commands by *calling*
    them rather than restating them. A second copy of this preflight would be
    free to drift from the command it is supposed to be equivalent to, and the
    drift would show up as a lane that landed without a check the standalone
    path enforces.
    """
    _, payload = registry.find(claim_id)
    if payload["state"] != "READY":
        raise WorkflowError(
            f"task lane is {payload['state']}; integration-start requires READY"
        )
    if current_branch(primary) != target:
        raise WorkflowError(
            f"primary checkout must have target branch {target!r} checked out"
        )
    source_sha = head_sha(primary, str(payload["branch"]))
    if source_sha != payload.get("ready_sha"):
        raise WorkflowError(
            "source branch moved after task-done; return it for inspection"
        )
    if run_git(["diff", "--cached", "--quiet"], cwd=primary, check=False).returncode != 0:
        raise WorkflowError("primary checkout has staged changes; integration is unsafe")
    registry.acquire_integration(claim_id, source_sha=source_sha, target=target)
    try:
        return registry.transition(
            claim_id,
            expected=("READY",),
            new_state="INTEGRATING",
            updates={"integration_target": target},
        )
    except Exception:
        registry.release_integration(claim_id)
        raise


def return_integration(
    *, registry: Registry, claim_id: str, decision: str, reason: str
) -> dict[str, Any]:
    """Return an unmerged lane to READY and release the integration lock."""
    payload = registry.transition(
        claim_id,
        expected=("INTEGRATING",),
        new_state="READY",
        updates={"integration_decision": decision, "integration_reason": reason},
    )
    registry.release_integration(claim_id)
    return payload


def hold_integration(
    *, primary: Path, registry: Registry, claim_id: str, target: str, reason: str
) -> dict[str, Any]:
    """Quarantine a post-merge failure and block later work repository-wide."""
    payload = registry.transition(
        claim_id,
        expected=("INTEGRATING",),
        new_state="QUARANTINED",
        updates={"quarantine_reason": reason},
    )
    registry.set_hold(claim_id, target_sha=head_sha(primary, target), reason=reason)
    registry.release_integration(claim_id)
    return payload


def complete_integration(
    *, primary: Path, registry: Registry, claim_id: str, target: str
) -> dict[str, object]:
    """Prove ancestry, park the slot, delete the branch, release both claims."""
    registry.transition(
        claim_id,
        expected=("INTEGRATING",),
        new_state="CLEANING",
        updates={"verified_target_sha": head_sha(primary, target)},
    )
    result = cleanup_integrated_claim(
        primary=primary,
        registry=registry,
        claim_id=claim_id,
        target=target,
    )
    registry.release_integration(claim_id)
    return result


def command_integration_start(
    *, cwd: Path, selector: str | None, claim: str | None, target: str | None
) -> int:
    repo_root = repository_root(cwd)
    primary = require_primary_checkout(repo_root)
    target = resolve_integration_target(primary, target)
    registry = atomic_registry(primary)
    claim_id = resolve_lane_claim(registry, selector=selector, claim=claim)
    result = start_integration(
        primary=primary, registry=registry, claim_id=claim_id, target=target
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


def command_integration_return(
    *, cwd: Path, selector: str | None, claim: str | None, decision: str, reason: str
) -> int:
    repo_root = repository_root(cwd)
    require_primary_checkout(repo_root)
    registry = atomic_registry(repo_root)
    claim_id = resolve_lane_claim(registry, selector=selector, claim=claim)
    payload = return_integration(
        registry=registry,
        claim_id=claim_id,
        decision=decision,
        reason=reason,
    )
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def command_integration_hold(
    *,
    cwd: Path,
    selector: str | None,
    claim: str | None,
    target: str | None,
    reason: str,
) -> int:
    repo_root = repository_root(cwd)
    primary = require_primary_checkout(repo_root)
    target = resolve_integration_target(primary, target)
    registry = atomic_registry(primary)
    claim_id = resolve_lane_claim(registry, selector=selector, claim=claim)
    payload = hold_integration(
        primary=primary,
        registry=registry,
        claim_id=claim_id,
        target=target,
        reason=reason,
    )
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cleanup_integrated_claim(
    *, primary: Path, registry: Registry, claim_id: str, target: str
) -> dict[str, object]:
    _, payload = registry.find(claim_id)
    slot = str(payload["slot"])
    branch = str(payload["branch"])
    worktree = Path(str(payload["worktree"]))
    if run_git(["status", "--porcelain"], cwd=worktree).stdout.strip():
        raise WorkflowError("task worktree is dirty; cleanup refused")
    if run_git(
        ["merge-base", "--is-ancestor", branch, target],
        cwd=primary,
        check=False,
    ).returncode != 0:
        raise WorkflowError(
            f"branch {branch!r} is not an ancestor of {target!r}; cleanup refused"
        )
    park_slot(cwd=primary, slot=slot, base=target)
    # Ancestry to target is proven above; an older upstream backup must not
    # become Git's deletion target. Preserve the remote branch itself.
    if run_git(
        ["for-each-ref", "--format=%(upstream)", f"refs/heads/{branch}"],
        cwd=primary,
    ).stdout.strip():
        run_git(["branch", "--unset-upstream", branch], cwd=primary)
    run_git(["branch", "-d", branch], cwd=primary)
    registry.release(claim_id, expected=("CLEANING", "QUARANTINED", "READY"))
    return {
        "slot": slot,
        "branch": branch,
        "worktree": str(worktree),
        "target": target,
        "target_sha": head_sha(primary, target),
    }


def command_integration_complete(
    *, cwd: Path, selector: str | None, claim: str | None, target: str | None
) -> int:
    repo_root = repository_root(cwd)
    primary = require_primary_checkout(repo_root)
    target = resolve_integration_target(primary, target)
    registry = atomic_registry(primary)
    claim_id = resolve_lane_claim(registry, selector=selector, claim=claim)
    result = complete_integration(
        primary=primary, registry=registry, claim_id=claim_id, target=target
    )
    print(
        json.dumps(
            {
                "status": "EMPTY",
                "state": "EMPTY",
                "mode": "lane",
                "backend": "atomic",
                "guarantees": "atomic",
                "session": str(result["slot"]),
                **result,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def command_advisory_task_land(
    *,
    primary: Path,
    selector: str | None,
    claim: str | None,
    target: str | None,
    verify: str | None,
    maintenance_record: Path | None = None,
) -> int:
    """Merge a derived-ready advisory task, prove ancestry, and free its session."""
    if claim:
        raise WorkflowError(
            "task-land --claim requires mode: lane; select an advisory task by "
            "task, branch, or session name"
        )
    target = resolve_integration_target(primary, target)
    record = resolve_advisory_session(primary, cwd=primary, selector=selector)
    worktree = Path(str(record["worktree"]))
    contract = central_board(primary)
    if contract is not None:
        contract.storage.canonical_root(worktree)
    session = str(record["session"])
    task = str(record["task"] or record["branch"])
    branch = str(record["branch"])
    if current_branch(primary) != target:
        raise WorkflowError(
            f"primary checkout must have target branch {target!r} checked out"
        )
    if run_git(["diff", "--cached", "--name-only"], cwd=primary).stdout.strip():
        raise WorkflowError(
            "primary checkout has staged changes; preserve them and land only after the index is clear"
        )
    if run_git(["status", "--porcelain"], cwd=worktree).stdout.strip():
        raise WorkflowError("task worktree is dirty; task-land requires committed work")
    if current_branch(worktree) != branch:
        raise WorkflowError(
            f"session {session!r} no longer has task branch {branch!r} checked out"
        )
    already_landed = run_git(
        ["merge-base", "--is-ancestor", branch, target],
        cwd=primary,
        check=False,
    ).returncode == 0
    needs_merged_check = False
    if not already_landed:
        if not verify or not verify.strip():
            raise WorkflowError(
                "advisory task-land requires --verify with an executable check command "
                "before integrating an unmerged branch"
            )
        target_sha = head_sha(primary, target)
        source_sha = head_sha(worktree)
        # An already-synchronized candidate may retain merges and original
        # commits cited as evidence. Rebasing it again would flatten that graph.
        synchronized = run_git(
            ["merge-base", "--is-ancestor", target_sha, source_sha],
            cwd=worktree,
            check=False,
        ).returncode == 0
        if not synchronized:
            rebased = run_git(
                ["-c", "rebase.autoStash=false", "rebase", target_sha],
                cwd=worktree,
                check=False,
            )
            if rebased.returncode != 0:
                detail = rebased.stderr.strip() or rebased.stdout.strip() or "unknown Git error"
                raise WorkflowError(
                    f"rebase of {branch!r} onto {target!r} conflicted and was NOT "
                    f"reverted: {detail}. Resolve or abort the rebase in {worktree}; "
                    f"the task branch and session {session!r} remain intact"
                )
            source_sha = head_sha(worktree)
        checked = subprocess.run(verify, cwd=worktree, shell=True, check=False)
        if checked.returncode != 0:
            raise WorkflowError(
                f"task-land pre-merge --verify failed with exit {checked.returncode}: {verify}; "
                "no merge was attempted; the task branch and session remain intact"
            )
        if (
            current_branch(worktree) != branch
            or head_sha(worktree) != source_sha
            or head_sha(primary, branch) != source_sha
            or run_git(["status", "--porcelain"], cwd=worktree).stdout.strip()
        ):
            raise WorkflowError(
                "task changed during --verify; no merge was attempted; inspect and reverify the candidate"
            )
        if current_branch(primary) != target or head_sha(primary, target) != target_sha:
            raise WorkflowError(
                "integration target moved during --verify; no merge was attempted; rebase and reverify"
            )
        if run_git(["diff", "--cached", "--name-only"], cwd=primary).stdout.strip():
            raise WorkflowError(
                "primary checkout acquired staged changes during --verify; no merge was attempted"
            )
        # Never auto-stash local work. Git itself refuses overlapping tracked or
        # untracked paths; merge the checked commit rather than a movable ref.
        merged = merge_with_board_guard(primary, source_sha,
                                       maintenance_record=maintenance_record, verify=verify)
        if merged.returncode != 0:
            detail = merged.stderr.strip() or merged.stdout.strip() or "unknown Git error"
            merge_in_progress = run_git(
                ["rev-parse", "-q", "--verify", "MERGE_HEAD"],
                cwd=primary,
                check=False,
            ).returncode == 0
            if merge_in_progress:
                raise WorkflowError(
                    f"merge of {branch!r} into {target!r} conflicted and was NOT "
                    f"reverted: {detail}. Resolve or abort the merge; the task branch "
                    f"and session {session!r} remain intact"
                )
            raise WorkflowError(
                f"git merge refused before a merge started: {detail}; the task "
                "branch and session remain intact"
            )
        needs_merged_check = (
            run_git(
                ["diff", "--quiet", source_sha, target],
                cwd=primary,
                check=False,
            ).returncode
            != 0
        )
    if verify and verify.strip() and needs_merged_check:
        merged_sha = head_sha(primary)
        task_sha = head_sha(worktree)
        primary_status = run_git(["status", "--porcelain"], cwd=primary).stdout
        primary_diff = run_git(["diff", "--binary", "--no-ext-diff"], cwd=primary).stdout
        checked = subprocess.run(verify, cwd=primary, shell=True, check=False)
        if checked.returncode != 0:
            raise WorkflowError(
                f"task-land --verify failed with exit {checked.returncode}: {verify}; "
                "the merge was NOT reverted and the session remains claimed"
            )
        if (
            current_branch(primary) != target
            or head_sha(primary) != merged_sha
            or current_branch(worktree) != branch
            or head_sha(worktree) != task_sha
            or head_sha(primary, branch) != task_sha
            or run_git(["status", "--porcelain"], cwd=worktree).stdout.strip()
            or run_git(["diff", "--cached", "--name-only"], cwd=primary).stdout.strip()
            or run_git(["status", "--porcelain"], cwd=primary).stdout != primary_status
            or run_git(["diff", "--binary", "--no-ext-diff"], cwd=primary).stdout != primary_diff
        ):
            raise WorkflowError(
                "repository changed during required merged-target --verify; cleanup refused; "
                "the merge was NOT reverted and the session remains claimed"
            )
    if run_git(
        ["merge-base", "--is-ancestor", branch, target],
        cwd=primary,
        check=False,
    ).returncode != 0:
        raise WorkflowError(
            f"branch {branch!r} is not an ancestor of {target!r}; cleanup refused"
        )
    park_slot(cwd=primary, slot=session, base=target)
    # Ancestry to target is proven above; an older upstream backup must not
    # become Git's deletion target. Preserve the remote branch itself.
    if run_git(
        ["for-each-ref", "--format=%(upstream)", f"refs/heads/{branch}"],
        cwd=primary,
    ).stdout.strip():
        run_git(["branch", "--unset-upstream", branch], cwd=primary)
    run_git(["branch", "-d", branch], cwd=primary)
    print(
        json.dumps(
            {
                "status": "EMPTY",
                "state": "EMPTY",
                "mode": "slot",
                "backend": "advisory",
                "guarantees": "advisory",
                "integration_disposition": "LANDED",
                "task": task,
                "session": session,
                "slot": session,
                "branch": branch,
                "worktree": str(worktree),
                "target": target,
                "target_sha": head_sha(primary, target),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def command_task_land(
    *,
    cwd: Path,
    selector: str | None,
    claim: str | None,
    target: str | None,
    verify: str | None,
    maintenance_record: Path | None = None,
) -> int:
    """Collapse integration-start, the merge, and integration-complete.

    Only where there is no separate reviewer. The gap between `start` and
    `complete` is the reviewer's bail-out window -- it is where
    `integration-return` hands a lane back unmerged -- so collapsing it is safe
    exactly when nobody is standing in it. That is `integration_mode: self`;
    `approval` and `hybrid` both require independent admission and
    keep the two-step form. A risk flag outranks the mode everywhere, so a
    flagged lane is refused even under `self`.

    On conflict this stops with the lane INTEGRATING, the lock still held, the
    branch intact and the conflict left in the tree. Nothing is reverted and no
    slot is parked, so the operator resolves, commits, and finishes with
    `integration-complete <sel>`. Never pushes.
    """
    # cmd.exe runs only the first line, and sh reports only the last line's exit.
    if verify and re.search(r"[\r\n]", verify.rstrip()):
        raise WorkflowError(
            "task-land --verify must be one line; join several checks with &&"
        )
    repo_root = repository_root(cwd)
    primary = require_primary_checkout(repo_root)
    if task_backend(primary) == "advisory":
        return command_advisory_task_land(
            primary=primary,
            selector=selector,
            claim=claim,
            target=target,
            verify=verify,
            maintenance_record=maintenance_record,
        )
    if maintenance_record is not None:
        raise WorkflowError("Bounded maintenance landing currently requires the advisory backend")
    target = resolve_integration_target(primary, target)
    registry = atomic_registry(primary)
    claim_id = resolve_lane_claim(registry, selector=selector, claim=claim)
    _, payload = registry.find(claim_id)
    flags = [str(flag) for flag in (payload.get("risk_flags") or [])]
    if flags:
        raise WorkflowError(
            f"task lane carries risk flags ({', '.join(flags)}); flagged work "
            "waits for the owner in every mode, so land it through "
            "integration-start and integration-complete once approved"
        )
    mode = read_integration_mode(primary)
    if mode != "self":
        raise WorkflowError(
            f"integration_mode is {mode!r}; task-land removes the window where a "
            "reviewer can integration-return an admitted lane, so it is available "
            "only where there is no separate reviewer (integration_mode: self)"
        )
    branch = str(payload["branch"])
    worktree = Path(str(payload["worktree"]))
    if verify and verify.strip():
        source_sha = head_sha(primary, branch)
        target_sha = head_sha(primary, target)
        checked = subprocess.run(verify, cwd=worktree, shell=True, check=False)
        if checked.returncode != 0:
            raise WorkflowError(
                f"task-land pre-merge --verify failed with exit {checked.returncode}: "
                f"{verify}; no merge was attempted and the lane remains READY"
            )
        if (
            current_branch(worktree) != branch
            or head_sha(worktree) != source_sha
            or head_sha(primary, branch) != source_sha
            or run_git(["status", "--porcelain"], cwd=worktree).stdout.strip()
        ):
            raise WorkflowError(
                "task changed during --verify; no merge was attempted; inspect and "
                "reverify the candidate"
            )
        if current_branch(primary) != target or head_sha(primary, target) != target_sha:
            raise WorkflowError(
                "integration target moved during --verify; no merge was attempted; "
                "resynchronize and reverify"
            )
    start_integration(
        primary=primary, registry=registry, claim_id=claim_id, target=target
    )
    # landing-merge.md prescribes a bare `--no-ff`; --no-edit only keeps git
    # from opening an editor when a tty happens to be attached.
    merged = merge_with_board_guard(primary, branch)
    if merged.returncode != 0:
        detail = merged.stderr.strip() or merged.stdout.strip() or "unknown Git error"
        merge_in_progress = run_git(
            ["rev-parse", "-q", "--verify", "MERGE_HEAD"],
            cwd=primary,
            check=False,
        ).returncode == 0
        if not merge_in_progress:
            reason = f"git merge refused before a merge started: {detail}"
            return_integration(
                registry=registry,
                claim_id=claim_id,
                decision="BLOCKED",
                reason=reason,
            )
            print(
                f"{reason}\n"
                f"The lane returned to READY and the integration lock was released; "
                f"its branch and slot are untouched. Resolve the primary-checkout "
                f"condition, then run task-land again.",
                file=sys.stderr,
            )
            return 2
        print(
            f"merge of {branch!r} into {target!r} conflicted and was NOT reverted:\n"
            f"{detail}\n"
            f"The lane stays INTEGRATING and still holds the integration lock; its "
            f"branch and slot are untouched.\n"
            f"Resolve the conflict in {primary}, commit the merge, then finish with:\n"
            f"  worktree-session.py integration-complete {payload['task']}\n"
            f"To hand it back unmerged instead, abort the merge and run "
            f"integration-return {payload['task']} --decision BLOCKED "
            f"--reason '<why it was returned>'.",
            file=sys.stderr,
        )
        return 2
    needs_merged_check = (
        run_git(
            ["diff", "--quiet", branch, target],
            cwd=primary,
            check=False,
        ).returncode
        != 0
    )
    if verify and verify.strip() and needs_merged_check:
        checked = subprocess.run(verify, cwd=primary, shell=True, check=False)
        if checked.returncode != 0:
            reason = f"task-land --verify failed with exit {checked.returncode}: {verify}"
            hold_integration(
                primary=primary,
                registry=registry,
                claim_id=claim_id,
                target=target,
                reason=reason,
            )
            print(
                f"{reason}\n"
                f"The merge is on {target!r} and was NOT reverted. The lane is "
                f"QUARANTINED and the repository is under INTEGRATION_HOLD, which "
                f"blocks later allocation and integration.\n"
                f"Repair the target, then clear the hold with:\n"
                f"  worktree-session.py integration-recover --acknowledge '<what you fixed>'",
                file=sys.stderr,
            )
            return 2
    result = complete_integration(
        primary=primary, registry=registry, claim_id=claim_id, target=target
    )
    print(
        json.dumps(
            {
                "status": "EMPTY",
                "state": "EMPTY",
                "mode": "lane",
                "backend": "atomic",
                "guarantees": "atomic",
                "session": str(result["slot"]),
                **result,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def command_integration_recover(*, cwd: Path, acknowledgement: str) -> int:
    repo_root = repository_root(cwd)
    primary = require_primary_checkout(repo_root)
    if not acknowledgement.strip():
        raise WorkflowError("integration-recover requires --acknowledge with the recovery performed")
    registry = atomic_registry(primary)
    registry.clear_hold()
    print(json.dumps({"status": "HOLD_CLEARED", "acknowledgement": acknowledgement}, indent=2))
    return 0


def command_slot_recover(
    *,
    cwd: Path,
    selector: str | None,
    claim: str | None,
    action: str,
    lock_kind: str | None,
    target: str,
    reason: str,
    session_command: Sequence[str],
) -> int:
    repo_root = repository_root(cwd)
    primary = require_primary_checkout(repo_root)
    registry = atomic_registry(primary)
    # `--action unlock --lock allocation|scope` names no lane at all, so the
    # lane is resolved only when one was actually given; the per-action checks
    # below stay the authority on which actions require one.
    claim_id = (
        resolve_lane_claim(registry, selector=selector, claim=claim)
        if (selector or claim)
        else None
    )
    if action == "unlock":
        if not lock_kind:
            raise WorkflowError("task-recover --action unlock requires --lock")
        lock = registry.clear_stale_lock(lock_kind, claim_id)
        print(json.dumps({"status": "LOCK_CLEARED", "lock": str(lock), "reason": reason}, indent=2))
        return 0
    if not claim_id:
        raise WorkflowError(
            f"task-recover --action {action} requires a task selector or --claim"
        )
    _, payload = registry.find(claim_id)
    worktree = Path(str(payload["worktree"]))
    if action == "quarantine":
        result = registry.transition(
            claim_id,
            expected=("CLAIMED", "OCCUPIED", "READY", "INTEGRATING"),
            new_state="QUARANTINED",
            updates={"quarantine_reason": reason},
        )
        registry.release_integration(claim_id)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    if action == "release":
        if payload["state"] == "INTEGRATING":
            raise WorkflowError("release the integration claim before slot recovery")
        if payload["state"] not in {"READY", "CLEANING", "QUARANTINED"}:
            raise WorkflowError(
                f"task lane is {payload['state']}; recovery release is unsafe"
            )
        if payload["state"] != "CLEANING":
            registry.transition(
                claim_id,
                expected=(str(payload["state"]),),
                new_state="CLEANING",
                updates={"recovery_reason": reason},
            )
        result = cleanup_integrated_claim(
            primary=primary,
            registry=registry,
            claim_id=claim_id,
            target=target,
        )
        # A landing whose cleanup failed still holds the integration lock, and
        # nothing can release it once the lane is gone. Another lane's lock stays.
        held = registry.snapshot()["integration_claim"]
        if held and held.get("claim_id") == claim_id:
            registry.release_integration(claim_id)
        print(json.dumps({"status": "EMPTY", **result}, indent=2, sort_keys=True))
        return 0
    if not session_command:
        raise WorkflowError("task-recover --action reopen requires a fresh session command after --")
    if payload["state"] not in {"READY", "QUARANTINED"}:
        raise WorkflowError(
            f"task lane is {payload['state']}; reopen requires READY or QUARANTINED"
        )
    if run_git(["status", "--porcelain"], cwd=worktree).stdout.strip():
        raise WorkflowError("task worktree is dirty; inspect it before reopening")
    reopened = registry.reopen(
        claim_id,
        expected=("READY", "QUARANTINED"),
        reason=reason,
    )
    new_token = str(reopened["claim_id"])
    print(json.dumps(reopened, indent=2, sort_keys=True), flush=True)
    child_env = os.environ.copy()
    child_env[ATOMIC_CLAIM_ENV] = new_token
    child_env["GIT_TASK_SLOT"] = str(reopened["slot"])
    child_env["GIT_TASK_ID"] = str(reopened["task"])
    return subprocess.run(
        list(session_command),
        cwd=worktree,
        env=child_env,
        check=False,
    ).returncode


def command_task_recover(
    *,
    cwd: Path,
    selector: str | None,
    claim: str | None,
    action: str,
    lock_kind: str | None,
    target: str,
    reason: str,
    session_command: Sequence[str],
) -> int:
    """Dispatch exceptional task recovery to the configured backend."""
    repo_root = repository_root(cwd)
    primary = require_primary_checkout(repo_root)
    if task_backend(primary) == "atomic":
        return command_slot_recover(
            cwd=primary,
            selector=selector,
            claim=claim,
            action=action,
            lock_kind=lock_kind,
            target=target,
            reason=reason,
            session_command=session_command,
        )
    if action != "release":
        raise WorkflowError(
            f"task-recover --action {action} requires mode: lane; mode: slot "
            "has no atomic claim, quarantine, or lock state to recover"
        )
    if claim or lock_kind or session_command:
        raise WorkflowError(
            "advisory recovery release accepts only a task/session selector, "
            "--target, and --reason"
        )
    record = resolve_advisory_session(primary, cwd=primary, selector=selector)
    session = str(record["session"])
    branch = str(record["branch"])
    task = str(record["task"] or branch)
    worktree = Path(str(record["worktree"]))
    recovery_target = current_branch(primary) if target == "HEAD" else target
    park_slot(cwd=primary, slot=session, base=recovery_target)
    print(
        json.dumps(
            {
                "status": "EMPTY",
                "state": "EMPTY",
                "mode": "slot",
                "backend": "advisory",
                "guarantees": "advisory",
                "integration_disposition": "RECOVERY_RELEASED",
                "task": task,
                "session": session,
                "slot": session,
                "branch": branch,
                "worktree": str(worktree),
                "target": recovery_target,
                "reason": reason,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def command_sync(cwd: Path, *, dry_run: bool) -> int:
    """Reapply ``worktree_seed`` and ``worktree_link`` to an existing worktree.

    Both operations skip anything already in place, so this is the repair path
    for worktrees created before a list existed -- or before the launcher did.

    The lists are read from the PRIMARY checkout's ``.git-workflow.yml``, not
    this worktree's. Its branch is exactly the one that may predate the key --
    which is the case sync exists for -- and the primary is already the source
    of the files themselves.
    """
    repo_root = repository_root(cwd)
    if not is_linked_worktree(repo_root):
        print(
            "sync applies to a linked worktree; this is the primary checkout",
            file=sys.stderr,
        )
        return 2
    source_root = primary_worktree_root(repo_root)
    seeds = read_worktree_seed(source_root)
    links = read_worktree_link(source_root)
    if dry_run:
        for entry in (*seeds, *links):
            state = "present" if (repo_root / entry).exists() else "missing"
            print(f"{entry}: {state} (source {source_root / entry})")
        return 0
    applied = [
        *(f"seeded {seed}" for seed in seed_worktree(repo_root, repo_root, seeds)),
        *(f"linked {link}" for link in link_worktree(repo_root, repo_root, links)),
    ]
    for line in applied:
        print(line)
    if not applied:
        print("already in sync")
    return 0


def command_preflight(cwd: Path) -> int:
    """Report local workflow settings and the next checkout step without writes."""
    root = repository_root(cwd)
    primary = primary_worktree_root(root)
    linked = not same_worktree(root, primary)
    branch = branch_or_detached(root)
    mode = read_mode(root)
    policy = read_worktree_policy(root)
    registry = read_slot_registry(primary)
    integration = read_integration_mode(primary)
    slots = read_session_slots(primary)
    slot = next((name for name in slots if linked and same_worktree(
        root, canonical_worktree_path(primary, name)
    )), None)
    trunk = _known_trunk(primary)
    if not trunk:
        main_exists = run_git(["show-ref", "--verify", "--quiet", "refs/heads/main"],
                              cwd=primary, check=False).returncode == 0
        master_exists = run_git(["show-ref", "--verify", "--quiet", "refs/heads/master"],
                                cwd=primary, check=False).returncode == 0
        trunk = "master" if not main_exists and master_exists else "main"
    landing = read_top_level_scalar(root, "isolation_landing", preset_default(root, "isolation_landing"))
    backup = read_top_level_scalar(root, "auto_push", preset_default(root, "auto_push")).lower()
    if landing not in {"auto", "approval"} or backup not in {"true", "false"}:
        raise WorkflowError(".git-workflow.yml requires isolation_landing: auto or approval and auto_push: true or false")
    status = run_git(["--no-optional-locks", "status", "--short"], cwd=root).stdout.rstrip()
    violation = worktree_contract_violation(root, policy)
    if linked and violation:
        next_step = violation
    elif branch == "(detached)":
        if slot and not status:
            next_step = f"Follow the {registry} session contract to claim {slot} before editing."
        else:
            next_step = "Stop and resolve the detached checkout before editing."
    elif violation:
        next_step = "Use an isolated worktree before editing."
        if read_primary_maintenance_paths(root):
            next_step += " For direct maintenance, verify each target with check --path."
    elif slot:
        next_step = "Verify the recorded task and branch before continuing in this session."
    elif status:
        next_step = "Inspect the listed changes and confirm ownership and overlap before editing."
    elif branch != trunk:
        next_step = "Confirm the branch purpose matches the task before editing."
    else:
        next_step = "Check repository instructions and known concurrency before proceeding on trunk."

    print(f"Repository: {root}")
    print(f"Checkout: {slot or ('linked' if linked else 'primary')} | branch={branch} | trunk={trunk}")
    print(f"Workflow: mode={mode} | worktree_policy={policy} | isolation_landing={landing} | auto_push={backup}")
    print(f"Sessions: slot_registry={registry} | integration_mode={integration} "
          f"| session_slots={', '.join(slots) or 'none'}")
    print(f"Working tree:\n{status}" if status else "Working tree: clean")
    print(f"Next: {next_step}")
    return 0


def command_check(cwd: Path, *, paths: Sequence[str] = (), staged: bool = False) -> int:
    repo_root = repository_root(cwd)
    policy = read_worktree_policy(repo_root)
    targets = [cwd / path for path in paths]
    if staged:
        targets.extend(repo_root / path for path in run_git(
            ["diff", "--cached", "--name-only", "--no-renames", "-z"], cwd=repo_root,
        ).stdout.split("\0") if path)
    violation = worktree_contract_violation(repo_root, policy, targets)
    if violation is not None:
        print(violation, file=sys.stderr)
        return 2
    return 0


def deny_payload(reason: str) -> str:
    """Serialize one deny decision in BOTH shapes the runtimes read.

    Claude Code takes it from the nested ``hookSpecificOutput`` block; Copilot
    CLI reads a top-level ``permissionDecision`` / ``permissionDecisionReason``
    pair. Emitting only one shape means the guard is advisory on the other
    runtime -- it prints a decision nobody reads and the write proceeds. The
    same ``reason`` fills both slots, so there is one message to maintain.
    """
    return json.dumps(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason,
            },
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    )


def path_candidates(tool_input: dict) -> list[str]:
    """Collect every documented or path-like argument, including rename ends.

    ``file_path`` / ``notebook_path`` / ``path`` cover Claude and Codex and are
    matched case-insensitively. Copilot's `create`, `edit` and
    `str_replace_editor` argument keys are NOT published, so also accept any
    other string value whose key reads like
    a path. It is deliberately narrow: content-carrying keys are excluded by
    name and multi-line values are excluded by shape, because a file body
    mistaken for a path is a wrong answer, not a missing one.
    """
    if not isinstance(tool_input, dict):
        return []
    lowered = {str(key).lower(): value for key, value in tool_input.items()}
    return [
        value
        for key, value in lowered.items()
        if isinstance(value, str)
        and value.strip()
        and "\n" not in value
        and key not in NON_PATH_KEYS
        and ("path" in key or "file" in key)
    ]


def write_targets(cwd: Path, tool_name: str, tool_input: dict) -> list[Path]:
    """Return every concrete path a native write payload can modify."""
    raw_targets: list[str] = list(path_candidates(tool_input))

    if str(tool_name).lower() in PATCH_TOOLS:
        patch_text = ""
        for key in ("patch", "input", "command"):
            raw = tool_input.get(key)
            if isinstance(raw, str) and raw:
                patch_text = raw
                break
        prefixes = (
            "*** Add File: ",
            "*** Update File: ",
            "*** Delete File: ",
            "*** Move to: ",
        )
        for line in patch_text.splitlines():
            for prefix in prefixes:
                if line.startswith(prefix):
                    raw_targets.append(line.removeprefix(prefix).strip())
                    break

    targets: list[Path] = []
    seen: set[Path] = set()
    for raw in raw_targets:
        # A candidate that will not resolve is skipped, never raised: an
        # unusable string must not abort the caller before its checkout-policy
        # check runs, which would turn a deny into a silent allow.
        try:
            candidate = Path(raw).expanduser()
            target = candidate if candidate.is_absolute() else cwd / candidate
        except Exception:
            continue
        if target not in seen:
            seen.add(target)
            targets.append(target)
    return targets


def write_probe(target: Path) -> Path:
    """Return an existing path from which Git can resolve a write target."""
    probe = target if target.is_dir() else target.parent
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    return probe


def may_hold_repository(folder: Path) -> bool:
    """Whether Git could find a repository from ``folder``, decided without starting Git.

    Git started in a junction or a linked folder finds the repository behind it, so the
    path is searched both as written and where it leads. In doubt, Git decides.
    """
    if os.environ.get("GIT_DIR"):
        return True
    try:
        return any(
            (parent / ".git").exists()
            for start in dict.fromkeys((folder, folder.resolve()))
            for parent in (start, *start.parents)
        )
    except OSError:
        return True


def guard_violation_reason(
    cwd: Path, repo_root: Path, targets: Sequence[Path], violation: str,
) -> str:
    """Explain linked write targets without allocating an already linked caller."""
    reason = f"{violation}. Native edits are blocked in this checkout."
    aliases = [
        (target, target.resolve()) for target in dict.fromkeys(targets)
        if Path(os.path.abspath(target)) != target.resolve()
    ]
    if not aliases:
        return reason
    context = " ".join(
        f"Write target '{target}' resolves to '{resolved}'."
        for target, resolved in aliases
    )
    try:
        caller_root = repository_root(cwd)
        existing_session = (
            is_linked_worktree(caller_root)
            and is_canonical_linked_worktree(caller_root)
            and primary_worktree_root(caller_root) == repo_root
        )
    except (WorkflowError, OSError):
        return f"{reason} {context}"
    if not existing_session:
        return f"{reason} {context}"
    remedies = []
    for _, resolved in aliases:
        if resolved.is_relative_to(repo_root):
            local = caller_root / resolved.relative_to(repo_root)
            if local.resolve().is_relative_to(caller_root):
                remedies.append(f"Use the branch-local implementation path '{local}'.")
    remedy = " ".join(remedies) or "Use a branch-local implementation path in the current worktree."
    return (
        "worktree_policy=always: the resolved write targets the integration-only primary checkout. "
        f"Native edits remain blocked. {context} {remedy}"
    )


def command_guard_hook(cwd: Path) -> int:
    atomic_mode = False
    try:
        data = json.load(sys.stdin)
        tool_name = str(data.get("tool_name") or "")
        if tool_name.lower() not in NATIVE_WRITE_TOOLS:
            return 0
        tool_input = data.get("tool_input") or {}
        target_paths = write_targets(cwd, tool_name, tool_input)
        probed_targets = (
            [(write_probe(target), target) for target in target_paths]
            if target_paths
            else [(cwd, None)]
        )
        repositories: dict[Path, list[Path]] = {}
        for probe, target in probed_targets:
            # Keep lexical ancestors as well as the resolved destination: a
            # symlink under a guarded repository must not hide that origin.
            for ancestor in (probe, *probe.parents):
                if not may_hold_repository(ancestor):
                    continue
                try:
                    repo_root = repository_root(ancestor)
                except (WorkflowError, OSError):
                    continue
                repositories.setdefault(repo_root, [])
                if target is not None:
                    repositories[repo_root].append(target)
                if target is None or (
                    ancestor.resolve() == ancestor and target.is_relative_to(repo_root)
                ):
                    break
        if not repositories:
            return 0

        # Cross-repository writes fail closed if any repository check errors;
        # one unprotected target may never mask a later atomic target.
        atomic_mode = len(repositories) > 1
        for repo_root, repo_targets in repositories.items():
            try:
                scopes = read_primary_maintenance_paths(repo_root)
            except Exception as exc:
                print(deny_payload(f"invalid primary maintenance configuration: {exc}"))
                return 0
            atomic_mode = atomic_mode or bool(scopes)
            policy = read_worktree_policy(repo_root)
            violation = worktree_contract_violation(repo_root, policy, repo_targets)
            if violation is not None:
                print(
                    deny_payload(
                        guard_violation_reason(cwd, repo_root, repo_targets, violation)
                    )
                )
                return 0
            if policy == "always" and primary_maintenance_permitted(repo_root, repo_targets):
                continue
            repo_is_atomic = (
                read_slot_registry(primary_worktree_root(repo_root)) == "atomic"
            )
            atomic_mode = atomic_mode or repo_is_atomic
            if not repo_is_atomic:
                continue

            registry = atomic_registry(repo_root)
            matching = [
                claim
                for claim in registry.snapshot()["slots"]
                if Path(str(claim.get("worktree", ""))).resolve() == repo_root
            ]
            if len(matching) != 1:
                print(
                    deny_payload(
                        "atomic task lanes require exactly one claim for this worktree"
                    )
                )
                return 0
            claim = matching[0]
            token = os.environ.get(ATOMIC_CLAIM_ENV, "")
            if not token or token != claim.get("claim_id"):
                print(
                    deny_payload(
                        "this session does not own the atomic task-lane claim; start a fresh task session"
                    )
                )
                return 0
            if claim.get("state") != "OCCUPIED":
                print(
                    deny_payload(
                        f"task lane is {claim.get('state')}; writes require OCCUPIED after task-scope"
                    )
                )
                return 0
            if not repo_targets:
                print(deny_payload("atomic task lanes require a concrete write path"))
                return 0
            for target_path in repo_targets:
                try:
                    relative = target_path.resolve().relative_to(repo_root).as_posix()
                except ValueError:
                    print(
                        deny_payload("write target is outside the claimed task worktree")
                    )
                    return 0
                if not path_is_scoped(relative, claim.get("expected_paths", [])):
                    print(
                        deny_payload(
                            f"write target {relative!r} is outside the declared task scope"
                        )
                    )
                    return 0
    except Exception as exc:
        if atomic_mode:
            print(
                deny_payload(
                    f"atomic task-lane write guard could not validate ownership: {exc}"
                )
            )
        return 0  # outside atomic mode, hook failures do not block unrelated tools
    return 0


def dash_c_directory(invocation: str, cwd: Path) -> Path | None:
    """Resolve the directory an explicit ``git -C`` chain selects, if any.

    Git applies repeated ``-C`` cumulatively: each relative path resolves
    against the one before it, and an absolute path resets the chain. Folding
    them in order is therefore the only correct reading -- taking the last one
    alone mis-resolves ``git -C ../other -C sub``.

    Returns ``None`` when the invocation carries no ``-C``, which means it runs
    in the session's own cwd.
    """
    target: Path | None = None
    for match in TOPOLOGY_DASH_C_RE.finditer(invocation):
        raw = match.group(1).strip("\"'")
        candidate = Path(raw).expanduser()
        base = cwd if target is None else target
        target = candidate if candidate.is_absolute() else base / candidate
    return target


def holds_integration_claim(primary: Path, token: str) -> bool:
    """Whether ``token`` is the live integration claim on this repository.

    The integration claim is the repository's single sanctioned authority for
    topology changes, so the holder is exempt from a guard whose entire purpose
    is keeping implementation sessions away from those commands. The claim
    records the lane's own claim id, so any session carrying that token counts
    as the holder -- the token is the authority, not the process.
    """
    if not token:
        return False
    try:
        claim = atomic_registry(primary).snapshot().get("integration_claim")
    except Exception:
        return False
    if not isinstance(claim, dict):
        return False
    return secrets.compare_digest(str(claim.get("claim_id", "")), token)


def branch_pinning_denial(repo_root: Path, primary: Path) -> str:
    """Explain why a persistent session worktree will not change branches.

    Names the pinned branch when it can. A session sitting on a detached HEAD
    is parked capacity rather than a live task, so the message says so instead
    of inventing a task -- the reader's next move differs completely between
    "your task is still open" and "this session is free, allocate it".
    """
    branch = ""
    try:
        result = run_git(
            ["symbolic-ref", "--quiet", "--short", "HEAD"], cwd=repo_root, check=False
        )
        if result.returncode == 0:
            branch = result.stdout.strip()
    except Exception:
        branch = ""
    if branch:
        held = f"is pinned to {branch!r} for the life of that task"
        finish = (
            f"Finish it: commit here, then land it from the primary checkout "
            f"({primary}) with `task-land`, which merges, proves ancestry and "
            f"parks this session back to a detached HEAD. Only then is it free."
        )
    else:
        held = "is parked on a detached HEAD and holds no task"
        finish = (
            "On a modifying request, claim this session with `task-start "
            "--session <name> --base <trunk> --no-launch`; it creates the branch here."
        )
    return (
        f"worktree_policy=always: this session worktree {held}, so it may not "
        "switch branches, create or delete them, or restructure the worktree "
        f"set. {finish} To work something else in parallel, take a different "
        "session; to discard file changes use `git restore`, which is not a "
        "topology command. To act on a DIFFERENT repository from here, name it "
        "explicitly with `git -C <path>`."
    )

def command_topology_guard_hook(cwd: Path) -> int:
    """Deny task-session commands that can change Git/worktree topology.

    The session's cwd decides which repository is *guarded*; the command decides
    which repository is *targeted*, and those are not the same question. A
    session launched inside one repository's task lane was previously denied
    every topology command on the machine, including commands aimed at an
    unrelated repository -- which stranded a git-integrator dispatched with a
    foreign cwd, unable to land a lane it had already admitted (observed
    2026-08-20).

    So an explicit ``git -C <path>`` that resolves to a DIFFERENT repository's
    primary is allowed, and everything else stays denied. Within the guarded
    repository ``-C`` is still ignored, which is what keeps it from being an
    evasion route, and an unresolvable ``-C`` fails closed. A command carrying
    no ``-C`` runs in the lane, so it is guarded; ``cd elsewhere && git merge``
    is denied for the same reason the module docstring already concedes -- this
    hook does not parse arbitrary shell.

    The gate is ``worktree_policy: always`` plus a linked checkout, NOT the
    registry mode. Both rungs that set ``always`` promise the same thing about a
    persistent session -- it holds ONE branch for the life of its task -- and
    under ``advisory`` that promise is the only thing standing behind occupancy,
    which :func:`advisory_session_records` derives from the checked-out branch
    rather than from a registry claim. A session free to ``git switch`` is a
    session that can walk out of its own state machine silently: no token to
    revoke, no claim to quarantine, and a worktree that now reads EMPTY while
    the task is still live.

    The two modes differ only in HOW MUCH is denied. Atomic keeps the full set,
    because a lane there is scope-bound and freezes at a ``ready_sha``, so
    history and remote verbs belong to the integration owner. Advisory denies
    the branch-pinning subset alone: it never claimed those guarantees, and
    charging for them would be ceremony with no lease behind it.
    """
    try:
        data = json.load(sys.stdin)
        command = (data.get("tool_input") or {}).get("command")
        if not isinstance(command, str) or not TOPOLOGY_GIT_RE.search(command):
            return 0
        repo_root = repository_root(cwd)
        primary = primary_worktree_root(repo_root)
        if repo_root == primary or read_worktree_policy(primary) != "always":
            return 0
        atomic = read_slot_registry(primary) == "atomic"
        pattern = TOPOLOGY_GIT_RE if atomic else BRANCH_PINNING_GIT_RE
        if not pattern.search(command):
            return 0
        # Every topology invocation in the command must clear the guard: one
        # foreign-targeted call does not license the same command's second,
        # unqualified call against this lane.
        guarded_targets = 0
        for match in pattern.finditer(command):
            directory = dash_c_directory(match.group(0), cwd)
            if directory is None:
                guarded_targets += 1
                continue
            try:
                target_primary = primary_worktree_root(repository_root(directory))
            except Exception:
                guarded_targets += 1  # unresolvable target: fail closed
                continue
            if target_primary != primary:
                continue
            guarded_targets += 1
        if not guarded_targets:
            return 0
        if atomic and holds_integration_claim(
            primary, os.environ.get(ATOMIC_CLAIM_ENV, "")
        ):
            return 0
        if not atomic:
            print(deny_payload(branch_pinning_denial(repo_root, primary)))
            return 0
        print(
            deny_payload(
                "implementation task sessions may commit but may not change branches, "
                "worktrees, history topology, tags, or remotes. This session's cwd is a "
                f"task lane in {primary.name} ({repo_root}), and this command targets "
                "that repository. Use an explicitly authorized independent reviewer or "
                "human integration owner selected under the host's routing policy, "
                "with the integration session cwd set to "
                f"the target repository's primary checkout ({primary}), which is where "
                "the integration commands belong; a session holding that repository's "
                "integration claim is also exempt. To act on a DIFFERENT repository "
                "from here, name it explicitly with `git -C <path>`."
            )
        )
    except Exception:
        return 0
    return 0


def changed_paths(repo_root: Path) -> list[str]:
    """Every repository-relative path ``git status`` reports as changed.

    ``-z`` because a path with a space or a quote is not hypothetical in a
    scientific repository, and the default porcelain format quotes those
    while ``-z`` does not. A rename or copy record carries its source in the
    following field, so both ends are reported: moving a file OUT of scope
    and moving one IN are each a scope event.
    """
    raw = run_git(["status", "--porcelain", "-z"], cwd=repo_root).stdout
    fields = raw.split("\0")
    found: list[str] = []
    index = 0
    while index < len(fields):
        entry = fields[index]
        index += 1
        if len(entry) < 4:
            continue
        status, path = entry[:2], entry[3:]
        found.append(path)
        if "R" in status or "C" in status:
            if index < len(fields) and fields[index]:
                found.append(fields[index])
                index += 1
    paths: list[str] = []
    for candidate in found:
        if not candidate:
            continue
        try:
            paths.append(validate_relative_path(candidate))
        except Exception:
            continue
    return paths


def committed_paths(repo_root: Path, base_sha: str) -> list[str]:
    """Every path this lane's own commits touched, since the claim's base.

    :func:`changed_paths` reads the working TREE, so committing an out-of-scope
    change clears the condition it tests, and the violation then travels into
    ``ready_sha`` unreported. A lane is EXPECTED to commit -- that is precisely
    what ``task-done`` freezes -- so its commits are as much of its footprint
    as its dirty files. Measured 2026-08-21: a lane reached ``READY`` carrying
    two committed out-of-scope files that never tripped the backstop, because
    each was committed before the next shell command ran.

    ``--no-renames`` on purpose. A rename then reports as a delete AND an add,
    so both ends are seen -- the same property :func:`changed_paths` gets from
    following the ``R``/``C`` source field, and for the same reason: moving a
    file OUT of scope and moving one IN are each a scope event.

    Failure is silent and empty. A detector must never break the session it
    watches, and a lane whose base has been garbage-collected should still get
    the working-tree half rather than nothing at all.
    """
    if not base_sha:
        return []
    try:
        raw = run_git(
            ["diff", "--name-only", "-z", "--no-renames", f"{base_sha}..HEAD"],
            cwd=repo_root,
        ).stdout
    except Exception:
        return []
    paths: list[str] = []
    for candidate in raw.split("\0"):
        if not candidate:
            continue
        try:
            paths.append(validate_relative_path(candidate))
        except Exception:
            continue
    return paths


def out_of_scope_ledger(repo_root: Path) -> Path:
    """Where a lane remembers which violations it has already reported.

    The worktree's private Git directory, so the ledger is per-lane, survives
    the session that wrote it, and -- being outside the working tree -- never
    shows up in the very ``git status`` this check reads.
    """
    git_dir = run_git(
        ["rev-parse", "--absolute-git-dir"], cwd=repo_root
    ).stdout.strip()
    return Path(git_dir) / "task-lane-out-of-scope.json"


def record_out_of_scope(repo_root: Path, offenders: Sequence[str]) -> list[str]:
    """Return the offenders not yet reported, and remember them.

    An out-of-scope change stays in the tree until somebody resolves it, so
    re-reporting it after every later shell command would bury the next real
    finding under the same one.
    """
    ledger = out_of_scope_ledger(repo_root)
    seen: set[str] = set()
    try:
        stored = json.loads(ledger.read_text(encoding="utf-8"))
        seen = {str(path) for path in stored.get("paths", [])}
    except Exception:
        seen = set()
    fresh = [path for path in offenders if path not in seen]
    if fresh:
        try:
            write_json_atomic(ledger, {"paths": sorted(seen.union(fresh))})
        except Exception:
            pass
    return fresh


def command_scope_backstop_hook(cwd: Path) -> int:
    """Report tree changes any tool made outside the declared scope.

    Registered on PostToolUse for every shell tool the runtime exposes. It
    judges the WORKTREE, never the command text, so it needs no per-shell
    knowledge -- the same reason `worktree-enforcement.md` warns that naming
    only ``Bash`` leaves a second shell tool as a standing bypass.

    The PreToolUse write guard sees only native write tools. A shell command
    can modify anything, and this module deliberately does not parse arbitrary
    shell: a deny-list catching ``sed -i`` and ``tee`` but not
    ``python script.py`` would read as protection while leaving the common case
    open. So this is a DETECTOR rather than a preventer -- it compares the
    worktree against ``expected_paths`` after the fact, which costs one
    ``git status`` (~70ms) and is independent of how the write happened.
    ``.gitignore`` already excludes build and cache noise, so there is no
    second allow-list to keep in step.

    It never reverts. ``expected_paths`` is declared once and cannot be
    widened, so an out-of-scope write is usually legitimate work against a
    scope drawn too narrow; reverting would destroy real work in the common
    case to catch the rare one. Naming the paths and stopping leaves that call
    where it belongs.

    Ownership is deliberately NOT required here. A session holding no claim
    cannot write through the native tools at all, which makes its shell writes
    exactly the ones worth catching.
    """
    try:
        data = json.load(sys.stdin)
        if str(data.get("tool_name") or "").lower() in NATIVE_WRITE_TOOLS:
            # Already vetted before it ran; re-reading the tree would only add
            # a `git status` to every edit.
            return 0
        repo_root = repository_root(cwd)
        primary = primary_worktree_root(repo_root)
        if read_slot_registry(primary) != "atomic" or repo_root == primary:
            return 0
        registry = atomic_registry(primary)
        matching = [
            claim
            for claim in registry.snapshot()["slots"]
            if Path(str(claim.get("worktree", ""))).resolve() == repo_root
        ]
        if len(matching) != 1:
            return 0
        claim = matching[0]
        expected = [str(path) for path in claim.get("expected_paths", [])]
        # The tree AND this lane's own commits: committing an out-of-scope
        # change must not clear the finding. See ``committed_paths``.
        observed = set(changed_paths(repo_root))
        observed.update(committed_paths(repo_root, str(claim.get("base_sha") or "")))
        offenders = sorted(
            path for path in observed if not path_is_scoped(path, expected)
        )
        if not offenders:
            return 0
        fresh = record_out_of_scope(repo_root, offenders)
        if not fresh:
            return 0
        declared = ", ".join(expected) if expected else (
            f"nothing yet -- the lane is {claim.get('state')}, so task-scope has "
            "not run"
        )
        listed = "\n".join(f"  {path}" for path in fresh)
        print(
            "task-lane scope violation: a shell command changed files outside "
            f"the declared scope of task {claim.get('task')!r}.\n"
            f"{listed}\n"
            f"Declared scope: {declared}\n"
            "Nothing was reverted. Either restore these paths, or stop and tell "
            "the owner the scope was drawn too narrow -- it cannot be widened "
            "on a live claim.",
            file=sys.stderr,
        )
        return 2
    except Exception:
        # A detector must never break the session it is watching.
        return 0


SELECTOR_HELP = (
    "task name, branch, or claim_... token naming the task; "
    "equivalent to --claim, which stays available for scripted callers"
)

TARGET_HELP = (
    "branch being integrated into (default: whatever the primary checkout "
    "has checked out, which integration-start requires anyway)"
)


def add_selector_argument(parser: argparse.ArgumentParser) -> None:
    """Attach the optional task selector positional.

    Optional rather than required so every existing ``--claim`` invocation
    keeps parsing unchanged; :func:`resolve_lane_claim` is what refuses the
    neither-given and both-given cases, with a message naming both forms.
    """
    parser.add_argument("selector", nargs="?", default=None, help=SELECTOR_HELP)


def build_parser() -> argparse.ArgumentParser:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cwd",
        type=Path,
        default=Path.cwd(),
        help="repository location to inspect (default: current directory)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("preflight", help="report local workflow settings, checkout state and next step")
    session_check = subparsers.add_parser("session-check", help="inspect current advisory session identity without writes")
    session_check.add_argument("--warn-only", action="store_true")
    session_check.add_argument("--json", dest="json_output", action="store_true")
    adopt = subparsers.add_parser("task-adopt", help="preview or register an existing advisory session branch")
    adopt.add_argument("--confirm", action="store_true")

    check = subparsers.add_parser(
        "check",
        help=(
            "fail in an always-isolated primary checkout or a noncanonical "
            "linked checkout"
        ),
    )
    check.add_argument("--path", action="append", default=[], help="concrete maintenance path; repeat for every write")
    check.add_argument("--staged", action="store_true", help="check all paths in the commit index, including both rename endpoints")
    subparsers.add_parser(
        "guard-hook",
        help=(
            "read a PreToolUse JSON envelope and deny native edits in "
            "disallowed checkouts"
        ),
    )
    subparsers.add_parser(
        "topology-guard-hook",
        help="deny topology-changing Git commands from atomic task sessions",
    )
    subparsers.add_parser(
        "scope-backstop-hook",
        help=(
            "read a PostToolUse JSON envelope and report shell writes made "
            "outside the declared task scope"
        ),
    )
    lane_banner = subparsers.add_parser(
        "lane-banner-hook",
        help="show current task identity and an optional worktree roster",
    )
    lane_banner.add_argument(
        "--current",
        action="store_true",
        dest="current_only",
        help="show only the current task or integration identity",
    )
    task_start = subparsers.add_parser(
        "task-start",
        help="allocate a configured session and launch a fresh task",
    )
    task_start.add_argument("--task", required=True)
    task_start.add_argument(
        "--type",
        choices=TASK_BRANCH_TYPES,
        default="chore",
        dest="branch_type",
    )
    task_start.add_argument(
        "--base",
        default=None,
        help=(
            "revision to branch from (default: the `trunk:` key, else "
            "origin/HEAD; never the primary's HEAD, which may be detached)"
        ),
    )
    task_start.add_argument(
        "--session",
        default=None,
        dest="session",
        help=(
            "allocate this configured session instead of the first available one"
        ),
    )
    task_start.add_argument(
        "--path",
        action="append",
        default=[],
        dest="paths",
        help=(
            "atomic mode only: expected write path, repeatable; declaring at "
            "least one scopes the task without a separate task-scope"
        ),
    )
    task_start.add_argument(
        "--resource",
        action="append",
        default=[],
        dest="resources",
        help="atomic mode only: shared runtime resource needed exclusively, repeatable",
    )
    task_start.add_argument(
        "--no-reseed",
        action="store_false",
        dest="reseed",
        help="advisory mode only: do not refresh stale or copy missing worktree_seed paths",
    )
    task_start.add_argument(
        "--no-launch",
        action="store_false",
        dest="launch",
        help=(
            "advisory mode only: claim the session and print its path without "
            "starting a child process; for a session that is already running "
            "and claiming capacity for itself"
        ),
    )
    task_start.add_argument("--dry-run", action="store_true")
    task_start.add_argument("session_command", nargs=argparse.REMAINDER)

    task_resume = subparsers.add_parser(
        "task-resume",
        help="launch a fresh child process into an active task/session",
    )
    add_selector_argument(task_resume)
    task_resume.add_argument("--claim")
    # No REMAINDER, for the reason given on task-recover: it would outrank the
    # optional selector. The session command arrives via split_session_command.

    task_scope = subparsers.add_parser(
        "task-scope",
        help="declare expected writes and move CLAIMED to OCCUPIED",
    )
    task_scope.add_argument("--claim")
    task_scope.add_argument("--path", action="append", required=True, dest="paths")
    task_scope.add_argument("--resource", action="append", default=[], dest="resources")

    task_done = subparsers.add_parser(
        "task-done",
        help="validate clean committed work and report the task ready",
    )
    task_done.add_argument("--claim")
    task_done.add_argument(
        "--risk",
        action="append",
        default=[],
        choices=(
            "release",
            "scientific",
            "numerical",
            "public-api",
            "migration",
            "destructive",
            "dependency",
            "configuration",
        ),
        dest="risk_flags",
    )
    task_done.add_argument("--validation", default="")

    task_status = subparsers.add_parser(
        "task-status",
        help="report active tasks and configured session capacity",
    )
    task_status.add_argument("--current", action="store_true", dest="current_only")

    integration_start = subparsers.add_parser(
        "integration-start",
        help="acquire exclusive integration ownership for a frozen READY branch",
    )
    add_selector_argument(integration_start)
    integration_start.add_argument("--claim")
    integration_start.add_argument("--target", help=TARGET_HELP)

    integration_return = subparsers.add_parser(
        "integration-return",
        help="return a pre-merge BLOCKED or NEEDS_HUMAN_REVIEW branch without merging",
    )
    add_selector_argument(integration_return)
    integration_return.add_argument("--claim")
    integration_return.add_argument(
        "--decision", choices=("BLOCKED", "NEEDS_HUMAN_REVIEW"), required=True
    )
    integration_return.add_argument("--reason", required=True)

    integration_complete = subparsers.add_parser(
        "integration-complete",
        help="verify ancestry, park the session, and delete the merged local branch",
    )
    add_selector_argument(integration_complete)
    integration_complete.add_argument("--claim")
    integration_complete.add_argument("--target", help=TARGET_HELP)

    integration_hold = subparsers.add_parser(
        "integration-hold",
        help="quarantine a post-merge failure and block further integrations",
    )
    add_selector_argument(integration_hold)
    integration_hold.add_argument("--claim")
    integration_hold.add_argument("--target", help=TARGET_HELP)
    integration_hold.add_argument("--reason", required=True)

    task_land = subparsers.add_parser(
        "task-land",
        help="integrate a ready task and return its session to idle",
    )
    add_selector_argument(task_land)
    task_land.add_argument("--claim")
    task_land.add_argument("--target", help=TARGET_HELP)
    task_land.add_argument("--maintenance-record", type=Path,
                           help="use the policy-enabled bounded maintenance exception with pinned evidence")
    guarded_merge = subparsers.add_parser("merge-guarded", help="merge a reviewed source with canonical board protection")
    guarded_merge.add_argument("source")
    task_land.add_argument(
        "--verify",
        default=None,
        help=(
            "advisory: required candidate check after rebase; atomic: optional "
            "candidate check; reruns in primary only when the merged tree differs"
        ),
    )

    integration_recover = subparsers.add_parser(
        "integration-recover",
        help="clear an integration hold after the recorded recovery is complete",
    )
    integration_recover.add_argument("--acknowledge", required=True)

    recover = subparsers.add_parser(
        "task-recover",
        help="perform an explicit exceptional task recovery",
    )
    add_selector_argument(recover)
    recover.add_argument("--claim")
    recover.add_argument(
        "--action",
        choices=("quarantine", "reopen", "release", "unlock"),
        required=True,
    )
    recover.add_argument(
        "--lock", choices=("allocation", "scope", "transition"), dest="lock_kind"
    )
    recover.add_argument("--target", default="HEAD")
    recover.add_argument("--reason", required=True)
    # No REMAINDER here, unlike the other session-launching commands: it sits
    # after an optional positional, and REMAINDER then swallows the rest of the
    # vector -- `task-recover <task> --action reopen` parsed `--action reopen`
    # as the session command and reported --action missing. The session command
    # arrives via split_session_command instead.
    sync = subparsers.add_parser(
        "sync",
        help="reapply worktree_seed and worktree_link to this linked worktree",
    )
    sync.add_argument("--dry-run", action="store_true")

    for name in ("create", "start"):
        child = subparsers.add_parser(name)
        child.add_argument("--task", required=True)
        child.add_argument(
            "--type",
            choices=ALLOWED_BRANCH_TYPES,
            default="chore",
            dest="branch_type",
        )
        child.add_argument("--base", default="HEAD")
        child.add_argument("--dry-run", action="store_true")
        child.add_argument(
            "--no-provision",
            action="store_false",
            dest="provision_env",
            help="skip the worktree_provision environment build",
        )
        if name == "start":
            child.add_argument(
                "session_command",
                nargs=argparse.REMAINDER,
                help="command to launch after --, for example: -- codex",
            )

    session_create = subparsers.add_parser(
        "session-create",
        help="create or locate persistent reusable session capacity",
    )
    session_create.add_argument("--session", dest="session")
    session_create.add_argument("--base", default="HEAD")
    session_create.add_argument("--dry-run", action="store_true")
    session_create.add_argument(
        "--no-provision",
        action="store_false",
        dest="provision_env",
        help="skip the worktree_provision environment build",
    )

    return parser


def split_session_command(argv: Sequence[str]) -> tuple[list[str], list[str]]:
    """Split ``argv`` at the first standalone ``--`` before argparse sees it.

    argparse cannot express "an optional positional, then everything after
    ``--``": ``nargs=REMAINDER`` competes with the optional positional and
    wins. Measured while adding the lane selector -- ``task-recover --claim
    <token> -- codex`` parsed ``codex`` as the SELECTOR and left the session
    command empty, silently breaking an invocation that had worked, and
    ``task-recover <task> --action reopen -- codex`` failed to parse at all.

    Splitting first removes the competition rather than tuning around it. The
    parsers keep their ``REMAINDER`` argument, so the undocumented no-``--``
    form still parses; this only takes precedence when a real ``--`` is
    present, which is the form every doc and test uses.
    """
    argv = list(argv)
    try:
        cut = argv.index("--")
    except ValueError:
        # PowerShell consumes an unquoted ``--`` while binding arguments to a
        # function.  The machine-local ``gw`` facade therefore forwards
        # ``task-resume <selector> -- <command>`` as two adjacent positional
        # streams.  Recover that one unambiguous shape at the portable backend
        # boundary: the first positional selects the task and the second starts
        # the child command.  With ``--claim``, the claim already selects the
        # lane, so the first positional starts the child command.
        try:
            verb = argv.index("task-resume")
        except ValueError:
            return argv, []
        claim_selects = False
        positional_count = 0
        index = verb + 1
        while index < len(argv):
            value = argv[index]
            if value == "--claim":
                if index + 1 >= len(argv):
                    return argv, []
                claim_selects = True
                index += 2
                continue
            if value.startswith("--claim="):
                claim_selects = True
                index += 1
                continue
            if not value.startswith("-"):
                positional_count += 1
                command_position = 1 if claim_selects else 2
                if positional_count == command_position:
                    return argv[:index], argv[index:]
            index += 1
        return argv, []
    return argv[:cut], argv[cut + 1 :]


def resolved_session_command(args: argparse.Namespace, tail: Sequence[str]) -> list[str]:
    """Prefer the pre-split tail; fall back to the parser's REMAINDER."""
    if tail:
        return list(tail)
    raw = list(getattr(args, "session_command", None) or [])
    if raw[:1] == ["--"]:
        raw = raw[1:]
    return raw


def main(argv: Sequence[str] | None = None) -> int:
    head, session_tail = split_session_command(sys.argv[1:] if argv is None else argv)
    hooks = {
        "guard-hook": command_guard_hook,
        "topology-guard-hook": command_topology_guard_hook,
    }
    try:
        # Runtime dispatch supplies a single fixed hook verb. The full parser
        # remains available for calls with explicit options, including --cwd.
        if len(head) == 1 and not session_tail and head[0] in hooks:
            return hooks[head[0]](Path.cwd().resolve())
        args = build_parser().parse_args(head)
        cwd = args.cwd.expanduser().resolve()
        if args.command == "preflight":
            return command_preflight(cwd)
        if args.command == "session-check":
            return command_session_check(cwd, warn_only=args.warn_only, json_output=args.json_output)
        if args.command == "task-adopt":
            return command_task_adopt(cwd, confirm=args.confirm)
        if args.command == "check":
            return command_check(cwd, paths=args.path, staged=args.staged)
        if args.command in hooks:
            return hooks[args.command](cwd)
        if args.command == "scope-backstop-hook":
            return command_scope_backstop_hook(cwd)
        if args.command == "lane-banner-hook":
            return command_lane_banner_hook(
                cwd=cwd, current_only=args.current_only
            )
        if args.command == "task-start":
            session_command = resolved_session_command(args, session_tail)
            session = args.session
            return command_task_start(
                cwd=cwd,
                task=args.task,
                branch_type=args.branch_type,
                base=args.base,
                slot=session,
                paths=args.paths,
                resources=args.resources,
                dry_run=args.dry_run,
                reseed=args.reseed,
                launch=args.launch,
                session_command=session_command,
            )
        if args.command == "task-resume":
            return command_task_resume(
                cwd=cwd,
                selector=args.selector,
                claim=args.claim,
                session_command=resolved_session_command(args, session_tail),
            )
        if args.command == "task-scope":
            return command_task_scope(
                cwd=cwd,
                claim_id=resolve_claim_token(args.claim),
                paths=args.paths,
                resources=args.resources,
            )
        if args.command == "task-done":
            return command_task_done(
                cwd=cwd,
                claim_id=args.claim,
                risk_flags=args.risk_flags,
                validation=args.validation,
            )
        if args.command == "task-status":
            return command_task_status(cwd=cwd, current_only=args.current_only)
        if args.command == "integration-start":
            return command_integration_start(
                cwd=cwd,
                selector=args.selector,
                claim=args.claim,
                target=args.target,
            )
        if args.command == "integration-return":
            return command_integration_return(
                cwd=cwd,
                selector=args.selector,
                claim=args.claim,
                decision=args.decision,
                reason=args.reason,
            )
        if args.command == "integration-complete":
            return command_integration_complete(
                cwd=cwd,
                selector=args.selector,
                claim=args.claim,
                target=args.target,
            )
        if args.command == "integration-hold":
            return command_integration_hold(
                cwd=cwd,
                selector=args.selector,
                claim=args.claim,
                target=args.target,
                reason=args.reason,
            )
        if args.command == "merge-guarded":
            primary = require_primary_checkout(repository_root(cwd))
            merged = merge_with_board_guard(primary, args.source)
            print(merged.stdout, end="")
            if merged.stderr:
                print(merged.stderr, file=sys.stderr, end="")
            return merged.returncode
        if args.command == "task-land":
            return command_task_land(
                cwd=cwd,
                selector=args.selector,
                claim=args.claim,
                target=args.target,
                verify=args.verify,
                maintenance_record=args.maintenance_record,
            )
        if args.command == "integration-recover":
            return command_integration_recover(
                cwd=cwd, acknowledgement=args.acknowledge
            )
        if args.command == "task-recover":
            session_command = resolved_session_command(args, session_tail)
            return command_task_recover(
                cwd=cwd,
                selector=args.selector,
                claim=args.claim,
                action=args.action,
                lock_kind=args.lock_kind,
                target=args.target,
                reason=args.reason,
                session_command=session_command,
            )
        if args.command == "sync":
            return command_sync(cwd, dry_run=args.dry_run)
        if args.command == "session-create":
            session = args.session
            if not session:
                raise WorkflowError("session-create requires --session")
            target = create_slot(
                cwd=cwd,
                slot=session,
                base=args.base,
                dry_run=args.dry_run,
                provision_env=args.provision_env,
            )
            print(target, flush=True)
            return 0

        target = create_worktree(
            cwd=cwd,
            task=args.task,
            branch_type=args.branch_type,
            base=args.base,
            dry_run=args.dry_run,
            provision_env=args.provision_env,
        )
        print(target, flush=True)
        if args.command == "create" or args.dry_run:
            return 0

        session_command = resolved_session_command(args, session_tail)
        if not session_command:
            raise WorkflowError("start requires a command after --")
        return subprocess.run(session_command, cwd=target, check=False).returncode
    except (WorkflowError, RegistryError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def use_utf8_streams() -> None:
    """Read and print UTF-8, as Git and the agent runtimes do, whatever the locale."""
    for stream, errors in (
        (sys.stdin, "surrogateescape"), (sys.stdout, "backslashreplace"), (sys.stderr, "backslashreplace"),
    ):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors=errors)


if __name__ == "__main__":
    use_utf8_streams()
    sys.exit(main())
