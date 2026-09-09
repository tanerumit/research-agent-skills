# Worktree enforcement

Load when `.git-workflow.yml` sets `worktree_policy: always`, or when a
repository needs stronger isolation than agent-honored pre-flight guidance.

## Contract

`worktree_policy: always` reserves the primary checkout for integration.
Read-only sessions may use it, but every task that can modify repository files
starts on its own task branch in a linked worktree before the first write.

Git does not enforce this configuration and ordinary commands do not
automatically create worktrees. The bundled `scripts/worktree-session.py`
provides three complementary controls:

1. **Launcher — enforcement floor.** `start` creates or safely reuses the task
   worktree, then launches the requested client with that worktree as its
   current directory. `session-create` provisions persistent branch-neutral
   worktrees; `task-start`, `task-resume`, `task-done`, and `task-land` form the
   lifecycle in both registry modes. Under `slot_registry: atomic`, the same
   commands additionally drive a non-expiring claim state, and `task-scope`
   plus the integration-owner commands expose the atomic-only controls.
2. **Native edit-tool guard — defense in depth.** `guard-hook` denies supported
   native edit/write tools when the write would LAND IN a checkout the contract
   reserves. Outside atomic mode it fails open on hook errors; after atomic mode
   is identified, an ownership-validation error denies the write. It cannot
   reliably identify arbitrary writes hidden inside shell commands, so it does
   not replace the launcher. In atomic mode it additionally requires the session claim token,
   `OCCUPIED` state, and a target inside the declared expected paths.
   `topology-guard-hook` denies branch/worktree/history-changing Git commands
   inside implementation sessions. Its gate is `worktree_policy: always` plus a
   linked checkout, NOT the registry mode: under `atomic` it denies the full
   set, under `advisory` the branch-pinning subset alone.

   Keep the registered matcher and `NATIVE_WRITE_TOOLS` in step. A tool the
   matcher names but the set omits reaches the hook and is then waved through
   by the unknown-tool fallthrough, which is a silent hole rather than an
   error — `NotebookEdit` sat that way until 2026-08-21.

   **It judges the write's target, not the session's cwd** — the contract is
   about which checkout is written to, and those differ constantly: a session
   sitting in the primary checkout to merge and land legitimately edits files
   inside its own linked worktrees. Resolving the repository from `cwd` alone
   denied exactly that, so an agent that did what `always` asks — create a task
   worktree, edit there — was locked out of it. Worse, it applied the *current*
   repository's policy to every write on the machine: with one repo set to
   `always`, edits to an unrelated repository were denied too, leaving no route
   forward that did not bypass the guard. Fixed 2026-08-07; the target is taken
   from the tool payload's `file_path` / `notebook_path`, walking up to the
   nearest existing ancestor so a not-yet-created file resolves, and falling back
   to `cwd` when no path is present so an unrecognized tool shape stays strict.

3. **Scope backstop — post-hoc detection.** `scope-backstop-hook` runs on
   PostToolUse and compares the worktree's changed paths against
   `expected_paths`, reporting anything outside them. It exists because layer 2
   sees only native write tools while a shell command can modify anything, and
   parsing arbitrary shell is not attempted: a deny-list catching `sed -i` and
   `tee` but not `python script.py` would read as protection while leaving the
   common case open. Judging the WORKTREE instead costs one `git status`
   (~70 ms) and is independent of how the write happened; `.gitignore` already
   excludes build and cache noise, so there is no second allow-list to maintain.

   It is a detector, not a preventer, and it **never reverts**. `expected_paths`
   is declared once and cannot be widened, so an out-of-scope write is usually
   legitimate work against a scope drawn too narrow — reverting would destroy
   real work in the common case to catch the rare one. Each path is reported
   once per lane, recorded in the worktree's private Git directory: a violation
   persists in the tree until somebody resolves it, and repeating it after every
   later command would bury the next real finding.

   Ownership is deliberately not required. A session holding no claim cannot
   write through the native tools at all, which makes its shell writes exactly
   the ones worth catching.

## Register hooks by absolute path, never a relative one

Every hook command below names a script. Give that script an **absolute** path,
or one built from the runtime's project-root variable — in Claude Code,
`$CLAUDE_PROJECT_DIR`. A relative path is resolved against the session's
current directory, not the repository root, so the first time a session `cd`s
into a subdirectory every hook stops finding its script.

That failure is worse than it sounds, because it is silent about its cause.
Python exits `2` on a missing file, and `2` is exactly the code a `PreToolUse`
hook uses to **deny** a call. Every shell and every edit tool is refused, with
an error naming a path that does not exist, and the session cannot repair
itself: the command that would `cd` back is blocked by the same hook. Nothing
distinguishes this from the guard working correctly. Measured 2026-08-21 in the
brain repository, whose `.claude/settings.json` registered all four hooks
relatively; one `cd` into the skill directory wedged the session until the
working directory was restored from outside the tool layer.

## Launcher

Resolve `<git-workflow-dir>` from the loaded skill package; do not hardcode the
authoring repository's path.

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

The only valid target is `<workspace>/.worktrees/<repo>/<task-or-slot>` — a
sibling of the repository, not a directory inside it. Keeping linked checkouts out of the tree
means no tool that walks the repo has to special-case them: size scanners stop
counting a second checkout as the repo's own bytes, search and lint stop
matching duplicates, and a worktree can no longer land inside an unrelated
sibling project when the shell happens to sit there. The path derives from the
repository root, so a vendored copy of this skill resolves correctly in any
project without an absolute path. The launcher exposes no path override;
`create`, `start`, `check`, and `guard-hook` reject linked worktrees elsewhere.

Use `--base <revision>` only when the task intentionally starts somewhere other
than the current committed `HEAD`.

The helper is idempotent only for an exact registered path-and-branch match. It
stops on a conflicting path, branch, or pre-existing directory rather than
guessing ownership.

For repositories where repeated environment or fixture setup is expensive,
create persistent detached session capacity and start a task in it:

```bash
python <git-workflow-dir>/scripts/worktree-session.py \
  session-create --session session-1 --base <trunk>
python <git-workflow-dir>/scripts/worktree-session.py \
  task-start --session session-1 --task <task> --type <type> \
  --base <trunk> -- codex
```

`task-done` checks readiness, and `task-land` integrates the branch and returns
the clean session to its detached idle state. Full selection, guarantees, and
compatibility aliases: `session-slots.md`.

For an atomic pool, the same start command may omit `--session` to allocate the
first free session, or retain it to pin capacity:

```text
python <git-workflow-dir>/scripts/worktree-session.py task-start \
  --task <task> --type <type> --base <trunk> -- <agent-command>
```

The child receives `GIT_TASK_CLAIM`; it inspects read-only, declares its paths
with `task-scope`, then edits, tests, commits, and calls `task-done`. Passing
`--path` to `task-start` folds the declaration into allocation, landing the
lane `OCCUPIED` in one command. When a lane outlives its session, relaunch into
it with `task-resume <sel> -- <agent-command>`, which re-attaches without
touching the registry. See `session-slots.md` for the full state machine,
integration-owner commands, and explicit recovery.

Bring an already-existing worktree up to the repository's declared
`worktree_seed:` and `worktree_link:` lists — the repair path for worktrees
created before a list existed, or before the launcher did:

```bash
python <git-workflow-dir>/scripts/worktree-session.py sync   # --dry-run to preview
```

Both lists are read from the **primary** checkout's `.git-workflow.yml`, since
this worktree's branch is exactly the one that may predate the key. Anything
already in place is left untouched, so re-running it is free; it exits `2` in
the primary checkout, where the operation has no meaning.

Check the current checkout without creating anything:

```bash
python <git-workflow-dir>/scripts/worktree-session.py check
```

Exit code `2` means `worktree_policy: always` is active but the command is
running in the primary checkout.

## Native edit-tool guard

Runtime hook schemas differ, so install the package-local helper through the
runtime's supported `PreToolUse` configuration. Match native edit tools only
(`Edit`, `Write`, `MultiEdit`, `ApplyPatch`, or the runtime equivalent) and
pipe the event JSON to:

```bash
python <git-workflow-dir>/scripts/worktree-session.py guard-hook
```

The hook emits a deny decision for a recognized native write tool when either:

- `.git-workflow.yml` resolves to `worktree_policy: always` and the current
  checkout is the primary worktree; or
- the current checkout is linked anywhere outside the canonical external root,
  regardless of whether policy is `always` or `concurrent`.

Do not register the guard as a blanket shell-command denial: agents need
read-only diagnostics and the bootstrap command itself.

## Topology guard

`topology-guard-hook` denies topology-changing Git commands issued from an
implementation task session. How much it denies depends on the registry mode,
but WHETHER it runs does not: the gate is `worktree_policy: always` plus a
linked checkout.

| Registry | Denied inside a session worktree | Why this set |
|---|---|---|
| `atomic` | `switch`, `checkout`, `branch`, `worktree`, `merge`, `rebase`, `reset`, `cherry-pick`, `revert`, `clean`, `push`, `tag` | The lane is scope-bound and freezes at a `ready_sha`, so history and remote verbs belong to the integration owner. |
| `advisory` | `switch`, `checkout`, `branch`, `worktree` | Branch pinning only. The session never claimed the other guarantees, and charging for them would be ceremony with no lease behind it. |

**Advisory needs this guard more than atomic does, not less.** Atomic occupancy
is a registry claim that a stray `git switch` cannot erase. Advisory occupancy
is *derived from the checked-out branch* (`advisory_session_records` reports
`OCCUPIED` on `claim or branch`), so a session free to switch branches can walk
out of its own state machine silently: the worktree then reads `EMPTY`, becomes
reallocatable, and the live task has no claim to quarantine and no token to
revoke. Pinning is what makes "occupied until it lands" true.

`merge` and `rebase` stay allowed under `advisory` on purpose. Neither changes
which branch is checked out, and `branching.md` treats rebasing an unpushed
single-owner branch onto the trunk as standard synchronization — an advisory
session must be able to resync in place. `git restore` is not a topology
command, so discarding file changes is unaffected.

Pipe the event JSON to:

```bash
python <git-workflow-dir>/scripts/worktree-session.py topology-guard-hook
```

**Register it for every shell tool the runtime exposes, not just one.** The
hook itself judges the command text and never looks at the tool name, so a
runtime offering both a Bash and a PowerShell tool while the hook is registered
only for `Bash` leaves the second tool as a standing bypass — an agent that
declines to use it is honoring a boundary the configuration does not draw. In
Claude Code that means a matcher such as `Bash|PowerShell`.

What it allows and what it refuses:

- **Guarded repository, no `-C`** — refused. The command runs in the lane.
- **Guarded repository, explicit `-C` pointing back into it** — refused.
  Ignoring `-C` inside the guarded repository is what stops `-C` from becoming
  the evasion route. Repeated `-C` is folded in Git's own cumulative order
  (each relative path against the previous, an absolute path resetting), so a
  chain cannot launder a local target through a foreign-looking first hop.
- **A different repository, named explicitly with `git -C <path>`** — allowed.
  One repository's lane policy has no authority over another repository, and
  denying it stranded a `git-integrator` that had already admitted a lane.
- **Unresolvable `-C`** — refused. A path that is missing or not a repository
  fails closed.
- **Holder of the target repository's integration claim** — allowed. The claim
  is that repository's single sanctioned authority for topology changes. The
  claim records the lane's own token, so any session carrying that token counts
  as the holder: the token is the authority, not the process.
- **`cd /other/repo && git merge`** — refused, because it carries no `-C`. This
  hook does not parse arbitrary shell, and failing closed is the correct
  outcome; name the repository with `-C` instead.

**Dispatching `git-integrator` in a multi-repo workspace:** launch it with its
session cwd set to the target repository's **primary checkout**. The guard
resolves the guarded repository from launch cwd, and an integrator launched
inside some other repository's task lane will be judged against that lane's
policy for every command it does not explicitly qualify. The `-C` and
integration-claim allowances above are a safety net for a misrouted dispatch,
not a substitute for launching it in the right place. Shells can also write
through redirection or arbitrary programs, which cannot be classified safely
from generic command text. Launching the session through `start` is therefore
the reliable boundary.

## Scope backstop

Layer 2 sees native write tools; a shell command can write anything. Register
this on **PostToolUse** for every shell tool the runtime exposes, so a second
shell is not a standing bypass:

```bash
python <git-workflow-dir>/scripts/worktree-session.py scope-backstop-hook
```

In Claude Code that means a matcher such as `Bash|PowerShell`. Unlike the
topology guard, this hook never reads the command text — it reads the worktree
— so it needs no per-shell knowledge and works for a tool nobody anticipated.

It skips tools already in `NATIVE_WRITE_TOOLS`, which the PreToolUse guard
vetted before they ran; re-reading the tree for those would add a `git status`
to every edit and find nothing.

Behavior:

- **Out-of-scope paths present** — exits `2` and names them on stderr, which
  the runtime feeds back to the agent. Nothing is reverted.
- **Same violation on a later command** — silent. Reported paths are recorded
  in the worktree's private Git directory, so a persistent violation does not
  bury the next one.
- **Lane still `CLAIMED`** — every change is out of scope, and the message says
  `task-scope` has not run rather than listing an empty declaration.
- **Change already committed** — still reported. The check unions the working
  tree with `<base_sha>..HEAD`, because a lane commits as ordinary work: a
  tree-only check goes quiet the moment a violation is committed, and the
  violation then reaches `ready_sha` unseen. A lane did exactly that on
  2026-08-21, freezing with two out-of-scope files it had never been warned
  about.
- **Any internal error** — silent, exit `0`. A detector must never break the
  session it watches.

Its limit is inherent: the write has already happened when the hook runs. That
is sufficient for an accidental out-of-scope edit, which is what it is for, and
it is not a containment boundary against a session determined to leave its lane.

## Prompt-time lane identity

Install the package-local banner in runtimes that expose session-start or
prompt-submission hooks:

```text
python <git-workflow-dir>/scripts/worktree-session.py lane-banner-hook
python <git-workflow-dir>/scripts/worktree-session.py lane-banner-hook --current
```

Use the first form at session start. It prints the current atomic task or
integration identity and, when several worktrees exist, a bounded roster with
branch descriptions. Use `--current` before each submitted prompt; it omits the
roster while retaining the task, slot, branch, state, and declared scope.

The banner never prints a claim token. An atomic linked worktree without a
matching claim prints `UNCLAIMED TASK LANE` and tells the session to stop before
modifying. Outside a Git repository it stays silent, and it exits successfully
because orientation is informational; `task-start`, `guard-hook`, and
`topology-guard-hook` remain the enforcement controls.

## Operational limits

- The launcher cannot infer a purpose-specific task slug before the user or
  orchestrator supplies one.
- Git itself still accepts `git worktree add <arbitrary-path>`; use this helper
  for supported sessions. Its checks and native edit guard make a noncanonical
  linked checkout non-modifying rather than silently adopting it.
- Existing task worktrees prove registration, not active ownership. Reuse only
  the exact task path/branch pair that the helper created. Session slots are the
  explicit exception: detached means idle, while any checked-out branch means
  occupied and is refused by `task-start`.
- The helper creates isolation and `task-land` performs the documented local
  integration/cleanup; it never pushes or guesses that a worktree is stale.
  Landing policy remains governed by `SKILL.md` and `worktrees.md`.
- Worktrees do not isolate resources outside the checkout. Apply the shared
  runtime-resource inventory in `worktrees.md` before parallel execution.

## Verification

Run both of the skill's test trees — the invocation and the reason
`--import-mode=importlib` is mandatory are in `SKILL.md` § *Testing this
skill*:

```bash
python -m pytest skills/git-workflow/tests skills/git-workflow/scripts/tests -q --import-mode=importlib
```

For a configured repository, verify:

1. `create --dry-run` names the intended path, branch, and base.
2. `check` returns `2` in the primary checkout and in any noncanonical linked
   checkout, and `0` only in a canonical task worktree or session slot under
   `worktree_policy: always`.
3. A native edit event is denied in the primary or a noncanonical linked
   checkout and allowed only in the canonical linked worktree.
4. The launched client reports the expected branch and worktree before editing.
5. A slot cannot be claimed twice or parked while dirty or unlanded; a landed
   branch parks detached while the worktree remains registered.
6. In atomic mode, concurrent allocators cannot select one slot; claims do not
   expire; scope overlap and wrong-token writes refuse; READY revokes writes;
   one integration lock serializes landing; and post-merge failure creates a
   hold until explicit recovery.
7. `lane-banner-hook --current` identifies a claimed lane and its scope without
   exposing its token, while an unclaimed atomic worktree emits a stop signal;
   the session-start form also renders the registered worktree roster.
8. From a task lane, `topology-guard-hook` refuses an unqualified topology
   command and one whose `-C` resolves back into the guarded repository, and
   allows one naming a different repository's checkout — with the denial text
   naming the primary checkout to dispatch `git-integrator` in.
