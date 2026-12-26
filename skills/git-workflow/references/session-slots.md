# Reusable sessions and task coordination modes

Load when repeated worktree setup is expensive, concurrent sessions need neutral capacity, or a repository enables `slot_registry: atomic`.

A **session** is persistent reusable capacity: a linked worktree with no permanent branch. The worktree, environment, caches, and copied fixtures survive. An advisory session keeps one short-lived branch for the user's batch of follow-up tasks; an atomic task gets its own branch. Both registry modes use the same `task-*` lifecycle. `slot_registry: advisory` coordinates allocation by convention; `atomic` adds a non-expiring filesystem claim and legal state machine. The older `slot-*` verbs and `--slot` flag are retired.

## Choose sessions for setup cost, atomic mode for enforced ownership

Start with one slot when setup is costly; add capacity after observed overlap. Use disposable task worktrees when setup is cheap. Use standing lanes when history shows durable, disjoint path ownership. Do not use a session slot and a standing lane for the same capacity.

One slot is the default capacity, which is what `mode: slot` and `mode: lane` both supply. The `trunk` and `branch` rungs pair `worktree_policy: concurrent` with an advisory registry for same-session continuity when there is no concurrent writer. `mode: slot` is the rung built on this file: it pairs `worktree_policy: always` with an advisory registry, so every modifying task works in a claimed persistent worktree while wrong-session writes, scope overlap, and readiness drift stay unprevented — a checked-out task branch means occupied, even when clean. The `lane` rung pairs `worktree_policy: always` with an atomic registry when those protections justify a fresh task session for every modifying task. Independent admission is a separate choice on top of either — see `integration_mode` in `configuration-options.md`.

Registered sessions use neutral names such as `session-1`. Their canonical path is `<workspace>/.worktrees/<repo>/<session>`, preserving the external worktree root. Create each session once and verify its environment:

```text
python <git-workflow-dir>/scripts/worktree-session.py session-create --session session-1 --base <trunk>
```

## Atomic registry contract

Enable the task-oriented lifecycle with:

```yaml
mode: lane                          # pins always + atomic + self + one slot
session_slots: [session-1, session-2]   # raise capacity after observed overlap
integration_mode: hybrid            # optional: restore independent admission
```

The registry lives at `<common-git-dir>/agent-slots/v1/`, shared by every worktree and absent from commits. Slot allocation uses atomic directory creation. State updates use a short-lived mutex and write-to-temporary plus `os.replace`. A corrupt, partial, or locked entry is unavailable until explicit recovery; it is never interpreted as free capacity.

Claims do not expire. Age, PID, and host metadata help diagnosis but never authorize reuse. This trades automatic recovery for protection against a live but quiet session being mistaken for idle. Use `task-status` to inspect and `task-recover` to resolve a stale claim.

The legal lifecycle is:

`EMPTY → CLAIMED → OCCUPIED → READY → INTEGRATING → CLEANING → EMPTY`

`QUARANTINED` is a conservative stop from inconsistent occupied state. It has no automatic exit. `INTEGRATION_HOLD` is repository-wide and blocks later allocation/integration until explicit recovery records what repaired the failed target.

## Registry migration

Before switching an existing advisory pool to atomic, load `session-migration.md` and complete its quiescent cutover procedure.

## Task-oriented command surface

In advisory mode a modifying request authorizes a clean, detached configured session to claim itself with `python <git-workflow-dir>/scripts/worktree-session.py task-start --task <task> --session <name> --base <trunk> --no-launch` (a script verb, not a command on PATH). Use `task-start` to create the branch and occupy the session together, not a separate manual `git branch` step. Advise the owner when a follow-up is substantially unrelated; the owner decides whether to switch sessions.

Before running `task-start`, `task-scope`, or `task-resume`, or advising how a lane is started, scoped, or resumed, load `session-lifecycle.md`: launch flags, `--base` resolution, path-scope grammar, per-mode resume semantics, and advisory occupancy. Invariant: under advisory, stay in the claimed session and branch across follow-up tasks until the user asks to switch or land; completing a task authorizes landing only where repository instructions grant standing landing authority for session work, and never authorizes pushing.

A session command is required rather than optional. Printing the token would let a running conversation adopt a lane, and the write guard honors only the token injected into the session that was launched into it — a lane is entered by being launched into, never by being told a secret.

Freeze a clean, committed branch:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-done \
  --validation "<checks and result>" [--risk <flag>]
```

In both modes, `task-done` requires a clean committed task branch and reports the validation summary. Advisory mode derives readiness without persisting state, freezing the branch, or revoking write access — and `task-land` re-derives every condition `task-done` checks, so under advisory `task-done` is a checkpoint for reporting validation or parking a finished branch, not a precondition for landing; a session that lands immediately finishes with `task-land --verify "<checks>"`. Atomic mode records the summary and exact `ready_sha`, moves to `READY`, revokes the write lease, and reports one `integration_disposition`:

| Mode | Unflagged lane | Flagged lane |
|---|---|---|
| `approval` | `AWAIT_HUMAN_APPROVAL` | `AWAIT_HUMAN_APPROVAL` |
| `hybrid` | `AUTO_TRIGGER_GIT_INTEGRATOR` | `AWAIT_HUMAN_APPROVAL` |
| `self` | `SELF_INTEGRATE` | `AWAIT_HUMAN_APPROVAL` |

Release, scientific, numerical, public-API, migration, destructive, dependency, and configuration flags are the flagged set, and a flag outranks the mode in all three rows. `AUTO_TRIGGER_GIT_INTEGRATOR` is a retained protocol value for independent admission, not a required role name. For `approval` and `hybrid`, use an explicitly authorized independent reviewer or human integration owner, selected under the host's routing policy. The runtime/orchestrator handles authorized dispatch; the mechanics do not synthesize an agent command. `hybrid` changes approval routing only and still requires independent admission.

`SELF_INTEGRATE` is the one disposition with no separate reviewer: the session that froze the lane runs the integration-owner commands itself. It gives up independent admission — a second reader of the full diff — and keeps everything else, because those protections live in the claim machinery rather than in the role. The session must still move to the primary checkout to integrate, where `integration-start` re-verifies the frozen SHA and takes the exclusive lock, and the topology guard exempts it for the same reason. Its write lease stays revoked, so it cannot amend the frozen branch on the way through: a lane that needs a fix returns for a fresh task session in every mode.

## Landing and integration recovery

Before landing or integration recovery, load `session-integration.md` for the advisory verification sequence and atomic lock, hold, and cleanup contracts.

## Persistent-state checks

At each allocation, require a clean detached slot, branch from current trunk, refresh stale `worktree_seed` copies, copy or report missing ones, and retain newer slot copies for manual reconciliation. `worktree_link` and `worktree_provision` retain their existing contracts. Do not use `git clean`, reset, forced removal, or manual registry deletion to make a slot look idle.

Expected paths describe intended writes, not only existing diffs. Include shared helpers, schemas, configuration, test modules, and mutable resources outside the checkout. When tasks overlap, serialize them or first land the smallest shared-contract change.

## Runtime limits

Native hooks cannot classify every write hidden inside arbitrary shell code; the fresh-session allocator is the enforcement floor. Runtime adapters should show the current slot, task, branch, state, and scope at every prompt where the runtime exposes a prompt hook. Use package-local `lane-banner-hook --current` for prompt-time identity and `lane-banner-hook` at session start to add the bounded worktree roster. An atomic claim/scope mismatch is a stop signal. An advisory topic mismatch is advice for the owner; keep the current session until directed otherwise. Neither permits switching branches manually.

The filesystem registry targets local Git worktrees. A database or daemon may be warranted for distributed agents across machines, but is outside this portable solo-workflow contract.
