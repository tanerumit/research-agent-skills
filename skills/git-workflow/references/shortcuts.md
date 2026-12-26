# Shortcuts

## Shortcut intent check

Treat `wrap it up` (alias `wrap this up`) and `save as it is` as commands only when used at the start of a message or clearly as a standalone instruction — not when they appear mid-sentence in casual conversation.

Before executing either shortcut, confirm the repository state and authorized work location. If `wrap this up` is incomplete or a required gate failed, hold landing and report why. If there is nothing to save, say so.

Both wrap phrases authorize landing the completed task onto the local trunk (`main`, or the repository’s existing `master`) and deleting its merged local branch. Existing verification, conflict, hold, and destructive-action gates still apply. Neither phrase authorizes a push, including the backup checkpoint.

### Branch-aware behavior

Both shortcuts behave differently depending on the current branch:

| Shortcut | On the trunk | On a feature branch |
|---|---|---|
| `wrap it up` / `wrap this up` | Verify and commit locally | Verify, land locally, clean lane |
| `save as it is` | Complete passing work only | Local checkpoint if policy permits |

---

## Staging rule (applies to all shortcuts)

Never stage changes blindly. Before committing:

1. Inspect both `git status` and the staged/unstaged diffs for task ownership.
2. Stage only task paths or separable hunks. A pathspec commit includes the whole working-file version of each named path; use it only when every hunk in those files belongs to this task. A bare commit includes unrelated staged content. If exact index scope cannot be preserved, leave it pending.
3. If untracked files belong to the task, review each one. Exclude files that are clearly generated, temporary, exported, secret, or unrelated (e.g. `*.log`, `*.tmp`, output directories, `.env` files, scratch notebooks).
4. If same-file ownership is ambiguous, stop and report the conflict. Do not stash or unstage unrelated work as a staging shortcut.

---

## Sync rule (applies to all shortcuts)

Before a trunk merge or authorized push, apply the repository's integration policy and `landing-merge.md` remote sync when a remote exists. Local-only work needs no remote setup. Stop on divergence; report skipped remote comparison.

---

## `wrap it up` / `wrap this up` — on a feature branch

Execute this workflow exactly:

1. Confirm the current directory is inside a Git working tree.
2. Confirm the current branch is a recognized feature branch (not the trunk).
3. Reconcile an existing task record or fallback DEVLOG.md with Git; carry lasting findings to their durable homes.
4. Apply `testing-policy` and mandatory gates to the final candidate. If a required gate fails, stop and report; do not commit or land.
5. Create the final commit using the task-scoped **Staging rule** above. Include fallback DEVLOG.md removal only when its completion policy calls for it.
6. Follow `landing-merge.md`: sync the trunk where applicable and rebase only when the eligible candidate is behind. Recheck when synchronization changes relevant tree, inputs, or environment; preserve mandatory verifier behavior.
7. Merge from the primary checkout only after the check passes. Prove the trunk has the same committed tree as the tested candidate and that the candidate is ancestral; rerun the gate on the merged target only when the trees differ. Registered sessions use `session-integration.md`.
8. Prove ancestry before deleting a merged local branch or removing a clean transient worktree; park reusable sessions. Delete a remote branch only with authorization. For a standing lane, follow `standing-lanes.md` instead of deleting it.
9. Confirm the task lane is free: reusable sessions are detached and idle; atomic claims and integration locks are released through `session-integration.md`. Do not push or evaluate the backup checkpoint; pushing requires a separate explicit request.

After success, use `landing-report.md`, including the freed lane when applicable.

---

## `wrap it up` / `wrap this up` — on the trunk

Execute this workflow exactly:

1. Confirm the current directory is inside a Git working tree.
2. Confirm the current branch is the trunk.
3. Use `testing-policy` and required gates for the final task candidate. On a failed required gate, stop and report; do not commit to trunk.
4. Create the final commit using the commit message format and the task-scoped **Staging rule** above.
5. Keep the commit local. Do not push or evaluate the backup checkpoint; pushing requires a separate explicit request.

After success, use `commit-report.md` for the local commit and check result.

---

## `save as it is` — on a feature branch

Execute this workflow exactly:

1. Confirm the current directory is inside a Git working tree.
2. Confirm the current branch is a recognized feature branch (not the trunk).
3. Update an existing authoritative record or fallback DEVLOG.md only with material resume state; do not add session-count or timeline ceremony.
4. Check what the repo requires for a local checkpoint. A feature branch may retain coherent incomplete or failed work in a local checkpoint if repo policy permits; label its status and failing or unrun checks honestly.
5. Commit only the exact task changes at the authorized location. A checkpoint does not declare readiness, waive a gate, or authorize landing.
6. Push the branch only with explicit sharing or backup authorization; multi-session work alone is not push authority.

After success, use `commit-report.md`; include the base branch, any explicitly authorized branch push, and the branch's unmerged state.

---

## `save as it is` — on the trunk

Execute this workflow exactly:

1. Confirm the current directory is inside a Git working tree.
2. Confirm the current branch is the trunk.
3. Apply required gates; only complete passing work can be committed on trunk. Preserve incomplete or failing work and follow `failure-handling.md`.
4. Create a commit using the commit message format and explicit task paths.
5. Do not push — `save as it is` commits only. It is a mid-flow save, not task completion, so it never triggers the backup checkpoint either. Pushing here is a separate, explicit step (an explicit push request; see **Push** in `SKILL.md`).

After success, use `commit-report.md` and note the commit is local (not pushed).
