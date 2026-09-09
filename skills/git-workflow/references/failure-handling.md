# Failure handling

Load when an attempt produces no progress, partial progress, a failing check after a complete attempt, or a merge conflict. Core rule across all scenarios: never land incomplete or check-failing work on the trunk — commit `[WIP]` on a branch instead and push it for backup (a stopping-point WIP is work you don't want to lose — a backup-worthy case under **Landing: merge and push** in `SKILL.md`), and update DEVLOG.md if it exists.

## Scenario A — no meaningful progress (see Definitions in `SKILL.md`)
- Do not create a commit or delete the branch.
- Report what was attempted and why it produced no result. Update DEVLOG.md if it exists.

## Scenario B — partial progress
- Verify previously passing tests still pass before committing; do not commit regressions.
- If the state is valid, create an intermediate `[WIP]` commit on a branch and push it for backup. Do not commit partial work to the trunk. Update DEVLOG.md.

## Scenario C — check fails after a complete attempt
- If the state is valid, commit `[WIP]` on a branch and push it for backup. Do not land on the trunk.
- Report the failure clearly. Update DEVLOG.md.

## Merge conflicts
- Stop and resolve carefully; do not discard either side blindly. Report which files needed manual resolution.

## Merge or checkout aborts with `fatal: stash failed`
- Cause: a dirty working tree — often regenerated artifacts or concurrent background-tool writes (dashboards, status-command output, `.obsidian/` state) — that `merge.autoStash` or `git checkout` tried to auto-stash, and the stash failed (e.g. a lock held by the concurrent writer). The operation aborts cleanly: no merge or branch switch happened and the repo is intact.
- Recover: inspect the dirty paths. Restore regenerated side-effects to their committed state — `git restore <path>` reverts your own command's output, not authored work — and commit or stash genuine changes. Then retry the merge/checkout. Do not force, and do not blindly `git stash` over a tracked-file lock.
