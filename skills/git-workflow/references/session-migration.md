# Session registry migration

Load before changing an existing pool from advisory to atomic. Read `session-slots.md` for the registry and allocation contract first.

## Migrate an advisory pool at a quiescent boundary

Treat an advisory-to-atomic change as a repository cutover, not as a config toggle. Atomic claims cannot safely be invented for sessions that started without tokens, and linked runtime configuration can be shared by every slot. Keep `slot_registry: advisory` until the existing pool is accounted for.

1. Inventory the primary checkout and every configured slot with `git worktree list`, `git status`, and the branch range against the trunk. Classify each slot explicitly:
   - clean and detached: reusable as-is;
   - clean branch already ancestral to the trunk: confirm no live session owns it, then park it through the advisory lifecycle;
   - branch with unique commits or any uncommitted state: preserve it and finish, integrate, or deliberately retain it under the advisory lifecycle;
   - ambiguous session liveness or ownership: stop with `NEEDS_HUMAN_REVIEW`.
2. Drain every slot except the one used for the migration. Do not edit linked agent/runtime configuration while another slot may be live; those paths are shared resources even though the tracked worktrees are isolated.
3. Allocate the migration session with advisory `task-start`. Update the repository config, instructions, runtime hooks, and activation wiring in one reviewable branch. Do not fabricate registry entries for pre-cutover branches.
4. Validate and merge that branch through the advisory landing procedure. The post-merge config may now say `atomic`; `task-land` proves ancestry, detaches the migration session, and deletes its merged branch.
5. Confirm every configured slot is clean and detached, then run `task-status` and a `task-start --dry-run`. The first real task must use `task-start`, declare scope, reach `READY`, integrate through the authorized independent reviewer or human integration owner (`session-slots.md`), and return its slot to `EMPTY` before the cutover is considered proven.

If the pool cannot be drained, defer the cutover and keep operating in advisory mode. Switching early would make new hooks reject the tokenless sessions while leaving their branches outside the registry that is supposed to protect them.

