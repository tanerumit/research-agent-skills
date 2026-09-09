# States, attempts, and transitions

Load before applying a state or attempt transition, or when recovering from an
interrupted one. This file defines the `managed` lifecycle; a `provenance` run
follows the reduced lifecycle in `references/conformance.md`.

## The state set

The only states are `planned`, `ready`, `running`, `succeeded`, `failed`, and
`cancelled`:

`planned → ready → running → succeeded | failed`, with `failed → ready` allowed
only when `resume_policy` is not `never` and `attempt < max_attempts`, and
`cancelled` reachable from any non-terminal state. `succeeded` and `cancelled`
are terminal; further work requires a new child run.

## Every transition is a single conditional write

`run-state` carries a monotonically increasing `state_revision`. Apply every
transition as one atomic compare-and-set against the exact `state_revision` the
writer read: all of the transition's field changes apply together or none do,
and the write fails if `state_revision` has advanced. A writer that loses the
CAS re-reads and re-evaluates its preconditions; it never retries blindly.

The transition, not its constituent field updates, is therefore the unit of
atomicity. There is no observable moment in which `attempt` has been incremented
but the attempt record has not been appended, in which `state` is `running` with
no executor, or in which two executors have allocated the same next attempt
number — the second CAS fails. Adopters realize this with the same class of
primitive as the namespace claim.

## Transition operations

| Transition | Preconditions | Postconditions, applied atomically |
| --- | --- | --- |
| `planned → ready` | every validity check passes; the namespace claim is held by this `run_id`; intent frozen and `intent_hash` computed | `state = ready`; intent immutable from here; `state_revision` incremented |
| `ready → running` | `state = ready`; `attempt < max_attempts`; required resource claims acquired | `attempt` incremented (it is `0` before the first attempt); a **new** `fencing_token` minted, strictly greater than every token previously issued for this run; an attempt record appended carrying `attempt`, `executor_id`, `started_at`, `resource_allocation`, `resume_mode`, that attempt's `fencing_token`, and — when resuming — `resumed_from_checkpoints`; `state = running` |
| `running → succeeded` | `state = running`; the writer presents the current `fencing_token`; all declared outputs present with recorded digests; every applicable slot's validation record present and passing | attempt closed with `outcome = succeeded` and `ended_at`; output inventory finalized; `state = succeeded`; fencing token retired |
| `running → failed` | `state = running`; the writer presents the current `fencing_token`, **or** an authorized `owner_id` closes an abandoned attempt | attempt closed with `outcome = failed`, `ended_at`, and structured `failure` (`reason`, `stage_id`, `detail`); fencing token retired; `state = failed` |
| `failed → ready` | `resume_policy ≠ never`; `attempt < max_attempts`; uncovered outputs quarantined | `state = ready`; `state_revision` incremented |
| any non-terminal `→ cancelled`, **no artifacts** | requested by an authorized `owner_id`; the output inventory is empty and the namespace is verified free of attempt products | any open attempt closed with `outcome = cancelled`; fencing token retired; resource claims released; namespace claim released; `state = cancelled` |
| any non-terminal `→ cancelled`, **artifacts exist** | requested by an authorized `owner_id` | any open attempt closed with `outcome = cancelled`; fencing token retired; resource claims released; namespace claim converted to a **tombstone** bound to this `run_id`; `state = cancelled` |

Attempt records are append-only; a closed attempt is never rewritten. Explicit
cancellation is available from `planned` and `ready` as well as `running`, so a
run abandoned before execution reaches a terminal state rather than lingering as
an un-releasable namespace claim.

## Recovery from an interrupted transition

Because each transition is a single CAS, an interrupted transition either
committed or did not, and recovery is a re-read: observe `state_revision` and
take the recorded state at face value. Two residual cases are defined
explicitly:

- **An open attempt whose executor is gone.** `state = running` with an unclosed
  attempt record. Only an authorized `owner_id` may close it, as `failed` with
  reason `interrupted`, which retires the fencing token in the same atomic
  transition. Never infer this from a timeout.
- **Artifacts with no live provenance.** Any artifact in the output namespace
  whose recorded publishing `fencing_token` is absent, retired, or lower than
  that of the most recent successful attempt is **uncovered**, and must be
  quarantined at the next `failed → ready`.

Staleness *detection* — deciding an attempt is abandoned — remains an adopter
concern and may be a human judgement. Staleness *consequences* are not, because
token retirement is contractual: once the owner closes the abandoned attempt, a
previously live executor can no longer publish anything.
