# Checkpoints, quarantine, and the resume frontier

Load when judging whether a checkpoint may be reused, or when selecting the
frontier for a resumed attempt.

## `resume_policy`

One of `never`, `restart_attempt`, or `from_valid_checkpoint`, with a positive
`max_attempts`. `resume_policy` must be `never` at the `provenance` conformance
level.

## What a checkpoint records

A checkpoint is a record carrying:

- `checkpoint_id`;
- the completed `stage_id` with its `stage_interface_version` and the
  `stage_graph_version` under which it ran;
- the `source_attempt` that produced it;
- the producing `capability_binding` revision **and** an `environment_digest`
  over the resolved runtime environment including transitive dependencies;
- a complete `dependency_closure` — every intent-resolved input digest and
  upstream checkpoint the stage actually consumed;
- output digests;
- a `completeness` status (`complete` or `partial`);
- a `validation` record naming the validating authority (`validator_id`), the
  procedure and its version, and the outcome.

## Reusability: all six conditions must hold

1. `stage_graph_version` and `stage_interface_version` match the current intent.
2. Every entry of `dependency_closure` recomputes against the immutable intent or
   against an already-reusable upstream checkpoint.
3. The producing binding revision and `environment_digest` match the intent's
   bindings.
4. `completeness` is `complete`.
5. The referenced artifacts still validate against their digests.
6. The `validation` record carries a passing outcome whose `validator_id`
   matches the `validation_authority` the current intent's binding declares for
   that stage.

Validation authority is never inferred from execution ownership:
`simulation_engine` checkpoints are validated under the `system_model_validation`
slot by `model-validator`, not by the `model-builder` who executed them, and an
automated validator is authorized only when the binding names it with a recorded
identity and procedure version. Because the authority is a declared field of the
immutable intent, the same checkpoint is accepted or rejected identically by
every conforming implementation. Successful file existence never implies
validation.

**Invalidation is explicit and downstream-transitive.** When a checkpoint becomes
unreusable, every checkpoint whose `dependency_closure` reaches it becomes
unreusable in the same evaluation, and the artifacts they cover lose reusable
status together.

## Quarantine before the next attempt

`failed → ready` requires that uncovered outputs, and every output not covered by
a reusable checkpoint, be **quarantined** — moved to a retained but non-active
sub-location of the namespace, or otherwise durably excluded from being read as
current — before the next attempt executes. Quarantine is retention, not
deletion: the failed attempt's products stay auditable.

## Selecting the resume frontier

The new attempt records `resume_mode` (`restart_attempt` or
`from_valid_checkpoint`) and, for the latter, `resumed_from_checkpoints`: the
canonically sorted set (a `set` array under the canonicalization) of checkpoint
IDs forming the **resume frontier**. The stage graph is a DAG, so several
independent branches may each contribute a reusable checkpoint; recording only
one would force a conforming implementation either to recompute reusable branches
or to reuse them without recording that fact — both wrong.

The selected frontier must be:

- **individually reusable** — every member satisfies all six conditions above,
  including, by the transitive-invalidation rule, a fully reusable upstream
  closure;
- **dependency-consistent** — where one member's `dependency_closure` reaches a
  stage another member covers, that closure entry must resolve to the selected
  member, so the frontier never mixes two different checkpoints' versions of one
  stage's output;
- **non-overlapping** — no stage output is supplied by more than one member.

Every artifact the resumed attempt reuses must be covered by a frontier member or
its dependency closure; everything else is recomputed. What a resumed attempt
actually reused therefore remains a recorded fact rather than an inference drawn
from the filesystem. Resume never mutates intent and never reuses an artifact it
cannot verify.

## Known limitation

Validation records have an authority but no normative collection. Every binding
declares a `validation_authority`, and `running → succeeded` requires a passing
validation record for every applicable slot — but the contract defines no
normative collection or serialization for those records, and no coverage rule
tying them to slots and covered artifact or checkpoint digests, least of all for
stages producing no reusable checkpoint. Two conforming adopters can therefore
store mutually unreadable records, and the same run may be provably successful
under one implementation and not provable under another despite matching
validation authorities.
