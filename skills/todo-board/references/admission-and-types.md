# Admission, item types, and bundling

The three routing decisions taken *before* a note is written: does this earn an item, which type is it, and is it its own item or a step inside one. Read when something new arrives at the board.

## Admission gate — track work that needs durable management

Add an item when work is expected to span multiple sessions, is substantial enough that its scope, progress, or decisions need tracking, or needs durable visibility or coordination beyond the current session. A small, self-contained edit that the diff and Git history fully explain creates no board item. This gate keeps a note-per-item board lean without hiding consequential work.

**Failing the gate does not mean untracked.** Route it: durable knowledge nobody intends to act on becomes a `watch-item`; only genuinely ephemeral detail becomes nothing.

A project with no such route grows a second backlog file beside the board and then hand-syncs the two — observed in the wild as a 2,000-line followups file with its own parallel ID scheme, cited from code, drifting against a TODO table that still listed a fixed item as `backlog`.

## The two types

`type:` in frontmatter says what a note is for.

- **`todo-item`** (default) — work intended to be done. Overview carries **What / Why / Effort**; `## Progress` required; participates in `queue`, `next`, and `backlog`/`active`/`blocked`.
- **`watch-item`** — something true about the system that needs durable visibility but no action: a knowingly-accepted trade-off, a parked ruling, an upstream defect a local workaround already covers. Overview carries **What / Why / Trigger**; no `## Progress`, no `queue`, no `status`, and `next` never returns one.

**Trigger replaces Effort, and it is what keeps the type honest.** It names the observable condition that would turn this into work — "hydromt ships a fixed `to_yml`", "a Linux runner exists", "the owner rules on X". If no such condition can be written, it is not a watch-item: it is either work (make it a `todo-item`) or nothing (delete it — the diff and Git history carry it).

**Mark a recorded cause as measured or inferred, and say which by what you ran.**
A watch-item usually records why the thing it watches behaves as it does, and
that explanation is often the best available guess rather than a finding. Write
which it is: *"measured: <command>, <result>"* or *"inferred from <observations>;
not measured."* An unmarked cause reads as established on every later visit.

**On revisiting an inferred cause, re-derive it rather than re-confirming the
symptom.** Reproducing the symptom tests only that the item is still live; it
leaves the explanation untested however many times it succeeds, and each pass
makes the guess read as better established. Vary one input at a time against the
stated mechanism instead. When a re-derivation contradicts the recorded cause,
correct the note before acting on it — the closure row should say the original
diagnosis was wrong, because the next reader's first question is why it took so
long.

A watch-item ends two ways: its trigger fires and it is **converted** to a `todo-item` under the same ID; or it stops being true and `done --outcome superseded` files it in `LOG.md`.

The two share one ID space and one directory deliberately — a second store is the thing this type exists to prevent (see the admission gate).

**Watch-items have their own, slower cadence:** their triggers are re-checked at a milestone close or periodic review — `todoboard list --type watch-item` — not per session. Without a named review point they accumulate unread, which is this type's main failure mode; a watch-item nobody has re-read in a year is evidence the trigger was unwritable, not that the review is overdue.

## Origin — which bundle the item fell out of

An optional `origin:` field naming the milestone, phase, release or campaign the item was surfaced by (`R10`, `2026-Q3`, `onboarding`). Free text in the project's own vocabulary: the board neither validates nor infers it. Both types carry it — a watch-item's trigger is re-read against the same backlog.

It answers a question `area` cannot. **Area is where the work lives; origin is what it is left over from**, and the second is what makes a stale backlog legible: eight items still tagged with a milestone sealed months ago is a visible fact, where the same eight spread across areas is not. Prioritisation reads them together — clear the tail of one bundle, or take the next thing in one subsystem.

**A blank origin means "no owning bundle", never "not filled in yet."** Fill it only where the origin is *recorded* — the item's source ID, the section it was migrated from, the milestone that opened it. Work that arose on its own, or whose lineage would have to be inferred from prose, leaves the field empty and puts the derivation in the body. A column used for prioritisation must not carry guesses.

Both surfaces are **opt-in**: the field is omitted from a scaffolded note when blank, and the rendered `Origin` column appears only in a table where some item declares one — so a board that does not use it renders exactly the bytes it did before the field existed.

## Bundling — several small pieces as one item

The board already has the container: a bundle is an ordinary `todo-item` whose `## Progress` steps *are* the pieces. One note, one row, one rank. No bundle type, no parent field, no grouping key — the ceremony a small piece has not earned is a note of its own, and a checklist line is what it earns instead.

Bundle when **all three** hold:

- **One decision.** The pieces are done, deferred or dropped together. If you can picture doing the third now and the seventh next quarter, they are separate items.
- **One landing.** One branch, one commit. `branch:` and `status:` are per-item, so a piece that needs its own blocked state, or its own branch, cannot hide inside a checklist without disappearing from every surface that reads those fields.
- **One area and one origin.** A bundle spanning either cannot carry a truthful cell, and the remedy is the field's own rule: single-valued, or blank.

**Thematic similarity is not a bundle.** "All the naming ones" fails the one-decision test and becomes an immortal misc bucket — the failure mode this rule exists to prevent, and the reason a bundle's title names an outcome ("Fix the three stale docstring paths in the loader") rather than a container ("Small loader cleanups"). The `## Progress` step cap already bounds the size.

**A bundle closes only when every step is ticked.** A piece that survives splits out into its own item under its own ID; the bundle does not stay open waiting for it. Without that rule the bucket never closes, which is the ceremony the bundle was reaching past in the first place.
