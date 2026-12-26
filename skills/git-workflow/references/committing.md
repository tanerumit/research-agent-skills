# Committing — mechanics and edge cases

Load at commit time when the working tree holds untracked files or staged deletions, when other sessions share the checkout, on any `pathspec did not match` error, when committing from PowerShell or passing a multi-line message from any shell, or for the worked message example. `SKILL.md` § *Commit* carries the gate and the core rules; this file carries the mechanics.

After a successful commit, use `commit-report.md` for the session completion message.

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

## Exact commit scope

Inspect both staged and unstaged diffs before a dirty-tree commit. A pathspec commit (`git commit -m "…" -- <paths>`) takes the whole working-file version of named tracked paths and ignores other staged paths. It is safe only when all hunks in each named file belong to the task. Separable same-file hunks can be staged as a task-only patch, but commit from the exact task index only when the unrelated index remains preserved; if the procedure cannot ensure that, leave the commit pending. Never unstage another writer's changes.

For scripted partial staging, keep Git diffs as bytes from capture through hunk selection and `git apply --cached`. Pass patch bytes directly to the subprocess; avoid shell text pipelines and `text=True` on patch stdin, which can change LF to CRLF on Windows. If text processing is necessary, explicitly decode UTF-8, preserve LF, and encode UTF-8 again; the Windows locale encoding can corrupt non-ASCII context. Check the selected patch with `git apply --cached --check` before applying it, then inspect the staged diff.

Two pathspec edge cases also matter:

**Untracked files (`??` in `git status`) are not known to git** and silently error with `pathspec did not match any file(s) known to git` when used with `git commit -- <path>`. Run `git add <path>` first to register them, then commit normally (with or without an explicit pathspec).

**A staged deletion (`D ` in `git status`) may fail the same way** because the path is gone from the working tree. Verify the index scope before any bare commit:

```bash
git diff --cached --name-status     # confirm the index holds ONLY this task's paths
git commit -m "<type>(<scope>): <subject>"
```

If the index holds unrelated changes, do not make a bare commit. Preserve their index state and use a supported exact-index procedure or leave the deletion pending. This can arise when closing a board item or retiring a file.

## Confirm a commit made in a shared checkout

Git records the index as it stands when the commit object is written, after pre-commit hooks finish. If another session stages a path while hooks run, the commit includes it, even though `git diff --cached` showed only task paths beforehand. After committing in a checkout that other sessions may also use (typically the primary under branch or trunk mode), compare the result with the paths you staged:

```bash
git show --stat --format=%s HEAD   # every listed path must be one you staged
```

Report any extra path to the owner. Do not amend or reset without approval, because the swept-in change belongs to another writer who may still expect to commit it. To avoid the race, commit from a separate worktree.

## Message example

```text
fix(validation): handle null values in input validation

Added guard clauses for NULL and NA inputs in validate_params().
Affects validate_params.R and the wind_profile() pipeline entry point.
```

Subject ≤ 72 characters, no trailing period; type ∈ {`fix`, `feat`, `refactor`, `docs`, `test`, `chore`}; body wrapped at 120 characters names what changed, why, and where.
