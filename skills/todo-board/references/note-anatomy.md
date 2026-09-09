# Note anatomy

The two specified sections every task-note body opens with, and what goes after them. Read when writing or reviewing a note body — scaffolding an item, filling in an Overview, or maintaining a checklist.

## Overview callout — written for a cold reader

Every body opens with a `> [!note] Overview` carrying **What** / **Why** / **Effort** (a watch-item carries **Trigger** in place of Effort). Its one job is to re-orient someone who has forgotten the context entirely. Four rules:

- **Gloss every name on first use.** No bare decision-record number, task ID, spec title, or tool name standing in for an idea. Bare identifiers belong in the body's refs, not the summary.
- **What = the change only.** One or two sentences in observable terms — not the mechanism (that's the body) and not the payoff (that's Why). Overlap between the three lines is what makes a callout hard to read.
- **Why = what it costs to leave this undone.** Never the item's lineage — "step 7 of X", "deferred per Y", "predecessor Z shipped the rest" is body material, not a reason.
- **Effort = the shape of the work plus its main unknown.** Never a one-word restatement of the `effort:` field, which the reader already has. `— large` carries nothing; `— Large, but mostly editing rather than building; the open question is how much of the old decision record must be rewritten` does.

Plain language means no unglossed jargon, **not** fewer facts: keep version pins, counts, and specifics that a cold reader can act on.

## Progress checklist — the body's second specified section

After the Overview, every `todo-item` body carries a `## Progress` section: a flat list of `- [ ]` and `- [x]` steps, one line each, **no nesting**. Its one job is to answer "what is left on this item?" without reading the item's prose. Five rules:

- **Steps are the work, not the title restated.** Each line names something that can actually be finished and ticked off.
- **A ticked step carries its outcome** — `- [x] <step> — <what it produced>`. Completion evidence belongs on the step, not in a "Done <date>" log accumulating at the bottom of the note.
- **Flat and short.** About seven steps is the ceiling. Past that the item is usually two items, or its detail belongs in a `doc:` draft.
- **A blocked item says why**, as one italic line directly under the heading: `*Blocked — <what must clear first>.*` `status: blocked` records that an item cannot advance but never what would release it.
- **Ticking every box changes nothing on its own.** The checklist is evidence for a human, not a state source: it never flips `status:` and never closes the item. Closure stays an explicit `done` call.

## After the checklist

Everything after `## Progress` is free-form working draft, and `## Refs` is the convention for pointers. Neither is scaffolded — an empty heading on a small item is noise.

When that material grows its own argument structure (findings, alternatives, recommendations), it has become a design document: move it to `dev/drafts/` and point the note's `doc:` field at it.

## Note frontmatter shape

`dev/tasks/t<YYMMDDHHMM>[letter]-<slug>.md`. The frontmatter *is* the table row:

| Field | Meaning |
|---|---|
| `title` | headline, ≤ ~12 words |
| `type` | `todo-item` (default) or `watch-item` |
| `status` | `backlog` · `active` · `blocked` — `todo-item` only |
| `effort` | `1` small / `2` large — `todo-item` only |
| `area` | where the work lives |
| `origin` | which bundle it fell out of; omitted when blank |
| `queue` | rank, lowest first; blank sorts last — `todo-item` only |
| `branch` | portable Git ref carrying unfinished work, never a worktree path — `todo-item` only |
| `doc` | long-form backing draft under `dev/drafts/` |
| `created` / `updated` | dates; `updated` is rewritten by any mutation |

Completeness is deliberately absent: a hand-maintained `progress:` number said less than the checklist, was read by no view or command, and is retired.
