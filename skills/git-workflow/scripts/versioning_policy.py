"""Resolve git-workflow versioning policy without mutating repository state."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import PurePosixPath
from typing import Any, Mapping, Sequence


SEMVER_RE = re.compile(
    r"^(?P<prefix>v?)(?P<major>0|[1-9]\d*)\."
    r"(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)$"
)
R_PACKAGE_RE = re.compile(
    r"^(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\."
    r"(?P<patch>0|[1-9]\d*)(?:\.(?P<development>0|[1-9]\d*))?$"
)
TOP_LEVEL_KEYS = {
    "mode",
    "auto_push",
    "isolation_landing",
    "worktree_policy",
    "primary_maintenance_paths",
    "primary_maintenance_excludes",
    "maintenance_landing",
    # Launcher-owned lists (worktree-session.py). Declared here because the
    # top-level schema is closed: a repo that uses them would otherwise fail
    # validation on a key the shipped launcher itself reads.
    "worktree_seed",
    "worktree_link",
    "worktree_provision",
    "session_slots",
    "trunk",
    "slot_registry",
    "integration_mode",
    "versioning",
    # Read by attribution_guard.py; validated here because the schema is closed.
    "attribution_guard",
}
#: Mirrors attribution_guard.LEVELS (asserted by test_attribution_guard.py).
ATTRIBUTION_GUARD_LEVELS = ("off", "attribution", "strict")
VERSIONING_KEYS = {"cadence", "adapters"}
ADAPTER_KEYS = {
    "id",
    "type",
    "scheme",
    "root",
    "carrier",
    "history",
    "apply",
    "validate",
    "release",
}
CADENCES = {"manual", "milestone", "qualifying-change"}
CHANGE_KINDS = {"fix", "feature", "breaking", "stability"}
AVAILABLE_ADAPTER_TYPES = {"brain-role", "brain-skill", "command"}
AVAILABLE_SCHEMES = {"r-package", "semver"}
#: Presets are a ladder ordered by *where work happens*: each rung isolates
#: more strongly than the one above it, from direct-to-trunk through per-task
#: branches and claimed persistent worktrees to governed task lanes. Picking a
#: rung is meant to replace reasoning about the individual keys; explicit
#: overrides still win. Landing gating is a separate axis that does not follow
#: the same order: `branch` holds its merges for approval because its branches
#: are deliberate feature work, while every other rung's branches are transport.
PRESETS = {
    "trunk": {
        "auto_push": False,
        "isolation_landing": "auto",
        "worktree_policy": "concurrent",
        "slot_registry": "advisory",
        "integration_mode": "approval",
        "session_slots": (),
    },
    "branch": {
        "auto_push": False,
        "isolation_landing": "approval",
        "worktree_policy": "concurrent",
        "slot_registry": "advisory",
        "integration_mode": "approval",
        "session_slots": (),
    },
    # The task lifecycle without the state machine: a persistent, pre-provisioned
    # worktree allocated through `task-start` / `task-land`, but no fresh session,
    # no scope declaration, no frozen readiness, and no admission gate. Setup
    # cost is paid once and amortized; claiming is nearly free, so small tasks
    # do not each pay for a worktree build.
    "slot": {
        "auto_push": False,
        "isolation_landing": "auto",
        "worktree_policy": "always",
        "slot_registry": "advisory",
        "integration_mode": "approval",
        "session_slots": ("session-1",),
    },
    # `atomic` is an error without a declared slot, so this rung carries the
    # documented default capacity of one. Naming `session_slots:` explicitly
    # still overrides it, which is how a repo adds capacity after real overlap.
    "lane": {
        "auto_push": False,
        "isolation_landing": "auto",
        "worktree_policy": "always",
        "slot_registry": "atomic",
        "integration_mode": "self",
        "session_slots": ("session-1",),
    },
}
#: Legacy names remain aliases of the current canonical presets. Backup is
#: opt-in for every mode; an explicit auto_push setting overrides that default.
#: `ResolvedConfig.mode` keeps the *declared* name.
MODE_ALIASES = {"lite": "trunk", "full": "branch"}
DEFAULT_MODE = "full"


def canonical_mode(mode: str) -> str | None:
    """The preset name backing a declared mode, or None when unknown."""
    resolved = MODE_ALIASES.get(mode, mode)
    return resolved if resolved in PRESETS else None


class PolicyError(ValueError):
    """Raised when policy input cannot produce a safe release plan."""


@dataclass(frozen=True)
class SemVer:
    major: int
    minor: int
    patch: int
    prefix: str = ""

    @classmethod
    def parse(cls, value: str) -> "SemVer":
        match = SEMVER_RE.fullmatch(value)
        if not match:
            raise PolicyError(f"invalid SemVer {value!r}; expected X.Y.Z or vX.Y.Z")
        return cls(
            int(match.group("major")),
            int(match.group("minor")),
            int(match.group("patch")),
            match.group("prefix"),
        )

    def __str__(self) -> str:
        return f"{self.prefix}{self.major}.{self.minor}.{self.patch}"


@dataclass(frozen=True)
class RPackageVersion:
    major: int
    minor: int
    patch: int
    development: int | None = None

    @classmethod
    def parse(cls, value: str) -> "RPackageVersion":
        match = R_PACKAGE_RE.fullmatch(value)
        if not match:
            raise PolicyError(
                f"invalid R-package version {value!r}; expected X.Y.Z or X.Y.Z.9000+"
            )
        development = match.group("development")
        if development is not None and int(development) < 9000:
            raise PolicyError(
                f"invalid R-package version {value!r}; development component "
                "must be 9000 or greater"
            )
        return cls(
            int(match.group("major")),
            int(match.group("minor")),
            int(match.group("patch")),
            int(development) if development is not None else None,
        )

    def __str__(self) -> str:
        base = f"{self.major}.{self.minor}.{self.patch}"
        return base if self.development is None else f"{base}.{self.development}"


@dataclass(frozen=True)
class Adapter:
    id: str
    type: str
    scheme: str
    root: str
    carrier: str
    history: str | None
    apply: str | tuple[str, ...]
    validate: str | tuple[str, ...]
    release: str | tuple[str, ...] | None


@dataclass(frozen=True)
class Versioning:
    cadence: str
    adapters: tuple[Adapter, ...]


@dataclass(frozen=True)
class ResolvedConfig:
    mode: str
    auto_push: bool
    isolation_landing: str
    worktree_policy: str
    slot_registry: str
    integration_mode: str
    session_slots: tuple[str, ...]
    versioning: Versioning | None
    primary_maintenance_paths: tuple[str, ...] = ()
    primary_maintenance_excludes: tuple[str, ...] = ()


def maintenance_paths(value: Any) -> tuple[str, ...]:
    """Validate literal repository subtrees; never accept root or glob scopes."""
    if not isinstance(value, list):
        raise PolicyError("primary_maintenance_paths must be a list of relative directories")
    paths = []
    for entry in value:
        if not isinstance(entry, str) or not entry:
            raise PolicyError("primary_maintenance_paths entries must be non-empty strings")
        normalized = entry.replace("\\", "/").rstrip("/")
        parts = normalized.split("/")
        if (not normalized or any(part in {"", ".", ".."} for part in parts)
                or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_./-]*", normalized)
                or normalized.lower() in {"true", "false", "yes", "no", "on", "off", "null"}
                or any(part.endswith((".", " ")) for part in parts)
                or parts[0].lower() == ".git"):
            raise PolicyError("primary_maintenance_paths must name literal relative subdirectories")
        paths.append(normalized)
    return tuple(dict.fromkeys(paths))


def _unknown_keys(mapping: Mapping[str, Any], allowed: set[str], context: str) -> None:
    unknown = sorted(set(mapping) - allowed)
    if unknown:
        raise PolicyError(f"{context} contains unknown keys: {', '.join(unknown)}")


def _require_mapping(value: Any, context: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise PolicyError(f"{context} must be a mapping")
    return value


def _relative_path(value: Any, context: str, *, allow_fragment: bool = False) -> str:
    if not isinstance(value, str) or not value.strip():
        raise PolicyError(f"{context} must be a non-empty relative path")
    normalized = value.replace("\\", "/")
    path_part = normalized.split("#", 1)[0] if allow_fragment else normalized
    path = PurePosixPath(path_part)
    if path.is_absolute() or ".." in path.parts:
        raise PolicyError(f"{context} must stay within the declared repository root")
    if allow_fragment and "#" not in normalized:
        raise PolicyError(f"{context} must name its field selector after #")
    return normalized


def _action(
    value: Any, context: str, *, optional: bool = False
) -> str | tuple[str, ...] | None:
    if value is None and optional:
        return None
    if isinstance(value, str) and value.strip():
        return value.strip()
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        parts = tuple(value)
        if parts and all(isinstance(part, str) and part for part in parts):
            return parts
    suffix = " or null" if optional else ""
    raise PolicyError(f"{context} must be a non-empty alias or argv list{suffix}")


def _adapter(value: Any, index: int) -> Adapter:
    context = f"versioning.adapters[{index}]"
    mapping = _require_mapping(value, context)
    _unknown_keys(mapping, ADAPTER_KEYS, context)
    missing = sorted(
        {"id", "type", "scheme", "root", "carrier", "apply", "validate"} - set(mapping)
    )
    if missing:
        raise PolicyError(f"{context} missing required keys: {', '.join(missing)}")
    adapter_id = mapping["id"]
    adapter_type = mapping["type"]
    scheme = mapping["scheme"]
    if not isinstance(adapter_id, str) or not re.fullmatch(
        r"[a-z0-9][a-z0-9-]*", adapter_id
    ):
        raise PolicyError(f"{context}.id must be a lowercase kebab-case identifier")
    if not isinstance(adapter_type, str) or not re.fullmatch(
        r"[a-z0-9][a-z0-9-]*", adapter_type
    ):
        raise PolicyError(f"{context}.type must be a lowercase kebab-case identifier")
    if adapter_type not in AVAILABLE_ADAPTER_TYPES:
        raise PolicyError(
            f"{context}.type {adapter_type!r} is unavailable; available types: "
            f"{', '.join(sorted(AVAILABLE_ADAPTER_TYPES))}"
        )
    if not isinstance(scheme, str) or scheme not in AVAILABLE_SCHEMES:
        raise PolicyError(
            f"{context}.scheme must be one of: {', '.join(sorted(AVAILABLE_SCHEMES))}"
        )
    history = mapping.get("history")
    return Adapter(
        id=adapter_id,
        type=adapter_type,
        scheme=scheme,
        root=_relative_path(mapping["root"], f"{context}.root"),
        carrier=_relative_path(
            mapping["carrier"], f"{context}.carrier", allow_fragment=True
        ),
        history=(
            _relative_path(history, f"{context}.history")
            if history is not None
            else None
        ),
        apply=_action(mapping["apply"], f"{context}.apply"),
        validate=_action(mapping["validate"], f"{context}.validate"),
        release=_action(mapping.get("release"), f"{context}.release", optional=True),
    )


def resolve_config(raw: Mapping[str, Any] | None) -> ResolvedConfig:
    """Validate and resolve workflow presets plus optional versioning policy."""
    mapping = {} if raw is None else _require_mapping(raw, ".git-workflow.yml")
    _unknown_keys(mapping, TOP_LEVEL_KEYS, ".git-workflow.yml")
    if "trunk" in mapping:
        trunk = mapping["trunk"]
        if not isinstance(trunk, str) or not trunk.strip():
            raise PolicyError("trunk must be a non-empty string")
    mode = mapping.get("mode", DEFAULT_MODE)
    preset = canonical_mode(mode) if isinstance(mode, str) else None
    if preset is None:
        choices = ", ".join(sorted(PRESETS))
        aliases = ", ".join(sorted(MODE_ALIASES))
        raise PolicyError(f"mode must be one of: {choices} (aliases: {aliases})")
    resolved = dict(PRESETS[preset])
    enums = {
        "isolation_landing": {"auto", "approval"},
        "worktree_policy": {"always", "concurrent", "none"},
        "slot_registry": {"advisory", "atomic"},
        "integration_mode": {"approval", "hybrid", "self"},
    }
    for key, choices in enums.items():
        if key in mapping:
            value = mapping[key]
            if value not in choices:
                raise PolicyError(f"{key} must be one of: {', '.join(sorted(choices))}")
            resolved[key] = value
    if "auto_push" in mapping:
        value = mapping["auto_push"]
        if not isinstance(value, bool):
            raise PolicyError("auto_push must be true or false")
        resolved["auto_push"] = value

    raw_slots = mapping.get("session_slots", list(resolved["session_slots"]))
    if not isinstance(raw_slots, list) or not all(
        isinstance(slot, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slot)
        for slot in raw_slots
    ):
        raise PolicyError("session_slots must be a list of kebab-case identifiers")
    if len(raw_slots) != len(set(raw_slots)):
        raise PolicyError("session_slots contains duplicate names")
    if resolved["slot_registry"] == "atomic" and not raw_slots:
        raise PolicyError("slot_registry=atomic requires at least one session_slots entry")
    resolved["session_slots"] = tuple(raw_slots)

    versioning = None
    if "versioning" in mapping:
        version_mapping = _require_mapping(mapping["versioning"], "versioning")
        _unknown_keys(version_mapping, VERSIONING_KEYS, "versioning")
        cadence = version_mapping.get("cadence")
        if cadence not in CADENCES:
            raise PolicyError(
                "versioning.cadence must be one of: manual, milestone, qualifying-change"
            )
        raw_adapters = version_mapping.get("adapters")
        if not isinstance(raw_adapters, list) or not raw_adapters:
            raise PolicyError("versioning.adapters must be a non-empty list")
        adapters = tuple(_adapter(item, i) for i, item in enumerate(raw_adapters))
        ids = [adapter.id for adapter in adapters]
        duplicates = sorted({item for item in ids if ids.count(item) > 1})
        if duplicates:
            raise PolicyError(
                f"versioning.adapters contains duplicate ids: {', '.join(duplicates)}"
            )
        versioning = Versioning(cadence=cadence, adapters=adapters)

    if mapping.get("maintenance_landing", "approval") not in {"approval", "bounded"}:
        raise PolicyError("maintenance_landing must be approval or bounded")
    # YAML reads an unquoted `off` as false.
    if (mapping.get("attribution_guard") or "off") not in ATTRIBUTION_GUARD_LEVELS:
        raise PolicyError(
            "attribution_guard must be one of: " + ", ".join(ATTRIBUTION_GUARD_LEVELS)
        )
    return ResolvedConfig(
        mode=mode, versioning=versioning,
        primary_maintenance_paths=maintenance_paths(mapping.get("primary_maintenance_paths", [])),
        primary_maintenance_excludes=maintenance_paths(mapping.get("primary_maintenance_excludes", [])),
        **resolved,
    )


def _version_for_scheme(value: str, scheme: str) -> SemVer | RPackageVersion:
    if scheme == "semver":
        return SemVer.parse(value)
    if scheme == "r-package":
        return RPackageVersion.parse(value)
    raise PolicyError(f"scheme must be one of: {', '.join(sorted(AVAILABLE_SCHEMES))}")


def _version_key(version: SemVer | RPackageVersion) -> tuple[int, ...]:
    base = (version.major, version.minor, version.patch)
    if isinstance(version, RPackageVersion):
        return (*base, -1 if version.development is None else version.development)
    return base


def bump_version(current: str, change: str, *, scheme: str = "semver") -> str:
    """Classify a compatible or incompatible change under the repository versioning policy."""
    version = _version_for_scheme(current, scheme)
    if change not in CHANGE_KINDS:
        raise PolicyError(f"change must be one of: {', '.join(sorted(CHANGE_KINDS))}")
    if change == "fix":
        parts = (version.major, version.minor, version.patch + 1)
    elif change == "feature":
        parts = (version.major, version.minor + 1, 0)
    elif change == "breaking":
        parts = (
            (version.major + 1, 0, 0)
            if version.major >= 1
            else (0, version.minor + 1, 0)
        )
    else:
        if version.major != 0:
            raise PolicyError("stability is only valid for a pre-1.0 artifact")
        parts = (1, 0, 0)
    target = (
        SemVer(*parts, prefix=version.prefix)
        if isinstance(version, SemVer)
        else RPackageVersion(*parts)
    )
    return str(target)


def development_version(current: str, *, important: bool = False) -> str:
    """Enter or retain the R-package development state."""
    version = RPackageVersion.parse(current)
    if version.development is None:
        return str(RPackageVersion(version.major, version.minor, version.patch, 9000))
    if not important:
        return str(version)
    return str(
        RPackageVersion(
            version.major,
            version.minor,
            version.patch,
            version.development + 1,
        )
    )


def release_due(
    cadence: str,
    *,
    explicit_request: bool = False,
    milestone: bool = False,
    qualifying_change: bool = False,
) -> bool:
    """Return whether the configured cadence opens a release plan."""
    if cadence not in CADENCES:
        raise PolicyError(f"unknown release cadence: {cadence}")
    if explicit_request:
        return True
    if cadence == "milestone":
        return milestone
    if cadence == "qualifying-change":
        return qualifying_change
    return False


def planned_paths(adapter: Adapter) -> tuple[str, ...]:
    """Return the only repository paths an adapter may change."""
    root = PurePosixPath(adapter.root)
    carrier_path = adapter.carrier.split("#", 1)[0]
    paths = [str(root / carrier_path)]
    if adapter.history:
        paths.append(str(root / adapter.history))
    return tuple(paths)


def validate_carrier_state(
    carrier_version: str | None,
    history_versions: Sequence[str] | None = None,
    *,
    scheme: str = "semver",
) -> str:
    """Validate one authoritative carrier against optional derived history."""
    if carrier_version is None:
        raise PolicyError("authoritative version carrier is missing")
    carrier = _version_for_scheme(carrier_version, scheme)
    if history_versions is not None:
        if not history_versions:
            raise PolicyError("declared version history contains no version rows")
        history = [_version_for_scheme(item, scheme) for item in history_versions]
        latest = max(history, key=_version_key)
        if _version_key(carrier) != _version_key(latest):
            raise PolicyError(
                f"carrier {carrier} does not match highest history version {latest}"
            )
    return str(carrier)


def release_plan(
    config: ResolvedConfig,
    adapter_id: str,
    current: str,
    change: str,
    *,
    explicit_request: bool = False,
    milestone: bool = False,
    qualifying_change: bool = False,
) -> dict[str, Any]:
    """Build a read-only release plan for one declared artifact."""
    if config.versioning is None:
        raise PolicyError("versioning is disabled; no release plan can be opened")
    adapter = next(
        (item for item in config.versioning.adapters if item.id == adapter_id), None
    )
    if adapter is None:
        raise PolicyError(f"unknown versioning adapter: {adapter_id}")
    due = release_due(
        config.versioning.cadence,
        explicit_request=explicit_request,
        milestone=milestone,
        qualifying_change=qualifying_change,
    )
    if not due:
        return {
            "adapter": adapter.id,
            "scheme": adapter.scheme,
            "release_due": False,
            "current": validate_carrier_state(current, scheme=adapter.scheme),
            "planned_paths": [],
        }
    current_version = _version_for_scheme(current, adapter.scheme)
    target = bump_version(current, change, scheme=adapter.scheme)
    target_version = _version_for_scheme(target, adapter.scheme)
    return {
        "adapter": adapter.id,
        "scheme": adapter.scheme,
        "release_due": True,
        "change": (
            "breaking-pre-1.0"
            if change == "breaking" and current_version.major == 0
            else change
        ),
        "current": current,
        "target": target,
        "owner_approval_required": (
            change == "stability" or (change == "breaking" and target_version.major > 1)
        ),
        "planned_paths": list(planned_paths(adapter)),
        "release_action_declared": adapter.release is not None,
    }


def load_config(path: str) -> ResolvedConfig:
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover - environment-specific
        raise PolicyError(
            "PyYAML is required for YAML config input; install pyyaml or call "
            "resolve_config() with an already parsed mapping"
        ) from exc
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    return resolve_config(raw)


def _jsonable(config: ResolvedConfig) -> dict[str, Any]:
    return asdict(config)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate and plan opt-in git-workflow versioning."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    check = subparsers.add_parser("check-config")
    check.add_argument("path")
    bump = subparsers.add_parser("bump")
    bump.add_argument("current")
    bump.add_argument("change", choices=sorted(CHANGE_KINDS))
    bump.add_argument("--scheme", choices=sorted(AVAILABLE_SCHEMES), default="semver")
    development = subparsers.add_parser("development")
    development.add_argument("current")
    development.add_argument("--important", action="store_true")
    plan = subparsers.add_parser("plan")
    plan.add_argument("path")
    plan.add_argument("adapter")
    plan.add_argument("current")
    plan.add_argument("change", choices=sorted(CHANGE_KINDS))
    plan.add_argument("--explicit", action="store_true")
    plan.add_argument("--milestone", action="store_true")
    plan.add_argument("--qualifying-change", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "check-config":
            result: Any = _jsonable(load_config(args.path))
        elif args.command == "bump":
            result = {
                "current": args.current,
                "scheme": args.scheme,
                "target": bump_version(args.current, args.change, scheme=args.scheme),
            }
        elif args.command == "development":
            result = {
                "current": args.current,
                "scheme": "r-package",
                "target": development_version(args.current, important=args.important),
            }
        else:
            result = release_plan(
                load_config(args.path),
                args.adapter,
                args.current,
                args.change,
                explicit_request=args.explicit,
                milestone=args.milestone,
                qualifying_change=args.qualifying_change,
            )
    except (OSError, PolicyError) as exc:
        print(f"versioning-policy: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
