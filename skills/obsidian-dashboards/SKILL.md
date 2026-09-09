---
name: obsidian-dashboards
description: >
  Use when building or refactoring Obsidian dashboards, control panels,
  status notes, or index pages. Trigger when stat cards, chip filters,
  sortable tables, wiring sections, Problems tables, dashboard CSS, or
  Dataview views are involved. Invoke for scannable derived note state.
theme: obsidian
version: v0.9.0
---

# Obsidian Dashboards

## Scope

Dashboards are notes whose job is to **show derived state** — counts, lists, relationships, problems — about other notes. Dataview drives the data; this skill governs how it is laid out, styled, and made interactive: sortable tables, filter chips, stat cards, dashboard-scoped CSS, and compact reading guides.

## Non-Goals

- Use `obsidian-markdown` for wikilinks, callouts, frontmatter, embeds, and general Obsidian markdown syntax.
- Use `obsidian-bases` for `.base` files and database-like views.
- Use `obsidian-cli` for vault automation, plugin reloads, screenshots, and command execution.
- Use this only where derived state is being presented — not for normal article layout or prose editing.
- Treat the role/skill boundary as delivery versus rules: vault roles own dashboard maintenance; this skill supplies design and implementation patterns.

## When to use this skill

- Creating a control panel, status note, or index page.
- Splitting a sprawling dashboard into focused sub-dashboards.
- Adding a section (list, wiring, filter, problems) to an existing dashboard.
- Refactoring a dashboard whose alignment, hierarchy, or interactivity drifted.

## Design Principles

The rules behind the patterns. Operating Rules, templates, and recipes operationalize them; if a recipe and a principle disagree, the principle wins.

1. **Symbols carry semantics, not decoration.** Every color, emoji, and swatch earns its meaning: red for missing/error, neutral gray for passive/external/not-applicable, blue or accent for owned/active, yellow for warning. One glyph = one meaning across the whole dashboard, and a new color needs a documented semantic before it appears in a cell.
2. **Honest signals; never paper over with vague positives.** When an artifact exists, link to it by its actual name; when it is missing, show the failure indicator. A generic green check hides convention violations and erodes trust. Absence of data is state, not a reason to omit an entry — a chip, row, or card whose data went empty still renders and says so.
3. **Compress redundancy ruthlessly.** Every column, label, and symbol earns its space. If column A is fully implied by column B, drop A; if two tables overlap on more than two columns, merge them. Prefer `-` over "orphan", `🟦` over "🟦 owned" inside cells, and a one-line legend over a multi-paragraph callout.
4. **Anchor on consistent structure across views.** The first two columns of every table on a dashboard are the same identifier pair; same chipColumn index, same eventChannel, same filter axes. Predictability lets the eye skim sibling tables — and sibling dashboards — without re-orienting.
5. **Progressive disclosure, three layers deep.** Abstract callout (one-line gist plus jump links) at the top, table data in the middle, collapsed Reading guide at the bottom. The reader picks the depth; the page never forces full explanation upfront.
6. **Filters compose globally and drive multiple tables.** Filters live in one section at the top, share state on a single `window.__<scope>Filters` object, dispatch `<scope>-filter:<channel>` events, and AND across channels. The reader filters once; every subscribed table updates. A vault picks one prefix and every page uses it — the recipes ship `__dashboardFilters` / `dashboard-filter:`; this brain's dashboards use `__brainFilters` / `brain-filter:`.
7. **Visual detail is part of the design contract.** Symmetric margins, swatches sized to their neighbouring emoji, hidden filter tokens so HTML cells still satisfy a plain-text comparison, state normalisation when a chip value changes between sessions. Misalignment and broken filter state are defects, not polish to defer.
8. **User-facing copy excludes implementation jargon.** Internal vocabulary belongs in `dataviewjs` comments for whoever reads the source. The Reading guide explains *what cells mean*, never how the data was computed.
9. **Heavy derivation belongs off the render path.** A `dataviewjs` block re-executes on every note open *and* every vault metadata change, so any work it does is paid again for every reader. Whole-vault scans, per-file read loops, and cross-file graph building belong in a build step that writes a small JSON manifest. Stay live only for cheap, single-folder counts where freshness outweighs the cost. Snapshot obligations and the pattern: `references/manifest-rendering.md`.

## Operating Rules

**Page shape**

- Follow the template shape: abstract callout, optional stat cards, optional shared filters, sortable tables, wiring section, a single Problems table, and one collapsed Reading guide.
- Split a mega-dashboard by concern — one index plus several sub-dashboards beats one note doing everything — and keep section names identical across siblings.
- Put a single-line subtitle under every `##` table heading saying what the table shows and what the default sort does. The Reading guide at the bottom carries the detail.
- Keep every anomaly in one Problems table, and encode severity once, usually in the Issue icon.

**Cells and symbols**

- Document every status glyph in the abstract callout legend, and pin it to a semantic in `references/recipes-cells.md` § *Status palette* before introducing it. New semantics extend the palette; ad-hoc glyphs don't.
- Render the artifact's actual name as a link when showing that a backing artifact exists; reserve the failure glyph for genuine absence.
- Render a property that varies by configuration scope as one pill per scope, stacked, and sort the column by state rank rather than badge text. Two config files routinely answer differently for the same row, so a collapsed single badge is wrong for one scope on every diverging row, and each scope's marker is declared rather than derived from its label: `references/recipes-scope-pills.md`.
- Keep external and internal links visually distinct, and link off-vault targets with an absolute `file:///` URI plus `class="external-link"` — Obsidian's delegated handler opens those even from an `innerHTML` cell, where a *relative* `<a href>` silently won't.
- Wrap every catalogue cell whose source field could be YAML-list-valued in a `stack()` helper, so a future multi-value frontmatter needs no dashboard edit.
- Prefer stat cards over tiny count tables, and chip lists over comma-joined or `<br>`-stacked relationship columns.

**Filters**

- Pick channel scope deliberately: share a channel name across dashboards when the categorical values mean the same thing (e.g. `theme`); keep it page-local when the values live in different namespaces.
- When cell content is HTML rather than a plain emoji, include a hidden text token matching the chip's `data-chip-value` so the filter's `plain()` exact-match still hits.
- When swapping a glyph or chip value between sessions, add a legacy-state normaliser at the top of the chip-strip block so the persisted filter state migrates instead of breaking the active-chip rendering.
- Guard every document-level listener with `container.isConnected` and remove it on detach, or it leaks across Dataview re-renders.

**Tables**

- Render normal tables through the sortable Dataview view; reserve manual tables for rows needing custom classes.
- Sort formatted columns by their underlying value: pass a parallel `sortValues` matrix so `"1.8 MB"` sorts above `"900 KB"` and `"9 Jul"` after `"10 Jun"`.
- Preserve Markdown column alignment — `---:` / `:---:` render as `align="right"` / `align="center"`, so carry that onto body cells via `[align]` selectors (with `tabular-nums` for numeric columns) instead of blanket-`text-align: left`.
- At a narrow-width breakpoint, `display:none` the low-priority columns and re-lay-out the grid rather than letting the table overflow. Flex-wrap handles chips and cards, not table columns.

**CSS and data**

- Scope every dashboard CSS rule under the page's `cssclasses` value.
- Ship a documented opt-out wrapper class with every aggressive global table rule (shrink-to-fit first column, fixed layout), and state the escape hatch beside the rule.
- Precompute expensive or vault-wide derived data into a JSON manifest and render from it (Principle 9).
- After editing a manifest-backed dashboard, rebuild its manifest and confirm the render moved — a manifest is a snapshot, so a correct block over a stale build shows the old state with no error anywhere. In the brain the build step is `brain refresh --dashboards`, and an edit to the underlying roles or skills needs its own refresh scope too; `brain-agent-system` owns that side of the contract.
- When merging, deleting, or moving a `dataviewjs` block, reconcile helper names first. Each block is its own scope, so duplicated `fmt`, `attr`, or per-runtime constants are normal until two blocks become one and collide — often with the same name carrying different fields. Extract each edited block to a scratch file and `node --check` it before rendering: a redeclaration surfaces as a silently dead block in reading mode, with no error anywhere on the page.

## Quick start

1. Copy `references/css-template.css` → `.obsidian/snippets/dashboard.css`. Find/replace `dashboard` with a narrower scope name if one is wanted.
2. Copy `references/sortable-view.js` → `<dashboards-folder>/_views/sortable/view.js`.
3. Copy `references/dashboard-template.md` → the new dashboard note and fill in the sections.
4. Add `cssclasses: [dashboard]` to that note's frontmatter.
5. Open in reading mode and check: tables left-align with headings, callout icons render at consistent size, stat cards reflow at narrow widths, the sortable view shows search plus count, and a chip filter ANDs with search.

## Verification

Verify in reading mode — Dataview and `.base` output cannot be tested headless, so a YAML-valid page is not a rendering one.

- Confirm every CSS rule is scoped under the page's `cssclasses` value.
- Audit the symbol legend: every glyph used in a cell has a legend entry, and every entry is used.
- Audit positive-state cells: no bare 🟢 stands in for "artifact exists".
- Click each chip and confirm every subscribed table reacts.
- Re-render a manifest-backed page from a fresh build and confirm the data moved.
- Report which checks were skipped and the residual risk that leaves.

Full closeout list and the anti-patterns to call out when reviewing someone else's page: `references/review-checklist.md`.

## Output

- State the dashboard path, CSS class, copied reference assets, Dataview views used, and which render/read-mode checks were actually performed.
- Separate dashboard layout issues from Obsidian syntax, Bases, or CLI automation concerns.
- Hand off general Obsidian markdown issues to `obsidian-markdown`, `.base` views to `obsidian-bases`, and vault automation to `obsidian-cli`.

## References

Assets to copy, then recipes to load by question.

- `references/dashboard-template.md` — fill-in page skeleton matching the shape above. Start here for a new dashboard.
- `references/css-template.css` — scoped snippet covering every pattern in this skill.
- `references/sortable-view.js` — `dv.view`-callable sortable, searchable, chip-filterable table. Supports `sortValues` (typed sort decoupled from display), `chipColumn` / `rowChipValues`, `eventChannel`, `extraFilters` (multi-channel AND), and `searchChannel`; debounced search and self-cleaning listeners built in.
- `references/recipes-cells.md` — what goes inside a cell: link builders, `stack()` for multi-value fields, value pills, the status palette and gray external swatch, honest-signal link cells.
- `references/recipes-scope-pills.md` — one property reported under several configuration scopes: the stacked pill, its markers, tint-as-state, and rank sorting.
- `references/recipes-filters.md` — chips and search: inline and shared chip strips, wrapping chip-list cells, the shared text-search input, legacy-state normalisation.
- `references/recipes-tables.md` — rows rather than cells: severity-tier sort, typed sort values, aggregate rows, the Problems table, responsive column-drop.
- `references/recipes-blocks.md` — whole sections: stat cards, health summaries, magnitude bars with a click-to-expand drawer, the master-detail selector strip.
- `references/manifest-rendering.md` — moving derivation into a build step, and the `generated_at` / refresh-hint obligations that come with a snapshot.
- `references/review-checklist.md` — closeout checks and review anti-patterns.
