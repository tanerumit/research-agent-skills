# Admission, recorded causes, and bundling

Route a new arrival through capture, admission, recorded causes, and bundling.

## Quick capture — remember it without switching tasks

Use the person's existing inbox or capture note across projects. If no destination is established, choose one easy-to-open note or app with the owner. Project-specific inboxes are an explicit preference, not a default installation step for every board. The capture surface belongs to its host; this portable skill does not require a particular application or add another board file.

Capture one sentence and, when useful, a source link or project hint. Do not require a task ID, Overview, effort estimate, priority, branch switch, or commit. During focused work, record the thought and return to the foreground task; capture alone does not authorize investigation or implementation. Keep real deadlines visible in the person's existing calendar or reminder system instead of burying them in an inbox.

At a brief daily planning check, process each arrival:

- Discard it when it no longer matters.
- Handle a genuinely small action during the review when time permits, without a board item. The interruption itself is not the time to invoke this shortcut.
- Route reference material to its established notes or knowledge home.
- Admit work worth retaining to the owning project's board using the gate below. Search for an existing item first; add context there instead of creating a duplicate.

An admitted item gets its ordinary note and explicit state. Leave it unranked unless it is deliberately selected for the queue. Keep the capture until the destination exists and its content is confirmed; then remove it from the unprocessed list or replace it with a processed marker and a pointer. Do not maintain progress or priority in both places. If board creation is temporarily unavailable, retain the capture with that routing obstacle rather than losing it or bypassing the board's Git rules.

The inbox holds undecided arrivals. Deferred work already accepted as worth keeping belongs on the board. After a missed review, process the oldest arrivals first and resume current work without requiring a complete inbox cleanup.

## Admission gate — track work that needs durable management

Add an item when non-trivial work is expected to span multiple sessions, is substantial enough that its scope, progress, or decisions need tracking, or needs durable visibility or coordination beyond the current session. Multiple steps alone do not require an item. A quick bug fix, visual change, or simple text edit that the diff and Git history fully explain creates no board item. This gate keeps a note-per-item board lean without hiding consequential work.

**Deferred work stays on the board.** Capture an idea in the backlog with its title and one **Problem** sentence, and plan it only when it is about to become work. Work set aside stays in the backlog without a queue rank.

A project with no such route grows a second backlog file beside the board and then hand-syncs the two — observed in the wild as a 2,000-line followups file with its own parallel ID scheme, cited from code, drifting against a TODO table that still listed a fixed item as `backlog`.

## Recorded causes

Every note is a `todo-item` (`type: todo-item`); the board has no other type.

**Mark a recorded cause as measured or inferred, and say which by what you ran.** An item often records why the thing it describes behaves as it does, and that explanation is often the best available guess rather than a finding. Write which it is: *"measured: <command>, <result>"* or *"inferred from <observations>; not measured."* An unmarked cause reads as established on every later visit.

**On revisiting an inferred cause, re-derive it rather than re-confirming the symptom.** Reproducing the symptom tests only that the item is still live; it leaves the explanation untested however many times it succeeds, and each pass makes the guess read as better established. Vary one input at a time against the stated mechanism instead. When a re-derivation contradicts the recorded cause, correct the note before acting on it — the closure row should say the original diagnosis was wrong, because the next reader's first question is why it took so long.

An item that stops being true closes with `done --outcome superseded --result "..."`; the note and evidence are retained.

## Origin — which bundle the item fell out of

An optional `origin:` field naming the milestone, phase, release or campaign the item was surfaced by (`R10`, `2026-Q3`, `onboarding`). Free text in the project's own vocabulary: the board neither validates nor infers it.

It answers a question `area` cannot. **Area is where the work lives; origin is what it is left over from**, and the second is what makes a stale backlog legible: eight items still tagged with a milestone sealed months ago is a visible fact, where the same eight spread across areas is not. Prioritisation reads them together — clear the tail of one bundle, or take the next thing in one subsystem.

**A blank origin means "no owning bundle", never "not filled in yet."** Fill it only where the origin is *recorded* — the item's source ID, the section it was migrated from, the milestone that opened it. Work that arose on its own, or whose lineage would have to be inferred from prose, leaves the field empty and puts the derivation in the body. A column used for prioritisation must not carry guesses.

The field is omitted from a scaffolded note when blank. Origin stays in note metadata and JSON; use `list --origin <value>` to filter it. The standard five-column board does not display an Origin column, even when items declare one.

## Bundling — several small pieces as one item

The board already has the container: a bundle is an ordinary `todo-item` whose `## Progress` steps *are* the pieces. One note, one row, one rank. No bundle type, no parent field, no grouping key — the ceremony a small piece has not earned is a note of its own, and a checklist line is what it earns instead.

Bundle when **all three** hold:

- **One decision.** The pieces are done, deferred or dropped together. If you can picture doing the third now and the seventh next quarter, they are separate items.
- **One delivery outcome.** The pieces share a completion decision and can use one task state and branch link. Several implementation commits are fine. A piece needing independent delivery, a separate branch, or its own blocked state needs its own item so that work remains visible.
- **One area and one origin.** A bundle spanning either cannot carry a truthful cell, and the remedy is the field's own rule: single-valued, or blank.

**Thematic similarity is not a bundle.** "All the naming ones" fails the one-decision test and becomes an immortal misc bucket — the failure mode this rule exists to prevent, and the reason a bundle's title names an outcome ("Fix the three stale docstring paths in the loader") rather than a container ("Small loader cleanups"). The `## Progress` step cap already bounds the size.

**Resolve every piece before closing the bundle.** Verify completed work; record dropped pieces explicitly. Move retained unfinished work into its own item and link that destination before closing. Never tick unfinished work merely to close the bundle. Use the ordinary closure procedure once its outcome is settled.
