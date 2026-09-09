"""Atomic filesystem registry for reusable Git task lanes.

The registry lives in the repository's common Git directory, so every linked
worktree sees one control plane while no registry file enters a commit.  Slot
selection uses atomic directory creation; state updates use a short-lived
per-claim mutex and ``os.replace``.  Claims never expire automatically.
"""
from __future__ import annotations

from contextlib import contextmanager
import datetime as dt
import json
import os
from pathlib import Path, PurePosixPath
import secrets
import socket
import time
from typing import Any, Iterator, Sequence


SCHEMA_VERSION = 1
STATES = {
    "CLAIMED",
    "OCCUPIED",
    "READY",
    "INTEGRATING",
    "CLEANING",
    "QUARANTINED",
}
WRITABLE_STATE = "OCCUPIED"
LOCK_WAIT_SECONDS = 2.0
LOCK_POLL_SECONDS = 0.02


class RegistryError(RuntimeError):
    """A registry refusal that the CLI can report without a traceback."""


def now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


CLAIM_TOKEN_PREFIX = "claim_"


def new_claim_id() -> str:
    """Return a CLI-safe opaque token that can never look like an option."""
    return f"{CLAIM_TOKEN_PREFIX}{secrets.token_urlsafe(24)}"


def looks_like_claim_token(value: str) -> bool:
    """Whether ``value`` names a claim token rather than a task or a branch.

    This is a total discriminator, not a heuristic. :func:`new_claim_id` always
    emits the ``claim_`` prefix, and :func:`validate_name` rejects ``_`` in a
    task name, so no task can wear it. A branch is ``<type>/<task>`` built from
    that same underscore-free task, so no branch can either. One selector
    argument can therefore carry all three kinds without an ambiguous case to
    resolve by precedence -- which is what makes a single positional safe here
    rather than merely convenient.
    """
    return value.startswith(CLAIM_TOKEN_PREFIX)


def validate_name(value: str, *, label: str) -> None:
    if not value or any(ch not in "abcdefghijklmnopqrstuvwxyz0123456789-" for ch in value):
        raise RegistryError(f"{label} must use lowercase letters, digits, and hyphens")
    if value.startswith("-") or value.endswith("-") or "--" in value:
        raise RegistryError(f"{label} must be a kebab-case identifier")


def validate_relative_path(value: str) -> str:
    normalized = value.replace("\\", "/").strip("/")
    pure = PurePosixPath(normalized)
    if not normalized or pure.is_absolute() or ".." in pure.parts:
        raise RegistryError(
            f"expected write paths must be repository-relative and may not contain '..': {value!r}"
        )
    return pure.as_posix()


#: Trailing segments a scope declaration may end with, and that carry no
#: meaning. Scope matching is PREFIX-based -- ``dev/tasks`` already covers
#: everything beneath it -- so a ``**`` suffix is redundant. It is accepted
#: because it reads as documentation of intent, and it is STRIPPED because
#: leaving it in makes the declaration match nothing: the comparison in
#: :func:`paths_overlap` puts the literal ``"**"`` against a real filename.
#: Measured on a live lane 2026-08-22, where every write to an in-scope
#: ``dev/tasks/<file>.md`` raised a violation while the sibling literal
#: ``dev/TODO.md`` matched normally. A guard that cries wolf on in-scope
#: writes trains its reader to ignore it, which is the failure that matters.
_SCOPE_GLOB_SEGMENTS = frozenset({"*", "**"})


def strip_scope_glob(path: str) -> str:
    """Drop trailing glob segments from a normalized scope declaration.

    Returns ``""`` when the declaration was nothing but globs; the caller must
    refuse that rather than store it, since an empty prefix matches the whole
    repository and is the same as declaring no scope at all.
    """
    parts = list(PurePosixPath(path).parts)
    while parts and parts[-1] in _SCOPE_GLOB_SEGMENTS:
        parts.pop()
    return "/".join(parts)


def normalize_expected_paths(paths: Sequence[str], *, label: str) -> list[str]:
    """Validate, de-glob, and de-duplicate a scope declaration.

    One implementation so ``task-start --path`` cannot accept a path shape
    ``task-scope`` would reject, which would move the failure past allocation
    and into the quarantine path.
    """
    declared: set[str] = set()
    for path in paths:
        stripped = strip_scope_glob(validate_relative_path(path))
        if not stripped:
            raise RegistryError(
                f"{label} may not be a bare glob: {path!r} would scope the whole "
                "repository, which is the same as declaring no scope at all"
            )
        if any("*" in segment for segment in PurePosixPath(stripped).parts):
            raise RegistryError(
                f"{label} matches by path PREFIX, not by glob: {path!r}. A "
                "trailing '*' or '**' is accepted and ignored; any other "
                "wildcard would be stored literally and match nothing"
            )
        declared.add(stripped)
    if not declared:
        raise RegistryError(f"{label} requires at least one expected write path")
    return sorted(declared)


def paths_overlap(left: str, right: str) -> bool:
    left_parts = PurePosixPath(left).parts
    right_parts = PurePosixPath(right).parts
    common = min(len(left_parts), len(right_parts))
    return left_parts[:common] == right_parts[:common]


def path_is_scoped(relative: str, expected: Sequence[str]) -> bool:
    """Whether ``relative`` lies at or under any declared scope path.

    Declarations are re-stripped here rather than trusted as already
    normalized: a claim registered before the de-globbing above still carries
    its literal ``**`` segment in the registry, and that lane's writes must
    keep working across the upgrade instead of starting to fail.
    """
    relative = validate_relative_path(relative)
    relative_depth = len(PurePosixPath(relative).parts)
    for declared in expected:
        stripped = strip_scope_glob(validate_relative_path(declared))
        if not stripped:
            continue
        if not paths_overlap(relative, stripped):
            continue
        if len(PurePosixPath(stripped).parts) <= relative_depth:
            return True
    return False


def write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.{secrets.token_hex(4)}.tmp")
    try:
        temporary.write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        os.replace(temporary, path)
    finally:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass


def read_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RegistryError(f"registry state is unreadable: {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise RegistryError(f"registry state must be a JSON object: {path}")
    return payload


def acquire_mutex(lock: Path, *, operation: str) -> None:
    """Wait briefly for an active transition; preserve stale locks for recovery."""
    deadline = time.monotonic() + LOCK_WAIT_SECONDS
    while True:
        try:
            lock.mkdir()
            return
        except FileExistsError as exc:
            if time.monotonic() >= deadline:
                raise RegistryError(
                    f"{operation} is already in progress or needs recovery: {lock}"
                ) from exc
            time.sleep(LOCK_POLL_SECONDS)


class Registry:
    """One repository's atomic task-lane control plane."""

    def __init__(self, root: Path):
        self.root = root.resolve()
        self.slots_root = self.root / "slots"
        self.integration_claim = self.root / "integration-claim"
        self.integration_hold = self.root / "integration-hold.json"

    def ensure(self) -> None:
        self.slots_root.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def _allocation_lock(self) -> Iterator[None]:
        self.ensure()
        lock = self.root / ".allocation-lock"
        acquire_mutex(lock, operation="task allocation")
        try:
            yield
        finally:
            try:
                lock.rmdir()
            except OSError:
                pass

    def slot_dir(self, slot: str) -> Path:
        validate_name(slot, label="slot")
        return self.slots_root / slot

    def state_path(self, slot: str) -> Path:
        return self.slot_dir(slot) / "state.json"

    def iter_claims(self) -> Iterator[tuple[str, dict[str, Any]]]:
        if not self.slots_root.is_dir():
            return
        for directory in sorted(self.slots_root.iterdir(), key=lambda path: path.name):
            if not directory.is_dir():
                continue
            state = directory / "state.json"
            if not state.is_file():
                raise RegistryError(
                    f"slot registry entry has no state.json and is not free: {directory}"
                )
            payload = read_json(state)
            self._validate_payload(payload, state)
            yield directory.name, payload

    def _validate_payload(self, payload: dict[str, Any], path: Path) -> None:
        if payload.get("schema_version") != SCHEMA_VERSION:
            raise RegistryError(f"unsupported registry schema in {path}")
        if payload.get("state") not in STATES:
            raise RegistryError(f"unknown task-lane state in {path}: {payload.get('state')!r}")
        if not payload.get("claim_id"):
            raise RegistryError(f"registry claim has no claim_id: {path}")

    def claim_first(
        self,
        slots: Sequence[str],
        *,
        task: str,
        branch: str,
        base: str,
        base_sha: str,
        worktrees: dict[str, str],
    ) -> dict[str, Any]:
        if not slots:
            raise RegistryError("no session_slots are configured")
        self.ensure()
        if self.integration_hold.exists():
            raise RegistryError(
                f"repository is under INTEGRATION_HOLD: {self.integration_hold}"
            )
        with self._allocation_lock():
            for _, existing in self.iter_claims():
                if existing.get("task") == task or existing.get("branch") == branch:
                    raise RegistryError(
                        f"task or branch already has a live claim: {task!r} / {branch!r}"
                    )
            for slot in slots:
                validate_name(slot, label="slot")
                directory = self.slot_dir(slot)
                try:
                    directory.mkdir()
                except FileExistsError:
                    continue
                claim_id = new_claim_id()
                stamp = now()
                payload: dict[str, Any] = {
                    "schema_version": SCHEMA_VERSION,
                    "claim_id": claim_id,
                    "slot": slot,
                    "task": task,
                    "branch": branch,
                    "base": base,
                    "base_sha": base_sha,
                    "worktree": worktrees[slot],
                    "state": "CLAIMED",
                    "owner": {
                        "host": socket.gethostname(),
                        "allocator_pid": os.getpid(),
                    },
                    "created_at": stamp,
                    "updated_at": stamp,
                    "expected_paths": [],
                    "runtime_resources": [],
                    "ready_sha": None,
                    "risk_flags": [],
                    "last_transition": "EMPTY -> CLAIMED",
                }
                try:
                    write_json_atomic(directory / "state.json", payload)
                except Exception:
                    try:
                        directory.rmdir()
                    except OSError:
                        pass
                    raise
                return payload
        raise RegistryError("no EMPTY session slot is available")

    def find(self, claim_id: str) -> tuple[str, dict[str, Any]]:
        for slot, payload in self.iter_claims():
            if secrets.compare_digest(str(payload.get("claim_id", "")), claim_id):
                return slot, payload
        raise RegistryError("claim token is unknown; the task may be closed or reassigned")

    def resolve(self, selector: str) -> tuple[str, dict[str, Any]]:
        """Find one live claim by claim token, task name, or branch name.

        :meth:`claim_first` refuses a duplicate task *or* branch against every
        live claim, so both are unique keys over the registry and neither can
        silently pick a winner from several lanes. The ambiguity branch below
        is therefore unreachable through the CLI; it exists because a
        hand-edited registry should fail closed rather than act on an
        arbitrary match.
        """
        if not selector:
            raise RegistryError("a task name, branch, or claim token is required")
        if looks_like_claim_token(selector):
            return self.find(selector)
        matches = [
            (slot, payload)
            for slot, payload in self.iter_claims()
            if payload.get("task") == selector or payload.get("branch") == selector
        ]
        if not matches:
            raise RegistryError(
                f"no live task lane matches {selector!r}; run task-status to list them"
            )
        if len(matches) > 1:
            named = ", ".join(sorted(slot for slot, _ in matches))
            raise RegistryError(
                f"{selector!r} matches more than one live task lane ({named}); "
                "name the lane by its claim token instead"
            )
        return matches[0]

    @contextmanager
    def _claim_lock(self, slot: str) -> Iterator[None]:
        lock = self.slot_dir(slot) / ".transition-lock"
        acquire_mutex(lock, operation="task-lane transition")
        try:
            yield
        finally:
            try:
                lock.rmdir()
            except OSError:
                pass

    @contextmanager
    def _scope_lock(self) -> Iterator[None]:
        self.ensure()
        lock = self.root / ".scope-lock"
        acquire_mutex(lock, operation="scope allocation")
        try:
            yield
        finally:
            try:
                lock.rmdir()
            except OSError:
                pass

    def transition(
        self,
        claim_id: str,
        *,
        expected: Sequence[str],
        new_state: str,
        updates: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if new_state not in STATES:
            raise RegistryError(f"unknown target state: {new_state}")
        slot, _ = self.find(claim_id)
        with self._claim_lock(slot):
            payload = read_json(self.state_path(slot))
            self._validate_payload(payload, self.state_path(slot))
            if not secrets.compare_digest(str(payload.get("claim_id", "")), claim_id):
                raise RegistryError("claim token changed during transition")
            old_state = str(payload["state"])
            if old_state not in expected:
                choices = ", ".join(expected)
                raise RegistryError(
                    f"task lane is {old_state}; this transition requires {choices}"
                )
            payload.update(updates or {})
            payload["state"] = new_state
            payload["updated_at"] = now()
            payload["last_transition"] = f"{old_state} -> {new_state}"
            write_json_atomic(self.state_path(slot), payload)
            return payload

    def reopen(
        self,
        claim_id: str,
        *,
        expected: Sequence[str],
        reason: str,
    ) -> dict[str, Any]:
        """Rotate authority and reopen a frozen branch for a fresh session."""
        slot, _ = self.find(claim_id)
        with self._claim_lock(slot):
            payload = read_json(self.state_path(slot))
            self._validate_payload(payload, self.state_path(slot))
            if not secrets.compare_digest(str(payload.get("claim_id", "")), claim_id):
                raise RegistryError("claim token changed during recovery")
            old_state = str(payload["state"])
            if old_state not in expected:
                choices = ", ".join(expected)
                raise RegistryError(f"task lane is {old_state}; reopen requires {choices}")
            payload["claim_id"] = new_claim_id()
            payload["state"] = "OCCUPIED"
            payload["ready_sha"] = None
            payload["integration_decision"] = None
            payload["recovery_reason"] = reason
            payload["updated_at"] = now()
            payload["last_transition"] = f"{old_state} -> OCCUPIED (authority rotated)"
            write_json_atomic(self.state_path(slot), payload)
            return payload

    def assert_scope_available(
        self, declared: Sequence[str], *, skip_slot: str | None = None
    ) -> None:
        """Refuse a declaration that prefix-overlaps another live claim.

        Shared by :meth:`scope` and by ``task-start --path``, which needs the
        same answer BEFORE it allocates. ``task-start`` quarantines rather than
        rolls back when a later step fails, so learning about an overlap after
        ``claim_first`` would burn a slot to ``QUARANTINED`` over a typo and
        leave a human to recover it.
        """
        for other_slot, other in self.iter_claims():
            if other_slot == skip_slot or other["state"] in {"CLEANING", "QUARANTINED"}:
                continue
            for ours in declared:
                for theirs in other.get("expected_paths", []):
                    if paths_overlap(ours, str(theirs)):
                        raise RegistryError(
                            f"expected path {ours!r} overlaps {other['task']!r} "
                            f"in {other_slot}: {theirs!r}"
                        )

    def scope(
        self,
        claim_id: str,
        *,
        expected_paths: Sequence[str],
        runtime_resources: Sequence[str],
    ) -> dict[str, Any]:
        declared = normalize_expected_paths(expected_paths, label="task-scope")
        with self._scope_lock():
            slot, payload = self.find(claim_id)
            if payload["state"] != "CLAIMED":
                raise RegistryError(
                    f"task lane is {payload['state']}; task-scope requires CLAIMED"
                )
            self.assert_scope_available(declared, skip_slot=slot)
            return self.transition(
                claim_id,
                expected=("CLAIMED",),
                new_state="OCCUPIED",
                updates={
                    "expected_paths": declared,
                    "runtime_resources": sorted(set(runtime_resources)),
                },
            )

    def acquire_integration(
        self,
        claim_id: str,
        *,
        source_sha: str,
        target: str,
    ) -> None:
        self.ensure()
        if self.integration_hold.exists():
            raise RegistryError(
                f"repository is under INTEGRATION_HOLD: {self.integration_hold}"
            )
        try:
            self.integration_claim.mkdir()
        except FileExistsError as exc:
            raise RegistryError(
                f"another integration owns the target branch: {self.integration_claim}"
            ) from exc
        try:
            write_json_atomic(
                self.integration_claim / "state.json",
                {
                    "schema_version": SCHEMA_VERSION,
                    "claim_id": claim_id,
                    "source_sha": source_sha,
                    "target": target,
                    "owner": {"host": socket.gethostname(), "pid": os.getpid()},
                    "acquired_at": now(),
                },
            )
        except Exception:
            try:
                self.integration_claim.rmdir()
            except OSError:
                pass
            raise

    def release_integration(self, claim_id: str) -> None:
        state = self.integration_claim / "state.json"
        if not state.is_file():
            return
        payload = read_json(state)
        if not secrets.compare_digest(str(payload.get("claim_id", "")), claim_id):
            raise RegistryError("integration claim belongs to another task")
        state.unlink()
        self.integration_claim.rmdir()

    def set_hold(self, claim_id: str, *, target_sha: str, reason: str) -> None:
        if self.integration_hold.exists():
            raise RegistryError(f"integration hold already exists: {self.integration_hold}")
        write_json_atomic(
            self.integration_hold,
            {
                "schema_version": SCHEMA_VERSION,
                "claim_id": claim_id,
                "target_sha": target_sha,
                "reason": reason,
                "created_at": now(),
            },
        )

    def clear_hold(self) -> None:
        if not self.integration_hold.is_file():
            raise RegistryError("repository has no INTEGRATION_HOLD")
        self.integration_hold.unlink()

    def clear_stale_lock(self, kind: str, claim_id: str | None = None) -> Path:
        """Remove one exact empty mutex after explicit external inspection."""
        if kind == "allocation":
            lock = self.root / ".allocation-lock"
        elif kind == "scope":
            lock = self.root / ".scope-lock"
        elif kind == "transition":
            if not claim_id:
                raise RegistryError("transition lock recovery requires a claim token")
            slot, _ = self.find(claim_id)
            lock = self.slot_dir(slot) / ".transition-lock"
        else:
            raise RegistryError(f"unknown registry lock: {kind}")
        if not lock.is_dir():
            raise RegistryError(f"registry lock does not exist: {lock}")
        try:
            lock.rmdir()
        except OSError as exc:
            raise RegistryError(f"registry lock is not empty and was preserved: {lock}") from exc
        return lock

    def release(self, claim_id: str, *, expected: Sequence[str]) -> None:
        slot, payload = self.find(claim_id)
        if payload["state"] not in expected:
            choices = ", ".join(expected)
            raise RegistryError(
                f"task lane is {payload['state']}; release requires {choices}"
            )
        with self._claim_lock(slot):
            state = self.state_path(slot)
            current = read_json(state)
            if not secrets.compare_digest(str(current.get("claim_id", "")), claim_id):
                raise RegistryError("claim token changed during release")
            state.unlink()
        self.slot_dir(slot).rmdir()

    def snapshot(self) -> dict[str, Any]:
        return {
            "root": str(self.root),
            "integration_hold": (
                read_json(self.integration_hold) if self.integration_hold.is_file() else None
            ),
            "integration_claim": (
                read_json(self.integration_claim / "state.json")
                if (self.integration_claim / "state.json").is_file()
                else None
            ),
            "locks": [
                str(path)
                for path in (
                    self.root / ".allocation-lock",
                    self.root / ".scope-lock",
                )
                if path.exists()
            ]
            + [
                str(path)
                for path in self.slots_root.glob("*/.transition-lock")
                if path.exists()
            ],
            "slots": [payload for _, payload in self.iter_claims()],
        }
