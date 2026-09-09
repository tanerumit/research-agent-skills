# Landing: merging into the trunk

Load before any merge into the trunk: the `origin` sync check, the merge itself, the post-merge assertion, and cleanup. Deciding whether to *push* afterwards is a separate gate — `landing-push.md`. Concurrent-session landing order: `parallel-landing.md`.

## Stay in sync with `origin`


Before merging a branch into the trunk or pushing the trunk, check the local trunk against `origin` so cross-machine work doesn't diverge silently:

```bash
git fetch origin
git status -sb
```

| Local trunk vs `origin/<trunk>` | Action |
|---|---|
| Behind | Fast-forward first (`git pull --ff-only`), then merge or push. |
| Ahead | Continue; push per the checkpoint or on request. |
| Diverged (both ahead and behind) | Stop and ask before reconciling — do not auto-rebase or force-push. |

For a feature-branch merge, run this **on the trunk after checking it out and before merging the branch in**, so a branch built on a stale trunk is caught. Skip the fetch when `origin` is unavailable or the user is offline, and report that sync was not verified.

## Merge


### Assert `HEAD` is on the trunk first

The `git checkout <trunk>` below is a step, not an assertion. A checkout of a branch another linked worktree already holds leaves the checkout **detached at that branch's tip** rather than failing, so under `worktree_policy: always` or `concurrent` any session can leave the primary detached — after your pre-flight ran, and before your merge.

```bash
git rev-parse --abbrev-ref HEAD   # must print the trunk name; `HEAD` means detached
```

`HEAD` is the Pre-flight *Detached HEAD* row arriving at landing time: **stop, report the SHA, and ask.** Do not merge first and check afterwards. A merge into a detached `HEAD` exits **0** and prints an ordinary file summary while writing an unreferenced commit that fuses two unrelated branches; the trunk is untouched and the branch you meant to land is still unmerged.

The post-merge `git merge-base --is-ancestor` in *After merge — clean up* is the backstop, not the guard: it catches this only if you reach it, and every step after it deletes the branch and its worktree.

### When the branch renames a path, grep the trunk for the old literal

A branch that **moves a tracked path and adds a resolver for it** merges cleanly and textually while leaving every hardcoded reference to the old location pointing at nothing. Rename detection reports the move as a single high-similarity rename and says nothing about the literals elsewhere in the tree that named the old path; the new resolver helps only the callers that go through it.

List the branch's renames, then search for each old path:

```bash
git diff --diff-filter=R -M --name-status $(git merge-base <trunk> <branch>) <branch>
git grep -n -F '<old/path>'
```

Classify every hit — the distinction is what makes the grep actionable instead of noise:

| Hit | Action |
|---|---|
| **Live target** — a path resolved at run time by code, config, a link, or an instruction to a future agent | Fix it. Route it through the resolver the branch added; a bare literal bypasses that resolver, which is the whole defect. |
| **Historical prose** — history and changelog rows, design notes, or text describing the old state or a retained compatibility fallback | Leave it. Rewriting it falsifies the record. |

Two traps make this worth doing before the merge rather than after:

- **A green branch proves little.** Tests that build fixtures under `tmp_path` keep passing whatever the real layout does, so a suite can stay green except for the one test that reads the *real* path — and a branch whose check ran before the rename never saw even that. Run the documented check on the merged trunk, not on the branch's own report.
- **Non-code targets have no check at all.** A dashboard link, a docs cross-reference, or a line of skill guidance naming the moved file resolves to nothing, and no test or status command notices. Only the grep does.

### The merge

```bash
git checkout <trunk>                     # from the main worktree if the branch lives in a linked one
git fetch origin && git pull --ff-only   # sync first — see above
git merge --no-ff <feature-branch>
```

A fast-forward is fine for a trivial one-commit branch. On a nonzero exit, report the paths Git names and stop — never `stash`, `reset`, or unstage to force a merge through.

#### The one false positive: a stale stat cache

`local changes would be overwritten by merge` can name files whose content is byte-identical to the index. Git decides dirtiness from cached stat data, so an editor, indexer, or sync client that rewrites a file's mtime without changing its bytes (Obsidian on an open vault, an IDE, Dropbox/OneDrive) makes clean files look modified. Under `worktree_policy: always` this surfaces often, because every task ends in a merge into a checkout something else may have open.

Prove it before acting. For **every** path Git named:

```bash
git hash-object <file>      # worktree content
git rev-parse :<file>       # index content
```

| Result | Action |
|---|---|
| All paths match | Stale stat cache. `git update-index --really-refresh -- <file> …`, then retry the merge. |
| Any path differs | Real uncommitted work. Stop and report — this is the case the prohibition above covers. |

`update-index --really-refresh` re-reads content to recompute the cache; it cannot discard work, so it is not "forcing the merge through" and is outside the stash/reset/unstage prohibition. Two operational notes: pass **file paths, not directories** (a directory is silently ignored), and expect a nonzero exit plus a `<file>: needs update` line for any genuinely-modified file in the same invocation — that is the command reporting real changes, not failing. If the toucher is still running, refresh and merge in one command so the mtimes cannot go stale again in between.

#### When the editor does more than touch mtimes

The same programs that dirty a stat cache also **rename and rewrite tracked files** while you work. Obsidian on an open vault is the common case in this repo — its properties editor rewrites frontmatter, and a stray interaction in the file explorer renames a note — but an IDE, a formatter-on-save, or a sync client does the same. Three symptoms, all of which read as your own tooling misbehaving:

- **A tracked file goes missing**, or an unfamiliar name appears beside it. The board or index silently loses an entry.
- **A value you just committed comes back modified** seconds later, with no edit of yours in between.
- **Files you never touched** show as modified across unrelated commands.

Before assuming your own commands did it, check whether such a program is running (`Get-Process Obsidian`, or the equivalent). Then:

- **To restore a renamed file**, prove the content first — `git hash-object <stray-file>` against `git rev-parse :<original-path>`. Matching hashes mean a pure rename, so renaming it back is lossless. Compare normalized for line endings: a `git show` of the index emits LF, so a CRLF worktree file appears to differ on every line.
- **To stop a rewrite loop**, emit the form the editor normalizes *to*, not the form you prefer. A quoted `queue: "3"` that the properties editor unquotes on sight leaves every written note dirty; writing `queue: 3` ends the churn at the source. Preserving the original quoting only defers the rewrite.

Treat a file the editor is actively rewriting as genuinely uncommitted work — it is — and follow the stop-and-report rule above rather than refreshing the index past it.

### After merge — clean up

A merged branch, and any worktree backing it, have served their purpose — unless the branch is one that survives.

**Decide which it is first.** A standing lane, or a task landing one increment of several, keeps its branch and worktree and gets resynced instead of deleted:

```bash
git -C <lane-worktree> merge --ff-only <trunk>   # the merge made the lane an ancestor
```

`--ff-only` is the point: it asserts the lane held nothing the trunk lacks, and a non-fast-forward failure means the merge missed something — reconcile, never reach for a plain merge. Push afterwards if the lane has an upstream, and rerun the check: the lane now holds code it did not have when it last passed.

To remove a finished branch:

0. **Confirm the merge landed.** `git merge-base --is-ancestor <branch> <trunk>` must return 0 before any step below. Nonzero means stop and keep everything.
1. If the branch had a transient worktree and it's no longer needed: `git worktree remove <path>`, then `git worktree prune` — **before** touching the branch, because a branch checked out in a registered worktree cannot be deleted (`git branch -d` refuses with `used by worktree`), and under `worktree_policy: always` that is every task branch. `remove` refuses while the worktree is dirty; `--force` (which discards uncommitted content) needs explicit user confirmation. On Windows, read the MAX_PATH case below before reading an error here as "nothing happened". For reusable session capacity, use `task-land`; it integrates the task and returns the clean worktree to its detached idle state. For a session that has no ready task, `task-recover <selector> --action release --reason "<why>"` is the administrative release.
2. Delete the merged branch locally: `git branch -d <branch>` (the `-d` form deletes only when fully merged — a backstop, not a substitute for step 0). Delete its remote **only if you had pushed it**: `git push origin --delete <branch>`.
3. Evaluate the backup checkpoint (below) now that the task's work is on the trunk.

#### The other false positive: `worktree remove` fails halfway on Windows

`git worktree remove` can abort with `Filename too long` **after** it has already de-registered the worktree and deleted its `.git` file. The path vanishes from `git worktree list` while every file stays on disk, so a failed removal reads as a completed one and the orphan is found only later. This is the mirror image of the stale-stat-cache case above: there Git refuses work that is safe, here Git reports an error for work it has already half-done.

Generated trees invite it, because MAX_PATH is 260 characters and a worktree accumulates depth nobody authored: pytest tmpdirs, `node_modules`, and Snakemake's `.snakemake/metadata/`, which base64-encodes an entire absolute output path into a single filename.

Measure before removing, and finish the job if it aborts anyway:

```powershell
Get-ChildItem -LiteralPath <path> -Recurse -Force |
  ForEach-Object { $_.FullName.Length } | Sort-Object -Descending | Select-Object -First 1
Remove-Item -LiteralPath '\\?\<path>' -Recurse -Force   # only after the abort
git worktree prune
```

The `\\?\` prefix opts the call out of MAX_PATH. Confirm the worktree is clean first: this is a plain recursive delete with no Git safety net, so it discards uncommitted content exactly like `--force` and needs the same explicit user confirmation. `git config core.longpaths true` is the durable fix and lets Git finish the removal itself.

Why a dirty primary checkout does not block an auto-land: `parallel-landing.md` § *Rationale*.
