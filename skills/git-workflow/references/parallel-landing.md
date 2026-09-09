# Landing under concurrency

Load when an isolation branch is ready to land and more than one session is in play. Covers who may merge, the rebase-then-merge order, what a dirty primary checkout does and does not block, and the assertion that must pass before any cleanup. Worktree setup: `worktrees.md`. The merge procedure itself: `landing-merge.md`.

- **Assign one integration owner:** only one active session may update or merge through the primary checkout. Other sessions commit and report their isolation branches; they do not independently auto-land. Without a clearly designated live integration owner, treat `isolation_landing: auto` as `approval` for that run.
- **Land sequentially:** the integration owner merges one branch to the trunk, then rebases the next on the updated trunk before landing it. For `isolation_landing: auto`, a complete, verified, eligible isolation branch rebases, reruns its documented check, merges from the main worktree, and cleans up without another prompt. For `approval`, or on any conflict, failed check, staged changes in the primary checkout, explicit hold, uncertain owner/liveness, or overlap needing judgment, stop for the user's merge decision. This rebase of an unpushed, single-owner isolation branch is standard, not a confirmation-gated destructive op (see **Safe behavior rules** in `SKILL.md`).
- **Rebase immediately before the merge — the order carries the safety.** Once rebased onto the trunk tip the branch is a strict descendant, so the merge cannot conflict; that is what makes landing over unrelated uncommitted work safe. If the trunk moves between the rebase and the merge (another branch landed, a trunk commit slipped in), re-rebase and rerun the check before merging, or stop. Never reverse the order: merging first and rebasing after forfeits the guarantee.
- **Unrelated uncommitted work in the primary checkout is not a blocker.** Only staged changes are — they make Git refuse even with no path overlap, so name them and ask. Unstaged modifications and untracked files outside the merge's touched paths survive the merge untouched; overlapping ones make Git refuse by name and abort cleanly, which is the gate. Run the merge and read its exit code rather than pre-computing overlap, and never `stash`, `reset`, or unstage to clear the way. Report the dirty paths the merge landed over so loose ends stay visible:

  ```bash
  git -C <main> merge --no-ff <branch>          # nonzero exit ⇒ report Git's named paths, stop
  git -C <main> status --porcelain -z           # for the report: what was left uncommitted
  ```
- **Assert the branch actually landed before any cleanup — exit 0 is not proof.** If the branch argument never reaches `git merge` (a shell-quoting mishap swallows it — likeliest with a multi-line `-m` message — or the ref is typo'd), Git falls back to merging the branch's **configured upstream**. Whenever the local trunk is ahead of `origin` — the normal state between backup checkpoints, and always so where push is on request — that fallback is a guaranteed no-op: `Already up to date`, exit **0**, nothing merged. Read as success it authorizes deleting the branch and its worktree, discarding the work. So gate cleanup on an explicit reachability check, not the exit code:

  ```bash
  git -C <main> merge-base --is-ancestor <branch> <trunk>   # must be 0 before ANY cleanup
  ```

  Nonzero means the merge did not happen: stop, keep the branch and worktree, and report. `Already up to date` on a branch you just committed to is a red flag, never a no-op to shrug at — re-run the merge with the ref as its own argument (simplify the `-m` message to a single line to rule out quoting) and confirm the trunk's commit count moved. Don't rely on `git branch -d` to catch this: it refuses for whichever reason it hits first — *"not fully merged"*, or merely *"used by worktree"* if the worktree is still registered — so its refusal is an incidental backstop, not the check. The same assertion is step 0 of **After merge — clean up** in `landing-merge.md` and a safety invariant in `SKILL.md`.
- **Land from the main worktree.** The trunk cannot be checked out in a linked worktree (Git refuses: it's already checked out in the main tree). Run the merge-back from the main worktree — `git -C <main-worktree-path> merge --no-ff <branch>` — or hand landing to the session that owns the main tree. Then remove a transient worktree, or park a reusable session slot; both paths delete the merged task branch only after the ancestor assertion.

## Rationale


### Why a dirty primary checkout does not block an auto-land

Unstaged modifications and untracked files that the merge does not touch are left alone: Git refuses only when a path the merge would write is locally modified, and it aborts cleanly. So the merge attempt itself is the gate — run it, and on a nonzero exit report the paths Git names and stop. Do not pre-judge eligibility from a path-overlap guess. **Staged** changes are the one exception: they block the merge even with no path overlap, so name them and ask.

This relaxation applies **only** to the post-rebase merge in the auto-land procedure, where the branch is a strict descendant of the trunk and the merge therefore cannot conflict. It is never general licence to merge into a dirty tree, because `git merge --abort` is documented as unable to reconstruct pre-existing uncommitted changes in some cases.

### Why step 0 of cleanup is not optional

A merge that never received a valid branch argument — a multi-line `-m` message swallowing it, a typo'd ref — merges the branch's configured **upstream** instead. That is a guaranteed no-op whenever the local trunk is ahead of `origin`, which is the normal state here: `Already up to date`, exit **0**, nothing merged. Branch and worktree deletion at that point discards the work.

`git merge-base --is-ancestor <branch> <trunk>` is the assertion that catches it. `git branch -d`'s "not fully merged" refusal is not a substitute: it refuses for whichever reason it hits first, and may report merely *"used by worktree"* if the worktree is still registered. See **Land sequentially** in `parallel-agents.md` for the same assertion in the concurrent-landing path.

The trunk is the one durable working tree; branches and worktrees are transient — created per task, torn down once merged.
