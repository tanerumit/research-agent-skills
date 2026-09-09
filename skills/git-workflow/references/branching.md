# Branching

Load before creating, resuming, rebasing, or otherwise operating a feature
branch. Concurrent-worktree creation and cleanup belong to `worktrees.md`;
merge execution belongs to `landing-merge.md`.

## Branch model

- Use `<type>/<short-description>`, where `<type>` is `fix`, `feat`,
  `refactor`, `docs`, `test`, or `chore`.
- Keep one purpose per branch. Do not silently add unrelated work or branch a
  second feature from the first unless the user requests a stack.
- Keep branches local by default. Push one only for explicit sharing or
  off-machine backup.
- Do not create a long-lived `dev` or `develop` integration branch in a solo
  repository.
- Treat repository-defined release or hotfix branches as protected and request
  direction before acting on them.
- Use standing lanes only when the repository declares a closed set of
  permanent, disjoint path territories; load `standing-lanes.md`.

## Route the current state

| Current state | Action |
|---|---|
| Trunk, clean | Apply the trunk-versus-branch gate in `SKILL.md`. |
| Trunk, dirty | Preserve unrelated work and commit only explicit task paths. |
| Recognized branch, matching purpose | Re-enter it using the sequence below. |
| Recognized branch, unrelated request | Surface the mismatch and ask for the trunk or a separate branch. |
| Detached HEAD | Stop, report the SHA, and ask how to proceed. |
| Protected branch | Stop and request direction. |
| Concurrent writer | Use a separate branch and worktree; load `worktrees.md`. |

## Re-enter a branch

1. Read root `DEVLOG.md` if one exists.
2. Run `git log --oneline -5` and confirm the branch purpose still matches the
   request.
3. Resync from the current trunk using the publication rule below.
4. Rerun the documented check against the resynced state.
5. Report the branch, purpose, sync result, and check before editing.

Yesterday's passing check does not describe the resynced branch. Never resume
implementation before the current state has been checked.

## Resync rule

| Branch state | Resync with | Reason |
|---|---|---|
| Local, unpushed, single-owner | `git rebase <trunk>` | Keeps history linear without rewriting published work. |
| Published | `git merge <trunk>` | Avoids a force-push. |
| Survives after landing | `git merge --ff-only <trunk>` | Proves it contains nothing the trunk lacks. |

Prefer `--ff-only` wherever a fast-forward is expected. A plain merge can hide
an unexpected branch-only commit behind a merge result.

## DEVLOG decision

Create root `DEVLOG.md` on the feature branch only when work spans sessions,
has unresolved design questions, or ends with known issues. Do not create it
for a single-session task that finishes cleanly. Load `devlog.md` for lifecycle
rules and reuse `devlog-template.md`.

## Branch completion

Before merging, load `landing-merge.md`. After the documented check passes,
merge only when the branch class and active configuration authorize it. Prove
ancestry before deletion. Delete the remote branch only if it was pushed.
