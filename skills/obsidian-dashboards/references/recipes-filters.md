# Filter recipes

Chips and search: the interactive layer that narrows what the tables show. Read when adding a filter, sharing one across tables or dashboards, or migrating persisted filter state.

The reusable building blocks for an Obsidian dashboard. Each recipe is self-contained: drop into a ` ```dataviewjs ` block, point at your data, render.

All snippets assume:

- `cssclasses: [dashboard]` in the page frontmatter.
- `css-template.css` installed as a snippet and enabled.
- `sortable-view.js` saved at a known vault path (substitute `<sortable-path>` below with that path, e.g. `_views/sortable`).

The link/HTML cell builders every block reuses live in `recipes-cells.md` § *Common cell builders* — keep those definitions at the top of any block emitting HTML cells.

---

## Inline chips (many-to-many in one column)

Replaces `<br>`-stacked parallel columns. One column. One chip per related entity. All facets bundled inside the chip.

```js
function chip(e, { isMissing, isExternal }) {
  const icon = isMissing ? "🔴" : (isExternal ? "🔶" : "🟢");
  const body = isMissing ? `<code>${e.name}</code>` : link("others/" + e.name + "/index.md", e.name);
  const cond = !e.cond || e.cond === "always" ? "" : ` <span class="dashboard-chip-cond">${e.cond}</span>`;
  const cls  = "dashboard-chip" + (isMissing ? " dashboard-chip--missing" : "");
  return `<span class="${cls}">${icon} ${body}${cond}</span>`;
}

const rows = items.map(it => [
  link(it.file.path, it.file.name),
  (it.entries || []).map(e => chip(e, { isMissing: false, isExternal: false })).join(" ")
    || '<em class="dashboard-chip-cond">none declared</em>',
]);

await dv.view("<sortable-path>", { columns: ["Item", "Entries"], rows, searchPlaceholder: "Filter…" });
```

**When to use:** any one-to-many or many-to-many relationship where each related thing has 1–2 small facets. If facets grow beyond two, reconsider — chips become cluttered.

---

## Wrapping chip-list cells

When a cell carries five or more links (roles for a skill, skills for a repo), comma-joining forces the column wide. Wrap the chips in a `.dashboard-chip-list` container; each chip stays `white-space: nowrap` so it never breaks mid-name, but the list wraps onto multiple lines naturally.

```js
const items = (skill.users || []).sort((a, b) => a.name.localeCompare(b.name));
const cell = items.length === 0
  ? "<em>orphan</em>"
  : `<div class="dashboard-chip-list">${
      items.map(u => `<span class="dashboard-chip">${link(u.path, u.name)}</span>`).join("")
    }</div>`;
```

**When to use:** any cell whose value is a list of links and whose count varies meaningfully across rows. Keep `, `-joined for cells where the list is short, fixed, and prose-like.

---

## Filter chip strip — inline (one table)

Pill buttons above a single table — exact-match filter that ANDs with the search box. Rendered by the sortable view itself when `chips:` is supplied.

```js
// Compute one chip per distinct value in the row's filter dimension.
const counts = new Map();
for (const r of rowsRaw) counts.set(r.theme, (counts.get(r.theme) || 0) + 1);
const chips = [...counts.entries()]
  .sort((a, b) => (b[1] - a[1]) || a[0].localeCompare(b[0]))
  .map(([label, count]) => ({ label, value: label, count }));

await dv.view("<sortable-path>", {
  columns: ["Item", "Theme", "..."],
  rows,
  searchPlaceholder: "Filter items…",
  chipColumn: 1,           // the Theme column
  chipColumnLabel: "themes",
  chips,
});
```

**When to use:** the dashboard has one big table and a clear categorical dimension. Three to twelve distinct chip values reads well; fewer than three → drop the strip; more than twelve → consider a search box only.

---

## Filter chip strip — shared (multiple tables on one page)

Render the chip strip in its own dataviewjs block at the top of the page; each table subscribes via `eventChannel`. The strip writes to `window.__dashboardFilters[<channel>]` and dispatches a `dashboard-filter:<channel>` CustomEvent on `document`.

The `dashboard` prefix is a per-vault choice, not a fixed API: pick one and use it on every page and in every subscribing view, since two prefixes in one vault means two filter states that never compose. (This brain's dashboards use `__brainFilters` / `brain-filter:`.)

```js
// Block 1 — the shared chip strip (place above the tables it controls).
const counts = new Map();
for (const p of items) counts.set(p.theme, (counts.get(p.theme) || 0) + 1);
const total = [...counts.values()].reduce((a, b) => a + b, 0);
const sorted = [...counts.entries()].sort((a, b) => (b[1] - a[1]) || a[0].localeCompare(b[0]));

window.__dashboardFilters = window.__dashboardFilters || {};
const initial = window.__dashboardFilters.theme || "";

const strip = dv.container.createDiv({ cls: "dashboard-shared-filter" });
strip.createEl("button", {
  cls: "dashboard-chip-filter" + (initial === "" ? " is-active" : ""),
  text: `All themes · ${total}`,
  attr: { type: "button", "data-chip-value": "" },
});
for (const [label, c] of sorted) {
  strip.createEl("button", {
    cls: "dashboard-chip-filter" + (initial === label ? " is-active" : ""),
    text: `${label} · ${c}`,
    attr: { type: "button", "data-chip-value": label },
  });
}
strip.addEventListener("click", (e) => {
  const btn = e.target.closest("button.dashboard-chip-filter");
  if (!btn) return;
  const v = btn.getAttribute("data-chip-value") || "";
  window.__dashboardFilters.theme = v;
  strip.querySelectorAll("button.dashboard-chip-filter").forEach(b => {
    b.classList.toggle("is-active", (b.getAttribute("data-chip-value") || "") === v);
  });
  document.dispatchEvent(new CustomEvent("dashboard-filter:theme", { detail: { value: v } }));
});
```

```js
// Block 2 — a subscribing table whose filter dimension is a visible column.
await dv.view("<sortable-path>", {
  columns: ["Item", "Theme", "..."],
  rows,
  chipColumn: 1,              // Theme is column 1
  eventChannel: "theme",
  searchPlaceholder: "Filter…",
});
```

```js
// Block 3 — a subscribing table whose filter dimension is NOT a visible column.
// Pass per-row theme via rowChipValues (parallel to rows).
await dv.view("<sortable-path>", {
  columns: ["Item", "Owner", "..."],
  rows: rowsWithTheme.map(x => x.row),
  rowChipValues: rowsWithTheme.map(x => x.theme),
  eventChannel: "theme",
  searchPlaceholder: "Filter…",
});
```

```js
// Block 4 — a non-sortable-view table (e.g. Problems) subscribing manually.
// Tag each row with data-chip; toggle visibility on event.
const wrap = dv.container.createDiv();
const table = wrap.createEl("table", { cls: "dataview table-view-table" });
// ... build rows with: tr.setAttribute("data-chip", row.theme) ...

function applyFilter(want) {
  want = (want || "").toLowerCase();
  for (const tr of Array.from(table.tBodies[0].children)) {
    const t = (tr.getAttribute("data-chip") || "").toLowerCase();
    tr.style.display = (!want || t === want) ? "" : "none";
  }
}
applyFilter(window.__dashboardFilters && window.__dashboardFilters.theme);

const handler = (ev) => {
  if (!wrap.isConnected) {                                  // self-clean
    document.removeEventListener("dashboard-filter:theme", handler);
    return;
  }
  applyFilter(ev.detail && ev.detail.value);
};
document.addEventListener("dashboard-filter:theme", handler);
```

**When to use:** any page with two or more tables sharing a categorical dimension. The shared strip is a single source of truth — clicking once narrows everything.

**Self-cleaning listeners are mandatory.** Dataview re-runs blocks on edit / index rebuild, leaving stale handlers attached to `document`. The `container.isConnected` check + `removeEventListener` guarantees the handler dies with its block.

**Channel scope.** A channel can be **dashboard-local** (e.g. `roleTheme` — only this page subscribes) or **portfolio-shared** (e.g. `theme` — every dashboard subscribing to the same channel filters together). Use a shared channel when the same categorical dimension appears on multiple dashboards *and* a value-by-value match is meaningful across them (e.g. theme buckets). Use a dashboard-local channel when the values live in different namespaces (e.g. a role's pipeline-input enum vs a skill's source enum).

---

## Shared text-search filter

Pair the shared chip strip with a single full-text input that drives every subscribing table. Reuses the same channel pattern as chip filters but routes the query string through `searchChannel`.

```js
// Block — the shared search input (place alongside the chip strips).
window.__dashboardFilters = window.__dashboardFilters || {};
const initial = window.__dashboardFilters.search || "";

const wrap = dv.container.createDiv({ cls: "dashboard-shared-search" });
wrap.style.width = "100%";
const input = wrap.createEl("input", {
  attr: { type: "search", placeholder: "Filter rows…", value: initial },
  cls: "dashboard-sortable-search dashboard-shared-search-input",
});
input.style.width = "100%";
input.style.boxSizing = "border-box";
input.addEventListener("input", () => {
  const v = input.value;
  window.__dashboardFilters.search = v;
  document.dispatchEvent(new CustomEvent("dashboard-filter:search", { detail: { value: v } }));
});
```

Subscribing tables pass `searchChannel` to the sortable view. The view skips its own local `<input>` and listens to the shared one:

```js
await dv.view("<sortable-path>", {
  columns: ["Item", "Theme", "..."],
  rows,
  chipColumn: 1,
  eventChannel: "theme",
  searchChannel: "search",   // drop the per-table input; the shared one wins
});
```

**When to use:** any page with two or more subscribing tables where a single query should narrow all of them. The text filter ANDs with whatever chip filters are also active.

**Header layout.** Conventional pattern: one `## Filters` section at the top of the page, with `**Filter by theme**` / `**Filter by source**` / `**Filter by text**` bold labels above each block. The label is enough — the chips/input itself carries no heading.

---

## Legacy-state normalisation when chip values evolve

When a chip's `data-chip-value` or the channel key changes between versions (e.g. you rename a glyph, or rename the channel), stored state in `window.__dashboardFilters` will reference the old value and the chip strip will look stuck. Migrate at the top of the chip-strip block:

```js
window.__dashboardFilters = window.__dashboardFilters || {};
let initial = window.__dashboardFilters.source || "";
// Legacy normaliser — rewrite previous values to the current keys so the
// user's last selection still resolves to the right chip.
if (initial === "🟢 owned" || initial === "🟦 owned") initial = "owned";
if (initial === "🔶 external" || initial === "🟪") initial = "external";
window.__dashboardFilters.source = initial;
```

If you also renamed the channel key, migrate the key too:

```js
// Migrate window.__dashboardFilters.oldChannel → .newChannel one-time.
if (!window.__dashboardFilters.newChannel && window.__dashboardFilters.oldChannel) {
  window.__dashboardFilters.newChannel = window.__dashboardFilters.oldChannel;
}
```

**When to use:** every time you change a chip's `data-chip-value`, a channel name, or a stored-state key. Leave the normaliser in place for at least one release cycle so old sessions migrate on their next render.

---
