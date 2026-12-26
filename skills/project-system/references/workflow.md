# Project task lifecycle

Load for admission, project status, durable handoff and resumption, project review, or outcome closure. `todo-board` owns adoption, IDs, queue, note format, and closure when a board is installed. `git-workflow` owns branch, worktree, commit, and integration decisions. `testing-policy` owns check selection.

## Admission

Ask whether work needs visibility beyond this focused session and its Git diff. Admit a tracked task when a future reader needs to recover progress, an unresolved decision or blocker, consequential rationale, or an explicit owner-requested record. A multi-step or multi-language change, subagent, or worktree is not sufficient by itself. A small fix with tests and a clear diff can finish without an ID. Admit later if a real handoff need appears.

When a board is present and tracking is warranted, use `todo-board` to create the one live item. Without a board, use the project's established task mechanism or a concise task record only when durable need warrants it. Do not install a board merely to handle one task.

## Project status and continuity

For repositories adopting this convention, maintain an ignored root `STATUS.md` in each worktree using [the status template](../assets/status.md). Each file belongs to that worktree's lane and branch; never share, link, commit, or seed it from another lane. Reuse an equivalent local status file rather than creating a competing file. Adoption supplies a continuity need; it does not require a board or a separate handoff for every task.

Make adoption explicit in the repository's agent instructions, through `project-instructions`. A suitable rule is:

> Read this worktree's local `STATUS.md` first when orienting or resuming for a quick view of active work and next steps. Maintain it at meaningful checkpoints and explicit handoffs using `project-system`; keep it ignored and limited to this lane's current work.

Add `/STATUS.md` to the repository ignore rules. When absent, initialize it from the template and inspected checkout state. When reusing a lane for a new task or branch, retain needed evidence in its durable home, then refresh the status and remove obsolete work. Ignored files survive branch switches; check lane and branch identity even when the file already exists.

For migration from a tracked status file, preserve each checkout's copy outside the tracked path before removing it from tracking or merging that removal. Restore each copy in its owning lane and verify it is ignored and untracked. Follow repository scratch and retention rules for backups. Do not overwrite another lane's copy; branches predating the policy can still track the path and require explicit collision handling on checkout.

### Updating status

Update when the objective, progress, blockers, settled decisions, validation, or next action materially changes. Also update on an explicit request to handoff, save progress, switch tools, or pause, including unfinished work. Batch related changes and skip writes when nothing material changed. Do not depend on a final session update: sessions may end unexpectedly.

1. Identify the repository from the task and checkout; clarify only if ambiguous.
2. Read the lane status and relevant existing task records. Check the current branch, `HEAD`, relevant working changes, and validation evidence.
3. Update affected sections and remove obsolete statements and resolved blockers. Preserve relevant owner-authored context. Record the observed short `HEAD` SHA in **Context**. Include **Working changes** only when uncommitted work matters for resumption. Name the relevant repository-relative paths and what remains unfinished. Cover only work actually active on this lane, with one concrete next action. Omit other lanes, task-board inventories, and unrelated completed or landed work.
4. Link authoritative plans, decisions, and evidence instead of duplicating their contents. Task records own task state; Git owns branch state. Keep durable decisions and verification evidence in their owning records or committed documentation, not solely in ignored status.
5. Follow existing Git and retention policies. Status maintenance changes only the current checkout's ignored file; it does not authorize commits, pushes, deployment, or cross-repository writes. Tools using the same checkout see it.

Keep the status short enough to scan in about a minute. Include lane and branch, repository-relative paths, portable commands, and an update timestamp with timezone. Exclude secrets and machine-specific paths; continuation must not depend on a prior transcript. Distinguish implemented, verified, committed, and merged work. Record relevant checks actually performed, their scope or revision, and remaining uncertainty. Omit irrelevant template sections rather than padding them.

Routine maintenance needs no announcement. For an explicit handoff, report the file location and a short continuation instruction, such as `Continue with <project>; read its STATUS.md`.

### Resuming work

1. Read the lane status, applicable repository instructions, and relevant linked records.
2. Compare the recorded branch and, when present, commit with the current branch and `HEAD`. Inspect the working changes and affected files even if the commit matches. Reconcile material discrepancies before relying on the saved state.
3. Treat status as context, not new authorization or proof that checks remain valid.
4. Briefly state the current position and continue the requested work. Ask only when an unresolved choice materially affects scope or correctness.

### Retention

The lane status is maintained current, not an accumulating session log. Keep durable decisions and evidence in their owning records. Before task closure, replace or remove status links to temporary records; preserve any needed context in its durable home. Keep the local status after individual tasks close, stating the remaining focus or that no work is active.

## Live task records and history logs

When a task record (brief, task note, or lane status) has a companion history log, the record alone must suffice to resume: status, current deliverable and its freshness, pending actions, blockers, owner decisions, and one next action. The log holds dated, append-only history and evidence; it carries no pending action, live status, or undated "current" section. At each checkpoint:

1. Promote any pending item (a rebuild, a decision, a known-stale output) from the log or session into the record before stopping.
2. Mark superseded log text as dated history instead of editing it to look current.
3. Keep one home per fact: no section that restates the next action, and no current-state claim that the record defers to the log.

Before relying on a record, reconcile it with the files it names; a pending item found only in a log is a record defect to fix first.

## Handoff and work

Use `assets/handoff.md` only when the current task record cannot already carry the needed state. Keep the packet short: outcome, current revision or files, settled decisions, exact checks and results, blockers, and one next action. Link evidence rather than copying logs or transcript history. Review completion may leave implementation active.

When the user specifies the next session's focus, tailor the handoff to that outcome while preserving relevant constraints and unresolved blockers. Include skill suggestions only when they provide useful routing context the receiving agent would otherwise lack; explain their relevance and treat them as recommendations, not new authority.

For substantial dependent implementation, load `phased-execution.md`. Use `agent-routing` for specialist delegation and the host's authority rule for agent count; `git-workflow` handles isolation and landing. A workflow spec, when one exists, retains its own stages and gates through `workflow-driver`.

## Outcome and closure

Verify the user-facing outcome and report exact commands/results. At closure, identify any unique rationale, evidence, or rule a future reader needs and place it in its maintained or retained home. An adopted board retains the task folder under `dev/tasks/_completed/`, so only maintained rules need promoting. Repoint editable links. Leave the records of a past design-review run unchanged. Let the installed board perform its own closure and link rewriting; do not repeat its ID, queue, or Git algorithm here. Where no board exists, complete the project's existing record without inventing one.

Route a reusable lesson once:

| Need | Destination |
|---|---|
| One-off detail | Git history |
| User-visible behavior | Root changelog when project policy calls for it |
| Agent instruction | `project-instructions` / `AGENTS.md` |
| Current maintainer guidance | `software-documentation` / project reference home |
| Consequential decision | `design-document` / project decision record |
| New unfinished work | Existing task mechanism, if admission passes |

## Project review

Run a health or milestone review only when requested by the user, required by project policy, or specified by an accepted plan. There is no automatic milestone or monthly trigger. Check the material evidence for that review; fix routine findings only when remediation is already authorized. Otherwise present the findings and needed owner decision. Admit only unfinished work meeting the durable gate. Retain `assets/review.md` only for an identified future reader or evidence need. The review's lifecycle follows its home and stated reader; add an explicit lifecycle label only when ambiguity matters. A review does not automatically become a tracked task.
