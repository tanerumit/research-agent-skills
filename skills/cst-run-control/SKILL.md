---
name: cst-run-control
description: >
  Use when a climate-stress-test run must emit, validate, or resume a run
  manifest under a managed project root. Trigger when run intent, capability
  slots, a typed stage graph, canonical digests, `intent_hash`, namespace
  claims, fencing tokens, attempts, checkpoints, quarantine, or conformance
  vectors appear. Invoke when concurrent runs must be coordinated, an
  interrupted run resumed, or a Snakemake or manual adapter written against the
  contract. Not for CST method or stage rationale — use `climate-stress-testing`;
  not for environment pinning or lock files — use `reproducible-computing`.
theme: climate-risk
version: v0.1.0
---

# CST Run Control

## Scope

The scheduler-agnostic operational contract a climate-stress-test (CST) run must
satisfy: capability-slot bindings, the two-record run manifest, canonical digests
and run identity, atomic namespace claiming, fenced single-writer publication,
the state and attempt machine, checkpoint reuse and resume, and the two
conformance levels with their validity profiles. It governs what a run records
about itself so it can be identified, claimed, fenced, audited, and resumed
identically by a manual workspace, a Snakemake workflow, or a future service.

This is a skill, not a role: the records it governs are written by several roles
— the architect emits intent, `model-builder` opens attempts and produces
checkpoints, `model-validator` supplies validation records,
`stress-test-analyst` publishes typed products, `python-engineer` implements
adapters — so the protocol belongs to shared reference material rather than to
one role body.

The contract prescribes semantics, never mechanism. It is the operational
specification of ADR 0022 (*Use capability slots and a scheduler-agnostic
resumable CST run contract*), which remains the decision of record and the
rationale; this skill does not amend or re-litigate it.

## Non-Goals

- Use `climate-stress-testing` for the scientific stage ordering and why it
  holds. This skill owns only the machine-checkable encoding of that ordering.
- Use `robustness-metrics` for metric selection, computation, and
  interpretation; it appears here only as a slot binding.
- Use `reproducible-computing` for environment pinning, lock files, task
  runners, and publication supplements.
- Use `scientific-workflows` for cross-engine pipeline hygiene not specific to
  this contract — fixture design, smoke gates, source/cache/output separation.
- Use `snakemake` and `python-engineer` for rule mechanics, profiles, and
  wildcards. This skill states what an adapter must realize, not how.
- Avoid naming any web stack, service API, scheduler, queue, storage engine, or
  lock implementation as required.

## Operating Rules

- Treat applicability as locational, not situational: every run whose
  `output_namespace` lies under a managed project root carries a manifest and
  holds a namespace claim, regardless of who launched it or whether another run
  is active. Runs outside every managed root are unaffected.
- Write the manifest as two separately serializable records joined by `run_id` —
  immutable `run-intent` and mutable `run-state`. Freeze the intent when the run
  first enters `ready`, and never mutate it afterwards.
- Include every capability slot in `capability_bindings`, or mark it
  `not_applicable` with a reason. Each binding records an immutable revision (a
  commit SHA, content digest, or immutable registry digest), a delegated owner,
  and a `validation_authority`. Reject a mutable tag, branch name, or version
  range as a revision.
- Read validation authority off the intent's declared binding rather than
  inferring it from execution ownership, so every conforming implementation
  accepts and rejects the same checkpoints.
- Compute `config_hash`, `scientific_design_hash`, and `intent_hash` under the
  `canonicalization_id` the intent declares, and reproduce that
  `schema_version`'s conformance vectors before exchanging manifests with
  another adopter.
- Validate the CST stage ordering as reachability over the declared typed stage
  graph. `bottom_up: true` is required but never sufficient, and the check
  audits the declaration, not the bytes a component actually read.
- Apply one atomic compare-and-set at the project-root claim authority to claim
  `output_namespace`, excluding exact, ancestor, and descendant overlaps in that
  one operation. Fail planning with `namespace_claimed` rather than proceeding
  on an observation that the namespace looked empty.
- Apply every state and attempt transition as a single compare-and-set against
  the exact `state_revision` observed. Re-read and re-evaluate preconditions
  after a lost CAS instead of retrying blindly.
- Write output bytes into attempt-private staging, seal them into the
  namespace's content-addressed object store, and publish them by one
  token-checked inventory compare-and-set. Treat a direct executor write into
  the active namespace as non-conforming.
- Resolve current artifacts through the output inventory and verify their
  digests. Never resolve them by listing the namespace; a materialized path view
  is a derived convenience, never authoritative.
- Verify a checkpoint against every reusability condition before reusing it.
  Successful file existence never implies validation.
- Evaluate a candidate resume frontier for three properties — individually
  reusable, dependency-consistent, and non-overlapping — and record `resume_mode`
  and `resumed_from_checkpoints` so what a resumed attempt reused stays a
  recorded fact. Quarantine uncovered outputs before the next attempt executes.
- Set `conformance` to `provenance` or `managed` and validate against that
  level's own profile. `provenance` is a distinct schema with its own reduced
  lifecycle, not the `managed` schema with fields left blank.
- Treat a change to the CST stage ordering as a coordinated change: an edit to
  the ordering that `climate-stress-testing` owns forces a matching edit to the
  ordering rules here and a `stage_graph_version` bump in the same change.

## Workflow

1. Confirm the target project root is managed, and confirm its declared claim
   discipline and any case or Unicode folding it declares.
2. Author `run-intent`: identifiers, `conformance` level, `capability_bindings`
   with revisions/owners/authorities, typed `inputs`, `scientific_design` with
   its `stage_graph`, `resource_request`, and `resume_policy`.
3. Compute the three digests under the declared `canonicalization_id` and
   reproduce the schema version's conformance vectors.
4. Run the level's validity profile, then claim `output_namespace` by CAS and
   record `planned → ready`.
5. Execute under the `managed` lifecycle — open an attempt, mint a fencing
   token, publish through write/seal/inventory-CAS — or record a single terminal
   outcome under the `provenance` lifecycle.
6. On failure, quarantine uncovered outputs, evaluate the resume frontier, and
   reopen with `failed → ready` while `attempt < max_attempts`.

## Verification

- Check that the run satisfies every rule of its declared level's validity
  profile; a run failing one rule is invalid, not partially valid.
- Verify that all three digests and every input digest recompute, and that the
  validator reproduces the schema version's conformance vectors.
- Check the stage graph against all six ordering rules evaluated as reachability,
  with every consumed input declared as a typed edge and no artifact carrying two
  `input_role`s.
- Verify that no artifact in the namespace is uncovered under the level's own
  coverage definition.
- Audit `run-state` for transition legality: monotonic `state_revision` and
  `attempt`, append-only attempt records, and a live fencing token on any active
  attempt.
- Report residual risk explicitly. ADR 0022 records five known limitations this
  contract does not close — orphaned resource claims, tombstone release, declared
  rather than observed bottom-up compliance, configuration leakage into
  `scientific_design_hash`, and validation records with no normative collection.
- Escalate to the `project_id` owner rather than repairing in place when a run
  fails validity in a way no legal transition can fix — an orphaned resource
  claim, a tombstone awaiting release, or a manifest whose intent no longer
  matches its state.

## Output

State the run's `run_id`, `conformance` level, the three digests, the claimed
`output_namespace`, the current `state`/`state_revision`/`attempt`, and any
validity rule that fails with the field or edge that failed it. On a resume,
state `resume_mode`, the selected frontier, and what was quarantined.

## References

- `references/manifest-schema.md` — load when authoring or reviewing record
  fields: the two records, the ten capability slots, and resource requests and
  claims (`cst-architect`).
- `references/stage-graph.md` — load when declaring or checking a stage graph:
  node/edge typing, the `input_role` vocabulary, and the six ordering rules
  (`cst-architect`, `stress-test-analyst`).
- `references/canonicalization.md` — load before computing or verifying any
  digest: the `cst-canon/1` rules and which fields enter which digest.
- `references/namespace-claims.md` — load before claiming, releasing, or
  diagnosing a namespace: canonical keys, overlap, the two claim disciplines,
  and tombstones.
- `references/state-transitions.md` — load before applying a state or attempt
  transition, or recovering an interrupted one (`model-builder`).
- `references/publication-fencing.md` — load before publishing an output
  artifact or checkpoint, or diagnosing a superseded writer (`model-builder`,
  `stress-test-analyst`).
- `references/resume.md` — load when judging checkpoint reusability or selecting
  a resume frontier (`model-validator`, `model-builder`).
- `references/conformance.md` — load when choosing a level, declaring a root
  managed, importing legacy outputs, or running a validity profile. It also
  carries the reduced `provenance` lifecycle, which has no `running` state, no
  attempts, and no `failed → ready`.
- `references/conformance-vectors.md` — load when writing or verifying vectors,
  or implementing an adapter (`python-engineer`).
