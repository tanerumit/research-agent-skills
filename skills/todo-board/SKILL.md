---
name: todo-board
description: >
  Use when setting up or operating a project TODO board: capturing ideas, prioritizing,
  advancing, closing or reopening tasks, continuing work without a named task, retaining evidence, allocating IDs, linking
  worktrees, or generating filtered views. Invoke to vendor the standalone todoboard CLI.
  Not for project layout (project-system), Git landing (git-workflow), or cross-project aggregation.
theme: workflows
version: v0.40.1
---

# Todo board

One project owns one board. Task notes hold state, progress and retained closure evidence; views are derived. The task note is the owner's central guide to a task: it alone shows where the work stands, what comes next and which documents matter. The portable `todoboard/` package owns mutation and presentation. Host wrappers select a repository and forward the CLI output without rebuilding its rows.

## Confirm the board is adopted

Every instruction here assumes a persistent board: a committed `dev/tasks/.board.yml` (schema 2). Check before the first mutation in a repository.

- **No board, or an empty `dev/tasks/`:** load `references/persistent-adoption.md` § New board and adopt before capturing anything.
- **Task notes without `.board.yml`:** a pre-adoption board. Every command except `adopt` and `help` refuses it and changes no file. Load `references/persistent-adoption.md` and run its cutover first.
- **Metadata missing but once present** (`.board.yml` in Git history, or a surviving common-Git `todoboard/` directory): recovery, in the same reference. Never initialize or delete records to get past it.

Also load `references/persistent-adoption.md` before worktree or runtime-permission setup. Do not adopt another repository merely because its skill activation updated.

## Capture and choose work

Read `references/admission-and-types.md` when deciding whether an arrival needs a task, whether pieces belong in one item, or how to record its cause or origin. Load `references/note-anatomy.md` when writing or reviewing a note body, choosing `area` or `waiting_on`, or adding a section.

- New records use `dev/tasks/t943/t943-improve-search.md`; evidence stays beside the note. Only the canonical note may start with `<id>-`; name supporting documents without that prefix (`t943/search-review.md`) or every board command refuses. Existing flat notes retain their IDs. Closure moves the task folder to `dev/tasks/_completed/<id>/`; never move task folders by hand or create a second board.
- IDs are project-local sequences, padded to at least three digits and growing past `t999`. Never recycle a number. Capture may leave gaps after failure. Commit the note and advanced allocation floor on trunk before using its ID for a branch, handoff, or external reference.
- `backlog` is everything not started, `active` is current work, and `blocked` is waiting on a named dependency.
- A backlog item may be just an idea: a title and one sentence passed as `--idea`, which becomes the **Problem** line of a partial Overview (say what is wrong or missing today). Views label it `backlog (idea)` and list it last. Every other open item has the full Overview and a flat Progress checklist; the CLI refuses to start or block an idea until both exist.
- Queue ranks express deliberate priority, lowest first, and are what separates chosen work from the rest of the backlog. Unranked, blocked and closed tasks are excluded from `next`. Views do not assign or compact ranks.
- `waiting_on` says whose move is next: `owner`, `agent`, `others` or `time`. `waiting_for` says what is needed, in a few words. Views show them together, such as `You: approve the three checks`, so the owner sees their own list without opening notes. Every open task except an idea has them; follow `references/note-anatomy.md` § Waiting on.
- `autonomous: true` marks low-risk work an agent can start and finish without the owner. Set it only under `references/note-anatomy.md` § Autonomous, always with a `queue:` rank.

### Choosing work and waiting

Default to one foreground task per person, with a ranked backlog alternative. Each concurrent executor may have an active task; record ownership where ambiguous. Starting means setting `active` and adding one concrete `Next:` action under Progress. Views show the declared state: ticked steps do not make a task active, so a started task that nobody is working on goes back to `backlog`. Clear the queue rank when an item is no longer a commitment; drop it when it is no longer worth keeping. Blocking needs the dependency, responsible person/event and follow-up trigger in `--reason`. A date passing never starts or unblocks work. Completing all steps never closes a task; use `done`.

### Continuing without a named task

When the owner asks to continue or keep working and names no task, first finish the work this session already has open. Then work through the autonomous queue:

1. Run `next --autonomous` and reread the note against § Autonomous before starting. If a condition no longer holds, remove the mark, clear the rank, set `waiting_on` and `waiting_for`, and take the next one. If another session is already working on the task, leave it and take the next from `list --autonomous`.
2. Start it, do it, verify it, land it under the repository's rules, close it with `done` and commit the board change.
3. Repeat until no ranked autonomous task is left, then report what was finished and which tasks wait on the owner. Never fill the gap with unmarked work.

A problem met midway follows step 1's rule after preserving the work; it does not stop the queue. The request covers this project's board only and adds no authority to push, publish or skip a check.

When implementation starts or moves, set `branch:` and update the note's `## Work location` section with the logical session and current branch, never a machine path. At landing, point it to trunk and keep the former session, branch and landed commit as history. A detached or reused session is not a current task location.

Capture distracting thoughts in the existing inbox or directly as a backlog idea when ownership is clear. Do not create tasks solely for scratch or conversational status updates. Search before capturing a duplicate; keep separately cited task identities stable rather than dissolving them into another checklist. Substantial task evidence belongs in the task folder beside the note; a task's `.tmp/` is ignored, disposable scratch.

## Operate the canonical board

All board reads and writes resolve to the main checkout on configured trunk. Implementation worktrees have a verified `dev/tasks` directory symlink; TODO.md, TODO.base and LOG.md remain main-only. Never create a local substitute if a link is missing; use git-workflow's provisioning and landing guards.

The CLI serializes its mutations with a kernel-held lock; manual concurrent edits still need coordination. Adopted boards accept `always` or `concurrent` worktree isolation. With `concurrent`, primary may host development; serialize board commits and integration through its writer and isolate additional writers. Commands never create commits. When committing, keep a mutation's notes, the files it names as `links updated`, `.board.yml` and regenerated TODO.md in one commit on the board owner's trunk.

An explicitly bound private administrative repository may own the board separately from the code primary. Load `references/persistent-adoption.md` before configuring or using this split; commit task reservations on the board owner's trunk and implementation on the code task branch.

Run `python -m todoboard` with this skill directory on the Python import path, or the host's `todo` wrapper. Use `--root` to select an explicit repository. `help <command>` lists each command's options and examples.

| Command | Result |
|---|---|
| `add "Idea" --idea "What is missing today"` | Reserve an ID and capture a backlog idea |
| `add "Work" --problem "Now" --outcome "Then" --effort "Low. One edit" --risk "Low. Unknown: X"` | Scaffold planned work |
| `add "Work" --step "Investigate" --step "Fix" --next "Reproduce"` | Supply ordered steps and a next action |
| `add "Work" --waiting-on owner --waiting-for "choose the format"` | Say whose move is next |
| `status <id> backlog\|active\|blocked` | Deliberate open-state change; blocked needs a reason |
| `list [--view work\|closed\|all]` | Read a filtered view; Work is the default |
| `next [--autonomous]` | Suggest eligible ranked work with restart cues; does not start it |
| `done <id> --result "Result and evidence"` | Close and retain; outcome shipped unless `--outcome superseded` |
| `drop <id> --result "Disposition"` | Close as dropped, preserving contents |
| `correct-close <id> --result "Corrected result"` | Append a correction without rewriting history |
| `reopen <id> --reason "Why revisit"` | Reopen to backlog |
| `render` | Repair or regenerate the canonical Work Markdown view |
| `relocate-closed` | Move closed tasks left in place into `dev/tasks/_completed/` |
| `check` | Inspect records, and whether TODO.md matches them, without mutation |
| `worktrees` | Reconcile open task branches with live worktrees |

`list` also filters by `--area`, `--origin`, `--status`, `--waiting-on` and `--autonomous`, and emits `--json`; contradictory view and status filters are refused. No command sets a rank on an existing note: edit its `queue:` deliberately, then `render`. Edit `waiting_on:` and `waiting_for:` the same way. `--idea` takes no other Overview, step or next-action option.

## Close and retain evidence

Close shipped implementation only after verification and landing on the target trunk. Until then, retain branch verification evidence in the open task. Close dropped/superseded work once its disposition is settled. Write one explicit result of about 40 words or fewer, linking supporting evidence. Before closing, remove the `Next:`, `Stop when:` and `Resume context:` lines; the result replaces them. Move any log or file the note or result cites from `.tmp/` into the task folder, or summarize it in the note. Move long checkpoint prose into a task-folder evidence file. When work is left open, open a task for it and name its ID in the result. `done` warns on each remainder, on a result that names open work without such an ID, on documents missing from `## References`, and on a long result or body; `check` keeps flagging cues and scratch.

Closure atomically changes the note and appends its event history, then moves the whole task folder, including scratch and working documents, to `dev/tasks/_completed/<id>/`. The move rewrites relative Markdown links and `dev/tasks/<id>/` mentions in the repository's tracked Markdown, except closure history and results. A mention with a project name in front, such as `knowledge:dev/tasks/t010/`, follows the move only when this board's `.board.yml` lists the name as its own; references from other repositories need manual updates. Closure does not append to the historical LOG.md or compact ranks. An identical close retry is harmless and completes an interrupted move; a conflicting close requires correction or reopening. When the folder cannot be moved, as on Windows while a program holds it open, closing or reopening changes nothing: free the folder and rerun the command. Rerunning the same command also finishes an interrupted reopen. When only a linking file cannot be written, the task has moved and the command names the file and fails: free the file and rerun the command. Reopen clears current closure fields and queue, retains all earlier events and moves the folder back. Never hand-edit history. `relocate-closed` migrates closed tasks left in place by earlier versions; `check` warns about them.

Promote reusable knowledge or maintained documentation to its proper owner when needed; retained review evidence can stay with the task. Closure grants no deletion authority, including over ignored paths; scratch cleanup is a separate explicit project-system operation. An owner-authorized, explicitly adopted repository maintenance policy may prune aged task scratch, including closed tasks, with project-system's retention and safety guards; it protects active tasks and configured tool state. Never delete task folders or move them outside the CLI.

## Views and validation

Work excludes closed; Closed and All expose the same records with different filters. The generated TODO.md contains Work and links to canonical notes. Never edit its table manually. Its in-place write can be interrupted; `render` repairs it from atomic task authorities. Read `references/views.md` when configuring presentation. Wrappers must preserve CLI selection and ordering.

Update the note in the same change as the work it describes: tick finished steps, replace a stale `Next:` line, update `waiting_on` and `waiting_for` when the move passes to someone else, and list each document that is created, renamed, replaced or removed under `## References` (`references/note-anatomy.md` § References). After material note edits, run `check`, render and review prose. Live consumers should use `list --json` instead of parsing a potentially stale generated TODO.md. Report changed IDs, paths, state and material limitations.

Before changing the `todoboard` package, a host wrapper, a view or this skill's files, load `references/verification.md`: it sets which checks the change needs and when the full test suite is warranted.

## Boundaries and activation

Projects own task content. Project-system owns layout and durable handoffs; git-workflow owns branching, landing and safe worktree removal. Runtime adapters own sandbox grants. No cross-project allocation lock is needed. A qualified reference includes its project identity.

The portable package ships beside this file and depends on Python and PyYAML, with no host imports. To give a project the CLI, activate this skill by live link or pin a copy of this directory, then expose it through a thin wrapper that puts the skill directory on the import path and forwards arguments and output unchanged. Linked activations read canonical code; a pinned copy changes only on a deliberate resync. Git-workflow needs the sibling todo-board package when a consumer adopts central storage.
