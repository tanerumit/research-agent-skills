# Reusable sessions and task coordination modes

Load when repeated worktree setup is expensive, concurrent sessions need
neutral capacity, or a repository enables `slot_registry: atomic`.

A **session** is persistent reusable capacity: a linked worktree with no
permanent branch. The worktree, environment, caches, and copied fixtures
survive; each **task** gets one short-lived branch. Both registry modes use the
same `task-*` lifecycle. `slot_registry: advisory` coordinates allocation by
convention; `atomic` adds a non-expiring filesystem claim and legal state
machine. The older `slot-*` surface remains compatibility/admin syntax only.

## Choose sessions for setup cost, atomic mode for enforced ownership

Use one to four slots when setup is costly and task territories vary. Start
with one under `worktree_policy: always`; add capacity only after real overlap.
Use disposable task worktrees when setup is cheap. Use standing lanes when
history shows durable, disjoint path ownership. Do not use a session slot and a
standing lane for the same capacity.

One slot is the default capacity, which is what `mode: slot` and `mode: lane`
both supply. The `trunk` and `branch` rungs pair `worktree_policy: concurrent`
with an advisory registry for same-session continuity when there is no
concurrent writer. `mode: slot` is the rung built on this file: it pairs
`worktree_policy: always` with an advisory registry, so every modifying task
works in a claimed persistent worktree while wrong-session writes, scope
overlap, and readiness drift stay unprevented — a dirty slot means occupied, and
that is the whole of the protocol. The `lane` rung pairs `worktree_policy:
always` with an atomic registry when those protections justify a fresh task
session for every modifying task. Independent admission is a separate choice on
top of either — see `integration_mode` in `configuration.md`.

Registered sessions use neutral names such as `session-1`. Their canonical path
is `<workspace>/.worktrees/<repo>/<session>`, preserving ADR 0021's external
worktree root. Create each session once and verify its environment:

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

The registry lives at `<common-git-dir>/agent-slots/v1/`, shared by every
worktree and absent from commits. Slot allocation uses atomic directory
creation. State updates use a short-lived mutex and write-to-temporary plus
`os.replace`. A corrupt, partial, or locked entry is unavailable until explicit
recovery; it is never interpreted as free capacity.

Claims do not expire. Age, PID, and host metadata help diagnosis but never
authorize reuse. This trades automatic recovery for protection against a live
but quiet session being mistaken for idle. Use `task-status` to inspect and
`task-recover` to resolve a stale claim.

The legal lifecycle is:

`EMPTY → CLAIMED → OCCUPIED → READY → INTEGRATING → CLEANING → EMPTY`

`QUARANTINED` is a conservative stop from inconsistent occupied state. It has
no automatic exit. `INTEGRATION_HOLD` is repository-wide and blocks later
allocation/integration until explicit recovery records what repaired the
failed target.

## Migrate an advisory pool at a quiescent boundary

Treat an advisory-to-atomic change as a repository cutover, not as a config
toggle. Atomic claims cannot safely be invented for sessions that started
without tokens, and linked runtime configuration can be shared by every slot.
Keep `slot_registry: advisory` until the existing pool is accounted for.

1. Inventory the primary checkout and every configured slot with `git worktree
   list`, `git status`, and the branch range against the trunk. Classify each
   slot explicitly:
   - clean and detached: reusable as-is;
   - clean branch already ancestral to the trunk: confirm no live session owns
     it, then park it through the advisory lifecycle;
   - branch with unique commits or any uncommitted state: preserve it and
     finish, integrate, or deliberately retain it under the advisory lifecycle;
   - ambiguous session liveness or ownership: stop with
     `NEEDS_HUMAN_REVIEW`.
2. Drain every slot except the one used for the migration. Do not edit linked
   agent/runtime configuration while another slot may be live; those paths are
   shared resources even though the tracked worktrees are isolated.
3. Allocate the migration session with advisory `task-start`. Update the
   repository config, instructions, runtime hooks, and activation wiring in one
   reviewable branch. Do not fabricate registry entries for pre-cutover
   branches.
4. Validate and merge that branch through the advisory landing procedure. The
   post-merge config may now say `atomic`; `task-land` proves ancestry, detaches
   the migration session, and deletes its merged branch.
5. Confirm every configured slot is clean and detached, then run `task-status`
   and a `task-start --dry-run`. The first real task must use `task-start`,
   declare scope, reach `READY`, integrate through `git-integrator`, and return
   its slot to `EMPTY` before the cutover is considered proven.

If the pool cannot be drained, defer the cutover and keep operating in advisory
mode. Switching early would make new hooks reject the tokenless sessions while
leaving their branches outside the registry that is supposed to protect them.

## Task-oriented command surface

Normal task creation runs only from the primary integration checkout. It picks
the first available configured session unless the caller pins one for mental
or operational tracking with `--session`:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-start \
  --task <task> --type <type> \
  [--session <configured-session>] \
  --path <expected-path> [--path ...] [--resource <name>] -- <agent-command>
```

This surface is stable across both registry modes and always launches a fresh
child session. Advisory mode refuses the atomic-only scope/resource
declarations; atomic mode accepts and enforces them. `--no-launch` claims the
session for the process already running and is advisory-only; `--no-reseed`
skips the seed staleness refresh on that claim.

Declaring `--path` makes day one one command: allocate, create the branch,
declare scope, land `OCCUPIED`, and launch. Omit it and the lane lands
`CLAIMED` for a separate `task-scope`, which stays the inspect-then-declare
path for work whose write set is not knowable up front. Path grammar and the
cross-lane overlap scan run **before** allocation, because a later failure
quarantines rather than rolling back — validating afterwards would spend a slot
on a typo and leave a human to recover it.

`--base` resolves in order: the flag, then a `trunk:` key in
`.git-workflow.yml`, then `origin/HEAD`, then an error naming the fix. It is
never the primary's `HEAD` and never a hardcoded `main`. `landing-merge.md`
documents that the primary can be left detached at a branch tip, where `HEAD`
bases the lane on whatever is checked out — or on the right sha by luck, which
hides the bug instead of surfacing it.

In advisory mode, `task-start` claims a clean detached session by checking out
the task branch; occupancy is inferred from worktree state, so the protocol is
cooperative. In atomic mode it selects an `EMPTY` session atomically and
launches a **fresh** child session with an unguessable claim token in
`GIT_TASK_CLAIM`. A task is not reassigned to an existing conversation.
`--no-launch` is refused under atomic mode: it would register no usable claim,
because the write guard honors only the token `task-start` injects into the
session it launches. A running conversation never adopts an atomic lane.

`task-start` chooses the first available configured session by default.
`--session` narrows allocation to one configured session; in either mode it
fails if that session is unconfigured or occupied and never falls back to
another. This is an allocation-time tracking choice, not permission to switch a
running task between sessions.

A lane started without `--path` begins in `CLAIMED`, which permits read-only
inspection. Before the first edit, derive and declare expected write paths and
shared runtime resources:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-scope \
  --path skills/git-workflow --path artifacts/agents \
  --resource local-service-name
```

Paths are repository-relative and match by **prefix, not by glob**: a declared
directory already covers everything beneath it. A trailing `*` or `**` is
accepted and stripped, so `dev/tasks` and `dev/tasks/**` are the same
declaration and neither widens the other; any other wildcard is refused,
because it would be stored literally and then match nothing. A bare `**` is
refused too -- it is not a scope, it is the absence of one. The transition
refuses prefix overlap with another active claim, then moves to `OCCUPIED`. The native write guard permits
writes only when the session token matches, the state is `OCCUPIED`, and the
target lies under a declared path. The topology guard denies task-session Git
commands that switch/create/delete branches, alter worktrees or history, tag,
push, clean, merge, or rebase. Implementation sessions may inspect, edit, test,
and commit; they do not integrate.

Pick a task back up on a later day — the session ended, the work did not:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-resume <sel> \
  -- <agent-command>
```

In advisory mode, `task-resume` locates the task branch in its configured
session and launches the requested process there. It is a convenience, not a
gate: advisory sessions carry no token, so `cd <session-worktree>` and starting
an agent there is an equally valid resume — the branch is already checked out
and occupancy is derived from it. Use `task-resume` when you want the session
recorded and the roster to name the holder; use `cd` when you just want to work.
Atomic is the opposite and deliberately so: its write guard honours only the
token the launcher injects, so `task-resume` is the ONLY way back in.

Register `lane-banner-hook --current` on the runtime's prompt event when
sessions are entered by `cd`. It prints the session, task, branch and state in a
live session and routes a parked one to `task-start`; without it, a `cd` entry
has no identity signal at all, because no launcher ran to report one.

Occupancy under advisory is a property of the worktree, not of a process. A
session holds its branch from `task-start` until `task-land` parks it back to a
detached HEAD, across restarts, reboots, and an expired or deleted claim file.
Under `worktree_policy: always` the topology guard pins that branch in place,
which is what keeps the derived state honest. In atomic mode it writes
**nothing** to the registry: same claim, same token, same scope, a new process.
It accepts `CLAIMED` and `OCCUPIED` and refuses `READY`, whose write lease is
deliberately revoked — reopening a frozen lane is `task-recover --action
reopen`, which rotates the token. Resuming continues a live claim; reopening
replaces its authority.

A session command is required rather than optional. Printing the token would
let a running conversation adopt a lane, and the write guard honors only the
token injected into the session that was launched into it — a lane is entered
by being launched into, never by being told a secret.

Freeze a clean, committed branch:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-done \
  --validation "<checks and result>" [--risk <flag>]
```

In both modes, `task-done` requires a clean committed task branch and reports
the validation summary. Advisory mode derives readiness without persisting
state, freezing the branch, or revoking write access — and `task-land`
re-derives every condition `task-done` checks, so under advisory `task-done`
is a checkpoint for reporting validation or parking a finished branch, not a
precondition for landing; a session that lands immediately finishes with
`task-land` alone. Atomic mode records the summary and exact `ready_sha`,
moves to `READY`, revokes the write lease, and reports one
`integration_disposition`:

| Mode | Unflagged lane | Flagged lane |
|---|---|---|
| `approval` | `AWAIT_HUMAN_APPROVAL` | `AWAIT_HUMAN_APPROVAL` |
| `hybrid` | `AUTO_TRIGGER_GIT_INTEGRATOR` | `AWAIT_HUMAN_APPROVAL` |
| `self` | `SELF_INTEGRATE` | `AWAIT_HUMAN_APPROVAL` |

Release, scientific, numerical, public-API, migration, destructive, dependency,
and configuration flags are the flagged set, and a flag outranks the mode in all
three rows. Where the disposition names `git-integrator`, the
runtime/orchestrator dispatches it; the mechanics do not synthesize an agent
command. `hybrid` changes approval routing only and still routes admission
through `git-integrator`.

`SELF_INTEGRATE` is the one disposition with no separate reviewer: the session
that froze the lane runs the integration-owner commands itself. It gives up
independent admission — a second reader of the full diff — and keeps everything
else, because those protections live in the claim machinery rather than in the
role. The session must still move to the primary checkout to integrate, where
`integration-start` re-verifies the frozen SHA and takes the exclusive lock, and
the topology guard exempts it for the same reason. Its write lease stays
revoked, so it cannot amend the frozen branch on the way through: a lane that
needs a fix returns for a fresh task session in every mode.

## Integration-owner commands

Only the primary checkout runs these commands:

- `integration-start <sel>` — verify the frozen SHA, acquire the one
  integration lock, and move `READY → INTEGRATING`.
- `integration-return <sel> --decision BLOCKED|NEEDS_HUMAN_REVIEW --reason
  <text>` — release the integration lock without merging and preserve the
  frozen branch.
- `integration-complete <sel>` — after post-merge verification, prove ancestry,
  park the slot, delete only the merged local branch, and release both claims.
- `integration-hold <sel> --reason <text>` — quarantine a post-merge failure
  and block later work.
- `integration-recover --acknowledge <text>` — clear the repository hold only
  after the stated recovery and target re-verification are complete.

`<sel>` is one positional naming the lane: its task name, its branch, or its
`claim_…` token. The three cannot collide — tokens always carry the `claim_`
prefix, task names forbid `_`, and allocation already refuses a duplicate task
or branch among live claims — so no precedence rule is needed to tell them
apart. `--claim <token>` remains accepted everywhere and stays the right form
for a scripted caller holding a token that `task-recover --action reopen`
rotates; passing both is refused rather than resolved by precedence. A
superseded token still fails with `claim token is unknown`, so the selector
adds a typable key without widening authority.

`--target` defaults to the branch the primary checkout has checked out.
`integration-start` refuses unless the target *is* that branch, so passing it
restated a precondition the command already enforces; give it explicitly only
when the primary is detached, where it cannot be inferred.

The shared completion command is:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-land <sel> \
  [--verify "<checks>"]
```

In advisory mode, `task-land` rebases the clean task branch onto the current
target, merges it, runs the optional check, proves ancestry, deletes the merged
branch, and detaches the reusable session. It refuses recorded risk/scope
conditions because advisory mode has no independent admission gate. In atomic
mode it runs `integration-start`, `git merge --no-ff`, the optional check, and
`integration-complete` — by calling them, not by restating them, so it cannot
drift from the two-step form. Atomic `task-land` is available **only** under
`integration_mode: self`, and refuses a lane carrying any risk flag even there.
The gap between `start` and `complete` is the reviewer's bail-out window: it is
where `integration-return` hands a lane back unmerged, so collapsing it is safe
exactly when nobody is standing in it. `approval` and `hybrid` both keep the
two-step form.

No failure path strands a lane, and none reverts:

| Failure | State left behind | How it finishes |
|---|---|---|
| Merge refused before `MERGE_HEAD` exists | `READY`, integration lock released, branch and slot untouched | repair the primary-checkout condition, rerun `task-land <sel>` |
| Merge conflicts | `INTEGRATING`, lock held, branch and slot untouched, conflict in the tree | resolve, commit, `integration-complete <sel>` |
| `--verify` exits non-zero | `QUARANTINED` + repository `INTEGRATION_HOLD`, merge left on the target | repair the target, `integration-recover --acknowledge <text>` |

`task-land` never pushes.

`task-recover <sel>` is the administrative path. `--action reopen` rotates the token
and launches a fresh session, making the old session read-only. `release`
requires a clean worktree and ancestry proof. `quarantine` preserves uncertain
work while removing it from normal operation. `unlock --lock
allocation|scope|transition` removes only the named empty mutex after inspection
and requires a recorded reason; it never releases a task claim.

`session-create` and `task-*` are the whole vocabulary. The `slot-*` verbs and
the `--slot` flag were retired; each spelling now fails as an unknown choice
rather than resolving to a second name for the same operation.

## Persistent-state checks

At each allocation, require a clean detached slot, branch from current trunk,
refresh stale `worktree_seed` copies, and retain newer slot copies for manual
reconciliation. `worktree_link` and `worktree_provision` retain their existing
contracts. Do not use `git clean`, reset, forced removal, or manual registry
deletion to make a slot look idle.

Expected paths describe intended writes, not only existing diffs. Include
shared helpers, schemas, configuration, test modules, and mutable resources
outside the checkout. When tasks overlap, serialize them or first land the
smallest shared-contract change.

## Runtime limits

Native hooks cannot classify every write hidden inside arbitrary shell code;
the fresh-session allocator is the enforcement floor. Runtime adapters should
show the current slot, task, branch, state, and scope at every prompt where the
runtime exposes a prompt hook. Use package-local `lane-banner-hook --current`
for prompt-time identity and `lane-banner-hook` at session start to add the
bounded worktree roster. A visible mismatch is a stop signal, not a cue to
switch branches manually.

The filesystem registry targets local Git worktrees. A database or daemon may
be warranted for distributed agents across machines, but is outside this
portable solo-workflow contract.
