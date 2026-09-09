# Views

The board's one per-project variable. A project picks a view by creating the file or not — an Obsidian `.base` renders live, otherwise the CLI regenerates a read-only `dev/TODO.md`. An Obsidian project that prefers the plain table is a supported configuration, not a downgrade. Read when adopting, changing, or debugging a view.

Both views show the same five columns: `ID` · `Item` · `Area` · `#` · `State`. Metadata such as branch, effort, created, updated, and doc stays in the task note. Per-item completeness is deliberately not a column — it lives in the note's `## Progress` checklist, which carries which steps remain rather than a number.

## Obsidian — a `.base` file

Filter `type == "todo-item"`, a `state` formula, and Active/Backlog/Blocked views keyed on `status`. It renders live; `dev/TODO.md` is not generated.

Add a **Watch** view beside Active/Backlog/Blocked, filtered `type == "watch-item"`, columns `ID` · `Item` · `Area`; the other three keep the `type == "todo-item"` filter so "what is next" stays uncontaminated.

Put that filter **on each view, not at the top level** — a top-level `type == "todo-item"` ANDs the Watch view into a permanently empty set, and the watch-items are then invisible with nothing on screen to say so.

A board that uses `origin` adds it after `Area` in each view.

**Trigger is deliberately absent from the Obsidian view.** It is an Overview *body* line (`board.trigger_of` parses it back out), and a `.base` reads frontmatter and file properties only — so the column the CLI's `## Watching` table prints cannot be built here at all. Open the note to read a trigger, or use `list --type watch-item`. Mirroring Trigger into frontmatter would buy the column at the cost of two copies of the load-bearing field drifting apart, so the CLI does not do it; a project that wants the column anyway owns that trade-off and the sync.

## Non-Obsidian — a generated `dev/TODO.md`

Read-only, same five visible columns, with the `ID` cell a relative Markdown link to the note (`[t2601010900](tasks/t2601010900-board-entry-point.md)`) so the table is a way *into* the board rather than a summary of it. An ordinary link, never a `[[wikilink]]`, because the table is read in Obsidian, in a terminal, on GitHub and in an editor preview, and only the plain form works in all four.

Columns are **padded to a common width**, which is not cosmetic: Obsidian's Markdown formatter pads tables on sight, so a compact table is rewritten the moment the vault touches it — leaving a generated file permanently dirty and refusing merges into an open vault. Emitting the form the formatter normalises *to* ends that at the source, the same fix `LOG.md` got in v0.8.1.

The file's own existence is the opt-in: create it with `render` to adopt this view, delete it to leave. A board without one is untouched by the re-render, so it diffs by zero bytes — the same non-adopter rule the watch-item and origin surfaces follow, and the reason there is no flag or config key to keep in sync.

**Re-rendering on mutation is not a convenience.** A generated file that a mutation skips reads as fact while disagreeing with its own source, and the ranks are what drift first, because closing one item silently rewrites the `queue` of every item below it.

Watch-items render as a second `## Watching` table below the open one (`ID` · `Item` · `Area` · `Trigger`), **omitted entirely when there are none** — a board that has not adopted the type produces the same bytes it did before the type existed.

`Origin` inserts after `Area` in either table, on the same opt-in rule and decided **per table**: a column of empty cells is noise, so the open and watch sets each ask only their own rows.

The generated Markdown bytes use LF on every platform, so a Windows render does not create repository-wide line-ending churn.
