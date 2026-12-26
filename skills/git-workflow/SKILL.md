---
name: git-workflow
description: >
  Use when a solo Git repository state changes.
  Trigger when committing, branching, merging, pushing, versioning,
  release classification, SemVer, feature branches, trunk-based flow,
  wrap this up, save as it is, dirty worktrees, parallel agents,
  concurrent sessions, session slots, atomic task lanes, or new repo setup.
  Invoke when Git state will change.
theme: software
version: v0.63.1
---

# Git Workflow

## Scope

Govern solo-repository work location, commits, branches, worktree isolation, landing, backup pushes, and opt-in releases. Trunk integrates; short-lived branches isolate risk, unfinished work, or concurrent writers.

## Non-Goals

- Pull requests, issues, reviews, and CI are GitHub operations outside this skill; use the host's GitHub tooling.
- Use `project-system` for non-Git placement and durable task records; `testing-policy` for proportionate verification and evidence reuse.
- Keep repository-owner decisions—publishing, destructive recovery, accepting risk—outside this skill.
- Do not introduce a long-lived `dev` or `develop` integration branch in a solo repository.

## Invariants

- Keep the trunk complete and verified. Unfinished, check-failing, or genuinely uncertain work stays uncommitted or on a short-lived branch.
- Preserve unrelated changes. Inspect index and worktree before a commit; stage only task hunks or paths. Same-file edits may be separable; stop when ownership or the exact commit boundary is ambiguous.
- Isolate concurrent writers in separate branches and worktrees. Never share a working tree or branch between writing sessions.
- In an applicable managed advisory session, check identity before writes or agent startup with `session-check`; reconcile mismatches. Trunk lag is a warning.
- Treat stash, reset, amend, force-push, `clean`, forced worktree removal, and rebasing published work as approval-gated destructive actions. Rebasing an unpushed, single-owner branch onto the trunk is standard synchronization.
- Never delete a branch or worktree until `git merge-base --is-ancestor <branch> <trunk>` succeeds. A merge command's exit status alone does not prove the branch landed.
- Never use stash, reset, or unstaging to force a blocked merge through.
- Ask before committing secrets or credentials, rewriting published or shared history, tagging, publishing, or performing a stable major release.
- Delete a fully merged local branch and its clean transient worktree as normal cleanup. Deleting unmerged work or using force requires explicit authority.

## Shortcut commands

When the user invokes `wrap it up`, `wrap this up`, or `save as it is`, load `references/shortcuts.md` and follow that workflow exactly. `save as it is` requests a local checkpoint at the authorized work location; `wrap it up` and `wrap this up` finish, land locally, and free the task lane without pushing or triggering the backup checkpoint.

## Pre-flight

Once per repository context before the first edit or Git write:

1. Run `python <git-workflow-dir>/scripts/worktree-session.py preflight` from the target checkout. Use its branch, trunk, status, resolved settings, and next checkout step with the repository instructions. Load `references/configuration.md` for config edits, validation, provisioning, or ambiguous resolution.
2. Verify task identity in managed sessions and recheck changing facts before a consequential commit, branch switch, merge, deletion, or push.
3. Under `worktree_policy: always`, remain in the primary checkout for read-only inspection or integration. For direct maintenance under explicitly permitted paths, load `references/configuration-options.md` and check the concrete paths before writing.

For a clean detached configured session, load `references/session-slots.md`. Under advisory, a modifying request authorizes `task-start --no-launch` with that session and local trunk before editing; never create the branch by hand. `task-start` and the other task verbs belong to `scripts/worktree-session.py` (`python <git-workflow-dir>/scripts/worktree-session.py task-start ...`), not PATH. Under atomic, follow its claim contract. Stop for any other detached checkout, protected branch, purpose mismatch, or inseparable or ambiguous edits. Without a repository, offer local edits or setup. A local-only repository needs no remote; inspect remotes only when integration or a push requires one.

Reconcile stale worktrees or merged branches only when they affect the current task or cleanup is requested; load `references/worktrees.md` before doing so.

## Mode resolution

Root configuration selects work location. Explicit keys override mode defaults. Repository instructions outrank the configuration file: where they route work to sessions, lanes, or a checkout the configured mode would not choose, follow the instructions and report the conflict.

| Mode | Where work happens | Isolation landing | `worktree_policy` | `slot_registry` | `integration_mode` |
|---|---|---|---|---|---|
| `trunk` | primary checkout; no feature branches | `auto` | `concurrent` | `advisory` | `approval` (dormant) |
| `branch` (default) | branch when risky or multi-session | `approval` | `concurrent` | `advisory` | `approval` (dormant) |
| `slot` | claimed persistent worktree | `auto` | `always` | `advisory` | `approval` (dormant) |
| `lane` | fresh claimed task session | `auto` | `always` | `atomic` | `self` |

`lite` and `full` remain exact aliases for `trunk` and `branch`. The ladder, override schema, default slot capacity, seed/link/provision behavior, and mode-selection tradeoffs live in `references/configuration.md`. These settings are agent-honored preferences unless a launcher, runtime hook, or repository hook enforces them.

`slot` and `lane` share the `task-*` vocabulary. Advisory sessions coordinate reusable worktrees; atomic lanes add task claims, scope, frozen readiness, and exclusive integration. Under `worktree_policy: always`, the topology guard pins session branches. An advisory follow-up continues the occupied branch until switching or landing is authorized; atomic scope stays task-bound. Load `references/session-slots.md` for the active managed contract.

## Choose the work location

Use trunk for complete, verified, low-risk single-session work; a short-lived branch for broad, uncertain, unfinished, multi-session, or explicitly isolated work. Under `trunk`, keep incomplete or failing work uncommitted unless the user requests a branch. `worktree_policy: none` keeps branch work in primary.

Load `references/branching.md` for feature-branch work. Continue a branch only for its declared purpose; an advisory purpose may span authorized follow-ups.

For concurrent writers or `worktree_policy: always` outside permitted primary maintenance paths, load `references/worktrees.md` before worktree writes. Load the applicable managed-session reference:

- `references/session-slots.md` for persistent sessions and the guarantees `slot_registry: atomic` adds, then `references/session-lifecycle.md` to start, scope, or resume a task;
- `references/standing-lanes.md` for a repository's closed set of permanent, path-owned lanes;
- `references/parallel-landing.md` for sequential concurrent landing; and
- `references/worktree-enforcement.md` when isolation must be mechanically enforced rather than agent-honored.

Linked worktrees live under `<workspace>/.worktrees/<repo>/<task-or-slot>`. Report the worktree, branch, relevant claim, and landing behavior before edits.

## Commit

Commit completed, verified work; an explicit feature-branch `save as it is` may make an honest local checkpoint under `references/failure-handling.md`. Use one logical change per commit. In a dirty tree, stage and commit only task changes. `git commit -- <path>` takes the whole working-file version of that path, so it cannot isolate task hunks in a file also containing unrelated edits. Preserve unrelated staged content and use an exact index boundary for separable hunks; if unavailable, leave the commit pending. When another session may write in the same checkout, confirm the landed commit with `git show --stat HEAD`: the index can change while commit hooks run, so a clean pre-commit check does not prove the result.

Use an imperative subject; check PowerShell's `$LASTEXITCODE` when success is unclear. Load `references/committing.md` for untracked files, staged deletions, multiline messages, pathspec edge cases, or any ambiguity. Do not commit failing or materially uncertain work to the trunk.

## Land and clean up

| Branch class | Landing rule |
|---|---|
| Deliberate feature branch | Merge only on explicit instruction or approval. |
| Isolation branch with `isolation_landing: approval` | Leave ready and wait. |
| Isolation branch with `isolation_landing: auto` | Auto-land only when every eligibility condition below holds. |

For a completed branch tied to a TODO item, landing approval covers `todo-board` closure: after the merge, run `done --result` on the board owner's trunk, which retains the note and its evidence. Closure needs no separate approval.

Auto-land requires a local, unpushed, single-owner isolation branch; complete, passing work; a clean branch worktree; an integration owner; no staged primary changes, conflicts, task overlap, or explicit hold. Unrelated unstaged primary changes may remain if Git leaves them untouched; report those paths.

Before merging, load `references/landing-merge.md`. Synchronize with trunk, verify the final candidate using required gates and relevant existing evidence, merge from primary, prove committed-tree equivalence and ancestry, then clean up. Rerun verification only if the merged tree or relevant environment differs; park persistent slots. Before parking, apply `project-system`'s task-closure scratch cleanup to the task's scratch in that session worktree. Atomic lanes follow `references/session-integration.md`'s frozen-SHA, integration-lock, hold, and cleanup procedure; risk flags wait for the owner. Advisory `task-land` requires `--verify` and skips rebase when the captured target SHA is ancestral to the candidate, preserving its graph and reachable evidence pins. Pins on branches needing rebase remain unprotected.

## Push

Pushing is separate from committing and merging. Feature branches stay local unless the user explicitly authorizes sharing or off-machine backup. Never force-push without explicit approval.

A request to sync, reconcile, or make a branch match its remote is not push authorization when the two histories have diverged. Report what each side holds and the options, and push only on an explicit instruction.

With explicitly configured `auto_push: true` and standing owner authority stated in the owner's or the repository's instructions, evaluate the trunk backup checkpoint once at task completion: push when the oldest unpushed commit is at least 24 hours old or at least 25 commits are unpushed. The checkpoint applies only to attended, single-owner, unshared trunks and only to the integration owner. The configuration key alone is not that authority; without the stated exception the no-push default governs. Treat a public, protected, collaborative, CI-triggering, or deployment-triggering push as publishing and require an explicit request instead.

Before any push, load `references/landing-push.md`. A push gate covers only the unpushed delta; a pass on an equivalent tree meets it. Respect an explicit keep-local instruction. If neither checkpoint trigger fires, do not push and do not mention it.

## Versioning and releases

When `.git-workflow.yml` declares `versioning:`, load `references/versioning.md` before classifying or applying any version change. An ordinary commit is not a release. Validate the closed schema, use the declared adapter and carrier, and keep tagging, publishing, stable-major releases, and their pushes as separate owner-approved gates.

## Failure handling

Load `references/failure-handling.md` when work is partial, blocked, conflicting, or check-failing. Preserve recoverable work and do not land it on the trunk. For a branch needing durable resume state, reuse an authoritative project task record when available. Load `references/devlog.md` only if a small branch-local fallback is warranted.

## Verification

- Confirm pre-flight resolved repository, branch, mode, relevant overrides and session identity. Check remote state only when integration or pushing needs it.
- Use `testing-policy` to select evidence on the final synchronized candidate; retain mandatory gates, then prove tree equivalence after merging.
- Confirm a dirty-tree commit contains only task-owned hunks and paths.
- Confirm every landed branch is ancestral to the trunk before deletion.
- Confirm a persistent slot is detached and idle after parking; for an atomic lane, also confirm claims, integration locks, and holds are cleared.
- After renaming a tracked path, search the merged trunk for live references to the old literal.
- When changing this skill's runtime, presets, hooks, or state-machine behavior, load `references/testing.md` to select affected checks and decide whether both complete test trees are warranted.

## Output

For completion messages in every repository and mode, load `references/commit-report.md` after committing or `references/landing-report.md` after landing. Return publishing, destructive recovery, and failed-check decisions to the owner.

## References

The body names each reference at the phase that loads it. The others:

- Creating a repository or connecting a remote: `references/repo-setup.md`
- Moving an existing session pool from advisory to atomic: `references/session-migration.md`
- Registering, changing or diagnosing runtime hooks: `references/worktree-hooks.md`
- Writing the `devlog.md` resume fallback: `references/devlog-template.md`
