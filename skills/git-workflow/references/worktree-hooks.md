# Worktree hooks

Load before registering, changing, or diagnosing runtime guards. Read `worktree-enforcement.md` first for the enforcement contract and mandatory absolute-path hook registration rule.

## Native edit-tool guard

Runtime hook schemas differ, so install the package-local helper through the runtime's supported `PreToolUse` configuration. Match native edit tools only (`Edit`, `Write`, `MultiEdit`, `ApplyPatch`, or the runtime equivalent) and pipe the event JSON to:

```bash
python <git-workflow-dir>/scripts/worktree-session.py guard-hook
```

The hook emits a deny decision for a recognized native write tool when either:

- `.git-workflow.yml` resolves to `worktree_policy: always` and the current checkout is the primary worktree and the complete operation is not within configured `primary_maintenance_paths` (see `configuration-options.md`); or
- the current checkout is linked anywhere outside the canonical external root, regardless of whether policy is `always` or `concurrent`.

For a denied write through a symlink or junction, report both the lexical and resolved paths. If the caller already occupies a linked worktree of that repository, direct it to its branch-local implementation path rather than asking it to allocate another task. Keep the denial in force.

Do not register the guard as a blanket shell-command denial: agents need read-only diagnostics and the bootstrap command itself.

## Topology guard

`topology-guard-hook` denies topology-changing Git commands issued from an implementation task session. How much it denies depends on the registry mode, but WHETHER it runs does not: the gate is `worktree_policy: always` plus a linked checkout.

| Registry | Denied inside a session worktree | Why this set |
|---|---|---|
| `atomic` | `switch`, `checkout`, `branch`, `worktree`, `merge`, `rebase`, `reset`, `cherry-pick`, `revert`, `clean`, `push`, `tag` | The lane is scope-bound and freezes at a `ready_sha`, so history and remote verbs belong to the integration owner. |
| `advisory` | `switch`, `checkout`, `branch`, `worktree` | Branch pinning only. The session never claimed the other guarantees, and charging for them would be ceremony with no lease behind it. |

**Advisory needs this guard more than atomic does, not less.** Atomic occupancy is a registry claim that a stray `git switch` cannot erase. Advisory occupancy is *derived from the checked-out branch* (`advisory_session_records` reports `OCCUPIED` on `claim or branch`), so a session free to switch branches can walk out of its own state machine silently: the worktree then reads `EMPTY`, becomes reallocatable, and the live task has no claim to quarantine and no token to revoke. Pinning is what makes "occupied until it lands" true.

`merge` and `rebase` stay allowed under `advisory` on purpose. Neither changes which branch is checked out, and `branching.md` treats rebasing an unpushed single-owner branch onto the trunk as standard synchronization — an advisory session must be able to resync in place. `git restore` is not a topology command, so discarding file changes is unaffected.

Pipe the event JSON to:

```bash
python <git-workflow-dir>/scripts/worktree-session.py topology-guard-hook
```

**Register it for every shell tool the runtime exposes, not just one.** The hook itself judges the command text and never looks at the tool name, so a runtime offering both a Bash and a PowerShell tool while the hook is registered only for `Bash` leaves the second tool as a standing bypass — an agent that declines to use it is honoring a boundary the configuration does not draw. In Claude Code that means a matcher such as `Bash|PowerShell`.

It recognizes `git` or `git.exe`, with any global options, at the start of any line of the command, after a separator or an opening bracket, and after `then`, `do` or `else`. A quoted text or here-document line that begins with a denied command is therefore refused as well; reword the line or pass the text from a file.

What it allows and what it refuses:

- **Listing forms** — allowed: `git worktree list`, and `git branch` alone or with only `--show-current`, `--list`, `-a`, `-r`, `-v`, `--contains` or `--merged` and their long or negated spellings.
- **Guarded repository, no `-C`** — refused. The command runs in the lane.
- **Guarded repository, explicit `-C` pointing back into it** — refused. Ignoring `-C` inside the guarded repository is what stops `-C` from becoming the evasion route. Repeated `-C` is folded in Git's own cumulative order (each relative path against the previous, an absolute path resetting), so a chain cannot launder a local target through a foreign-looking first hop.
- **A different repository, named explicitly with `git -C <path>`** — allowed. One repository's lane policy has no authority over another repository, and denying it stranded a `git-integrator` that had already admitted a lane.
- **Unresolvable `-C`** — refused. A path that is missing or not a repository fails closed.
- **Holder of the target repository's integration claim** — allowed. The claim is that repository's single sanctioned authority for topology changes. The claim records the lane's own token, so any session carrying that token counts as the holder: the token is the authority, not the process.
- **`cd /other/repo && git merge`** — refused, because it carries no `-C`. This hook does not parse arbitrary shell, and failing closed is the correct outcome; name the repository with `-C` instead.

**Independent admission in a multi-repo workspace:** select the explicitly authorized independent reviewer or human integration owner under the host's routing policy (`session-slots.md`). Set the integration session cwd to the target repository's **primary checkout**. The guard resolves the guarded repository from launch cwd, and an integrator launched inside some other repository's task lane will be judged against that lane's policy for every command it does not explicitly qualify. The `-C` and integration-claim allowances above are a safety net for a misrouted dispatch, not a substitute for launching it in the right place. Shells can also write through redirection or arbitrary programs, which cannot be classified safely from generic command text. Launching the session through `start` is therefore the reliable boundary.

## Scope backstop

Layer 2 sees native write tools; a shell command can write anything. Register this on **PostToolUse** for every shell tool the runtime exposes, so a second shell is not a standing bypass:

```bash
python <git-workflow-dir>/scripts/worktree-session.py scope-backstop-hook
```

In Claude Code that means a matcher such as `Bash|PowerShell`. Unlike the topology guard, this hook never reads the command text — it reads the worktree — so it needs no per-shell knowledge and works for a tool nobody anticipated.

It skips tools already in `NATIVE_WRITE_TOOLS`, which the PreToolUse guard vetted before they ran; re-reading the tree for those would add a `git status` to every edit and find nothing.

Behavior:

- **Out-of-scope paths present** — exits `2` and names them on stderr, which the runtime feeds back to the agent. Nothing is reverted.
- **Same violation on a later command** — silent. Reported paths are recorded in the worktree's private Git directory, so a persistent violation does not bury the next one.
- **Lane still `CLAIMED`** — every change is out of scope, and the message says `task-scope` has not run rather than listing an empty declaration.
- **Change already committed** — still reported. The check unions the working tree with `<base_sha>..HEAD`, because a lane commits as ordinary work: a tree-only check goes quiet the moment a violation is committed, and the violation then reaches `ready_sha` unseen. A lane did exactly that on 2026-08-21, freezing with two out-of-scope files it had never been warned about.
- **Any internal error** — silent, exit `0`. A detector must never break the session it watches.

Its limit is inherent: the write has already happened when the hook runs. That is sufficient for an accidental out-of-scope edit, which is what it is for, and it is not a containment boundary against a session determined to leave its lane.

## Prompt-time lane identity

Install the package-local banner in runtimes that expose session-start or prompt-submission hooks:

```text
python <git-workflow-dir>/scripts/worktree-session.py lane-banner-hook
python <git-workflow-dir>/scripts/worktree-session.py lane-banner-hook --current
```

Use the first form at session start. It prints the current atomic task or integration identity and, when several worktrees exist, a bounded roster with branch descriptions. Use `--current` before each submitted prompt; it omits the roster while retaining the task, slot, branch, state, and declared scope.

The banner never prints a claim token. An atomic linked worktree without a matching claim prints `UNCLAIMED TASK LANE` and tells the session to stop before modifying. Outside a Git repository it stays silent, and it exits successfully because orientation is informational; `task-start`, `guard-hook`, and `topology-guard-hook` remain the enforcement controls.

## Ordinary terminal checkouts

Runtime topology guards do not intercept Git invoked directly in a terminal. Compose this warning into the repository's existing Git `post-checkout` hook; do not overwrite unrelated hook behavior or change `core.hooksPath` blindly:

```sh
if test "$GIT_WORKFLOW_MANAGED" != "1"; then
    backend=.agents/skills/git-workflow/scripts/worktree-session.py
    if command -v python >/dev/null 2>&1 && test -f "$backend"; then
        python "$backend" session-check --warn-only
    fi
fi
```

Use the project's actual activated backend path if it differs. The backend marks its own Git subprocesses as managed so allocation and parking do not warn during their intermediate checkout states. The marker only suppresses redundant warnings; it grants no authority. `post-checkout` runs after a change and cannot prevent or roll it back. Always leave a successful hook exit for this warning. Managed agent startup uses strict `session-check`; missing allocations or branch mismatches require inspection and explicit adoption. Lag behind trunk warns.
