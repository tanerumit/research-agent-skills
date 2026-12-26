# Landing completion message

Use this brief session message after successful landing in every repository and mode: manual merges, advisory sessions, atomic lanes, standing lanes, and sequential batches. Report actual outcomes; do not repeat the work history.

Lead with the target branch and landing SHA. Include verification or verified-tree carry-forward, cleanliness, remaining findings, and applicable push reporting. Always add:

- **Origin status:** the comparison ref and both counts, `N ahead, M behind`. For a `master` target tracking `origin/master`, write `origin/master: N ahead, M behind`; use the actual origin ref in other repositories.
- **Cleanup names:** each deleted branch; include the worktree path when it was removed, or the session path and parked state when it was retained. Name retained standing branches and their worktrees instead of calling them deleted.

Identify the merged source branch and its worktree even when cleanup is deferred.

Capture branch and worktree names before cleanup. Compute counts from the final target after cleanup and any authorized push. Use the target's configured origin upstream, or an existing `origin/<target>` ref:

```powershell
git rev-list --left-right --count <target>...<origin-ref>
```

The left count is ahead; the right count is behind. If origin or its tracking ref is absent, report origin status as unavailable instead of inventing counts. When the landing sync fetch was skipped, label the counts as cached.

Keep cleanup wording compact:

- `Deleted branch <branch>; working tree clean.`
- `Removed worktree <path> and branch <branch>; working tree clean.`
- `Deleted branch <branch>; session <path> parked; working tree clean.`
- `Retained branch <branch> in <path>; working tree clean.`

Omit commentary about absent worktrees. Include only findings that remain and push outcomes required by the active workflow's reporting rules. For a batch, report origin counts once for the final target and list the cleanup names.
