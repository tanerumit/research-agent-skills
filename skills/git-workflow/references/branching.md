# Branching

Load before creating, resuming, rebasing, or otherwise operating a feature branch. Concurrent-worktree creation and cleanup belong to `worktrees.md`; merge execution belongs to `landing-merge.md`.

## Branch model

- Use `<type>/<short-description>`, where `<type>` is `fix`, `feat`, `refactor`, `docs`, `test`, or `chore`. When the work belongs to a tracked board item, use its task ID as the description, for example `feat/t123`, so branch and worktree listings map directly to board items; record the branch in the item's `branch:` field.
- Keep one purpose per feature branch. An advisory session branch may carry the user's ongoing batch of follow-up tasks, with one logical change per commit. Stay on that branch until the user asks to switch or land; a topic change alone does not require a new session. Atomic scope stays task-bound. Do not branch a second feature from the first unless the user requests a stack.
- Keep branches local by default. Push one only for explicit sharing or off-machine backup.
- Do not create a long-lived `dev` or `develop` integration branch in a solo repository.
- Treat repository-defined release or hotfix branches as protected and request direction before acting on them.
- Use standing lanes only when the repository declares a closed set of permanent, disjoint path territories; load `standing-lanes.md`.

## Rename a claimed session branch

Before renaming, read the session claim and determine how its recorded branch will be updated. A plain `git branch -m` changes Git refs but leaves a session claim naming the old branch, which quarantines the session. Use a supported rename operation that updates both; if none exists, obtain explicit authority for the claim repair before renaming. Preserve claim ownership and task metadata, then run `task-status` and confirm the session remains occupied on the new branch before resuming writes. Atomic claims require their supported administrative procedure; do not hand-edit them.

## Route the current state

| Current state | Action |
|---|---|
| Trunk, clean | Apply the trunk-versus-branch gate in `SKILL.md`. |
| Trunk, dirty | Preserve unrelated work and commit only explicit task paths. |
| Recognized branch, matching purpose | Re-enter it using the sequence below. |
| Occupied advisory session, conversational follow-up | Continue the same session and branch; commit each completed task separately. |
| Other recognized branch, unrelated request | Surface the mismatch and ask for the trunk or a separate branch. |
| Clean detached registered session | Load `session-slots.md`; advisory self-claims on a modifying request with `task-start --session <session> --task <task> --base <trunk> --no-launch` before any edit, atomic follows its claim contract. |
| Dirty detached registered session | Stop before modifying: report the dirty paths and wait for direction. Do not claim, stash, reset, discard, or commit there. |
| Other detached HEAD | Stop, report the SHA, and ask how to proceed. |
| Protected branch | Stop and request direction. |
| Concurrent writer | Use a separate branch and worktree; load `worktrees.md`. |

## Re-enter a branch

For an ongoing advisory conversation, continue in place; this re-entry sequence is for returning to a branch after leaving it, not each follow-up.

1. Read the existing authoritative task/handoff record, or root `DEVLOG.md` when that is the chosen fallback. Reconcile it with Git status, commits, and referenced artifacts before editing.
2. Run `git log --oneline -5` and confirm the branch purpose still matches the request.
3. At the start of a new advisory session on an existing clean branch, resync from the current local trunk before writes: rebase an unpushed, single-owner branch; merge the trunk into a published branch. For dirty work or conflicts, preserve it and request direction; do not stash or reset automatically. Atomic lanes follow their claim and integration contract.
4. Use `testing-policy` to decide whether the resync invalidated prior check evidence. Before landing, synchronize if needed and verify the final candidate.
5. Report the branch, purpose, sync result, and check before editing.

Prior checks can carry forward only when the relevant candidate, inputs, and environment remain equivalent; report any unverified state before resuming.

## Resync rule

| Branch state | Resync with | Reason |
|---|---|---|
| Local, unpushed, single-owner | `git rebase <trunk>` | Keeps history linear without rewriting published work. |
| Published | `git merge <trunk>` | Avoids a force-push. |
| Survives after landing | `git merge --ff-only <trunk>` | Proves it contains nothing the trunk lacks. |

Prefer `--ff-only` wherever a fast-forward is expected. A plain merge can hide an unexpected branch-only commit behind a merge result.

## Resume record

When work needs durable resumption, use an existing authoritative task or handoff record through `project-system` where available. Create a short root `DEVLOG.md` on the feature branch only if no suitable record exists. It is a fallback for human task state, not a substitute for Git or a managed session's machine state. Load `devlog.md` only when using that fallback.

## Branch completion

Before merging, load `landing-merge.md`. After the documented check passes, merge only when the branch class and active configuration authorize it. Prove ancestry before deletion. Delete a pushed remote branch only with explicit authorization.
