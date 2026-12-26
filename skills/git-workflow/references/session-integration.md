# Session integration

Load before `task-land`, integration-owner commands, or integration recovery. Allocation, readiness, and frozen-task guarantees are in `session-slots.md`.

## Reusable session readiness

For a reusable session with repository-configured canonical board projections, check those links after parking and after any later detached-checkout refresh, including synchronization after task closure. Confirm the expected link type, canonical target, and readability of the canonical board before writing through the projections. Restore missing links through the repository's documented board-view setup/check command, then verify them again. Preserve conflicting paths and report the session as not ready until they are resolved; never create a session-local substitute board. Confirm detached HEAD, a clean worktree, and no active allocation before reporting the session ready for reuse.

## Atomic integration-owner commands

Only the primary checkout runs these commands:

- `integration-start <sel>` — verify the frozen SHA, acquire the one integration lock, and move `READY → INTEGRATING`.
- `integration-return <sel> --decision BLOCKED|NEEDS_HUMAN_REVIEW --reason <text>` — release the integration lock without merging and preserve the frozen branch.
- `integration-complete <sel>` — after post-merge verification, prove ancestry, park the slot, delete only the merged local branch, and release both claims.
- `integration-hold <sel> --reason <text>` — quarantine a post-merge failure and block later work.
- `integration-recover --acknowledge <text>` — clear the repository hold only after the stated recovery and target re-verification are complete.

`<sel>` is one positional naming the lane: its task name, its branch, or its `claim_…` token. The three cannot collide — tokens always carry the `claim_` prefix, task names forbid `_`, and allocation already refuses a duplicate task or branch among live claims — so no precedence rule is needed to tell them apart. `--claim <token>` remains accepted everywhere and stays the right form for a scripted caller holding a token that `task-recover --action reopen` rotates; passing both is refused rather than resolved by precedence. A superseded token still fails with `claim token is unknown`, so the selector adds a typable key without widening authority.

`--target` defaults to the branch the primary checkout has checked out. `integration-start` refuses unless the target *is* that branch, so passing it restates a precondition the command already enforces. A detached primary is not an integration target: stop and resolve its state before landing.

## Advisory completion

For an unmerged advisory task, an executable verification command is required:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-land <sel> \
  --verify "<checks>"
```

Run from the primary checkout. `task-land` captures current target HEAD and checks whether it is ancestral to the clean task candidate. If so, it retains the candidate without rebasing, preserving merge topology and original commits used as evidence pins. Otherwise it rebases onto the captured target SHA using the existing conflict handling. This shortcut does not protect evidence pins on branches that still require rebasing; arrange ancestry-preserving synchronization before landing when those pins must survive.

Give the command on one line and join several checks with `&&`; both backends refuse a line break, because the platform shell would skip or ignore some of the lines. It runs the command in the task worktree and merges the exact verified SHA. It then proves committed-tree equivalence and ancestry; only a non-equivalent merge reruns the command in the primary. The command must work relative to either checkout and must not alter tracked state. The tool checks task branch/HEAD/cleanliness and target identity across verification and refuses candidate drift before merge. These checks do not provide atomic exclusion of concurrent writers; coordinate ownership before landing.

Any staged primary change blocks landing, including one created during the pre-merge check. Unrelated unstaged or untracked files may remain if Git can merge without touching them. Automatic stashing is disabled. After merging, the tool checks the primary status and tracked diff against their pre-check baseline; it does not hash the contents of already-untracked files.

A failed candidate check leaves the target unmerged and retains the task candidate, rebased only if synchronization was needed. A merge refusal or conflict preserves work for inspection. A failed merged-target check, required only after a non-equivalent merge, leaves the merge on the target and retains the task and session; repair and verify the target before retrying cleanup. Advisory mode has no atomic hold: coordinate a stop on subsequent landing until recovery is complete. Never stash, reset, or unstage to bypass a failure.

After passing the candidate check and integration assertions, delete the merged branch and detach the reusable session. Already-landed tasks may be cleaned up without `--verify`; a verifier supplied during cleanup is not rerun because no new merge occurred. Recorded risk/scope conditions still block advisory landing because it has no independent admission gate.

## Atomic completion

In atomic mode an optional `--verify` runs on the frozen candidate before `integration-start`; after `git merge --no-ff`, it reruns only when committed trees differ, then calls `integration-complete`. Atomic `task-land` is available **only** under `integration_mode: self`, and refuses a lane carrying any risk flag even there. The gap between `start` and `complete` is the reviewer's bail-out window: it is where `integration-return` hands a lane back unmerged, so collapsing it is safe exactly when nobody is standing in it. `approval` and `hybrid` both keep the two-step form.

Atomic failure handling preserves work:

| Failure | State left behind | How it finishes |
|---|---|---|
| Merge refused before `MERGE_HEAD` exists | `READY`, integration lock released, branch and slot untouched | repair the primary-checkout condition, rerun `task-land <sel>` |
| Merge conflicts | `INTEGRATING`, lock held, branch and slot untouched, conflict in the tree | resolve, commit, `integration-complete <sel>` |
| Candidate `--verify` exits non-zero | `READY`, target unmerged | repair the candidate and rerun `task-land` |
| Cleanup after the merge is refused, for example over a leftover file | `CLEANING`, lock held, merge left on the target | clean the worktree, `task-recover <sel> --action release --target <trunk> --reason <text>`, which also releases the lock |
| Required merged-target `--verify` exits non-zero | `QUARANTINED` + repository `INTEGRATION_HOLD`, merge left on the target | repair the target, `integration-recover --acknowledge <text>` |

`task-land` never pushes.

After successful `task-land` or `integration-complete`, use `landing-report.md` for the session completion message.

`task-recover <sel>` is the administrative path. `--action reopen` rotates the token and launches a fresh session, making the old session read-only. `release` requires a clean worktree and ancestry proof. `quarantine` preserves uncertain work while removing it from normal operation. `unlock --lock allocation|scope|transition` removes only the named empty mutex after inspection and requires a recorded reason; it never releases a task claim.

`session-create` and `task-*` are the whole vocabulary. The `slot-*` verbs and the `--slot` flag were retired; each spelling now fails as an unknown choice rather than resolving to a second name for the same operation.
