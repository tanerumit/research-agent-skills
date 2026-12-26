# Views

Read when configuring, changing or debugging how the board is presented. This skill is the one source of the board's look: `render` writes the generated TODO.md, and every terminal view prints `list` output. A wrapper that clips, wraps, sorts or labels rows itself is a duplicate to delete, not a variant to maintain.

## Selection and ordering

`list` defaults to Work (backlog/active/blocked). `--view closed` and `--view all` select the same canonical records. `--status` alone selects from All; an explicit incompatible view/status combination is refused. Supporting documents are never rows. Work sorts by queue, then by who it waits on, then created date and numeric sequence descending; unranked items follow ranked ones, and ideas come last. Within each of these groups, tasks waiting on the owner come first. Other views sort by updated date, or closed_at for Closed, then created date and numeric sequence. Pre-adoption timestamp IDs are a final deterministic tie-break, never a substitute for dates. Viewing never changes notes.

Work shows `#`, ID, Item, Area and Status. Closed shows Closed, ID, Item, Outcome and Area. All shows Status, ID, Item, Outcome and Area. CLI JSON uses the same selection and ordering, without presentation formatting. The main checkout owns every view; worktrees link only the task directory.

`list --waiting-on <who>` filters by [whose move is next](note-anatomy.md#waiting-on). JSON includes `waiting_on`, `waiting_for` and the ready-made `waiting_label` (empty when unset); consumers show the label as it is. `list --autonomous` and the JSON `autonomous` flag select [work an agent can finish alone](note-anatomy.md#autonomous); the flag is true only when the note's mark holds now. JSON `effort` and `risk` carry the lowercase levels from the Overview, or null. Generated TODO.md adds a Waiting on column when a displayed task has one, and the terminal Work list prints it under the title, yellow for the owner.

Progress counts come from flat checkboxes in `## Progress`, excluding fenced examples and other sections, and appear in the Status cell as `backlog (2/5)`. An idea without a Progress checklist shows `backlog (idea)`. Ticked steps change only this count, never the state. CLI `list` and `next` JSON include `progress: {done, total}`, `status_label` and `status`, plus the note's `updated` date as ISO text. Live panels consume this JSON so direct note edits do not leave a stale view. The optional Obsidian Bases view reads frontmatter only, so it does not mark ideas.

## Generated TODO.md

The file's existence is the opt-in: `render` creates it, and later mutations refresh it only while it exists. It shows the Work view; closed items stay out. It is written in place and is repairable by rendering. `check` warns (`stale-view`) when an existing file differs from what the notes would render, as after a direct note edit; run `render`.

- **Item shows the title only**, clipped at 140 characters; Area is clipped to two words. The rest stays in the linked note. Keep titles short and plain: `check` warns past 80 characters (`long-title`), and about 50 fits one board-card line.
- **The ID cell is a reference-style Markdown link** (`[t943][]`, with `[t943]: tasks/t943/...` definitions below the table), relative to the table's own directory. Never a `[[wikilink]]`: the table is read in Obsidian, in a terminal, on GitHub and in an editor preview, and only the plain form works in all four. It links both flat pre-adoption notes and nested canonical notes.
- **Columns are padded to a common width.** Obsidian's Markdown formatter pads tables on sight, so a compact table would be rewritten the moment the vault touches it, leaving a generated file permanently dirty. Do not compact it.
- **Bytes are stable.** The file uses LF on every platform and repeated `render` is byte-identical, so a Windows render creates no line-ending churn.
- **The page declares `cssclasses: [todo-board]`**, which a scoped Obsidian snippet can use to make the table full width.

## Terminal list

`list` prints the view's columns under a `TODO · <repo>` heading. Status is green for active, yellow for blocked and dim otherwise. The scan columns have fixed widths and Item takes the remaining line, never wider than its longest title; on a narrow terminal Item shrinks first, then Area, Status and ID. Cells wrap at spaces and after hyphens. The exact widths live in `todoboard/table.py` and `todoboard/render.py`; change them there, not in a wrapper.

## Terminal board cards

Terminal board views, such as an app pane rendering the board, show each task as a card: the ID and area hashtag, the title as the main label, and a subtitle from the first Overview line (**Problem**). The subtitle keeps at most two whole sentences, up to 240 characters, so write the Problem line to stand alone. Cards leave out the risk level, which stays in the note. Whose move is next appears with the next action in the task-note view, not on the card. The renderer, its layout and its install instructions belong to the host's setup documentation, not this skill.

## Obsidian Bases

Provision Obsidian with `render --base` during setup (it writes main-only TODO.base and therefore needs setup access beyond the routine TODO.md grant). This uses Work/Closed/All filters, scoped to canonical task notes under dev/tasks. Match the CLI's date and numeric ordering and exclude supporting documents even if they contain copied frontmatter. The generator uses the documented [Bases syntax](https://obsidian.md/help/bases/syntax) and [formula functions](https://obsidian.md/help/bases/functions). Validate rendering in the consumer's Obsidian version before claiming application-level parity; parser and fixture checks alone do not prove it, and YAML-valid does not mean it renders.
