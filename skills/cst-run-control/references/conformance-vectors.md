# Conformance vectors

Load when writing, verifying, or implementing against the vectors for a
`schema_version`.

Each `schema_version` ships conformance vectors: worked `run-intent` and
`run-state` fixtures with their expected `config_hash`,
`scientific_design_hash`, and `intent_hash`. An adopter that cannot reproduce
the vectors is non-conforming and must not exchange manifests. The vectors are
the executable definition of the canonicalization; the prose in
`references/canonicalization.md` is its rationale.

> **Status — digest values deferred.** The fixture below is a *format* example.
> Its digest fields carry the placeholder `sha256:<deferred>`, not values. Real
> vector digests are produced by the implementation task `t260722c` from a
> running canonicalizer, and are never hand-computed: a wrong hand-computed
> expectation is worse than an absent one, because a correct implementation
> matching the true closed form would be rejected against this document. Any
> value added later must arrive together with the runnable snippet that
> reproduces it and a dated one-line attestation that the snippet was executed.

## Vector directory layout

One directory per vector, named `<schema_version>-<case>`:

```
vectors/
  1-minimal-provenance/
    run-intent.json        # the fixture, pre-canonicalization
    run-state.json
    expected.json          # { "config_hash": ..., "scientific_design_hash": ..., "intent_hash": ... }
    resolved-config.json   # the fully resolved configuration `config_hash` covers
    notes.md               # what this case exercises and why
  1-managed-resume/
    ...
```

`expected.json` is the assertion target; every other file is input. A vector
directory carries no adapter-specific material, so the same directory validates a
manual workspace, a Snakemake adapter, and a service.

**Separate authored inputs from computed outputs.** Only `expected.json` holds
values a canonicalizer computes. Every digest appearing *inside* a fixture —
each `inputs[].input_hash`, each binding `revision`, and any referenced artifact
digest — is an authored input the vector author pins to a real, fixed value
before any expectation is computed. A vector whose fixture still carries a
placeholder digest validates nothing, because the placeholder itself enters the
canonical form and the resulting expectation is an assertion about the
placeholder. Pin the fixture inputs, then compute `expected.json` from them.

## Cases a `schema_version` must cover

- **minimal-provenance** — the smallest valid `provenance` run: all slots bound
  or `not_applicable` with a reason, `resume_policy: never`, no attempts, a
  terminal inventory with provenance publication records.
- **managed-resume** — a `managed` run with two attempts, a fencing token per
  attempt, a checkpoint, and a `resumed_from_checkpoints` frontier of two members
  on independent branches.
- **not-applicable-slot** — `impact_model` bound `not_applicable` with a reason,
  proving the reason is inside the digest.
- **presence** — a field omitted versus the same field explicitly `null`, which
  must produce two different `intent_hash` values.
- **set-ordering** — `inputs` and stage-graph edges supplied in two different
  source orders, which must produce the *same* `intent_hash`; `attempts` supplied
  in two orders, which must not.
- **decimal-string** — a non-integral perturbation quantity carried as a decimal
  string, proving no binary float reaches a hashed field.
- **overlay-rejection** — a stage graph routing an `overlay_input` into
  `performance_analysis`, which the validator must reject at rule 5 rather than
  hash.

## Worked fixture (format only)

Abbreviated `run-intent` for `1-minimal-provenance`. Note the canonicalization
rules it obeys: decimal quantities are strings, the namespace is a POSIX
relative key, revisions are immutable identifiers, and `parent_run_id` is
omitted rather than set to `null`.

```json
{
  "schema_version": 1,
  "canonicalization_id": "cst-canon/1",
  "run_id": "01J9X4V3QK7ZC2N8ME5RTB0000",
  "project_id": "proj:rhine-upper",
  "basin_id": "basin:rhine-upper",
  "owner_id": "role:cst-architect/utaner",
  "conformance": "provenance",
  "created_at": "2026-07-29T09:00:00Z",
  "output_namespace": "runs/rhine-upper-baseline-0001",
  "config_hash": "sha256:<deferred>",
  "scientific_design_hash": "sha256:<deferred>",
  "intent_hash": "sha256:<deferred>",
  "inputs": [
    {
      "logical_name": "observed_climate",
      "input_role": "system_input",
      "input_hash": "sha256:<deferred>"
    }
  ],
  "capability_bindings": {
    "ensemble_generator": {
      "component": "pkg:cran/weathergenr",
      "revision": "sha256:<deferred>",
      "delegated_owner": "model-builder",
      "validation_authority": "model-validator"
    },
    "impact_model": {
      "component": "not_applicable",
      "reason": "run declares no impact outputs; hydrological indicators are evaluated directly"
    }
  },
  "scientific_design": {
    "bottom_up": true,
    "perturbation_domain": {
      "temperature_delta_c": ["0.0", "1.0", "2.0"],
      "precipitation_scale": ["0.80", "1.00", "1.20"]
    },
    "stage_graph": {
      "stage_graph_version": "1.0.0",
      "nodes": [],
      "edges": []
    }
  },
  "resume_policy": "never"
}
```

## Reproduction procedure

The snippet below is the *procedure* an implementation runs to produce
`expected.json`. It is not a record of an executed run, and it asserts no value.
Implementation language here is Python because the two named adapters are
Python; the contract itself is language-neutral, and an R or Julia
implementation reaching different bytes indicates a canonicalizer defect, not a
dialect difference.

**Compute order is load-bearing.** The three digests nest: `config_hash` enters
`scientific_design_hash`, and both enter `intent_hash` as embedded fields of the
intent. Compute them in dependency order and **backfill each result into the
document before hashing the next** — `config_hash`, then
`scientific_design_hash`, then `intent_hash`. Hashing the fixture as shipped
digests the `sha256:<deferred>` placeholders in those slots and yields a value
no conforming implementation reproduces.

```python
# pip install rfc8785
import hashlib
import json
from pathlib import Path

import rfc8785  # RFC 8785 JSON Canonicalization Scheme

# Bindings whose revisions enter `scientific_design_hash`; `orchestrator` is excluded.
SCIENCE_BEARING = (
    "decision_framing", "data_adapter", "ensemble_generator", "simulation_engine",
    "impact_model", "performance_analysis", "robustness_evaluation", "projection_overlay",
)


def digest(document) -> str:
    """sha256 over the RFC 8785 canonical form, per cst-canon/1."""
    return "sha256:" + hashlib.sha256(rfc8785.dumps(document)).hexdigest()


def expected_digests(intent: dict, resolved_config: dict) -> dict:
    """Three digests in dependency order, backfilling each before the next."""
    # Pass 1 — the resolved configuration document, not the source file's bytes.
    config_hash = digest(resolved_config)
    intent["config_hash"] = config_hash

    # Pass 2 — the scientific_design subtree, plus config_hash, plus the
    # science-bearing bindings with revisions, plus the typed inputs.
    design_subject = {
        "scientific_design": intent["scientific_design"],
        "config_hash": config_hash,
        "capability_bindings": {
            slot: binding
            for slot, binding in intent["capability_bindings"].items()
            if slot in SCIENCE_BEARING
        },
        "inputs": intent["inputs"],
    }
    scientific_design_hash = digest(design_subject)
    intent["scientific_design_hash"] = scientific_design_hash

    # Pass 3 — the whole intent with both digests now populated, excluding
    # `run_id`, `created_at`, and `intent_hash` itself.
    intent_subject = {
        k: v
        for k, v in intent.items()
        if k not in {"run_id", "created_at", "intent_hash"}
    }
    return {
        "config_hash": config_hash,
        "scientific_design_hash": scientific_design_hash,
        "intent_hash": digest(intent_subject),
    }


vector = Path("vectors/1-minimal-provenance")
intent = json.loads((vector / "run-intent.json").read_text(encoding="utf-8"))
config = json.loads((vector / "resolved-config.json").read_text(encoding="utf-8"))

print(json.dumps(expected_digests(intent, config), indent=2))  # -> expected.json
```

Before running it, apply the `cst-canon/1` rules the snippet does not itself
enforce: reject binary floats in hashed fields, NFC-normalize strings, sort every
`set` array by its schema-declared sort key, drop `secret` fields, and inline
configuration includes by content. A canonicalizer that skips those steps will
produce stable but non-conforming digests.

## Regenerating a vector

Regenerate vectors only alongside a `schema_version` or `canonicalization_id`
change, never to make a failing adapter pass. A vector whose expected digests
change without a schema version change is a silent contract break: adopters that
already validated against the old values become non-conforming with no signal.
