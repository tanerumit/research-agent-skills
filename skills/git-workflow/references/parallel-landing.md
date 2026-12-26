# Landing under concurrency

Load when an isolation branch is ready to land and more than one session is in play. Covers who may merge, the rebase-then-merge order, what a dirty primary checkout does and does not block, and the assertion that must pass before any cleanup. Worktree setup: `worktrees.md`. The merge procedure itself: `landing-merge.md`.

- **Assign one integration owner:** only one active session may update or merge through the primary checkout. Other sessions commit and report their isolation branches; they do not independently auto-land unless repository instructions authorize a session to land its own branch through a guarded backend such as `task-land --verify`, which refuses staged primary changes and a target that moved during verification. Without that authority or a clearly designated live integration owner, treat `isolation_landing: auto` as `approval` for that run.
- **Land sequentially:** the integration owner merges one branch, then checks whether the next candidate contains the updated trunk. Synchronize only when needed. For `isolation_landing: auto`, apply required gates and relevant evidence to the final candidate, then merge and clean up if eligible. For `approval`, conflict, failed gate, staged primary changes, hold, uncertain owner, or overlap needing judgment, stop for the owner's decision.
- **Check ancestry immediately before merging.** If the candidate already contains the trunk tip, do not rebase. Otherwise synchronize an eligible unpushed single-owner branch, then revalidate evidence affected by that change. If trunk moves before merge, resynchronize or stop. The candidate must descend from the actual trunk tip before landing over unrelated uncommitted primary work.
- **Unrelated uncommitted work in the primary checkout is not a blocker.** Only staged changes are — they make Git refuse even with no path overlap, so name them and ask. Unstaged modifications and untracked files outside the merge's touched paths survive the merge untouched; overlapping ones make Git refuse by name and abort cleanly, which is the gate. Run the merge and read its exit code rather than pre-computing overlap, and never `stash`, `reset`, or unstage to clear the way. Report the dirty paths the merge landed over so loose ends stay visible:

  ```bash
  git -C <main> merge --no-ff <branch>          # nonzero exit ⇒ report Git's named paths, stop
  git -C <main> status --porcelain -z           # for the report: what was left uncommitted
  ```
- **Assert the branch actually landed before cleanup.** A malformed or omitted branch argument can merge an unintended ref or do nothing while Git exits 0. Prove reachability rather than interpreting exit text as landing:

  ```bash
  git -C <main> merge-base --is-ancestor <branch> <trunk>   # must be 0 before ANY cleanup
  ```

  Nonzero means stop, preserve branch/worktree, and inspect actual refs and command arguments. The same ancestry assertion guards cleanup in `landing-merge.md` and `SKILL.md`.
- **Land from the main worktree.** The trunk cannot be checked out in a linked worktree (Git refuses: it's already checked out in the main tree). Run the merge-back from the main worktree — `git -C <main-worktree-path> -c merge.autoStash=false merge --no-ff <branch>` — or hand landing to the session that owns the main tree. Then remove a transient worktree, or park a reusable session slot; both paths delete the merged task branch only after the ancestor assertion.

## Rationale


### Why a dirty primary checkout does not block an auto-land

Unstaged modifications and untracked files that the merge does not touch are left alone: Git refuses only when a path the merge would write is locally modified, and it aborts cleanly. So the merge attempt itself is the gate — run it, and on a nonzero exit report the paths Git names and stop. Do not pre-judge eligibility from a path-overlap guess. **Staged** changes are the one exception: they block the merge even with no path overlap, so name them and ask.

This relaxation applies **only** to the post-rebase merge in the auto-land procedure, where the branch is a strict descendant of the trunk and the merge therefore cannot conflict. It is never general licence to merge into a dirty tree, because `git merge --abort` is documented as unable to reconstruct pre-existing uncommitted changes in some cases.

### Why step 0 of cleanup is not optional

A merge with the wrong ref can report success without landing the intended branch. Cleanup in that state could discard the only local copy of its work.

`git merge-base --is-ancestor <branch> <trunk>` is the assertion that catches it. `git branch -d`'s "not fully merged" refusal is not a substitute: it refuses for whichever reason it hits first, and may report merely *"used by worktree"* if the worktree is still registered. See `landing-merge.md` for the merge and cleanup sequence.

The trunk is the one durable working tree; branches and worktrees are transient — created per task, torn down once merged.
