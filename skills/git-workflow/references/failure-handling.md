# Failure handling

Load when work is partial, blocked, check-failing, or conflicting. Preserve recoverable work; never land incomplete or failing work on the trunk. Recovery does not expand authority: stash, reset, destructive cleanup, history rewriting, and publishing retain the gates in `SKILL.md`. Never stash, reset, or unstage changes to force a blocked merge through. Reconcile the existing authoritative task record or fallback DEVLOG.md when it carries resume state.

## No meaningful progress

Do not create a commit or delete the branch. Report the attempts, evidence, blocker, and the decision needed to proceed.

## Partial progress

On an authorized feature branch, an explicit `save as it is` request may checkpoint coherent incomplete or check-failing task work when repository policy permits. Label `[WIP]` or equivalent honestly, including failed, interrupted, or unrun checks; it is not ready to land. Without that request, preserve work and use `testing-policy` to choose the next evidence. On trunk, keep incomplete or failing work uncommitted under the repository's gate; do not silently relocate it to a new branch. A checkpoint is local; a branch push needs explicit sharing or backup authority.

## Check fails after a complete attempt

Preserve the changes and report the failing command and result. Diagnose and repair before claiming readiness or landing. An explicit feature-branch `save as it is` may retain an honest local checkpoint under repo policy; it does not convert the failed gate into a pass.

## Malformed injected Git config

If Git reports a missing `GIT_CONFIG_VALUE_<n>` or related injected-config error, inspect the named `GIT_CONFIG_COUNT`, key, and value slot. Repair only the malformed slot or run the command in an environment that omits that specific invalid injection. Preserve unrelated injected entries and runtime controls; never blanket-clear the `GIT_CONFIG_*` family.

## Gate interrupted by the environment

A commit gate that is terminated — an out-of-memory kill, a runner timeout, a lost session — has reported no result. Separate it from a failure before acting: read the gate's output for a reported verdict, and treat truncation without one as an interruption. Verify the same surface in short-lived batches so each process exits and releases its resources, then retry the gate when the constraint eases. Record an interruption as unverified rather than as a pass, and resolve it by retrying rather than by disabling or bypassing the hook: a batched run supplies evidence, while the gate still decides.

## Scratch repository captures the session

Run Git in a scratch or fixture repository with `git -C <path>` and keep the session's working directory in the host repository. Hooks that locate their script through `git rev-parse --show-toplevel` resolve the scratch repository once the session sits inside it, so every hooked tool call fails, and the directory cannot be deleted while the shell holds it. Recovery needs the owner to remove the scratch repository from outside the session.

## Merge conflicts

Inspect Git state before acting. Resolve carefully within the authorized task; do not discard either side blindly. Report files requiring manual resolution. If ownership or the intended resolution is unclear, preserve the conflict and request direction. Do not delete the branch or worktree.

## Merge or checkout reports `fatal: stash failed`

Do not assume an unchanged repository from the message alone. Inspect `git status`, the current branch and HEAD, merge/rebase state, and the stash list to determine what happened. An automatic stash or concurrent writer may have changed state before failure. Preserve unrelated work and any recovery entries. Disable automatic stashing for a retry; never discard generated or authored changes merely to make it succeed. Retry only after the blocking condition is understood and resolved within existing authority; otherwise report the exact paths and recovery decision needed.
