"""Validate a pinned, explicit eligibility record for bounded maintenance landing."""
from __future__ import annotations

import json
from pathlib import Path

ATTESTATIONS = frozenset({
    "bounded_single_session_repair", "no_public_behavior_or_api_change", "no_schema_change",
    "no_dependency_change", "no_security_or_permission_change", "no_policy_change",
    "no_destructive_change", "no_unresolved_findings", "required_checks_passed",
})


def validate(record: Path, *, source: str, target: str, paths: list[str], verify: str) -> dict:
    """Semantic scope is an author assertion; bind it to the actual checked candidate."""
    value = json.loads(record.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("schema_version") != 1:
        raise ValueError("Invalid maintenance eligibility record")
    if value.get("source_sha") != source or value.get("target_sha") != target:
        raise ValueError("Maintenance record is stale; review the current candidate and target")
    claims = value.get("attestations")
    if not isinstance(claims, dict) or set(claims) != ATTESTATIONS or any(v is not True for v in claims.values()):
        raise ValueError("Maintenance scope is incomplete, expanded or ambiguous; owner approval required")
    if sorted(value.get("paths", [])) != sorted(paths) or not paths:
        raise ValueError("Maintenance changed-path scope disagrees with the record")
    if not verify.strip() or value.get("verification_command") != verify:
        raise ValueError("Maintenance requires its recorded verification command")
    if not all(isinstance(value.get(key), str) and value[key].strip() for key in ("result", "evidence")):
        raise ValueError("Maintenance requires a result and retained verification evidence")
    if any(Path(path).name in {"AGENTS.md", "CLAUDE.md", ".git-workflow.yml"} for path in paths):
        raise ValueError("Policy/instruction changes require ordinary owner approval")
    return value
