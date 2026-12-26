# covers: skills/git-workflow/scripts/versioning_policy.py
from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).parents[1] / "scripts" / "versioning_policy.py"
SPEC = importlib.util.spec_from_file_location("versioning_policy", SCRIPT)
assert SPEC and SPEC.loader
policy = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = policy
SPEC.loader.exec_module(policy)


@pytest.mark.parametrize("value", ["dev/", ["/dev"], ["../dev"], ["."], ["dev/*"],
                                  ["C:/dev"], [".git"], [None], ["dev/../src"]])
def test_primary_maintenance_rejects_unsafe_configuration(value):
    with pytest.raises(policy.PolicyError, match="primary_maintenance_paths"):
        policy.resolve_config({"mode": "slot", "primary_maintenance_paths": value})


def test_primary_maintenance_configuration_is_opt_in():
    assert policy.resolve_config({"mode": "slot"}).primary_maintenance_paths == ()
    assert policy.resolve_config({"mode": "slot", "primary_maintenance_paths": ["dev/"]}).primary_maintenance_paths == ("dev",)
    config = policy.resolve_config({"mode": "slot", "primary_maintenance_paths": ["dev/"],
                                    "primary_maintenance_excludes": ["dev/scripts/"]})
    assert config.primary_maintenance_excludes == ("dev/scripts",)


def adapter(**overrides):
    value = {
        "id": "example",
        "type": "brain-skill",
        "scheme": "semver",
        "root": "skills/example",
        "carrier": "SKILL.md#frontmatter.version",
        "history": "HISTORY.md",
        "apply": "skill-design:brain-skill",
        "validate": "skill-maintenance:brain-skill",
        "release": None,
    }
    value.update(overrides)
    return value


def configured(*, cadence="manual", adapters=None):
    return policy.resolve_config(
        {
            "mode": "lite",
            "versioning": {
                "cadence": cadence,
                "adapters": adapters or [adapter()],
            },
        }
    )


@pytest.mark.parametrize("trunk", ["main", "master", "release/stable"])
def test_explicit_trunk_is_accepted_without_changing_mode_defaults(trunk):
    assert policy.resolve_config({"mode": "slot", "trunk": trunk}) == policy.resolve_config({"mode": "slot"})


@pytest.mark.parametrize("trunk", [None, "", " ", True, 4, [], {}])
def test_explicit_trunk_requires_a_nonempty_string(trunk):
    with pytest.raises(policy.PolicyError, match="trunk must be a non-empty string"):
        policy.resolve_config({"trunk": trunk})


def test_absent_versioning_uses_lite_defaults_without_backup_authority():
    resolved = policy.resolve_config({"mode": "lite"})

    assert resolved.mode == "lite"
    assert resolved.auto_push is False
    assert resolved.isolation_landing == "auto"
    assert resolved.worktree_policy == "concurrent"
    assert resolved.versioning is None


@pytest.mark.parametrize("mode", [None, *policy.PRESETS, *policy.MODE_ALIASES])
def test_backup_requires_explicit_opt_in_independent_of_mode(mode):
    config = {} if mode is None else {"mode": mode}
    assert policy.resolve_config(config).auto_push is False
    assert policy.resolve_config({**config, "auto_push": True}).auto_push is True
    assert policy.resolve_config({**config, "auto_push": False}).auto_push is False


@pytest.mark.parametrize(
    "config",
    [
        {"mode": "manual"},
        {"mode": "lite", "branches": "never"},
        {"mode": "lite", "auto_commit": False},
        {"mode": "full", "changelog": True},
    ],
)
def test_retired_mode_and_toggles_fail_validation(config):
    with pytest.raises(policy.PolicyError):
        policy.resolve_config(config)


@pytest.mark.parametrize(
    ("alias", "rung"),
    [("lite", "trunk"), ("full", "branch")],
)
def test_legacy_aliases_resolve_identically_to_their_rung(alias, rung):
    """Legacy names remain aliases of the corresponding current preset."""
    legacy = policy.resolve_config({"mode": alias})
    ladder = policy.resolve_config({"mode": rung})

    assert legacy.mode == alias, "the declared name is preserved verbatim"
    assert ladder.mode == rung
    for key in ("auto_push", "isolation_landing", "worktree_policy", "slot_registry",
                "integration_mode", "session_slots"):
        assert getattr(legacy, key) == getattr(ladder, key)


def test_lane_rung_pins_every_toggle_without_further_keys():
    resolved = policy.resolve_config({"mode": "lane"})

    assert resolved.worktree_policy == "always"
    assert resolved.slot_registry == "atomic"
    assert resolved.integration_mode == "self"
    assert resolved.isolation_landing == "auto"
    # `atomic` is invalid with no slot, so the rung must supply its own capacity.
    assert resolved.session_slots == ("session-1",)


def test_slot_rung_claims_a_persistent_worktree_without_the_state_machine():
    """The middle rung: isolation and a claimed slot, but no lane ceremony."""
    resolved = policy.resolve_config({"mode": "slot"})

    assert resolved.worktree_policy == "always", "work is isolated"
    assert resolved.session_slots == ("session-1",), "the worktree persists between tasks"
    assert resolved.slot_registry == "advisory", "no claims, scope leases, or frozen readiness"
    assert resolved.isolation_landing == "auto", "the branch lands itself"


def test_the_ladder_orders_rungs_by_isolation_strength():
    rungs = [policy.resolve_config({"mode": name}) for name in
             ("trunk", "branch", "slot", "lane")]
    policies = [r.worktree_policy for r in rungs]
    registries = [r.slot_registry for r in rungs]

    assert policies == ["concurrent", "concurrent", "always", "always"]
    assert registries == ["advisory", "advisory", "advisory", "atomic"]


def test_explicit_keys_still_override_their_rung():
    resolved = policy.resolve_config(
        {"mode": "lane", "integration_mode": "hybrid", "auto_push": False,
         "session_slots": ["session-1", "session-2"]}
    )

    assert resolved.integration_mode == "hybrid"
    assert resolved.auto_push is False
    assert resolved.session_slots == ("session-1", "session-2")
    assert resolved.slot_registry == "atomic", "unnamed keys still come from the rung"


def test_unknown_mode_names_the_rungs_and_the_aliases():
    with pytest.raises(
        policy.PolicyError,
        match=r"branch, lane, slot, trunk \(aliases: full, lite\)",
    ):
        policy.resolve_config({"mode": "strict"})


def test_explicit_always_worktree_policy_is_preserved():
    resolved = policy.resolve_config({"mode": "lite", "worktree_policy": "always"})

    assert resolved.worktree_policy == "always"


def test_atomic_task_lane_configuration_is_resolved():
    resolved = policy.resolve_config(
        {
            "mode": "lite",
            "worktree_policy": "always",
            "session_slots": ["session-1", "session-2"],
            "slot_registry": "atomic",
            "integration_mode": "hybrid",
        }
    )
    assert resolved.session_slots == ("session-1", "session-2")
    assert resolved.slot_registry == "atomic"
    assert resolved.integration_mode == "hybrid"


def test_atomic_registry_requires_a_configured_slot():
    with pytest.raises(policy.PolicyError, match="requires at least one"):
        policy.resolve_config({"mode": "lite", "slot_registry": "atomic"})


@pytest.mark.parametrize(
    ("current", "change", "expected"),
    [
        ("v0.4.2", "fix", "v0.4.3"),
        ("v0.4.2", "feature", "v0.5.0"),
        ("v0.4.2", "breaking", "v0.5.0"),
        ("v1.4.2", "breaking", "v2.0.0"),
        ("v0.9.3", "stability", "v1.0.0"),
    ],
)
def test_semver_classification(current, change, expected):
    assert policy.bump_version(current, change) == expected


@pytest.mark.parametrize(
    ("current", "change", "expected"),
    [
        ("1.4.2", "fix", "1.4.3"),
        ("1.4.2", "feature", "1.5.0"),
        ("1.4.2", "breaking", "2.0.0"),
        ("0.4.2", "breaking", "0.5.0"),
    ],
)
def test_unprefixed_semver_classification(current, change, expected):
    assert policy.bump_version(current, change) == expected


@pytest.mark.parametrize(
    ("current", "change", "expected"),
    [
        ("0.0.0.9000", "fix", "0.0.1"),
        ("0.0.0.9000", "feature", "0.1.0"),
        ("0.4.2.9007", "breaking", "0.5.0"),
        ("1.4.2.9000", "breaking", "2.0.0"),
    ],
)
def test_r_package_release_targets_ignore_development_component(
    current, change, expected
):
    assert policy.bump_version(current, change, scheme="r-package") == expected


def test_r_package_release_to_development_and_important_feature_transitions():
    assert policy.development_version("1.4.2") == "1.4.2.9000"
    assert policy.development_version("1.4.2.9000") == "1.4.2.9000"
    assert policy.development_version("1.4.2.9000", important=True) == "1.4.2.9001"


@pytest.mark.parametrize(
    ("value", "scheme"),
    [
        ("v1.2.3", "r-package"),
        ("1.2.3.9000", "semver"),
        ("1.2.3.8999", "r-package"),
        ("01.2.3", "semver"),
    ],
)
def test_malformed_or_cross_scheme_versions_fail(value, scheme):
    with pytest.raises(policy.PolicyError, match="invalid"):
        policy.validate_carrier_state(value, scheme=scheme)


def test_pre_1_breaking_plan_preserves_breaking_label():
    plan = policy.release_plan(
        configured(),
        "example",
        "v0.4.2",
        "breaking",
        explicit_request=True,
    )

    assert plan["target"] == "v0.5.0"
    assert plan["change"] == "breaking-pre-1.0"
    assert plan["owner_approval_required"] is False


def test_first_stable_and_later_major_require_owner_approval():
    first_stable = policy.release_plan(
        configured(), "example", "v0.9.3", "stability", explicit_request=True
    )
    later_major = policy.release_plan(
        configured(), "example", "v1.4.2", "breaking", explicit_request=True
    )

    assert first_stable["owner_approval_required"] is True
    assert later_major["owner_approval_required"] is True


def test_ordinary_commit_does_not_open_manual_release():
    plan = policy.release_plan(configured(), "example", "v0.4.2", "feature")

    assert plan == {
        "adapter": "example",
        "scheme": "semver",
        "release_due": False,
        "current": "v0.4.2",
        "planned_paths": [],
    }


def test_plan_can_touch_only_declared_carrier_and_history():
    plan = policy.release_plan(
        configured(), "example", "v0.4.2", "fix", explicit_request=True
    )

    assert plan["planned_paths"] == [
        "skills/example/SKILL.md",
        "skills/example/HISTORY.md",
    ]


@pytest.mark.parametrize(
    "cadence,signal",
    [("milestone", "milestone"), ("qualifying-change", "qualifying_change")],
)
def test_non_manual_cadence_uses_only_its_declared_signal(cadence, signal):
    kwargs = {signal: True}
    plan = policy.release_plan(
        configured(cadence=cadence), "example", "v0.4.2", "feature", **kwargs
    )

    assert plan["release_due"] is True


@pytest.mark.parametrize(
    "raw,match",
    [
        ({"mode": "lite", "versoining": {}}, "unknown keys: versoining"),
        (
            {
                "versioning": {
                    "cadence": "manual",
                    "adapters": [adapter(carier="SKILL.md#frontmatter.version")],
                }
            },
            "unknown keys: carier",
        ),
        (
            {
                "versioning": {
                    "cadence": "continuous",
                    "adapters": [adapter()],
                }
            },
            "versioning.cadence",
        ),
        (
            {
                "versioning": {
                    "cadence": "manual",
                    "adapters": [adapter(), adapter()],
                }
            },
            "duplicate ids",
        ),
        (
            {
                "versioning": {
                    "cadence": "manual",
                    "adapters": [adapter(type="python-package")],
                }
            },
            "type 'python-package' is unavailable",
        ),
        (
            {
                "versioning": {
                    "cadence": "manual",
                    "adapters": [adapter(scheme="calver")],
                }
            },
            "scheme must be one of",
        ),
        (
            {
                "versioning": {
                    "cadence": "manual",
                    "adapters": [
                        {
                            key: value
                            for key, value in adapter().items()
                            if key != "scheme"
                        }
                    ],
                }
            },
            "missing required keys: scheme",
        ),
    ],
)
def test_unknown_or_unsafe_configuration_fails_clearly(raw, match):
    with pytest.raises(policy.PolicyError, match=match):
        policy.resolve_config(raw)


def test_missing_and_mismatched_carriers_fail():
    with pytest.raises(policy.PolicyError, match="carrier is missing"):
        policy.validate_carrier_state(None)
    with pytest.raises(policy.PolicyError, match="does not match"):
        policy.validate_carrier_state("v0.3.0", ["v0.2.0", "v0.4.0"])


def test_matching_carrier_uses_highest_history_version_not_row_order():
    assert (
        policy.validate_carrier_state("v0.4.0", ["v0.4.0", "v0.2.0", "v0.3.0"])
        == "v0.4.0"
    )


def test_r_carrier_history_orders_release_and_development_states():
    assert (
        policy.validate_carrier_state(
            "1.4.2.9000",
            ["1.4.1", "1.4.2", "1.4.2.9000"],
            scheme="r-package",
        )
        == "1.4.2.9000"
    )


def test_brain_role_adapter_type_is_available():
    resolved = configured(
        adapters=[
            adapter(
                id="academic-writer",
                type="brain-role",
                root="artifacts/agents",
                carrier="academic-writer.md#frontmatter.version",
                history="_history/academic-writer.md",
                apply="role-design:brain-role",
                validate="role-maintenance:brain-role",
            )
        ]
    )

    assert resolved.versioning.adapters[0].type == "brain-role"


def test_script_runs_as_a_standalone_subprocess_for_classification():
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "bump", "v0.4.2", "breaking"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert run.returncode == 0, run.stderr
    assert '"target": "v0.5.0"' in run.stdout


def test_script_runs_as_a_standalone_subprocess_for_r_development_state():
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "development", "1.4.2"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert run.returncode == 0, run.stderr
    assert '"target": "1.4.2.9000"' in run.stdout


def test_r_package_plan_uses_declared_scheme_and_confined_paths():
    plan = policy.release_plan(
        configured(
            adapters=[
                adapter(
                    id="r-package",
                    type="command",
                    scheme="r-package",
                    root=".",
                    carrier="DESCRIPTION#Version",
                    history="NEWS.md",
                    apply=["Rscript", "tools/version.R", "apply"],
                    validate=["Rscript", "tools/version.R", "validate"],
                )
            ]
        ),
        "r-package",
        "1.4.2.9000",
        "fix",
        explicit_request=True,
    )

    assert plan["scheme"] == "r-package"
    assert plan["target"] == "1.4.3"
    assert plan["planned_paths"] == ["DESCRIPTION", "NEWS.md"]


CONFIG_DOC = Path(__file__).parents[1] / "references" / "configuration.md"


def test_documented_rungs_match_presets():
    """The ladder's prose surfaces must list exactly the rungs PRESETS defines.

    `PRESETS` is the behavioral source, but a reader consults whichever prose
    surface is nearest -- and the schema comment is copied verbatim into every
    repo's `.git-workflow.yml`, so a rung missing there is invisible at the
    moment of choosing. See `references/configuration.md` under
    *Adding a rung is four edits, not one*.
    """
    rungs = set(policy.PRESETS)
    doc = CONFIG_DOC.read_text(encoding="utf-8")

    comment = re.search(r"^mode: \w+\s+# (.+?)\s+\(ladder", doc, re.M)
    assert comment, "schema comment lost its `mode:` line"
    documented = {name.strip() for name in comment.group(1).split("|")}
    assert documented == rungs

    header = re.search(r"^\| Toggle \|(.+)\|$", doc, re.M)
    assert header, "ladder table lost its header row"
    tabled = set(re.findall(r"`(\w+)`", header.group(1)))
    assert tabled == rungs

    skill = (CONFIG_DOC.parents[1] / "SKILL.md").read_text(encoding="utf-8")
    body = re.search(r"^\| Mode \|.+?\n\|[-| ]+\|\n((?:\|.+\n)+)", skill, re.M)
    assert body, "SKILL.md lost its Configuration mode table"
    listed = {row.split("|")[1].strip().strip("`") for row in body.group(1).splitlines()}
    assert {name.split("`")[0].strip() for name in listed} == rungs
