# Starting, scoping, and resuming a task session

Load before running `task-start`, `task-scope`, or `task-resume`, or when advising how a lane is started, scoped, or resumed. Registry modes, the state machine, freezing with `task-done`, and integration dispositions stay in `session-slots.md`.

Set `trunk: main` (or the actual local trunk name) in the repository policy to make the default explicit. `--base` still overrides it. A base resolves to a commit before checkout; new tasks start from that local commit, not the parked session's old HEAD. No fetch or background synchronisation occurs.

For an explicitly bound private administrative board, load todo-board's `references/persistent-adoption.md` before setup or use. Task reservations must be committed on the board owner's trunk; allocation, branch bases and landing stay in the code repository. Provisioning copies the ignored owner binding into code sessions and verifies their exact task-directory symlink. Preserve conflicting contents and reconcile a changed binding before resuming an occupied session.

Normal task creation runs from the primary integration checkout. It picks the first available configured session unless the caller pins one for mental or operational tracking with `--session`:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-start \
  --task <task> --type <type> \
  [--session <configured-session>] \
  --path <expected-path> [--path ...] [--resource <name>] -- <agent-command>
```

This surface is stable across both registry modes and always launches a fresh child session. Advisory mode refuses the atomic-only scope/resource declarations; atomic mode accepts and enforces them. `--no-launch` claims the session for the process already running and is advisory-only; `--no-reseed` skips refreshing stale seeds and copying missing ones on that claim.

A modifying request in a clean, detached configured advisory session also authorizes an in-place claim. Run `task-start --task <task> --session <name> --base <trunk> --no-launch` there. The launcher checks that the selected session is the caller's worktree, then creates the branch from the current local trunk. Verify the branch and claim before editing. `--task` need not be a board task: reuse an existing task ID when one applies, otherwise use a descriptive slug; never invent or allocate a board ID for it. Atomic lanes still require launch from the primary checkout.

Declaring `--path` makes day one one command: allocate, create the branch, declare scope, land `OCCUPIED`, and launch. Omit it and the lane lands `CLAIMED` for a separate `task-scope`, which stays the inspect-then-declare path for work whose write set is not knowable up front. Path grammar and the cross-lane overlap scan run **before** allocation, because a later failure quarantines rather than rolling back — validating afterwards would spend a slot on a typo and leave a human to recover it.

`--base` resolves in order: the flag, then a `trunk:` key in `.git-workflow.yml`, then `origin/HEAD`, then an error naming the fix. It is never the primary's `HEAD` and never a hardcoded `main`. `landing-merge.md` documents that the primary can be left detached at a branch tip, where `HEAD` bases the lane on whatever is checked out — or on the right sha by luck, which hides the bug instead of surfacing it.

In advisory mode, `task-start` claims a clean detached session by checking out the task branch; occupancy is inferred from worktree state, so the protocol is cooperative. In atomic mode it selects an `EMPTY` session atomically and launches a **fresh** child session with an unguessable claim token in `GIT_TASK_CLAIM`. A task is not reassigned to an existing conversation. `--no-launch` is refused under atomic mode: it would register no usable claim, because the write guard honors only the token `task-start` injects into the session it launches. A running conversation never adopts an atomic lane.

`task-start` chooses the first available configured session by default. `--session` narrows allocation to one configured session; in either mode it fails if that session is unconfigured or occupied and never falls back to another. This is an allocation-time tracking choice, not permission to switch a running task between sessions.

A lane started without `--path` begins in `CLAIMED`, which permits read-only inspection. Before the first edit, derive and declare expected write paths and shared runtime resources:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-scope \
  --path skills/git-workflow --path artifacts/agents \
  --resource local-service-name
```

Paths are repository-relative and match by **prefix, not by glob**: a declared directory already covers everything beneath it. A trailing `*` or `**` is accepted and stripped, so `dev/tasks` and `dev/tasks/**` are the same declaration and neither widens the other; any other wildcard is refused, because it would be stored literally and then match nothing. A bare `**` is refused too -- it is not a scope, it is the absence of one. The transition refuses prefix overlap with another active claim, then moves to `OCCUPIED`. The native write guard permits writes only when the session token matches, the state is `OCCUPIED`, and the target lies under a declared path. The topology guard denies task-session Git commands that switch/create/delete branches, alter worktrees or history, tag, push, clean, merge, or rebase. Implementation sessions may inspect, edit, test, and commit; they do not integrate.

Pick a task back up on a later day — the session ended, the work did not:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-resume <sel> \
  -- <agent-command>
```

In advisory mode, `task-resume` locates the task branch in its configured session and launches the requested process there. It is a convenience, not a gate: advisory sessions carry no token, so `cd <session-worktree>` and starting an agent there is an equally valid resume — the branch is already checked out and occupancy is derived from it. Use `task-resume` when you want the session recorded and the roster to name the holder; use `cd` when you just want to work. At a new advisory session's start, synchronize an existing clean branch with current local trunk before writes, following `branching.md`: rebase local, unpushed work; merge for published work. `task-resume` only launches; the agent performs this check. Fresh allocation already branches from the resolved trunk unless the owner explicitly selects another base, so it needs no rebase. Ongoing conversational follow-ups do not repeat synchronization. Atomic is the opposite and deliberately so: its write guard honours only the token the launcher injects, so `task-resume` is the ONLY way back in.

Register `lane-banner-hook --current` on the runtime's prompt event when sessions are entered by `cd`. It prints the session, task, branch and state in a live session and routes a parked one to `task-start`; without it, a `cd` entry has no identity signal at all, because no launcher ran to report one.

Occupancy under advisory is a property of the worktree, not of a process. A session holds its branch from `task-start` until `task-land` parks it back to a detached HEAD, across restarts, reboots, and an expired or deleted claim file. Stay in that advisory session and branch across conversational follow-up tasks until the user asks to switch or land, even when the topic changes. Commit each completed task separately. Do not allocate another session merely because the branch's original task slug is narrower than the current request. Completing a task does not authorize landing or pushing unless repository instructions grant standing landing authority for session work. A concurrent writer still needs a separate worktree and branch. Under `worktree_policy: always` the topology guard pins that branch in place, which is what keeps the derived state honest. In atomic mode it writes **nothing** to the registry: same claim, same token, same scope, a new process. It accepts `CLAIMED` and `OCCUPIED` and refuses `READY`, whose write lease is deliberately revoked — reopening a frozen lane is `task-recover --action reopen`, which rotates the token. Resuming continues a live claim; reopening replaces its authority.

## Detect and adopt manual branches

New advisory allocations record the branch, base ref and SHA in the worktree's private Git directory. These records do not expire with age; normal parking or explicit dropping clears them. Legacy matching claims remain compatible but warn that adoption can upgrade them. Do not infer absence of an owner from age.

Run `session-check` at entry and before writes, or `gw check` in the host shell. It reads current branch, allocation, dirty state and ahead/behind counts against local trunk without editing the tree or records. A free detached session is normal capacity. A branch without an allocation, a mismatched branch, a recorded session now detached, a detached HEAD whose commits are in no branch or tag, or an unreadable record needs reconciliation. `task-start` and `task-recover --action release` refuse a session with such commits; keep them with `git branch <name> <sha>` from the primary checkout. A trunk commit that was since amended or rebased does not count, but one that a reset or a rebase took off the trunk does. Trunk lag alone warns and does not block a valid session: apply the existing clean/unpushed rebase or published-branch merge rules at entry. Preserve dirty work first.

`session-check --json` exposes machine-readable results. `--warn-only` reports identity problems without a failing exit, for shell navigation or post-checkout warnings. It is a detector, not a security boundary. Primary checkouts, unconfigured worktrees and atomic sessions keep their existing contracts.

For a manually created branch, run `task-adopt` (host: `gw adopt`) to preview its identity and divergence. Only after reviewing it, run `task-adopt --confirm` (host: `gw adopt --confirm`). Confirmation updates the advisory allocation, reporting the previous branch when replacing a record, without switching, rebasing, committing, cleaning or discarding dirty work. Adoption records the merge-base with current local trunk; it does not claim the branch originally started from today's trunk. Detached sessions, trunk branches and atomic sessions cannot use this adoption path. Adoption records ownership; it does not resolve content conflicts or prove numerical correctness.

Managed host launchers must run the identity check before starting an agent. Manual executable launches and plain Git commands can bypass host checks, so keep the post-checkout warning and do not describe this as universal prevention.
