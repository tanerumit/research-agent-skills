# Configuration options

Load when interpreting or changing an explicit override or provisioning key. Resolve the mode and schema using `configuration.md` first.

## What each toggle gates (the bending rules in `SKILL.md`)

- **`auto_push: true`** (explicit opt-in) — off-machine backup under standing owner authority without a per-push prompt, but **not** a push per commit. Evaluated **once per task, at completion** (except local-only wrap shortcuts); fires only on the age ≥ 24h (primary) or count ≥ 25 (backstop) trigger. Trunk only; integration owner only; attended sessions only; solo, unshared trunks only — where a push is visible to other people it is a publishing act, so set `auto_push: false` and suggest instead. Triggers and limits: **Push** in `SKILL.md`; procedure, the shared-trunk heuristic, and the tuning dial: `landing-push.md`.
- **`auto_push: false`** (default) — never push automatically; push only on explicit push request. Mention backup only when unpushed work creates a material loss risk relevant to the task.
- **`isolation_landing: auto`** — a local, unpushed, single-owner branch created solely for concurrent-worktree isolation lands after a clean rebase and passing documented check. The agent merges it from the main worktree and removes the clean branch/worktree. Any conflict, failed check, staged changes in the primary checkout, task overlap, or explicit hold leaves the branch for user approval. Unrelated *unstaged* modifications in the primary checkout do **not** block the landing — the merge command is the gate — and the merge report names the dirty paths it landed over; see `parallel-landing.md`.
- **`isolation_landing: approval`** — leave every isolation branch ready and wait for an explicit merge decision.
- **`worktree_policy: concurrent`** (default) — create task worktrees when another writer is known or plausibly active; preserves direct-to-trunk work for an otherwise solitary session.
- **`worktree_policy: none`** — keep all work in the primary checkout. Use a branch for risky or multi-session work; this policy changes the work location without changing the branch's landing gate.
- **`worktree_policy: always`** — reserve the primary checkout for integration. Every modifying task starts in its own task branch and linked worktree before the first edit. Read-only sessions may remain in the primary checkout. Independent of `isolation_landing` because creation and landing are separate decisions. Use the launcher/guard in `worktree-enforcement.md` when this must be mechanically reliable rather than agent-honored.
- **`primary_maintenance_paths`** (default `[]`) — opt-in literal subdirectories maintained directly on the primary checkout without session allocation under `worktree_policy: always`. Add this key to the repository's existing configuration in an authorized task session, preserving its mode and other keys:

  ```yaml
  primary_maintenance_paths: [dev/]
  ```

  This permits task notes, supporting documents, board rendering and closure updates under `dev/`, including creation, edits, renames and deletion. Continue generating `dev/TODO.md` with the board CLI. Normal deletion safeguards apply. Outside the configured directories, authorized changes require claiming an idle session with task-start. Branch, integration, and explicit push rules stay in force; an atomic integration claim or hold suspends maintenance.

  Use a block or inline list of literal paths. Portable entries start with a letter or underscore and contain letters, digits, underscores, hyphens, dots and slashes; matching quotes and trailing slashes are accepted. Root scopes, traversal, glob patterns, YAML boolean/null words, and `.git` are rejected. `dev-other/` does not match `dev/`. Both the lexical and resolved paths must remain within the same permitted subtree; symlink or junction escapes fail. Every path in a mixed operation, including both rename endpoints, must pass.

  Optional **`primary_maintenance_excludes`** (default `[]`) uses the same literal directory grammar and subtracts subtrees from the permission. For a developer folder containing executable helpers, use `primary_maintenance_excludes: [dev/scripts/]`. Both lexical and resolved targets are checked, including rename endpoints and staged additions/deletions. Exclusions take precedence over an allowed parent. Derive repository exclusions from its code-owned layout; this field does not automatically classify every child of `dev/` as documentation.

  **`maintenance_landing: bounded`** is an explicit opt-in exception to ordinary owner approval on the advisory backend. Keep `isolation_landing: approval`; do not enable blanket auto-landing. Pass `task-land --maintenance-record <json> --verify <command>` only for a bounded single-session repair with no public behavior/API, schema, dependency, security, permission, policy or destructive change and no unresolved findings. Semantic eligibility is the author's explicit assertion. The command checks a schema-1 record with current `source_sha`, `target_sha`, exact changed `paths`, matching `verification_command`, nonempty `result` and `evidence`, and all true `attestations` defined by `scripts/maintenance_landing.py`. It refuses stale or incomplete scope and policy-file changes. Record eligibility and actual evidence before landing. Any ambiguity takes the normal approval path; all existing verification, board protection, merge, ancestry and cleanup checks remain applicable.

  Before a board/shell mutation, check every concrete output with `python <git-workflow-dir>/scripts/worktree-session.py check --path dev/tasks/t-1.md --path dev/TODO.md`. A bare `check` continues to deny unscoped modifying work. Native-write hooks enforce paths; arbitrary shell writes are not parsed or prevented by them.

  Commit each maintenance task separately. Inspect both rename endpoints, stage only explicit task paths, and use `git commit --only -m "..." -- <task-paths>` to preserve unrelated staged changes. `check --staged` checks the actual index (including both sides of renames) and can replace bare `check` in a pre-commit hook; Git supplies the temporary commit index for a scoped commit. Never add forbidden paths to the commit to satisfy a hook. If a staged deletion cannot use an explicit pathspec, stop with the index preserved; do not unstage others' work or make a bare commit containing it. See `committing.md`.

  After authorized configuration and activation, start a fresh runtime session and confirm its integration banner names the permitted directories. Cached instructions in an existing session are not evidence about the new banner.
- **`session_slots`** (default `[]`; `[session-1]` in the modes `slot` and `lane`) — neutral persistent worktree names used as allocation capacity. Configure at least one with `slot_registry: atomic`.
- **`slot_registry: advisory`** (default) — run the shared `task-*` lifecycle cooperatively: allocate configured sessions, infer occupancy from worktree state, and derive readiness without filesystem claims or frozen branches. Occupancy is the checked-out branch itself, so it survives the session that created it, needs no token to re-enter, and ends only at `task-land`. Under `worktree_policy: always` the topology guard pins that branch in place; see `worktree-enforcement.md`.
- **`slot_registry: atomic`** — keep the same `task-*` entry points, store non-expiring claims under the common Git directory, and enforce legal scope, readiness, integration, and cleanup transitions. The older `slot-*` verbs and `--slot` flag are retired and are not aliases. Full contract: `session-slots.md`.
- **`integration_mode: approval`** (default) — every READY task waits for owner approval before independent admission starts, by an explicitly authorized independent reviewer or human integration owner selected under the host's routing policy (`session-slots.md`).
- **`integration_mode: hybrid`** — a READY task with no release, scientific, numerical, public-API, migration, destructive, dependency, or configuration risk flag reports automatic-dispatch eligibility; flagged work waits for approval. The runtime adapter performs dispatch. Hybrid changes approval routing only; an atomic READY lane still requires that independent admission.
- **`integration_mode: self`** — the atomic lane machinery runs in full, but no separate reviewer is dispatched: an unflagged READY lane reports `SELF_INTEGRATE` and the session that froze it runs the integration-owner commands from the primary checkout. This is the switch for keeping lane protection without a second agent. It trades away independent admission — an unrelated reader of the full merge-base diff — and nothing else: the frozen `ready_sha`, exclusive integration lock, post-merge assertions, ancestry proof before cleanup, and revoked write lease all still apply, and a flagged lane still waits for the owner. Prefer `approval` or `hybrid` wherever a second reader is worth its cost; reach for `self` in a solo repo where the reviewer round-trip buys less than it costs.
- **`worktree_seed`** (default `[]`) — repo-relative paths **copied** into every new worktree. `git worktree add` brings tracked files only, so untracked-but-required trees (test fixtures, sample corpora, vendored data kept out of history) are missing in a fresh worktree. Where the suite *skips* on their absence rather than failing, the worktree reports a **green suite that never ran the affected layer** — a false gate, and worse than a red one. List the specific subtrees, not their parent, and see `worktrees.md` for why they must be copied rather than linked.

  ```yaml
  worktree_seed:
    - test_case/test_local
    - test_case/basin_map_fixture
  ```

  An inline flow list (`worktree_seed: [a, b]`) is equivalent. Entries must be repo-relative and may not contain `..`; a missing source is reported and skipped, not fatal. `task-start` also copies a seed that a reused session lacks.

- **`worktree_link`** (default `[]`) — repo-relative paths **symlinked** into every new worktree; the counterpart to `worktree_seed` for untracked state a tool *reads* instead of writes. Per-user agent and editor configuration (`.claude/`, `.codex/`, `.agents/`, `.vscode/`) is the case: gitignored, so `git worktree add` leaves it behind, and its absence **downgrades the session silently** — project skills and personas simply drop out of the catalog with no error, and under `worktree_policy: always` that is every modifying task. Copy is the wrong verb here: a configuration directory's value is that there is one of it, and a copy answers with last week's version. It is also lossy — a primary whose entries are themselves symlinks into an artifact repository gets dereferenced by a copy.

  ```yaml
  worktree_link:
    - .claude
    - .codex
    - .agents
  ```

  Same parsing and validation as `worktree_seed` (inline flow list accepted; repo-relative, no `..`; create/sync report missing sources). `task-start` requires all configured sources before allocation and reapplies links after checkout for reused sessions. Existing destinations must resolve to the configured source; real-file conflicts require migration. On Windows the launcher falls back to a directory junction where symlink creation is not permitted; file links require symlink privileges and fail without them. Prefer explicit runtime files/subdirectories when the parent also holds mutable session state. Reapply either list to a worktree that already exists with `worktree-session.py sync` (`worktree-enforcement.md`).

  **Ignore these paths without a trailing slash.** The pattern that hides the primary's `.claude/` **directory** stops matching once the worktree's entry is a symlink, because Git reads a symlink as a file — so linking makes the path appear as untracked in every `git status`, one `git add -A` from committing an absolute path that means nothing on another machine. Write `.claude`, not `.claude/`. The launcher runs `git check-ignore` after each link and says so when this fires, rather than leaving it to be noticed.

- **`worktree_provision`** (default `[]`) — shell commands **run inside** each new worktree, after seeding and linking, by `create` / `start` / `session-create`. The third case after copy and link: state that can only be **built**.

  ```yaml
  worktree_provision:
    - pixi install
    - pixi run install
  ```

  A conda or pixi prefix, a virtualenv, and `node_modules` all embed absolute paths, so *copying* one into a second worktree yields a subtly broken environment, and *linking* one points two checkouts at a single mutable prefix — the shared state worktrees exist to prevent. Building is the only correct option, and it is the one the other two keys cannot express.

  Entries are commands, not paths, so the repo-relative/no-`..` rules do **not** apply. They run through the platform shell with the worktree as the working directory, in the order given.

  **A failing command is reported, not fatal.** Provisioning is usually a long network build; the checkout, its seeds, and its links are all still correct when it fails, so the launcher prints the non-zero exit, names the command to rerun, and continues to the next one. Skip the whole step for one invocation with `--no-provision`.

  **Nothing else in the lifecycle notices a missing environment.** It is gitignored, so `git status` is silent, the worktree looks healthy, and the gap surfaces only when a run reaches the layer that is absent. `sync` does not run provisioning — it restores missing seeds and links, and re-running an environment build is neither cheap nor always idempotent. Where a repo can verify its own environment, run that check after creating a worktree rather than trusting the create succeeded.
