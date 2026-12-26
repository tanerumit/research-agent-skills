# Note anatomy

The shape of a task note from capture to closure. Read when writing or reviewing a note: scaffolding an item, filling in an Overview, maintaining the checklist, or adding supporting sections. `SKILL.md` owns the closure procedure.

## What the note is for

The note is the owner's central guide to the task. Someone who opens only this file can answer three questions:

| Question | Answered by |
|---|---|
| Where are we? | Status, ticked Progress steps and their outcomes |
| What is next? | The `Next:` line, or the blocked line and what releases it |
| Which documents matter? | `## References` |

Keep detail in the linked documents and keep these three answers current in the note.

## Layout and shape by state

The note is `<id>-<slug>.md` inside its task folder (`SKILL.md` § Capture and choose work). A generated slug stops at a whole word within 40 characters; pass `--slug` for a deliberate name. The body's shape follows the state:

| State | Body |
|---|---|
| `backlog`, idea only | A partial Overview with only **Problem**, and no Progress |
| `backlog` / `active` / `blocked` | Full Overview, then `## Progress`, then optional standard sections |
| `closed` | Authored content as left at closure, then CLI-owned `## Closure history`; never edit its events |

Planning an idea completes its Overview and adds Progress; the CLI refuses to start or block it until both exist.

## Overview — the summary someone reads first

Every open note starts with a `> [!note] Overview` box of four lines. Each label is the question its line answers. Write for someone who has never seen this work, or who has forgotten it: they should understand the item from these four lines alone.

```markdown
> [!note] Overview
> **Problem** — On a 40-item board, finding the work for one area means reading every row.
>
> **Outcome** — `todoboard list --area <name>` shows only that area's items.
>
> **Effort** — Low. One flag and a test.
>
> **Risk** — Low. Read-only and easy to undo. Unknown: whether the Obsidian views need it too.
```

Separate the lines with a bare `>` and keep each on one physical line; a wrapped line renders as a mid-sentence break in Obsidian.

- **Problem** — what is wrong, slow, risky or missing today, as an observed fact in the present tense. Not a goal ("improve X") and not the item's history: "step 7 of X", "deferred from Y" or "follows Z" belong in the body. The title already names the work; this line says why a reader should care. It is also the board card's subtitle (`views.md`), so write one sentence, two at most, within about 240 characters, and put the most important fact first.
- **Outcome** — what is true once the work is done, in one or two sentences a user could check. Describe the end state, not the actions: write "`list` filters by area", not "Add an area filter". Steps go in Progress; how the result is verified goes in `Done when:` under Scope and acceptance.
- **Effort** — open with `Low`, `Medium` or `High`, then say in a few words what work is left. Judge by work sessions: Low is one sitting, Medium is a few, High needs splitting or a plan first. Do not list the steps; that is Progress.
- **Risk** — open with `Low`, `Medium` or `High`, then say what could go wrong, and end with `Unknown:` and the main thing nobody knows yet, if there is one. Judge how bad a mistake would be and how hard it is to undo, not how uncertain the work is: Low is contained and easy to undo; Medium could mislead results or disrupt other work, but can be put right; High could cause lasting loss, exposure or wrong published results. A level alone is not useful: "Medium" does not say what to watch for.

`check` warns (`overview-level`) when either line does not open with a level. Re-judge both when the remaining work changes. JSON carries them as `effort` and `risk`.

Notes written with previous labels (**Size and unknowns** in place of Effort and Risk, or **What changes** / **Why it matters** / **What it takes**) remain valid; `check` warns on open ones so they can be migrated when next edited. Closed notes keep their labels.

Write plainly:

- **Use everyday words and short sentences.** Prefer "so you can" over "enabling", and "slow" over "performance-degraded".
- **Explain every name the first time.** A task ID, decision number, spec title or tool name says nothing to a newcomer. Write "the 2026 naming decision (ADR 0002)", not "ADR 0002". Bare IDs belong in `## References`.
- **Keep the facts.** Plain does not mean vague: keep versions, counts and specifics a reader can act on.
- **Keep each line to its own question.** If two lines say the same thing, the box gets harder to read, not easier.
- **Keep the box short.** History, file lists, implementation notes and dated decisions go in the sections below. `check` warns when the box passes 140 words.

## Progress — what is left

After the Overview, every open note carries `## Progress`: a flat list of `- [ ]` and `- [x]` steps, one line each, **no nesting**. Its one job is to answer "what is left on this item?" without reading prose.

- **Steps are the work, not the title restated.** Each line names something that can actually be finished and ticked off.
- **Every step opens with a stable ID** — `- [ ] S1 <step>`, numbered from `S1` in the order the steps are first written, so a message, commit or another note can point at one step (`t943 S3`) without quoting it. Never renumber: a step added later takes the next unused number wherever it sits in the list, and a removed step retires its number. `add --step` writes the IDs; add them to an older note when next editing it.
- **A ticked step carries its outcome** — `- [x] S2 <step> — <what it produced>`, usually a commit or a linked file. Completion evidence belongs on the step, not in a dated log at the bottom of the note.
- **Flat and short.** About seven steps is the ceiling. Past that the item is usually two items, or its detail belongs in a `doc:` draft. A findings tracker is the exception: when every step opens with its finding ID (`F1`, `F2`, …) in place of a step ID, list one finding per line, ticked with its commit or with `dropped:` and a reason; `check` does not apply the ceiling to it. `S` is reserved for ordinary steps, which keep the ceiling. Keep each finding's detail and evidence in the linked review document.
- **A blocked item says what releases it and when to revisit**, in one italic line directly under the heading. Include the responsible person or event and a follow-up date or a review trigger you actually use. For example: `*Blocked — Awaiting owner approval to land; follow up at the next planning review.*` `status <id> blocked --reason …` writes the state and this line together; leaving `blocked` clears the line. The date or trigger is a human reminder, not a scheduled notification. The CLI requires a reason but does not judge its completeness.

### Restart cues

An active item carries one plain `Next:` line in `## Progress` (a backlog item too, once work has started or a decision is awaited), preferably before the checklist and after any blocked-reason line. Name a small action you can start without planning the whole job again: a verb, the file or object to work on, and the immediate result. Keep the checklist for the broader work and its evidence.

```markdown
Next: Open the failing fixture and identify which input first breaks the parser.
Stop when: One minimal failing input is isolated.
Resume context: Preserve the public API; the encoding cause is still untested.
```

`Stop when:` and `Resume context:` are optional. Use them when the next action needs a stopping boundary or a constraint that would be costly to rediscover. Keep each cue on one physical line. Labels are case-sensitive plain text; place them before any subheading. `next` reads these labels only from Progress, ignoring fenced examples, and includes `next_action`, `stop_when`, and `resume_context` in JSON (empty strings when absent). Missing `Next:` prompts the reader to choose an action; it never silently substitutes a checklist step. `check` warns for active items without a next action, without failing or changing their state.

Update the cues when stopping, handing off, or materially changing direction; replace stale advice rather than appending a session history. Completing the named action means choosing the next cue, not necessarily closing the task. Newly captured or deferred items need no cues, and none is scaffolded. Before relying on an old cue, reconcile it with current evidence.

## Standard sections after Progress

Four optional sections, in this order, cover what notes otherwise invent ad hoc headings for. None is scaffolded; add one when the item earns it.

| Section | Holds |
|---|---|
| `## Work location` | For implementation work: the current logical checkout or session and branch, then the prior location and landed commit |
| `## Scope and acceptance` | In and out of scope, one `Done when:` line, dated owner decisions |
| `## Evidence` | Verified results: commits, test and audit outcomes, links to task-folder files |
| `## References` | The task's document guide: every supporting document, then related tasks, outside documents and issues |

### References

Add this section with the first supporting document or related task, and update it in the same change that creates, renames, replaces or removes a document. Update it before handing off or closing too, so no retained document in the task folder is missing from it.

- List the main document first (the one `doc:` names), then the other documents in the task folder, then related tasks and outside sources.
- Give each entry a descriptive link and say what the reader finds there: `- [Survey and draft checks](survey.md) — the three proposed checks and the mistakes behind them`.
- Group a long list under short bold labels. A set of similar files may share one line.
- Mark a superseded document and name its replacement, or remove the entry when the file is gone.
- Link tracked files only, never `.tmp/` scratch. Leave results in `## Evidence`; a document cited there still gets its entry here.

`check` warns (`unlisted-document`) when an open task's folder holds a file this section does not link, and `done` repeats the warning at closure. A link to a subfolder lists everything in it. Hidden files and idea-only notes are not checked.

Older notes may use the heading `## Refs`. It remains valid; rename it when next editing an open note, and leave closed notes as they are.

Write a work location as `Current: primary checkout, main. Implementation: session-2, fix/t010, landed at e23ea4a7.` Resolve physical paths with `git worktree list` at runtime.

Put a substantial assessment, partial-work handoff, measured evidence or alternatives in an existing maintained home when one exists. Otherwise put it in a file in the task folder, point `doc:` at the main Markdown document, leave a concise result and link on the step or in `## Evidence`, and list the file under `## References`. Promote durable findings to their owner before closing. Cite only tracked files, never `.tmp/` scratch.

A body over about 300 words, not counting frontmatter and the standard sections, or an Overview over about 140 words, earns a review of this split, not an automatic cut: evidence can be load-bearing.

Resolve `check`'s structural errors before treating the board as ready. Its length and checklist warnings prompt an editorial review; the command cannot judge plain language, factual accuracy, or evidence value.

## Frontmatter

The frontmatter is the table row. The scaffold writes fields in this order; omit optional fields when blank.

| Field | Meaning |
|---|---|
| `title` | headline, ≤ ~12 words |
| `type` | always `todo-item` |
| `sequence` | CLI-allocated integer on persistent records; never recycle or edit |
| `status` | `backlog` · `active` · `blocked` · `closed`; an older note's `someday` reads as `backlog` |
| `branch` | optional portable Git ref carrying unfinished work, never a worktree path |
| `area` | one value from [Areas](#areas) |
| `waiting_on` / `waiting_for` | whose move is next, and what is needed from them ([Waiting on](#waiting-on)); optional on an idea |
| `autonomous` | optional `true`: safe for an agent to start and finish alone ([Autonomous](#autonomous)) |
| `origin` | optional bundle the item fell out of |
| `queue` | deliberate priority rank, lowest first; blank means unranked and excluded from `next` |
| `doc` | optional main Markdown backing file in the task folder |
| `created` / `updated` | bare `YYYY-MM-DD` dates; any mutation rewrites `updated` |
| `outcome` / `closed_at` / `result` / `last_event` | CLI-owned closure fields, appended at closure |

Dates and empty values are written bare (`queue:`), never quoted or as `null`, so Obsidian's property editor has nothing to normalize. Effort and risk live in the Overview; the `effort:` and `progress:` fields are retired, and the CLI ignores them on existing notes.

## Waiting on

Two fields answer "is this waiting on me?" for an owner who reads only the board.

| `waiting_on` | Shown as | Use when the next move is |
| --- | --- | --- |
| `owner` | You | A decision, approval, input or manual check by the owner |
| `agent` | Agent | Work an agent can do now, without the owner |
| `others` | Others | Someone outside the project's control, such as an upstream maintainer or a reviewer |
| `time` | Time | A date, or enough normal use, to come |

`waiting_for` completes the sentence in at most 60 characters. Name the thing itself, in words the owner understands without opening the note: `approve the project, a new baseline and three checks`, not `input on S3`. For `time`, give the date or what must accumulate. It is required except for `agent`, where it is optional. Quote it when it contains a colon followed by a space.

Notes store `owner`, not "you", because an agent reading "you" would take it as itself. Record only the next move: if an agent can prepare something first, it is `agent` until the preparation is done. Update both fields in the same change that passes the move on, including when blocking or unblocking; `blocked` work never waits on `agent`. Closing clears them, so a reopened task needs a new answer.

`check` warns on an open task without a complete answer and leaves ideas alone.

These fields replace `execution` (`autonomous`, `needs-input`, `owner-design`), retired on 2026-12-16. `check` warns when an open note still has it. Choose the new value from the note's current next step, not from the old label. Closed notes keep theirs, and the CLI ignores it.

## Autonomous

`waiting_on: agent` covers only the next step. Add `autonomous: true` when an agent can also start the task and finish it, closure included, with the owner away. Every remaining step must meet all of these:

- **No owner input:** no decision, approval, manual check, credential, or acceptance of gaps, and no wait on others or on time.
- **Low risk:** the Overview's **Risk** line says Low, and the work is recoverable through Git or the board, within this repository. Not destructive, not published or sent anywhere, no paid service or long compute, and no change to dependencies, hooks, permissions, a public interface, scientific conclusions or migrated data.
- **Clear finish:** a settled outcome and a check the agent can run itself to show it is met.

When in doubt, leave it out. The mark describes safety, and grants no authority beyond the repository's instructions. Judge it when planning the task and again whenever its steps change; an agent that meets an unmet condition removes the mark and sets `waiting_on`. Closing clears it.

Rank every marked task in `queue:`; that order is what an agent follows when told to continue. Whoever sets the mark proposes the rank: first work that fixes wrong results or unblocks another task, then lower effort, then the older task. A rank the owner set stands. Ranks are shared with the rest of the board, so `next` without the filter can suggest the same task. When the mark is removed, clear the rank unless the owner chose it.

`todo next --autonomous` gives the first one. `todo list --autonomous` shows marked tasks that are planned, Low risk, waiting on an agent and not blocked. `check` warns (`invalid-autonomous`) when the mark contradicts the note, and (`unranked-autonomous`) when it has no rank.

## Areas

Every board, in every repository, draws `area:` from one closed list, so the same tag means the same kind of work everywhere. Give each open note exactly one area: the part of the project the work concerns, not the folder it touches and not whether it is a fix, feature or cleanup (a broken map is `figures`). When two fit, choose the one a reader would filter by to find it. A project may leave an area unused, but it does not add its own; propose a new area here instead. `check` warns (`unknown-area`) when an open note's area is missing or outside the list; closed notes keep the area they closed with.

| Area | Use for |
|---|---|
| `science` | Methods, assumptions and scientific validity of results |
| `data` | Datasets, catalogs, forcing and other inputs, and their provenance |
| `pipeline` | Workflow stages, processing steps and run outputs of a project's model chain |
| `figures` | Plots, maps and publication figures |
| `code` | Code structure, refactoring, naming, interfaces, performance, reproducibility and tests |
| `docs` | READMEs, documentation sites, vignettes, notebooks and contributor guidance |
| `knowledge` | Knowledge-system tooling and content: capture, sources, Zotero, wiki and vault |
| `agents` | Agent skills and roles, and their wiring and governance: manifests, activation, instructions, hooks and multi-stage agent workflows |
| `tooling` | Developer tooling and delivery: Git lanes and sessions, the TODO board, Herdr, shell and environments, machine setup, packaging, versioning, CI and publication |
