# Shortcuts

## Shortcut intent check

Treat `wrap this up` and `save as it is` as commands only when used at the start of a message or clearly as a standalone instruction — not when they appear mid-sentence in casual conversation.

Before executing either shortcut, confirm the repository state is consistent with the intent. If the state contradicts the shortcut (e.g. `wrap this up` but the documented check is failing, or `save as it is` but nothing has changed), stop and report the reason.

### Branch-aware behavior

Both shortcuts behave differently depending on the current branch:

| Shortcut | On the trunk | On a feature branch |
|---|---|---|
| `wrap this up` | Final commit → push trunk to `origin` | Final commit → merge to trunk → delete branch → push trunk |
| `save as it is` | Commit on trunk (push only when asked) | Commit on the branch (push only if it's a backup/shared branch) |

---

## Staging rule (applies to all shortcuts)

Never stage changes blindly. Before committing:

1. Run `git status` to review the full working tree.
2. Commit only files that belong to the current task, using an explicit pathspec: `git commit -m "<message>" -- <path> [<path> …]`. A bare `git commit` commits the entire staged index, including changes staged before this task; naming paths is the reliable guard (see **Committing** in `SKILL.md`).
3. If untracked files belong to the task, review each one. Exclude files that are clearly generated, temporary, exported, secret, or unrelated (e.g. `*.log`, `*.tmp`, output directories, `.env` files, scratch notebooks).
4. If task changes are entangled with unrelated edits in the same files, stop and report the conflict. Ask the user whether to commit separately, stash, or ignore the unrelated changes before proceeding.

---

## Sync rule (applies to all shortcuts)

Before any trunk merge or trunk push in the flows below, run the **Stay in sync with `origin`** check from `landing-merge.md`: fetch, fast-forward if the trunk is behind, and stop to ask if it has diverged. Skip only when `origin` is unavailable or the user is offline, and report that sync was not verified.

---

## `wrap this up` — on a feature branch

Execute this workflow exactly:

1. Confirm the current directory is inside a Git working tree.
2. Confirm the current branch is a recognized feature branch (not the trunk).
3. Update DEVLOG.md (if it exists): set status to `Completed` in the timeline. Review all Issues/Notes sections — carry any unexpected finding, workaround, or known limitation into the final report and the commit body. Discard routine progress notes.
4. Create the final commit using the commit message format and the explicit-pathspec **Staging rule** above. Include the DEVLOG.md deletion in this same commit.
5. Run the documented check (see Definitions in `SKILL.md`). If it fails, stop and report — do not proceed to merge.
6. If the task touched a broad set of files or core logic, report the scope and ask: *"This change touches [X files / module Y]. Merge to the trunk?"* Wait for confirmation.
7. Check out the trunk.
8. Merge: `git merge --no-ff <feature-branch>` (a fast-forward is fine for a trivial one-commit branch).
9. Delete the merged branch locally (`git branch -d`) — after the merge-landed assertion in `landing-merge.md` § *After merge*; delete its remote only if you had pushed it.
   For a **standing lane** or a branch landing one increment of several, skip the deletion and fast-forward it instead (`git merge --ff-only <trunk>`), then push it if it has an upstream.
10. Push the trunk to `origin` (the `wrap this up` sync point).

> **If the branch lives in a linked worktree:** the trunk cannot be checked out there — run steps 7–10 from the main worktree (`git -C <main-worktree-path> …`), then remove a transient worktree or park a reusable session slot. See `references/parallel-landing.md`.

After success, report the final commit message, the merged branch name, whether the trunk push to `origin` succeeded, and that the feature branch was deleted.

---

## `wrap this up` — on the trunk

Execute this workflow exactly:

1. Confirm the current directory is inside a Git working tree.
2. Confirm the current branch is the trunk.
3. Create the final commit using the commit message format and the explicit-pathspec **Staging rule** above.
4. Run the documented check. If it fails, stop and report — do not push.
5. Push the trunk to `origin`.

After success, report the commit message, the check result (passed / failed / unknown), and that the trunk was pushed to `origin`.

---

## `save as it is` — on a feature branch

Execute this workflow exactly:

1. Confirm the current directory is inside a Git working tree.
2. Confirm the current branch is a recognized feature branch (not the trunk).
3. Update DEVLOG.md (if it exists): finalize the current session block (Done, Pending, Issues/Notes). Add an `In Progress (session N)` timeline entry with the current timestamp. Include this update in the commit.
4. Create a commit using the commit message format and the explicit-pathspec **Staging rule** above.
5. Push the branch to `origin` **only if it's a backup/shared branch** (multi-session, multi-machine, or the user asked to publish it). Otherwise the commit stays local — it reaches `origin` when the trunk is next pushed after merge.

After success, report the commit message, the current feature branch name and base branch, whether it was pushed (backup/shared branches only), and that it remains unmerged.

---

## `save as it is` — on the trunk

Execute this workflow exactly:

1. Confirm the current directory is inside a Git working tree.
2. Confirm the current branch is the trunk.
3. Create a commit using the commit message format and the explicit-pathspec **Staging rule** above.
4. Do not push — `save as it is` commits only. It is a mid-flow save, not task completion, so it never triggers the backup checkpoint either. Pushing here is a separate, explicit step (`wrap this up` or an explicit push request; see **Landing: merge and push** in `SKILL.md`).

After success, report the commit message and note the commit is local (not pushed).
