# Review checklist

What to check before calling a dashboard done, and the anti-patterns to call out when reviewing someone else's. Read at closeout, or when auditing an existing page.

## Checks

- Every CSS rule is scoped under the page's `cssclasses` value.
- Sortable tables show search, row count, sort state, and usable keyboard/click behavior.
- Shared chip filters clean up detached listeners and AND with table search.
- Stat cards, chips, and crowded table cells wrap at narrow widths.
- **Symbol legend audit:** every glyph appearing in any cell of any table has an entry in the abstract callout legend, and every legend entry is actually used. Check the two states an author writes last and documents never: the `—` standing for "empty / not applicable here", and the `?` standing for stale or absent manifest data. Give `?` a `title=` naming the rebuild command, so a reader can fix it from the cell. Where a cell carries one marker per scope, confirm no two markers are identical — a marker derived from the label's first letter collides on pairs like `Claude`/`Codex`.
- **Positive-state audit:** the dashboard never renders a generic 🟢/✓ for "artifact exists" — the artifact's name is a link instead.
- For HTML cell contents (CSS-styled spans), a hidden text token matches the chip filter's `data-chip-value` so the exact-match still hits.
- Click each chip and confirm every subscribed table updates; if one doesn't react, check that its `chipColumn` / `rowChipValues` produce the same plain-text value as the chip's `data-chip-value`.
- No `dataviewjs` block does a whole-vault `dv.pages("")` scan or a per-file `adapter.read` loop on the render path; such derivation belongs in a precomputed JSON manifest, with the block showing a refresh hint when the manifest is absent (`manifest-rendering.md`).
- Columns displaying formatted numbers, sizes, or dates pass `sortValues`; `---:`/`:---:` alignment survives to the body cells; a narrow-width breakpoint hides low-priority columns rather than overflowing.
- A manifest-backed page has been re-rendered from a fresh build, and the rendered data reflects the source that changed.
- Report skipped Dataview/rendering checks and residual risk. `.base` rendering and Dataview output are not verifiable headless — confirm in Obsidian.

## Anti-patterns (call these out during review)

- **`dv.table([...], [...])` with one column blank** to fake side-by-side stat blocks → use stat cards.
- **`<br>`-joined parallel columns** for many-to-many → use chips.
- **Comma-joined link lists** crowding a column wide → wrap in `.dashboard-chip-list`.
- **Two severity signals on one row** (icon + dot column, or icon + row stripe) → keep the icon, drop the rest.
- **`> [!note] About this list` above every table** → merge into one collapsed `> [!note]- Reading guide` at the bottom of the page.
- **Long sentence in a callout title line** → split: short title, then `>`, then body.
- **Implementation jargon in user-facing prose** ("computed by `brain skills score` with weighted dimensions 25/30/20/25") → describe what the column means and when to act.
- **Multiple "gaps" sections** (separate "Wiring anomalies" + "Drift" + "Short descriptions") → one Problems table.
- **Coloured pills in every column** → one or two per table at most.
- **Unscoped CSS** (`.callout { ... }` without `.dashboard ` prefix) → leaks to other notes.
- **Document-level event listener with no `container.isConnected` guard** → leaks across Dataview re-renders.
- **Whole-vault `dv.pages("")` scan or per-file `adapter.read` loop on the render path** (often repeated across sibling blocks, re-run on every open and every vault change) → precompute to a JSON manifest and render from it (`manifest-rendering.md`).
- **Inventing new callout types per page** → stick with abstract / note / info / warning / success.
- **Using `file.tags` or `file.etags` for a controlled-vocabulary inventory** → read tags from `file.frontmatter.tags` instead. The all-tags APIs include inline body `#tag` mentions, which surface false positives like hex color codes (`#0072B2`) from palette docs and accidental `#word` matches inside code spans and prose. The canonical taxonomy is the frontmatter `tags:` field; inline tags are documentation, not metadata. (`file.frontmattertags` also exists but only in some Dataview versions; `file.frontmatter.tags` is the stable cross-version accessor. Normalise with a small helper since the raw value may be a string, an array of strings, or absent.) The same principle applies to any other dual-source field — prefer `file.frontmatter.X` over a derived all-sources collector when displaying a controlled vocabulary.
- **Building an entry conditionally on its data being non-empty** (`if (x.length) entries.push(...)`) → the entry disappears exactly when the reader most needs to know it went empty, and its own "none" message becomes dead code. Push it unconditionally and let the empty branch render.
