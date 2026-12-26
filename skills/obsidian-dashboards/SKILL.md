---
name: obsidian-dashboards
description: >
  Use when building or refactoring Obsidian dashboards, control panels, status
  notes, or index pages. Trigger when stat cards, chip filters, sortable tables,
  wiring sections, Problems tables, dashboard CSS, or Dataview views appear.
  Invoke when showing scannable derived state.
theme: knowledge
version: v0.11.0
---

# Obsidian Dashboards

## Scope

Dashboards are notes whose job is to **show derived state** — counts, lists, relationships, problems — about other notes. Dataview drives the data; this skill governs how it is laid out, styled, and made interactive: sortable tables, filter chips, stat cards, dashboard-scoped CSS, and compact reading guides.

## Non-Goals

- Use `obsidian-markdown` for wikilinks, callouts, frontmatter, embeds, and general Obsidian markdown syntax.
- `.base` files and Bases views are out of scope; no bound skill covers them.
- Use `obsidian-cli` for vault automation, plugin reloads, screenshots, and command execution.
- Use this only where derived state is being presented — not for normal article layout or prose editing.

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

- Follow the template shape: abstract callout (when it would hold only freshness, put that beside the title instead), optional stat cards, optional shared filters, sortable tables, wiring section, a single Problems table, and one collapsed Reading guide.
- Split a mega-dashboard by concern — one index plus several sub-dashboards beats one note doing everything — and keep section names identical across siblings.
- Omit descriptions under table headings unless the table would be misread; explain sorting and clicking in the Reading guide.
- Keep every anomaly in one Problems table, and encode severity once, usually in the Issue icon.

**Cells and symbols**

- Explain every status glyph where the reader meets it: a word beside it or hover text, otherwise an entry in the abstract callout legend. Pin it to a semantic in `references/recipes-cells.md` § *Status palette* before introducing it. New semantics extend the palette; ad-hoc glyphs don't.
- Render the artifact's actual name as a link when showing that a backing artifact exists; reserve the failure glyph for genuine absence.
- Render a property that varies by configuration scope as one stacked pill per scope, with declared markers, and sort by state rank rather than badge text; one collapsed badge is wrong wherever scopes diverge: `references/recipes-scope-pills.md`.
- Keep external and internal links visually distinct. Link off-vault targets with an absolute `file:///` URI plus `class="external-link"`; relative `<a href>` in `innerHTML` cells won't open.
- Wrap every catalogue cell whose source field could be YAML-list-valued in a `stack()` helper, so a future multi-value frontmatter needs no dashboard edit.
- Prefer stat cards over tiny count tables, and chip lists over comma-joined or `<br>`-stacked relationship columns.

**Filters**

- Pick channel scope deliberately: share a channel name across dashboards when the categorical values mean the same thing (e.g. `theme`); keep it page-local when the values live in different namespaces.
- When cell content is HTML rather than a plain emoji, include a hidden text token matching the chip's `data-chip-value` so the filter's `plain()` exact-match still hits.
- When swapping a glyph or chip value between sessions, add a legacy-state normaliser at the top of the chip-strip block so the persisted filter state migrates instead of breaking the active-chip rendering.
- Remove a document-level listener when a redraw replaces its block or the note closes, never on `isConnected`: a page in a background tab leaves the document too. Pattern: `references/recipes-filters.md`.

**Tables**

- Render normal tables through the sortable Dataview view; reserve manual tables for rows needing custom classes.
- For asynchronous views that populate data for a caller, set a completion promise such as `input.result.ready` before the first asynchronous pause and await it after `dv.view(...)`; awaiting `dv.view(...)` alone does not establish readiness.
- Sort formatted columns by their underlying value: pass a parallel `sortValues` matrix so `"1.8 MB"` sorts above `"900 KB"` and `"9 Jul"` after `"10 Jun"`.
- Put a column's shared unit on a small second header line, not in cells.
- Preserve Markdown column alignment — `---:` / `:---:` render as `align="right"` / `align="center"`, so carry that onto body cells via `[align]` selectors (with `tabular-nums` for numeric columns) instead of blanket-`text-align: left`.
- At narrow widths, `display:none` low-priority columns instead of letting the table overflow; flex-wrap suits chips and cards, not columns.

**CSS and data**

- Scope every dashboard CSS rule under the page's `cssclasses` value.
- Edit a snippet at its canonical source when the vault's snippets are materialized from one, then materialize. An edit to the materialized copy is reverted by the next sync. In the brain the source is `config/obsidian/baseline/snippets/` and `brain obsidian sync --write` materializes it.
- Render dates as `20 Oct 2026` and freshness timestamps as `20 Oct 2026, 17:00` (24-hour time, no seconds), using one locale consistently across dashboards. Keep ISO values in manifests and sort by the original timestamp. Show `unknown` for missing or invalid dates. Convert offset-aware timestamps to the viewer's local time; preserve local wall time when no offset is supplied. Use the formatter example in `references/manifest-rendering.md`.
- Size the reading column against the note pane (`100%`), never the window (`100vw`), which sidebars inflate past the pane. Prefer `max-width` plus auto margins, no explicit `width`.
- For a full-width page, lift the cap in both view modes under the page's `cssclasses`: the reading sizer and Live Preview's `--file-line-width` on `.cm-content` / `.cm-embed-block`.
- Ship a documented opt-out wrapper class with every aggressive global table rule (shrink-to-fit first column, fixed layout), and state the escape hatch beside the rule.
- After editing a manifest-backed dashboard, rebuild its manifest and confirm the render moved; a stale build shows old state with no error. In the brain the build step is `brain refresh --dashboards`; `agent-system` owns refreshes for role and skill edits.
- When merging, deleting, or moving `dataviewjs` blocks, reconcile helper names first: duplicated helpers collide once blocks merge. Extract each edited block and `node --check` it before rendering; a redeclaration silently kills the block in reading mode.

## Quick start

1. Copy `references/css-template.css` → `.obsidian/snippets/dashboard.css`. Optionally rename the `dashboard` scope.
2. Copy `references/sortable-view.js` (brain-styled vaults: the `sortable/view.js` kept with the brain's own dashboard views, noting its commit) → `<dashboards-folder>/_views/sortable/view.js`.
3. Copy `references/dashboard-template.md` → the new dashboard note and fill in the sections.
4. Add `cssclasses: [dashboard]` to that note's frontmatter.
5. Open in reading mode and check: tables left-align with headings, callout icons render at consistent size, stat cards reflow at narrow widths, the sortable view shows search plus count, and a chip filter ANDs with search.

## Verification

Verify in reading mode — Dataview and `.base` output cannot be tested headless, so a YAML-valid page is not a rendering one. When the Obsidian CLI is available, render the edit in memory and screenshot it before claiming a layout result, including edits that have not reached the open vault: `references/live-preview.md`.

- Confirm every CSS rule is scoped under the page's `cssclasses` value.
- Audit the symbols: every glyph in a cell has a word beside it, hover text or a legend entry, and every legend entry is used.
- Audit positive-state cells: no bare 🟢 stands in for "artifact exists".
- With the same dashboard open in two panes, click a shared chip and confirm both strips show the same selection and every subscribed table reacts. Confirm that a missing relationship target appears in Wiring and Problems.
- Re-render a manifest-backed page from a fresh build and confirm the data moved.
- Report which checks were skipped and the residual risk that leaves.

Full closeout list and the anti-patterns to call out when reviewing someone else's page: `references/review-checklist.md`.

## Output

- State the dashboard path, CSS class, copied reference assets, Dataview views used, and which render/read-mode checks were actually performed.
- Separate dashboard layout issues from Obsidian syntax or CLI automation concerns.
- Hand off general Obsidian markdown issues to `obsidian-markdown` and vault automation to `obsidian-cli`.

## References

- When starting a dashboard note, copy the [dashboard template](references/dashboard-template.md).
- When installing the dashboard’s scoped styles, copy the [CSS template](references/css-template.css).
- When adding a sortable Dataview table, copy the [sortable view](references/sortable-view.js) for typed sorting, search, and composable chip filters.
- When building table cells, use the [cell recipes](references/recipes-cells.md) for links, multi-value fields, pills, and the status palette.
- When a property varies across configuration scopes, use the [per-scope pill recipe](references/recipes-scope-pills.md) for markers, state colours, and rank sorting.
- When adding chips or search, sharing a filter across tables, or migrating filter state, use the [filter recipes](references/recipes-filters.md).
- When designing Problems, aggregate, or responsive tables, or sorting by a value behind formatted text, use the [table recipes](references/recipes-tables.md).
- When adding stat cards, health summaries, magnitude bars, or a master-detail section, use the [section recipes](references/recipes-blocks.md).
- When moving heavy derivation into a build step, read [manifest rendering](references/manifest-rendering.md) for freshness and refresh hints.
- When closing out a dashboard change or auditing a page, use the [review checklist](references/review-checklist.md).
- When verifying Dataview or CSS in a running Obsidian session, follow [live preview](references/live-preview.md) to render, inspect, and restore the pane.
