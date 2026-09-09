# Worktrees for parallel sessions

Load when more than one agent or session works the same repo concurrently, or under `worktree_policy: always`. Covers choosing isolation, creating the worktree, what does not travel into it, and reconciling leftovers. Landing a branch from a parallel session: `parallel-landing.md`.

When more than one agent or session works the same repo at the same time, **isolate each on its own branch in its own worktree.** Two agents sharing one working tree share one index and one `HEAD`: they stage each other's half-finished edits, race on commits, and produce interleaved, unbisectable history. A shared branch worked from separate directories still tangles history and collides on push.

**Selecting isolation:** resolve `worktree_policy` before relying on detection.
Under `always`, the primary checkout is integration-only and every modifying
task enters an isolated worktree before editing; this closes the simultaneous-start
race where two sessions both see no existing worktree. Under the default
`concurrent` policy, when it's plausible another agent is active, run
`git worktree list` at pre-flight — existing task worktrees (or the user saying
another session is running) means these rules apply. A roster shows registered
transient worktrees, not live session ownership, so treat ambiguous worktrees
conservatively. A reusable slot has a stronger signal: detached is idle and a
checked-out branch is occupied. Isolation applies in every mode — even `lite`'s trunk-only
model — because isolation branches are transport, not ceremony. Read
`isolation_landing` before editing and report whether the branch will auto-land
or wait for approval.

One agent ⇒ one branch ⇒ one worktree under
`<workspace>/.worktrees/<repo>/<task-or-slot>`.

For an always-isolated session, use the bundled launcher because it creates or
safely reuses the task worktree at that only supported location and starts the
client inside it:

```bash
python <git-workflow-dir>/scripts/worktree-session.py start \
  --task <task> --type <type> -- codex
```

When repeated environment or fixture setup is materially expensive and task
territories vary, use a small pool of persistent detached worktrees instead.
Each slot still carries one short-lived task branch at a time; before claiming
another, compare expected write paths and mutable runtime targets across active
tasks. Read `session-slots.md` for the choice, launcher commands, safe parking,
and the shared-contract-first pattern.

Use `--dry-run` first when the target path or branch is uncertain. The target
is always `<workspace>/.worktrees/<repo>/<task-or-slot>`, outside the repository.
Alternate roots and provider-specific in-repo worktrees are unsupported, so
task checkouts never appear to tools that walk the tree. Full setup and hook
guidance: `worktree-enforcement.md`.

- **Never** put two agents on the same branch or in the same working tree.
- **Partition by files or modules** where possible — disjoint paths merge cleanly regardless of order.
- **Keep branches short-lived** so they don't drift from the trunk.
- **Reserve a board item on trunk first** when the repository uses a note-per-item board: create and commit the item on the main worktree, then branch from that commit. This coordination commit records a valid reservation, not incomplete implementation work. Do not allocate a date-letter item independently inside a linked worktree.
- **A fresh worktree starts without untracked or gitignored state** — envs, build outputs, generated runtime files, local config, and **test fixtures kept out of history** don't follow from the main tree. Regenerate or copy what the task needs before working. Declare the recurring ones in `.git-workflow.yml` as `worktree_seed:` (see `configuration.md`) so the launcher copies them at creation instead of each session rediscovering the gap.

  **Why this is a correctness rule and not an ergonomics one:** where the suite *skips* on a fixture's absence rather than failing, the worktree reports a **green suite that never ran the affected layer**. Measured in one repo: an unseeded worktree gave *1567 passed, 31 skipped* and read as a clean pre-merge gate; seeded, the same commit gave *1590 passed, 8 skipped* — 23 tests that had silently not run, on a branch whose change was precisely what they cover. A skip-on-absence guard converts missing data into false confidence.

  **Copy, never symlink.** A seeded path is typically a working directory some tool writes into — a test that runs a real build against its fixture is the normal case. A link points two checkouts at **one** directory, which is the shared mutable state worktrees exist to prevent, arriving through the test suite rather than a deliberate run. A copy gives the worktree its own.

  **A seed inherits the primary's fixture AGE, and nothing reports it.** The copy is faithful to the primary at that moment, which is not the same as current: an untracked fixture regenerated *inside* a worktree never travels back, so the primary can be the stale copy while a months-old worktree holds the correct one. Measured in one repo: two lanes seeded the same day both failed a contract test that **passed** in an older worktree — the primary's fixture carried a superseded column order (mtime one day behind), and the run that had regenerated it had happened in a worktree where the fixture is untracked. **When a freshly seeded worktree fails a fixture-dependent test, compare the artifact across checkouts — header, shape, mtime — before diagnosing the code.** The failure looks exactly like a regression and is not one. Then fix the source: propagate the regenerated fixture back to the primary, or make regeneration something only the primary may do. In reusable session capacity this comparison runs automatically at each allocation — `task-start` refreshes a copy the primary has moved past and refuses to overwrite one that leads it (`session-slots.md` § *Persistent-state checks*); everywhere else it stays a manual diagnostic.

  **The exception, declared separately as `worktree_link:` — untracked configuration a tool READS.** Per-user agent and editor directories (`.claude/`, `.codex/`, `.agents/`) are gitignored, so they too stay behind, but sharing them is the entire point: one definition, edited once, seen by every checkout. Copying forks it, and a fork of a config directory is worse than its absence because it keeps answering with last week's version. The failure mode is also different in kind from a fixture's: nothing errors, the session simply has fewer skills and personas than the primary would give it, and reports nothing. Measured in one repo: a worktree's catalog was missing 14 of the 18 project skills — precisely the domain-specific ones — while every generic process skill resolved from the user-level directory and made the loss invisible.

  **Do not borrow the primary checkout to run a branch's gate instead.** `git checkout --detach <branch>` in the main tree, run, `git checkout <trunk>` parses as safe and is not: a test run holds that checkout for many minutes and nothing reserves it. Observed failure — another session merged onto the detached `HEAD`, then checked out the trunk mid-run; a directory that existed only on the branch under test vanished from the tree and six tests failed as pure artifact. The branch was fine and the run had to be discarded. A gate result you must first decide whether to believe is worse than no gate. Seeding is the correct method, not the cheap substitute, because a seeded worktree cannot be moved by another session.
- **Separate runtime resources as well as files** — inventory mutable paths and process-level resources before parallel execution: outputs outside the checkout, data/model directories, caches, temp directories, ports, services, databases, credentials with mutable state, and generated artifacts. Give each task distinct targets or serialize access; a worktree isolates tracked files, the index, and `HEAD`, not these shared resources.

- Hand a delegated agent a launcher-created canonical worktree. Do not use a
  runtime isolation option unless it can target that exact path.

## Reconcile stale worktrees and branches

A worktree outlives the session that made it — a session can end (or crash) with its worktree still on disk and its branch unmerged. So the roster is not just for orientation: **at session start, reconcile each worktree that isn't the one you're actively driving**, rather than letting abandoned trees pile up.

- **Runtime-provided noncanonical worktrees are invalid modifying surfaces.**
  If a harness creates `.claude/worktrees/<name>`, `.codex/worktrees/<name>`,
  or any path outside `<workspace>/.worktrees/<repo>/<task-or-slot>`, leave it
  untouched, preserve any attributable work, and recreate or move it to the
  canonical root before continuing. These paths are deliberately not ignored;
  the launcher check and native edit guard reject them.
- **Sweep each stale worktree to a decision:**
  - Detached reusable session slot → preserve it as idle capacity. If it has
    unattributed files, keep it unavailable until inspected; persistence is not
    permission to clean it forcibly.
  - Occupied session slot → reconcile its branch under the same landing rules,
    then park the slot after the branch reaches the trunk. Preserve the
    worktree; it is reusable capacity.
  - Transient worktree holding complete, committed work → land its branch per **Landing: merge and push** in `SKILL.md`. Auto-land only a branch that still meets every `isolation_landing: auto` condition; otherwise leave it for the user to decide, then `git worktree remove <path>` and `git worktree prune`.
  - Empty, superseded, or already merged → `git worktree remove <path>` (a non-`--force` remove refuses while dirty; `--force`, which discards content, needs explicit user confirmation) then `git worktree prune`.
  - Holds uncommitted work you can't attribute → leave it and surface it; don't merge, remove, or force anything.
- **Remove `worktree_link` entries before any recursive delete, and never with a tool that follows them.** A link points at real content — often another repository — so a recursive delete that traverses it destroys the *target*, not the link. Delete each linked path on its own first, with a call that removes the link itself (`[System.IO.Directory]::Delete(path, $false)` on Windows, `rm` on the link on POSIX), verify the targets still exist, and only then remove what remains. Measured: three `worktree_link` entries in one repo pointed at a checkout whose own `.claude/` symlinked into a *separate* artifacts repository, so one careless `Remove-Item -Recurse` would have reached across two hops into unrelated source.
- **A worktree carrying a built environment takes far longer to delete than a normal command budget allows.** `worktree_provision` trees — `.pixi/`, `node_modules/`, a virtualenv — are tens of thousands of small files, and `git worktree remove` on one routinely exceeds a two-minute timeout with nothing to show. Run the removal in the background rather than reading the timeout as failure, and expect to finish with directory shells that a normal delete then clears. Do not escalate to `--force` because a removal was slow; slow is not stuck.
- **Removal can also stall on a handle another process holds** — a sync client, a search indexer, or your own tooling walking the tree. The signature is `The process cannot access the file` naming a directory that is already empty. Stop whatever is reading the tree, then retry; do not force.
- **Run reconciliation merges from the main worktree** (see **Land from the main worktree** above) — the trunk can't be checked out in a linked tree.
- **Sweep leftover merged branches too.** During the same reconciliation (or any repository-state audit), run `git branch --merged <trunk>`, excluding the trunk and repository-defined permanent branches. Delete a recognized short-lived branch with `git branch -d` when Git confirms it is fully merged and it has no active linked worktree. Report ambiguous branch names rather than guessing whether they are permanent. A branch absent from `--merged` is unmerged: preserve it and report its unique commits before asking for a keep, merge, or delete decision.

## Stay oriented across worktrees

With several worktrees, the easy mistake is starting a session in the wrong one. Make "where am I" impossible to miss rather than something to recall:

- **Name for purpose.** Worktree dir `<repo>-<task>`, branch `<type>/<short-desc>` — then `git worktree list` already reads as a roster. Add a one-line purpose with `git config branch.<name>.description "…"`.
- **Surface it persistently**, not just once: show the current worktree + branch in the shell prompt / editor status line (so it's visible every action), and print a worktree roster at session start. A linked worktree should look visibly distinct from the main trunk tree.
