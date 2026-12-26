# Verification checklist and failure signals

Load before changing the `todoboard` package, a host wrapper, a view or this skill's files, and after standing a board up. The first section sets how much to check; the second lists what correct behavior looks like. Neither is a checklist to repeat after every board operation.

## Choosing checks for a change

For skill prose alone, inspect the changed instructions and affected boundaries and run the required artifact checks; package tests are unnecessary unless executable behavior changes.

Use `testing-policy` to select implementation checks by affected behavior. For a bounded CLI change, cover the affected command, its output modes and the affected host wrappers. For lifecycle, allocation, canonical routing or write-safety changes, include the corresponding fixtures and the relevant failure and recovery paths.

Do not run the full portable suite by default: it takes about 12 minutes, and the commit gate already runs staged and covering tests. Run it with `python -m pytest todoboard/tests/` from the skill directory only when the owner asks or a focused failure reveals wider risk; a change spanning subsystems alone does not justify it. Count mandatory hook tests toward verification, and run them manually first only when earlier feedback is needed. Reuse passing evidence until a change invalidates it; keep required gates enabled.

Fresh runtime adoption requires a new-session check; linked files alone prove visibility, not behavior.

## Expected behavior

Run mutating lifecycle checks on disposable fixture boards, never on live tasks as a smoke test.

- **Capture and selection agree.** New IDs are sequential and notes live under `dev/tasks/<id>/`. An idea needs only a title and a partial Overview with **Problem**, sorts last in Work and cannot start until planned. Other open work has an Overview and flat Progress checklist. `next` selects the lowest-ranked eligible task, skips blocked and unranked work, and never changes status or notes. Terminal and JSON output expose its restart cues; a missing cue prompts an explicit next action.
- **Closure retains evidence.** After verified implementation lands, `done --result` moves the task folder to `dev/tasks/_completed/<id>/`, and `reopen` moves it back. Confirm that the note, supporting files and scratch remain, history gains its closure event, LOG.md is unchanged, and other tasks keep their queue ranks. `drop` retains the same contents. An identical retry adds no duplicate event; conflicting results require correction or reopening. `correct-close` appends its correction; `reopen` preserves history, clears current closure fields and queue, and restores backlog.
- **One canonical board serves all worktrees.** Reads and mutations resolve to the board owner's trunk; implementation worktrees have the verified task-directory symlink and no branch-local board delta. Wrong or missing projections refuse operations. For a separate private owner, exercise the code-root entry point and its binding checks.
- **Allocation survives interruption.** Concurrent capture produces distinct IDs under the kernel lock. Reservations advance the machine-local fence before tracked metadata and note publication; failures may burn numbers but never reuse them. Commit the note and allocation floor on the owner's trunk before using its ID externally. Missing or corrupt metadata follows `persistent-adoption.md` recovery.
- **Views match canonical records.** Work, Closed and All agree with note state and documented ordering; supporting files never become rows. JSON uses the same selection and order. Existing TODO.md refreshes on mutation, and repeated `render` is byte-stable with LF line endings. An interrupted view write is repairable with `render` without changing task authorities.
- **Validation respects the note state.** `check` inspects ordinary work's Overview and Progress, accepts idea-only notes and retained closed notes, and returns nonzero for structural errors. Closed notes that keep a `Next:` cue or cite `.tmp/` scratch produce warnings, not errors. Review warnings and prose separately; a clean check does not establish factual quality.
- **Runtime and consumers work.** Run the relevant portable tests and affected host wrappers. The package requires Python and PyYAML without host imports. Setup also needs the worktree, permission and recovery checks in `persistent-adoption.md`; linked files alone do not establish fresh-session behavior. Validate `.base` rendering in Obsidian before claiming application parity.

For a busy kernel lock, retry after the current mutation finishes; process death releases the lock. Do not delete a lock file or reclaim it by age. `no board found` means the working directory has no `dev/tasks/` ancestor: pass `--root` or run inside the project.
