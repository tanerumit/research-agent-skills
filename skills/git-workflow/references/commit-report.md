# Commit completion message

Use this brief session message after committing in every repository and mode, including trunk commits and checkpoint shortcuts.

Lead with the commit SHA and branch name. Include the worktree path when working in a linked worktree. Read the actual commit subject, branch, and checkout identity from Git; omit commentary about absent worktrees.

```text
Committed <sha> on <branch>.
<type>(<scope>): <subject>

- Checks: <exact check and result>.
- Working tree <clean or remaining dirty paths>; <branch disposition>.
```

For a linked worktree, the first line becomes:

```text
Committed <sha> on <branch> in worktree <path>.
```

Report task-branch disposition: ready to land only when completion and verification requirements are met; otherwise retained for follow-up or review. Include remaining findings, residual risk, and push outcomes required by the active workflow. Checkpoint shortcuts retain their base-branch and unmerged-state reporting.

After landing, use `landing-report.md` to report origin ahead/behind counts, integration proof, and named branch/worktree cleanup.
