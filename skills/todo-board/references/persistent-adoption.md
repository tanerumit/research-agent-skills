# Persistent board adoption and recovery

Read before creating a board, migrating a pre-adoption board, provisioning a worktree, changing runtime grants or recovering allocation metadata. Adoption changes closure behavior; never activate it as an incidental skill update.

## New board

A repository with no task notes and no board history adopts directly.

1. On the configured trunk, commit an empty `dev/tasks/` (a `.gitkeep` is enough) and a `.git-workflow.yml` that states `trunk` and a `worktree_policy` of `concurrent` or `always`. Both keys must be explicit; a mode default is not read. A project scaffolded by `project-system` with a board already has them.
2. Run `adopt`, the read-only inventory. It must report `next_sequence: 1` and no existing IDs; anything else means earlier board history exists, so use the cutover below.
3. Save that inventory to a scratch file. When implementation worktrees will share the board, add the fixture results from cutover step 3. Run `adopt --apply --reason "..." --evidence <file>` and commit `dev/tasks/.board.yml`.
4. Run `render` once when the project wants a generated TODO.md, and commit it. Later mutations refresh the file only while it exists.
5. Capture the first task; IDs start at `t001`. Provision the runtime permissions below before a sandboxed agent uses the board.

## Coordinated cutover

A pre-adoption board has flat `dev/tasks/t<YYMMDDHHMM>[letter]-<slug>.md` notes, closes them by deleting the note into a `dev/LOG.md` row, and has no `.board.yml`. That contract was retired after v0.40.1 and survives only in this skill's Git history: the CLI refuses every command on such a board except `adopt` and `help`.

1. Inspect the existing board and consumers. Keep legacy flat notes, identities, dates, ranks and LOG.md. Resolve duplicate IDs and orphan folders before proceeding. Do not restore historical closed notes.
2. Establish a coordinating primary writer and configured trunk. Align project instructions and `.git-workflow.yml`: `worktree_policy: always` reserves primary for integration; `concurrent` permits primary development with each additional writer isolated in its own worktree and branch. Serialize board commits and integration through the primary writer. The primary maintenance exception may use `primary_maintenance_paths: [dev/]` with `primary_maintenance_excludes: [dev/scripts/]`. Apply the exclusion to native write guards and staged checks. Keep ordinary landing approval.
3. Prove directory-symlink privilege, sparse checkout, branch switching, staging, merging and safe removal in disposable fixtures. Existing linked worktrees need explicit reconciliation; never replace their contents automatically. Preserve inherited excludes and worktree-local configuration.
4. Commit the reviewed implementation and board changes, then land through the current approved workflow. Run `adopt` for a read-only inventory on trunk. `adopt --apply --reason "..." --evidence <file>` is the explicit cutover. The evidence must represent reviewed checks, not merely a file that exists. It refuses incompatible policy, dirty tracked board paths or prior adoption. Commit `.board.yml`.
5. Provision runtime permissions and a generated TODO.md before launching a fresh agent. Run capture, close, correction and reopen on fixtures; verify all supported consumer entry points. New tasks use nested notes while old notes remain where they are. Other repositories require their own authorization.

## Projection and landing

Git-workflow loads the sibling todo-board capability for an adopted repository. It checks symlink privilege before creating a worktree, uses `--no-checkout`, excludes canonical board paths with non-cone sparse checkout, preserves inherited ignore rules, then links `dev/tasks` to main. No junctions or file symlinks are substitutes. A missing or wrong link fails; it does not create a local board.

Implementation branches never carry board edits. Landing compares the branch against its merge-base and refuses any net board delta, even a clean merge. It checks the actual candidate tree against trunk's canonical board, pins source/trunk identities and holds the same board lock through the merge. Reconcile pre-adoption branch deltas explicitly; never suppress the check or silently drop them. Removing a worktree unlinks its task projection without walking the canonical target.

### Separate private administrative owner

Opt in only with an ignored, untracked ordinary file at the code primary's `dev/reference/private/board-owner.json`. Its JSON object contains exactly `root`, a string holding the absolute path of the administrative checkout. This is machine-local configuration; never commit it. The owner must be a different repository's primary checkout, on its own configured trunk, with an ordinary `dev/tasks` directory and schema-2 metadata. Ownership cannot chain through another binding.

Prepare the code primary explicitly: exclude `dev/tasks` from staging and create its directory symlink to the exact owner's `dev/tasks`. No foreign link is followed without the binding. The public index and HEAD must contain no board paths or binding. Optional public TODO/LOG entries must be ignored symlinks to the owner's exact ordinary files; duplicate copies and wrong links are refused. Existing tracked board content needs an explicit migration before this contract works. Missing, wrong or stale bindings/projections fail; tools do not infer owners or create substitute boards.

Git-workflow provisions each new code session with the same task symlink and an ignored local copy of the binding. Existing conflicting session contents require reconciliation; changing the primary binding does not silently retarget occupied sessions. The private owner retains views, reservation fences, kernel locks and committed task identities. Commit a new note and advanced allocation floor there before starting its code task. Uncommitted private progress may remain; an unresolved owner Git operation or wrong owner branch blocks operations. Public staged changes still block guarded landing.

Code branches, session allocation/claims and merge candidate refs remain in the code repository. Landing holds the private board lock while checking the public candidate, and refuses public board paths in newly reachable history as well as the candidate, even when Git could merge them. Invoke the shared CLI with `--root <code-checkout>` to validate that checkout and reconcile its code worktrees. Wrappers must retain that caller identity rather than substituting the administrative root before shared validation. Runtime grants use the private owner's three canonical targets; fresh launcher/sandbox behavior still needs verification in the consuming project.

## Windows runtime permissions

Provision an ordinary common-Git `todoboard/` directory for the fence and kernel lock. Grant recursive read/write access to canonical `dev/tasks/`, exact-file write access to existing `dev/TODO.md`, and read/write access to that metadata directory. Do not grant the parent `dev/` or the whole `.git/`. Exact-file permission cannot atomically replace TODO.md on the verified Windows runtime, so rendering writes the derived view in place. A failed render is repaired by `render`; notes remain atomic.

`runtime-access` emits an ephemeral Codex profile using `:read-only` on main or `:workspace` in a verified worktree, with these three grants. The host launcher consumes it and rejects conflicting permission or working-directory overrides. It does not rewrite the user's config. Verify with a fresh sandbox that task creation/replacement and rendering succeed, while main code writes and excluded-directory renames fail. A read-only child exclusion under a broadly writable parent does not prevent parent-level rename. Other runtimes need equivalent measured grants before claiming that they support the same boundary. Verify both the real launcher and the sandbox probe: the interactive Codex CLI selects `default_permissions` through configuration; the sandbox subcommand requires its own `-P` selector. A successful sandbox probe alone does not establish that the interactive launch arguments are valid.

## Allocation and recovery

Tracked `.board.yml` and machine-local `todoboard/todoboard-id-floor.json` contain a monotonically advancing next sequence. Reservation burns the fence first, then the tracked floor, then writes the note. A crash may leave a gap or an orphan folder to reconcile; it must never silently reuse a number.

`.board.yml` may also hold `names:`, the names under which references point to this project's tasks: `names: [infrastructure]` for `infrastructure:dev/tasks/t010/`. Closing or reopening a task rewrites a reference with a project name only when the name is listed, because the same number on another board is another task. Without the key, every such reference stays as written. Commands write the file without its comments, so do not explain anything there.

A genuinely new clone may initialize its missing fence with `init-fence --new-clone --reason "..."` after provisioning the metadata directory. This is an explicit assertion, not a repair for lost state. The board must be clean, including ignored material. A used clone with missing/corrupt metadata requires recovery: preserve its state, inspect all reachable branch/ledger/task history and surviving fence evidence, and establish a floor above every allocated sequence, including unpublished reservations. Do not guess from the highest surviving note or reset to one. If the high-water mark cannot be established, obtain an owner-directed conservative floor before writing recovered state. Never lower either surviving floor.

Records are mutable by authorized agents, so locks and validation prevent accidental drift, not malicious rewrites. Keep Git history and normal backups. Sequence uniqueness is per project, not cross-project.
