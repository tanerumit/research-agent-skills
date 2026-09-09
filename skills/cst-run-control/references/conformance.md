# Conformance levels, adoption, and validity profiles

Load when choosing a conformance level, declaring a project root managed,
importing legacy outputs, or running a validity profile.

## The objective adoption trigger

Applicability is not decided by whether an operator judges a run to be
"concurrently managed". That test is circular — an unmanaged manual run has
neither the states nor the enforcement point the test refers to — and it permits
a mixed estate in which legacy and managed runs collide unseen. The trigger is
locational:

> **Every run whose `output_namespace` lies under a managed project root must
> hold a namespace claim — regardless of how it is launched, by whom, or whether
> any other run is active at the time.**

A project root becomes *managed* by an explicit recorded declaration from its
`project_id` owner. From that moment the rule is objective and checkable by
inspecting the root, not by inferring operator intent. Consequences:

- A manual launch into a managed root is either a conforming run or a violation.
  There is no third category of "still isolated enough".
- Pre-existing outputs must be **imported or evicted before** a root is declared
  managed. An import registers a minimal `run-intent`/`run-state` pair at the
  `provenance` level, marked as an import, and claims the namespace those outputs
  occupy, so legacy results stay readable and citable while their namespaces stop
  being claimable by new runs. Outputs that cannot be imported move out of the
  managed root.
- Runs outside every managed project root are unaffected and need no manifest.

## The two levels

| Level | Requires | Permits |
| --- | --- | --- |
| `provenance` | full `run-intent` with all three digests and the stage graph; an atomic namespace claim; a `run-state` recording the terminal outcome and the output inventory with provenance-level publication records | omitting attempts, checkpoints, fencing, resource claims, and resume; `resume_policy` must be `never` |
| `managed` | everything in `provenance`, plus CAS state transitions, fencing tokens, attempt records, managed publication records, resource claims, and checkpoint validation | resume, retries, and concurrent operation |

Each level has its **own state schema and validity profile**. `provenance` is not
the `managed` schema with fields left blank: the managed publication rules
(attempt numbers, fencing tokens, token-based coverage) cannot be satisfied by a
run that has none of those concepts, and requiring them would force adopters to
reject every provenance manifest or invent incompatible synthetic tokens.

**Publication records are level-specific.** At `managed`, an inventory entry
records the artifact digest plus the `attempt` and `fencing_token` that published
it, and the fencing, staged-publication, and uncovered-artifact rules apply in
full. At `provenance` there are no attempts and no tokens: an entry records the
artifact digest, the publishing `executor_id` (or `owner_id`), and
`published_at`, and **coverage is defined by the claim, not by a token** — an
artifact is covered when it appears in the terminal inventory written by the
holder of the namespace claim. The same validity sentence holds at both levels —
no artifact in the namespace may be uncovered — evaluated under the level's own
coverage definition.

**The lifecycle is level-specific.** A `provenance` run moves
`planned → ready → succeeded | failed | cancelled`: the same planning checks and
the same namespace-claim precondition gate `ready`; execution itself is
unrecorded; a single final terminal write records the outcome and the complete
inventory. There is no `running` state, no attempt counter, and no
`failed → ready` — `failed` is terminal at this level.

The **namespace claim is required at both levels**. That single requirement is
what makes the estate collision-safe even where provenance-only single runs
persist, because every namespace in a managed root has exactly one recorded
owner. A `provenance` run cannot resume; upgrading it to `managed` requires a new
`run_id`.

## Validity profiles

A run is valid only when every rule of its profile holds. The core profile
applies at both levels; the concurrency profile applies additionally at
`managed`.

**At both levels:**

- the `schema_version`, `canonicalization_id`, and `conformance` level are
  supported, identifiers are present, and the state's `run_id`/`intent_hash`
  match the immutable intent;
- every capability slot is bound or explicitly `not_applicable` **with a
  reason**, and every binding records an immutable revision, a delegated owner,
  and a `validation_authority`;
- `config_hash`, `scientific_design_hash`, `intent_hash`, and every input digest
  recompute under the declared canonicalization, and the validator reproduces
  that `schema_version`'s conformance vectors;
- the namespace claim is held by this `run_id` and was acquired by
  compare-and-set before `ready`;
- the `stage_graph` satisfies all six ordering rules evaluated as reachability,
  every input a stage consumes is declared as a typed edge, no `overlay_input`
  artifact is declared as consumed by anything other than `projection_overlay`,
  and no artifact carries two `input_role`s. `bottom_up: true` is required but
  never sufficient, and this check audits the declaration, not the execution;
- every artifact in the output inventory carries its level's publication record,
  and no artifact in the namespace is uncovered under that level's coverage
  definition.

**Additionally at `managed`:**

- no two concurrently held resource claims conflict under the access-mode matrix,
  every capacity-bearing claim was admitted by its `capacity_authority`'s atomic
  compare-and-set, the aggregate quantity of live claims for each `resource_id`
  remains within its declared capacity, and every claim an active attempt relies
  on is recorded;
- state and attempt transitions are legal, each was applied as a single CAS
  against the observed `state_revision`, attempts are monotonic and within
  policy, and an active attempt has an executor, an allocation record, and a live
  fencing token;
- every published artifact was promoted through the token-checked publication
  step — never written directly into the active namespace;
- every reused checkpoint satisfies all reusability conditions, including
  `environment_digest`, complete `dependency_closure`, a dependency-consistent
  and non-overlapping resume frontier, and a passing `validation` record from the
  declared `validation_authority`.

## Adopters

- **Manual workspace.** Store one intent and one state YAML/JSON file beside the
  exclusive output directory, claim the namespace by `O_EXCL` creation of a claim
  file, and update transitions explicitly. At `managed`, write each attempt into
  an attempt-private staging directory, seal outputs into the namespace object
  store under their digests, and publish only through the token-checked inventory
  compare-and-set.
- **Snakemake.** Implement the same contract through wrapper/rule adapters.
- **A future service.** Store the records in other media, preserving the same
  fields, digests, immutability boundary, atomic-claim and CAS semantics,
  transition rules, and exportable representation.
