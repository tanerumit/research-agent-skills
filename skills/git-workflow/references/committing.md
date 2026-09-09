# Committing — mechanics and edge cases

Load at commit time when the working tree holds untracked files or staged deletions, on any `pathspec did not match` error, when committing from PowerShell or passing a multi-line message from any shell, or for the worked message example. `SKILL.md` § *Committing* carries the gate and the core rules; this file carries the mechanics.

## Gate required checks before Git writes in PowerShell

A failing native command does not necessarily stop a semicolon-separated PowerShell command sequence. Run validation and the subsequent `git commit` in separate tool calls, or inspect `$LASTEXITCODE` immediately after each required native check and exit nonzero before any write. Never place a commit after a required check unless that check's failure is guaranteed to stop execution.

## Match here-string syntax to the tool, not the OS

On Windows a runtime often exposes **both** a Bash tool and a PowerShell tool. The here-string syntaxes are not interchangeable, and picking the wrong one corrupts the commit message rather than failing:

- `@'…'@` is **PowerShell only**. Passed to a Bash tool it is literal text, so `git commit -m @'…'@` produces a commit whose subject line is a bare `@` and whose real subject sits on line 2.
- In Bash, pass a multi-line message on stdin instead:

  ```bash
  git commit -F - <<'EOF'
  <type>(<scope>): <subject>

  <body>
  EOF
  ```

Verify after any multi-line message — the malformed form commits successfully, so exit status proves nothing:

```bash
git log -1 --format=%s      # the subject alone; should not be "@" or empty
```

Fixing it means amending, which needs explicit user confirmation, and it is only clean while the bad commit is still `HEAD` — after the next commit it takes a rebase. Check before moving on.

## Pathspec edge cases

The explicit-pathspec guard (`git commit -m "…" -- <paths>`) commits the working-tree state of exactly those paths and ignores the rest of the index. Two cases break it:

**Untracked files (`??` in `git status`) are not known to git** and silently error with `pathspec did not match any file(s) known to git` when used with `git commit -- <path>`. Run `git add <path>` first to register them, then commit normally (with or without an explicit pathspec).

**A staged deletion (`D ` in `git status`) fails the same way** — the path is gone from the working tree, so `git commit -- <deleted-path>` aborts with the same error. The pathspec guard is unavailable here, so verify the index scope explicitly and then commit bare:

```bash
git diff --cached --name-status     # confirm the index holds ONLY this task's paths
git commit -m "<type>(<scope>): <subject>"
```

If the index also holds unrelated paths, commit the deletion separately rather than widening the commit. This case is common where a workflow removes a file as part of the task — closing a board item, pruning a generated file, retiring a source.

## Message example

```text
fix(validation): handle null values in input validation

Added guard clauses for NULL and NA inputs in validate_params().
Affects validate_params.R and the wind_profile() pipeline entry point.
```

Subject ≤ 72 characters, no trailing period; type ∈ {`fix`, `feat`, `refactor`, `docs`, `test`, `chore`}; body wrapped at 120 characters names what changed, why, and where.
