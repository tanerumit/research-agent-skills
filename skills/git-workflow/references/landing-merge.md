# Landing: merging into the trunk

Load before merging into trunk: `origin` sync, candidate gate, merge, equivalence and ancestry assertions, and cleanup. Deciding to *push* afterwards is a separate gate — `landing-push.md`. Concurrent-session landing order: `parallel-landing.md`; completion message: `landing-report.md`.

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

For an adopted persistent todo-board, use `task-land` or `merge-guarded` from the worktree-session backend. These hold the canonical board lock, reject branch board deltas and check the actual merge tree before merging. Direct `git merge` does not provide that protection. Reconcile legacy board deltas explicitly before landing. A policy-enabled bounded maintenance exception requires the pinned record described in `configuration-options.md`; other feature landings follow the landing table in `SKILL.md` and any standing landing authority in repository instructions.


### Assert `HEAD` is on the trunk first

The `git checkout <trunk>` below is a step, not an assertion. Standard Git refuses to check out a branch already held by another linked worktree unless an explicit override is used. Check its exit status and actual HEAD; do not infer success or a silent detach from the requested command.

```bash
git rev-parse --abbrev-ref HEAD   # must print the trunk name; `HEAD` means detached
```

If HEAD is detached or not the intended trunk, stop and reconcile the actual checkout state before merging. A successful merge into a detached HEAD does not land on the trunk.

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

- **A stale green branch proves little.** Tests that build fixtures under `tmp_path` keep passing whatever the real layout does, so a suite can stay green except for the one test that reads the *real* path. Account for target changes and real-path consumers using the synchronization and evidence-reuse rules below; rebase only when the target is not already ancestral.
- **Non-code targets need applicable checks.** Use link or consumer checks where available and grep for old literals that those checks may miss.

### The merge

Before merging an eligible unpushed single-owner branch, rebase it only when the synced trunk tip is not already ancestral to the candidate. Follow `testing-policy` for relevant evidence on the final candidate; reuse a valid prior check when candidate, inputs, and environment are equivalent. Required runtime verifiers, including advisory `task-land --verify`, still execute. Stop on a failed required gate. Merge that exact tested commit, then compare committed trees:

```bash
git diff --quiet <tested-commit> <trunk>
git merge-base --is-ancestor <tested-commit> <trunk>
```

When both commands succeed, the merged target contains the tested tree and the candidate is ancestral; do not rerun the same gate. If the tree comparison fails—because of conflict resolution, merge drivers, independently developed target changes, or any other integration difference—run the documented check on the merged target before cleanup. For persistent sessions, load `session-integration.md`; advisory `task-land` requires `--verify` on the candidate and conditionally reruns it for a non-equivalent merge. Atomic lanes retain their frozen-SHA procedure.

Advisory `task-land` rebases only when its captured target SHA is not ancestral to the candidate. Otherwise it preserves the graph, including merges retaining original evidence commits. Verification remains mandatory. Pins on branches needing rebase remain unprotected; synchronize while preserving ancestry before `task-land` when pins must survive.

```bash
git checkout <trunk>                     # from the main worktree if the branch lives in a linked one
git fetch origin && git pull --ff-only   # sync first — see above
git -c merge.autoStash=false merge --no-ff <feature-branch>
```

A fast-forward is fine for a trivial one-commit branch. On a nonzero exit, report the paths Git names and stop — never `stash`, `reset`, or unstage to force a merge through.

#### Diagnose an overwrite refusal

An overwrite refusal may reflect real local edits or stale stat information. Inspect every named path before retrying. Do not assume either diagnosis from the error text alone.

Prove it before acting. For **every** path Git named:

```bash
git hash-object <file>      # worktree content
git rev-parse :<file>       # index content
```

| Result | Action |
|---|---|
| All paths match | Stale stat cache. `git update-index --really-refresh -- <file> …`, then retry the merge. |
| Any path differs | Real uncommitted work. Stop and report — this is the case the prohibition above covers. |

`update-index --really-refresh` recomputes cached stat information; use it only after content comparison confirms equality. Pass file paths, not directories. A `<file>: needs update` result means inspect that path again.

#### When the editor does more than touch mtimes

An editor, formatter, or sync client may rename or rewrite tracked files while a task runs. Inspect actual state when files disappear, reappear dirty, or change without a task edit:

- **A tracked file goes missing**, or an unfamiliar name appears beside it. The board or index silently loses an entry.
- **A value you just committed comes back modified** seconds later, with no edit of yours in between.
- **Files you never touched** show as modified across unrelated commands.

Before assuming your own commands did it, check whether such a program is running (`Get-Process Obsidian`, or the equivalent). Then:

- **For an apparent rename**, compare worktree and index content before restoring a path; account for line-ending normalization.
- **For repeated rewrites**, identify the writer and preserve its changes until the authorized owner resolves the conflict.

Treat a file the editor is actively rewriting as genuinely uncommitted work — it is — and follow the stop-and-report rule above rather than refreshing the index past it.

### After merge — clean up

A merged branch, and any worktree backing it, have served their purpose — unless the branch is one that survives.

**Decide which it is first.** A standing lane, or a task landing one increment of several, keeps its branch and worktree and gets resynced instead of deleted:

```bash
git -C <lane-worktree> merge --ff-only <trunk>   # the merge made the lane an ancestor
```

`--ff-only` asserts the lane held nothing the trunk lacks. A non-fast-forward failure requires reconciliation, not a plain merge. Apply the active push policy afterwards. Recheck only claims invalidated by the lane's new tree or environment; preserve any required lane gate.

To remove a finished branch:

0. **Confirm the merge landed.** `git merge-base --is-ancestor <branch> <trunk>` must return 0 before any step below. Nonzero means stop and keep everything.
1. If the branch had a transient worktree and it's no longer needed: `git worktree remove <path>`, then `git worktree prune` — **before** touching the branch, because a branch checked out in a registered worktree cannot be deleted (`git branch -d` refuses with `used by worktree`), and under `worktree_policy: always` that is every task branch. `remove` refuses while the worktree is dirty; `--force` (which discards uncommitted content) needs explicit user confirmation. On Windows, read the MAX_PATH case below before reading an error here as "nothing happened". For reusable session capacity, use `task-land`; it integrates the task and returns the clean worktree to its detached idle state. For a session that has no ready task, `task-recover <selector> --action release --reason "<why>"` is the administrative release.
2. Delete the merged branch locally: `git branch -d <branch>`. If it has an upstream, first run `git branch --unset-upstream <branch>` after proving ancestry to trunk. Git otherwise checks merge status against that upstream, which may be an older remote backup. Keep `-d` as a backstop. Delete its remote **only with explicit authorization**: `git push origin --delete <branch>`.
3. Evaluate the backup checkpoint (`landing-push.md`) now that the task's work is on the trunk, unless the landing came from a `wrap it up`, `wrap this up` or `save as it is` shortcut or carries a keep-local instruction; those never evaluate it (`shortcuts.md`).

#### Partial worktree removal on Windows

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
