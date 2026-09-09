---
name: git-workflow
description: >
  Use when a solo Git repository state changes.
  Trigger when committing, branching, merging, pushing, versioning,
  release classification, SemVer, feature branches, trunk-based flow,
  wrap this up, save as it is, dirty worktrees, parallel agents,
  concurrent sessions, session slots, atomic task lanes, or new repo setup.
  Invoke when Git state will change.
theme: tooling-cli
version: v0.55.0
---

# Git Workflow

## Scope

Govern Git state changes in a solo repository: work location, commit and branch
gates, concurrent-worktree isolation, landing, backup pushes, and opt-in release
classification. The trunk is the single integration branch; short-lived
branches isolate risk, unfinished work, or concurrent writers.

## Non-Goals

- Use GitHub-specific skills for pull requests, issues, reviews, and CI.
- Use project-system skills for non-Git file placement and repository layout.
- Keep repository-owner decisions—publishing, destructive recovery, accepting
  risk—outside this skill.
- Do not introduce a long-lived `dev` or `develop` integration branch in a solo
  repository.

## Invariants

- Keep the trunk complete and verified. Unfinished, check-failing, or genuinely
  uncertain work stays uncommitted or on a short-lived branch.
- Preserve unrelated changes. Never blanket-stage a dirty tree; commit only
  task paths and stop when task edits are entangled with unrelated edits in the
  same file.
- Isolate concurrent writers in separate branches and worktrees. Never share a
  working tree or branch between writing sessions.
- Treat stash, reset, amend, force-push, `clean`, forced worktree removal, and
  rebasing published work as approval-gated destructive actions. Rebasing an
  unpushed, single-owner branch onto the trunk is standard synchronization.
- Never delete a branch or worktree until
  `git merge-base --is-ancestor <branch> <trunk>` succeeds. A merge command's
  exit status alone does not prove the branch landed.
- Never use stash, reset, or unstaging to force a blocked merge through.
- Ask before committing secrets or credentials, rewriting published or shared
  history, tagging, publishing, or performing a stable major release.
- Delete a fully merged local branch and its clean transient worktree as normal
  cleanup. Deleting unmerged work or using force requires explicit authority.

## Shortcut commands

When the user invokes `wrap this up` or `save as it is`, load
`references/shortcuts.md` and follow that workflow exactly. Both finish the
work; `wrap this up` also lands and pushes under its stated gates.

## Pre-flight

Run before the first file edit:

1. Read `references/git-config.yaml`; use `main` or the repository's existing
   `master` as the trunk and `origin` as the default remote.
2. Run `git rev-parse --is-inside-work-tree` and `git remote get-url origin`.
3. Read the root `.git-workflow.yml` when present. Resolve a simple `mode:`
   from the table below; load `references/configuration.md` only for explicit
   overrides, config edits or validation, provisioning keys, or ambiguity.
   Absent configuration resolves to `branch` (`full` is its permanent alias).
4. Inspect the current branch, `git status --short`, and—when concurrent or
   prior worktree activity is plausible—`git worktree list`.
5. Under `worktree_policy: always`, remain in the primary checkout only for
   read-only inspection or integration; start or enter an isolated worktree
   before editing.

Stop and request direction when the checkout is detached, the current branch
is protected or unrelated to the task, or same-file changes are entangled. If
there is no repository, offer local edits without version control or repository
setup. If `origin` is absent, offer local-only Git or remote setup and skip all
remote steps until the user chooses.

Reconcile stale worktrees and fully merged short-lived branches at session
start or when prior activity is discovered; load `references/worktrees.md`
before doing so.

## Mode resolution

One committed root configuration selects where work happens. Explicit keys
override the mode; the mode supplies all omitted values.

| Mode | Where work happens | Isolation landing | `worktree_policy` | `slot_registry` | `integration_mode` |
|---|---|---|---|---|---|
| `trunk` | primary checkout; no feature branches | `auto` | `concurrent` | `advisory` | `approval` (dormant) |
| `branch` (default) | branch when risky or multi-session | `approval` | `concurrent` | `advisory` | `approval` (dormant) |
| `slot` | claimed persistent worktree | `auto` | `always` | `advisory` | `approval` (dormant) |
| `lane` | fresh claimed task session | `auto` | `always` | `atomic` | `self` |

`lite` and `full` remain exact aliases for `trunk` and `branch`. The ladder,
override schema, default slot capacity, seed/link/provision behavior, and
mode-selection tradeoffs live in `references/configuration.md`. These settings
are agent-honored preferences unless a launcher, runtime hook, or repository
hook enforces them.

`slot` and `lane` share one task vocabulary: `task-start`, `task-resume`,
`task-status`, `task-done`, `task-land`, and `task-recover`. The repository's
`slot_registry` switch selects the guarantees behind those commands:
`advisory` coordinates a reusable session without enforcing ownership, while
`atomic` adds claims, scope, frozen readiness, and exclusive integration.

Both rungs pin a persistent session to one branch for the life of its task:
under `worktree_policy: always`, `topology-guard-hook` refuses branch and
worktree changes inside a session worktree in either registry mode. Occupancy
therefore runs from `task-start` to `task-land` and needs no ceremony to
re-enter — under `advisory`, `cd` into the session and start working, since the
branch is already checked out and nothing holds a token. Under `atomic` the
write guard still requires `task-resume`.
`session-create` provisions capacity. There is one vocabulary: the `slot-*`
verbs and the `--slot` flag were retired rather than kept as aliases.

## Choose the work location

Commit directly to the trunk when the task is single-session, complete,
verified, and low-risk. Use a short-lived branch when the task is broad,
structurally invasive, uncertain, multi-session, explicitly isolated, or not
yet complete. Under `trunk`, keep incomplete or failing work uncommitted unless
the user explicitly requests a branch; isolation branches remain available for
concurrent work.

When resuming, creating, rebasing, or otherwise operating a feature branch,
load `references/branching.md`. Continue an existing branch only for work that
belongs to its declared purpose.

When another writer is active or `worktree_policy: always`, load
`references/worktrees.md` before creating or entering a worktree. Then load:

- `references/session-slots.md` for the shared task lifecycle over persistent
  sessions and the extra guarantees supplied by `slot_registry: atomic`;
- `references/standing-lanes.md` for a repository's closed set of permanent,
  path-owned lanes;
- `references/parallel-landing.md` when several completed branches must land
  sequentially; and
- `references/worktree-enforcement.md` when isolation must be mechanically
  enforced rather than agent-honored.

All supported linked worktrees live under
`<workspace>/.worktrees/<repo>/<task-or-slot>`. Report the chosen worktree,
branch, claim state, and landing behavior before editing.

## Commit

Commit completed and verified work as part of finishing the task. Use one
logical change per commit. In a dirty tree, stage and commit only explicit task
paths; unrelated staged content must not enter the commit.

Use a one-line imperative subject for a simple commit and ensure the preceding
PowerShell command succeeded by checking `$LASTEXITCODE` when its output is not
conclusive. Load `references/committing.md` for untracked files, staged
deletions, multiline messages, pathspec edge cases, or any ambiguity. Do not
commit failing or materially uncertain work to the trunk.

## Land and clean up

| Branch class | Landing rule |
|---|---|
| Deliberate feature branch | Merge only on explicit instruction or approval. |
| Isolation branch with `isolation_landing: approval` | Leave ready and wait. |
| Isolation branch with `isolation_landing: auto` | Auto-land only when every eligibility condition below holds. |

Auto-land requires a local, unpushed, single-owner branch created solely for
isolation; complete and passing work; a clean branch worktree; an integration
owner; no staged primary-checkout changes; no conflict or task overlap; and no
explicit hold. Unrelated unstaged primary-checkout changes may remain when Git
can merge without touching them, and the landing report names those paths.

Before any merge into the trunk, load `references/landing-merge.md`. Rebase the
eligible unpushed branch onto the current trunk, rerun the documented check,
merge from the primary checkout, prove ancestry, then clean up. Persistent
slots are parked rather than removed. Atomic lanes follow the frozen-SHA,
integration-lock, hold, and cleanup state machine in
`references/session-slots.md`; risk flags always wait for the owner.

## Push

Pushing is separate from committing and merging. Feature branches stay local
unless the user requests or needs off-machine backup. Never force-push without
explicit approval.

With `auto_push: true`, evaluate the trunk backup checkpoint once at task
completion: push when the oldest unpushed commit is at least 24 hours old or at
least 25 commits are unpushed. The checkpoint applies only to attended,
single-owner, unshared trunks and only to the integration owner. Treat a public,
protected, collaborative, CI-triggering, or deployment-triggering push as
publishing and require an explicit request instead.

Before any push, load `references/landing-push.md`. If neither checkpoint
trigger fires, do not push and do not mention it.

## Versioning and releases

When `.git-workflow.yml` declares `versioning:`, load
`references/versioning.md` before classifying or applying any version change.
An ordinary commit is not a release. Validate the closed schema, use the
declared adapter and carrier, and keep tagging, publishing, stable-major
releases, and their pushes as separate owner-approved gates.

## Failure handling

Load `references/failure-handling.md` when work is partial, blocked, conflicting,
or check-failing. Preserve recoverable work and do not land it on the trunk.
Use `references/devlog.md` and `references/devlog-template.md` only for a
feature branch that must survive across sessions or carries unresolved design
state.

## Verification

- Confirm pre-flight resolved the branch, remote, mode, overrides, concurrency,
  and landing behavior before Git writes.
- Run the narrowest documented check before a commit and rerun it after any
  rebase or merge whose result will land.
- Confirm a dirty-tree commit contains only explicit task paths.
- Confirm every landed branch is ancestral to the trunk before deletion.
- Confirm a persistent slot is detached and idle after parking; for an atomic
  lane, also confirm claims, integration locks, and holds are cleared.
- After renaming a tracked path, search the merged trunk for live references to
  the old literal.
- When changing this skill or its executables, load `references/testing.md` and
  run both test trees exactly as specified there.

## Output

Report the work location and landing choice, commit and branch outcome, exact
check and result, any push that occurred or was held, unrelated dirty paths,
and residual risk. Return decisions about publishing, destructive recovery, or
accepting failed checks to the repository owner.

## References

Load each reference only when its phase fires:

- `references/configuration.md` — mode ladder, overrides, schema, and state
  provisioning.
- `references/branching.md` — branch naming, scope, re-entry, resync, and
  branch-local DEVLOG decision.
- `references/committing.md` — commit mechanics and message contract.
- `references/worktrees.md` — transient worktrees, reconciliation, and safe
  cleanup.
- `references/session-slots.md` — persistent slots and atomic task lanes.
- `references/parallel-landing.md` — sequential multi-branch integration.
- `references/standing-lanes.md` — permanent disjoint path-owned lanes.
- `references/worktree-enforcement.md` — launcher and mechanical guards.
- `references/landing-merge.md` — sync, merge, proof, and cleanup.
- `references/landing-push.md` — backup-checkpoint procedure and shared-trunk
  heuristic.
- `references/repo-setup.md` — repository or remote creation.
- `references/versioning.md` — release classification and adapters.
- `references/failure-handling.md` — partial, failed, and conflicting work.
- `references/devlog.md` and `references/devlog-template.md` — multi-session
  branch state.
- `references/shortcuts.md` — `wrap this up` and `save as it is`.
- `references/testing.md` — the complete skill-test invocation and rationale.
- `references/git-config.yaml` — user Git defaults.
