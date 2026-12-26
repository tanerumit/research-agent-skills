"""Bounded maintenance requires complete, candidate-pinned eligibility evidence."""
# covers: skills/git-workflow/scripts/maintenance_landing.py
import importlib.util
import json
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("maintenance_landing", Path(__file__).parents[1] / "maintenance_landing.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_eligibility_refuses_changed_scope_or_unresolved_findings(tmp_path: Path) -> None:
    path = tmp_path / "eligibility.json"
    value = {"schema_version": 1, "source_sha": "source", "target_sha": "target",
             "paths": ["module.py"], "verification_command": "pytest", "result": "Repaired",
             "evidence": "task verification", "attestations": dict.fromkeys(MODULE.ATTESTATIONS, True)}

    def validate():
        path.write_text(json.dumps(value), encoding="utf-8")
        return MODULE.validate(path, source="source", target="target", paths=["module.py"], verify="pytest")

    assert validate() == value
    value["source_sha"] = "old"
    with pytest.raises(ValueError, match="stale"):
        validate()
    value["source_sha"] = "source"
    value["attestations"]["no_public_behavior_or_api_change"] = False
    with pytest.raises(ValueError, match="owner approval"):
        validate()
    value["attestations"]["no_public_behavior_or_api_change"] = True
    value["paths"].append("extra.py")
    with pytest.raises(ValueError, match="scope"):
        validate()
