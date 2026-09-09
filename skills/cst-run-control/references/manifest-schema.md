# Manifest schema: records, slots, resources

Load when authoring or reviewing the fields of a `run-intent` or `run-state`
record, filling a capability slot, or declaring resource demand.

## The two records

Two separately serializable records joined by `run_id`. `run-intent` becomes
immutable when the run's state first enters `ready`; `run-state` is the only
execution-mutable record.

| Record | Minimum fields and semantics |
| --- | --- |
| `run-intent` | `schema_version`; `canonicalization_id`; globally unique, opaque `run_id`; computed `intent_hash` and `scientific_design_hash`; optional `parent_run_id`; `project_id`; `basin_id`; stable `owner_id`; declared `conformance` level; `created_at`; `capability_bindings` for every slot, each naming its `validation_authority`; resolved `config_hash`; typed `inputs`, each with an `input_hash` and an `input_role`; exclusive `output_namespace`; `scientific_design` including its `stage_graph`; `resource_request`; `resume_policy` |
| `run-state` | `schema_version`; matching `run_id` and `intent_hash`; monotonic `state_revision`; bounded `state`; monotonic `attempt`; `updated_at`; optional `executor_id` and `fencing_token`; actual `resource_allocation`; held `resource_claims`; append-only `attempts`; `checkpoints`; a produced-output inventory recording, per artifact, its digest and the level-specific publication record; structured `failure` when applicable |

`schema_version` selects the field, digest, and transition semantics.
`project_id` and `basin_id` are stable identifiers from their owning systems,
not display labels. Timestamps are UTC RFC 3339 values. `parent_run_id` records
lineage for an explicit fork or rerun and never authorizes output reuse by
itself. Each `inputs` entry identifies the logical input, its `input_role`, and
a content digest; an immutable upstream identifier may supplement but never
replace the checksum, and paths or modification times are never sufficient
identities.

## Capability slots

A fixed set of stable slots covering every result-affecting transformation from
decision framing through robustness evaluation, plus the optional plausibility
overlay. Every run names, for each applicable slot, a component identity (an
executable artifact or a documented procedure) with an immutable revision, a
configuration reference, a delegated owner, and a `validation_authority`. A
binding fills a slot; it never redefines it. Adding a future engine means
binding it to an existing slot, not extending the slot set.

| Stable slot | Responsibility | Current binding | Delegated owner |
| --- | --- | --- | --- |
| `decision_framing` | Fix decision context, indicators, acceptance thresholds, and the scenario-neutral perturbation domain before any run executes | `climate-stress-testing` + `robustness-metrics` procedures at recorded skill versions | `cst-architect` |
| `data_adapter` | Resolve source data and construct engine-ready model/input artifacts | HydroMT with `hydromt_wflow` where Wflow-specific, at pinned package revisions | `model-builder`, gridded/vector prep by `geospatial-data-analyst` |
| `ensemble_generator` | Generate stochastic realizations and systematic temperature × precipitation perturbations across the scenario-neutral domain | `weathergenr` at a pinned package revision | `model-builder` |
| `simulation_engine` | Execute the physical system model | Wflow at a pinned engine revision | `model-builder` |
| `system_model_validation` | Judge simulated behaviour against observations, benchmarks, and declared acceptance criteria | `hydro-model-validation` procedure at its recorded version | `model-validator` |
| `impact_model` | Transform hazards/system outputs into impact outcomes | `not_applicable` — the current hydrological CST evaluates hydrological indicators directly | — |
| `performance_analysis` | Reduce outputs to performance indicators and construct response/exposure surfaces and vulnerability-domain maps | analysis code at a pinned commit, governed by `hydro-indicators` | `stress-test-analyst` |
| `robustness_evaluation` | Score the option × scenario matrix under the named robustness metric and acceptance logic | `robustness-metrics` procedure at its recorded version, plus analysis code at a pinned commit | `stress-test-analyst`, against the metric named by `cst-architect` |
| `projection_overlay` | Prepare projection change factors and overlay plausibility onto an already-constructed response surface | optional; projection ensemble products at fixed dataset revisions, or `not_applicable` | `stress-test-analyst` |
| `orchestrator` | Materialize dependencies, sequence stages, enforce the transition contract, report progress | Snakemake at a pinned workflow revision | `cst-architect`, rule implementation by `python-engineer` |

Both halves of a binding are mandatory. A slot with a revision but no owner
leaves the scientific difference between two runs unaccountable; a slot with an
owner but no revision leaves it unreproducible. Where the capability is software,
the component identity is the package, container, or commit and its immutable
revision; where it is a judgement, the component identity is the governing
procedure document and its version, and the delegated owner is the accountable
role. `not_applicable` requires a reason and is valid only when the run's
declared outputs do not require that capability.

**Validation authority is a separate half of the binding.** The delegated owner
names who executes; it never implies who may validate. Where the stage graph
declares a validation stage covering a slot's outputs, the validation authority
is that validation stage's delegated owner — for `simulation_engine`, the
`system_model_validation` owner `model-validator`, so the `model-builder` who
executes a simulation is never the authority that validates it. For a slot with
no covering validation stage, the binding names either an accountable role with
a recorded procedure and version or an automated validator with a recorded
identity and procedure version.

## Resources

`resource_request` expresses node-local demand in portable quantities (CPU
count, memory bytes, optional wall-time seconds and accelerator count) plus a
list of `shared_resources`. A shared resource is a record, not a bare key:

| Field | Semantics |
| --- | --- |
| `resource_id` | Namespaced stable identifier `<authority>/<name>` (for example `project:rhine/forcing-cache`). Names are comparable only within an authority. |
| `access_mode` | `shared_read`, `shared_write`, or `exclusive`. |
| `quantity`, `unit` | Requested amount and unit where the resource is capacity-limited; omitted for purely exclusive resources. |
| `capacity_authority` | Where total capacity is declared, so oversubscription is decidable rather than a matter of opinion. |
| `claim_scope` | `run`, `attempt`, or a `stage_id` — the interval over which the claim is held. |

Access-mode compatibility for two concurrent claims on the same `resource_id`:

| | `shared_read` | `shared_write` | `exclusive` |
| --- | --- | --- | --- |
| `shared_read` | compatible | conflict¹ | conflict |
| `shared_write` | conflict¹ | conflict¹ | conflict |
| `exclusive` | conflict | conflict | conflict |

¹ Compatible only when the resource's authority explicitly provides the
requisite isolation — snapshot or transactional read semantics for
`shared_read` × `shared_write`, transactional or serialized write coordination
for `shared_write` × `shared_write` — and each benefiting claim records the
granted isolation and its authority reference. `shared_read` × `shared_read` is
the only unconditionally compatible pair; `exclusive` admits no exception.

Capacity is an aggregate property, never a pairwise one: three claims can exceed
a declared capacity even when no pair does, so no pairwise predicate decides
admission. Admit a capacity-bearing claim through one atomic compare-and-set at
the `capacity_authority` over its current holder set and declared capacity — the
same primitive class as the namespace claim. Mode conflicts are mechanically
detectable from two manifests alone; capacity admission is decidable only at the
authority.

Acquisition ordering, queueing, and release stay adopter mechanisms.
`run-state.resource_claims` records what the current attempt actually holds,
together with the `fencing_token` that authorizes it. A read-only input cache is
an input, not a shared resource; a mutable cache is a `shared_write` resource
and must be claimed. `resource_allocation` records what an executor actually
supplied. `owner_id` denotes accountable run ownership; `executor_id` denotes
the human or service performing the current attempt. Neither implies a queue or
scheduler.

**Known limitation.** Claims have admission semantics but no complete lifecycle:
no reservation identity binds a claim to its attempt, nothing rolls a claim back
when the `ready → running` CAS it was acquired for loses, and neither
`running → succeeded` nor `running → failed` releases attempt- or stage-scoped
claims. Reconciling orphaned claims is an operator action this contract neither
defines nor authorizes.
