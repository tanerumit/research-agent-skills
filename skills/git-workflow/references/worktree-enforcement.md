# Worktree enforcement

Load when `.git-workflow.yml` sets `worktree_policy: always`, or when a repository needs stronger isolation than agent-honored pre-flight guidance.

## Contract

`primary_maintenance_paths` is an opt-in exception for concrete maintenance paths on the primary checkout; it defaults to none. Native-write guards and `check --path <path>` / `check --staged` share its path contract. A bare `check` still denies unscoped primary-checkout work. Use `check --staged` in a Git pre-commit hook that should admit scoped maintenance commits. Runtime banners state the effective exception, and atomic integration claims or holds suspend it. A write through a canonical session worktree's link (for example its `dev/tasks` view of the primary's) counts as the primary write it resolves to only when both sit at the same relative path; other links stay lexical escapes. See `configuration-options.md` for boundaries and scoped commits.

`worktree_policy: always` reserves the primary checkout for integration. Read-only sessions may use it, but every task that can modify repository files starts on its own task branch in a linked worktree before the first write.

Git does not enforce this configuration and ordinary commands do not automatically create worktrees. The bundled `scripts/worktree-session.py` provides three complementary controls:

1. **Launcher — enforcement floor.** `start` creates or safely reuses the task worktree, then launches the requested client with that worktree as its current directory. `session-create` provisions persistent branch-neutral worktrees; `task-start`, `task-resume`, `task-done`, and `task-land` form the lifecycle in both registry modes. Under `slot_registry: atomic`, the same commands additionally drive a non-expiring claim state, and `task-scope` plus the integration-owner commands expose the atomic-only controls.
2. **Native edit-tool guard — defense in depth.** `guard-hook` denies supported native edit/write tools when the write would LAND IN a checkout the contract reserves. Outside atomic mode it fails open on hook errors; after atomic mode is identified, an ownership-validation error denies the write. It cannot reliably identify arbitrary writes hidden inside shell commands, so it does not replace the launcher. In atomic mode it additionally requires the session claim token, `OCCUPIED` state, and a target inside the declared expected paths. `topology-guard-hook` denies branch/worktree/history-changing Git commands inside implementation sessions. Its gate is `worktree_policy: always` plus a linked checkout, NOT the registry mode: under `atomic` it denies the full set, under `advisory` the branch-pinning subset alone.

   Keep the registered matcher and `NATIVE_WRITE_TOOLS` in step. A tool the matcher names but the set omits reaches the hook and is then waved through by the unknown-tool fallthrough, which is a silent hole rather than an error — `NotebookEdit` sat that way until 2026-08-21.

   **It judges the write's target, not the session's cwd** — the contract is about which checkout is written to, and those differ constantly: a session sitting in the primary checkout to merge and land legitimately edits files inside its own linked worktrees. Resolving the repository from `cwd` alone denied exactly that, so an agent that did what `always` asks — create a task worktree, edit there — was locked out of it. Worse, it applied the *current* repository's policy to every write on the machine: with one repo set to `always`, edits to an unrelated repository were denied too, leaving no route forward that did not bypass the guard. Fixed 2026-08-07; the target is taken from the tool payload's `file_path` / `notebook_path`, walking up to the nearest existing ancestor so a not-yet-created file resolves, and falling back to `cwd` when no path is present so an unrecognized tool shape stays strict.

3. **Scope backstop — post-hoc detection.** `scope-backstop-hook` runs on PostToolUse and compares the worktree's changed paths against `expected_paths`, reporting anything outside them. It exists because layer 2 sees only native write tools while a shell command can modify anything, and parsing arbitrary shell is not attempted: a deny-list catching `sed -i` and `tee` but not `python script.py` would read as protection while leaving the common case open. Judging the WORKTREE instead costs one `git status` (~70 ms) and is independent of how the write happened; `.gitignore` already excludes build and cache noise, so there is no second allow-list to maintain.

   It is a detector, not a preventer, and it **never reverts**. `expected_paths` is declared once and cannot be widened, so an out-of-scope write is usually legitimate work against a scope drawn too narrow — reverting would destroy real work in the common case to catch the rare one. Each path is reported once per lane, recorded in the worktree's private Git directory: a violation persists in the tree until somebody resolves it, and repeating it after every later command would bury the next real finding.

   Ownership is deliberately not required. A session holding no claim cannot write through the native tools at all, which makes its shell writes exactly the ones worth catching.

## Register hooks by absolute path, never a relative one

Every hook command in `worktree-hooks.md` names a script. Give that script an **absolute** path, or one built from the runtime's project-root variable — in Claude Code, `$CLAUDE_PROJECT_DIR`. A relative path is resolved against the session's current directory, not the repository root, so the first time a session `cd`s into a subdirectory every hook stops finding its script.

That failure is worse than it sounds, because it is silent about its cause. Python exits `2` on a missing file, and `2` is exactly the code a `PreToolUse` hook uses to **deny** a call. Every shell and every edit tool is refused, with an error naming a path that does not exist, and the session cannot repair itself: the command that would `cd` back is blocked by the same hook. Nothing distinguishes this from the guard working correctly. Measured 2026-08-21 in the brain repository, whose `.claude/settings.json` registered all four hooks relatively; one `cd` into the skill directory wedged the session until the working directory was restored from outside the tool layer.

## Launcher

Resolve `<git-workflow-dir>` from the loaded skill package; do not hardcode the authoring repository's path.

Preview:

```bash
python <git-workflow-dir>/scripts/worktree-session.py \
  create --task validate-config --type test --dry-run
```

Create or reuse the worktree and launch Codex:

```bash
python <git-workflow-dir>/scripts/worktree-session.py \
  start --task validate-config --type test -- codex
```

The only valid target is `<workspace>/.worktrees/<repo>/<task-or-slot>` — a sibling of the repository, not a directory inside it. Keeping linked checkouts out of the tree means no tool that walks the repo has to special-case them: size scanners stop counting a second checkout as the repo's own bytes, search and lint stop matching duplicates, and a worktree can no longer land inside an unrelated sibling project when the shell happens to sit there. The path derives from the repository root, so a vendored copy of this skill resolves correctly in any project without an absolute path. The launcher exposes no path override; `create`, `start`, `check`, and `guard-hook` reject linked worktrees elsewhere.

Use `--base <revision>` only when the task intentionally starts somewhere other than the current committed `HEAD`.

The helper is idempotent only for an exact registered path-and-branch match. It stops on a conflicting path, branch, or pre-existing directory rather than guessing ownership.

For repositories where repeated environment or fixture setup is expensive, create persistent detached session capacity and start a task in it:

```bash
python <git-workflow-dir>/scripts/worktree-session.py \
  session-create --session session-1 --base <trunk>
python <git-workflow-dir>/scripts/worktree-session.py \
  task-start --session session-1 --task <task> --type <type> \
  --base <trunk> -- codex
```

`task-done` checks readiness, and `task-land` integrates the branch and returns the clean session to its detached idle state. Full selection, guarantees, and compatibility aliases: `session-slots.md`.

For an atomic pool, the same start command may omit `--session` to allocate the first free session, or retain it to pin capacity:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-start \
  --task <task> --type <type> --base <trunk> -- <agent-command>
```

The child receives `GIT_TASK_CLAIM`; it inspects read-only, declares its paths with `task-scope`, then edits, tests, commits, and calls `task-done`. Passing `--path` to `task-start` folds the declaration into allocation, landing the lane `OCCUPIED` in one command. When a lane outlives its session, relaunch into it with `task-resume <sel> -- <agent-command>`, which re-attaches without touching the registry. See `session-slots.md` for the full state machine, integration-owner commands, and explicit recovery.

Bring an already-existing worktree up to the repository's declared `worktree_seed:` and `worktree_link:` lists — the repair path for worktrees created before a list existed, or before the launcher did:

```bash
python <git-workflow-dir>/scripts/worktree-session.py sync   # --dry-run to preview
```

Both lists are read from the **primary** checkout's `.git-workflow.yml`, since this worktree's branch is exactly the one that may predate the key. Anything already in place is left untouched, so re-running it is free; it exits `2` in the primary checkout, where the operation has no meaning.

Check the current checkout without creating anything:

```bash
python <git-workflow-dir>/scripts/worktree-session.py check
```

Exit code `2` means the command ran in the primary checkout under `worktree_policy: always`.

## Hook configuration

Load `worktree-hooks.md` before installing, changing, or diagnosing native-write, topology, scope, or prompt hooks; its payload and matcher contracts apply with the absolute-path rule above.

## Operational limits

- The launcher cannot infer a task slug the user or orchestrator has not supplied.
- Git itself still accepts `git worktree add <arbitrary-path>`; use this helper for supported sessions. Its checks and native edit guard make a noncanonical linked checkout non-modifying rather than silently adopting it.
- Existing task worktrees prove registration, not active ownership. Reuse only the exact task path/branch pair that the helper created. Session slots are the explicit exception: detached means idle, while any checked-out branch means occupied and is refused by `task-start`.
- The helper creates isolation and `task-land` performs local integration and cleanup; it never pushes or guesses staleness. `SKILL.md` and `session-integration.md` govern landing.
- Worktrees do not isolate resources outside the checkout. Apply the shared runtime-resource inventory in `worktrees.md` before parallel execution.

## Verification

Run both of the skill's test trees:

```bash
python -m pytest skills/git-workflow/tests skills/git-workflow/scripts/tests -q
```

For a configured repository, verify:

1. `create --dry-run` names the intended path, branch, and base.
2. `check` returns `2` in the primary checkout and in any noncanonical linked checkout, and `0` only in a canonical task worktree or session slot under `worktree_policy: always`.
3. A native edit event is denied in the primary or a noncanonical linked checkout and allowed only in the canonical linked worktree.
4. The launched client reports the expected branch and worktree before editing.
5. A slot cannot be claimed twice or parked while dirty or unlanded; a landed branch parks detached while the worktree remains registered.
6. In atomic mode, concurrent allocators cannot select one slot; claims do not expire; scope overlap and wrong-token writes refuse; READY revokes writes; one integration lock serializes landing; and post-merge failure creates a hold until explicit recovery.
7. `lane-banner-hook --current` identifies a claimed lane and its scope without exposing its token, while an unclaimed atomic worktree emits a stop signal; the session-start form also renders the registered worktree roster.
8. From a task lane, `topology-guard-hook` refuses an unqualified topology command and one whose `-C` resolves back into the guarded repository, and allows one naming a different repository's checkout — with the denial text naming the primary checkout for the authorized independent reviewer or human integration owner, selected under the host's routing policy.
