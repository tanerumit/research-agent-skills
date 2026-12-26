# Page-block recipes

Whole blocks that sit above or beside the tables: stat cards, health summaries, magnitude bars, and the master-detail selector strip. Read when laying out a section rather than a table.

The reusable building blocks for an Obsidian dashboard. Each recipe is self-contained: drop into a ` ```dataviewjs ` block, point at your data, render.

All snippets assume:

- `cssclasses: [dashboard]` in the page frontmatter.
- `css-template.css` installed as a snippet and enabled.
- `sortable-view.js` saved at a known vault path (substitute `<sortable-path>` below with that path, e.g. `_views/sortable`).

The link/HTML cell builders every block reuses live in `recipes-cells.md` § *Common cell builders* — keep those definitions at the top of any block emitting HTML cells.

---

## Stat cards

Replaces small `Label | Count` tables. Big tabular number, small uppercase label, optional warning accent.

```js
// stats: array of { value, label, warn? }
const stats = [
  { value: items.length, label: "Items" },
  { value: missing,      label: "Missing refs", warn: missing > 0 },
  { value: orphans,      label: "Orphans",      warn: orphans > 0 },
];

const wrap = dv.container.createDiv({ cls: "dashboard-stats" });
for (const s of stats) {
  const card = wrap.createDiv({ cls: "dashboard-stat" + (s.warn ? " dashboard-stat--warn" : "") });
  card.createDiv({ cls: "dashboard-stat-value", text: String(s.value) });
  card.createDiv({ cls: "dashboard-stat-label", text: s.label });
}
```

**When to use:** the top-of-page snapshot. Three to five cards is the sweet spot. More than five → reconsider whether the metrics are really top-line.

---

## Health summary (for index pages)

Per-sub-dashboard problem counts so the index serves as both wayfinding and triage.

```js
// Compute counters for each sub-dashboard with the same logic those pages use.
let aCrit = 0, aWarn = 0, aInfo = 0;
let bCrit = 0, bWarn = 0, bInfo = 0;
// ... your counters ...

function dot(sev, n) {
  if (n === 0) return `<span class="dashboard-sev-dot dashboard-sev-dot--${sev}" style="opacity:0.25"></span> 0`;
  return `<span class="dashboard-sev-dot dashboard-sev-dot--${sev}"></span> ${n}`;
}

const t = dv.container.createEl("table", { cls: "dataview table-view-table" });
const hr = t.createEl("thead").createEl("tr");
for (const c of ["Dashboard", "🔴 critical", "🟠 warning", "🔵 info", "Total"]) hr.createEl("th", { text: c });
const tbody = t.createEl("tbody");

const tr1 = tbody.createEl("tr");
tr1.createEl("td").innerHTML = link("dashboard-a.md", "Dashboard A");
tr1.createEl("td").innerHTML  = dot("critical", aCrit);
tr1.createEl("td").innerHTML  = dot("warning",  aWarn);
tr1.createEl("td").innerHTML  = dot("info",     aInfo);
tr1.createEl("td", { text: String(aCrit + aWarn + aInfo) });
// ... more rows per sub-dashboard
```

**When to use:** an index page fronting multiple sub-dashboards. Skip on standalone dashboards.

---

## Magnitude bars + click-to-expand drawer

When a numeric column is really "share of a total" — disk per folder, count per category, budget per line item — render each category as one row of a CSS-grid track set instead of a plain number. The grid is `minmax(name) | 1fr bar-track | fixed-ch numeric cells`, so the numeric cells line up vertically **across** rows regardless of how long each bar is. Bar width is the category's share of the largest category (or of the total). A row click toggles an inline drawer spanning `grid-column: 2 / -1` with the top-N detail for that category.

```dataviewjs
// Reads a precomputed manifest (see manifest-rendering.md).
// Each category: { name, total, tracked?, top: [{ label, value }] }.
const data = JSON.parse(await app.vault.adapter.read("<path>/<name>.json"));

const fmt = (n) => n.toLocaleString();
const cats = data.categories.slice().sort((a, b) => b.total - a.total);
const grand = cats.reduce((s, c) => s + c.total, 0);
const maxTotal = Math.max(1, ...cats.map((c) => c.total));

const rows = dv.container.createDiv({ cls: "dashboard-bar-rows" });
for (const c of cats) {
  const row = rows.createDiv({ cls: "dashboard-bar-row" });
  if (c.other) row.addClass("dashboard-bar-row--other");
  row.createDiv({ cls: "dashboard-bar-name", text: c.name });

  // Bar in its own track so the numeric cells to its right stay aligned.
  const track = row.createDiv({ cls: "dashboard-bar-track" });
  const bar = track.createDiv({ cls: "dashboard-bar" });
  bar.style.width = ((c.total / maxTotal) * 100).toFixed(2) + "%";
  // Optional stacked two-segment bar (e.g. tracked vs. untracked share).
  if (c.tracked != null) {
    const frac = c.total ? c.tracked / c.total : 0;
    bar.createDiv({ cls: "dashboard-bar-tracked" }).style.width = (frac * 100).toFixed(2) + "%";
    bar.createDiv({ cls: "dashboard-bar-untracked" }).style.width = ((1 - frac) * 100).toFixed(2) + "%";
  }

  // Fixed-ch numeric cells — digits line up vertically across all rows.
  const share = grand ? ((c.total / grand) * 100).toFixed(1) : "0.0";
  row.createDiv({ cls: "dashboard-bar-cell dashboard-bar-cell--value", text: fmt(c.total) });
  row.createDiv({ cls: "dashboard-bar-cell dashboard-bar-cell--pct", text: share + "%" });

  // Click to toggle a drawer of the top-N detail. Clicks inside the drawer are
  // swallowed so selecting text there doesn't collapse it.
  let drawer = null;
  row.addEventListener("click", () => {
    if (drawer) { drawer.remove(); drawer = null; return; }
    drawer = row.createDiv({ cls: "dashboard-bar-drawer" });
    drawer.addEventListener("click", (ev) => ev.stopPropagation());
    if (!c.top || c.top.length === 0) {
      drawer.innerHTML = "<em>no detail</em>";
      return;
    }
    const ol = drawer.createEl("ol");
    for (const t of c.top) {
      ol.createEl("li").innerHTML = `<code>${t.label}</code> — ${fmt(t.value)}`;
    }
  });
}
```

The row-level `grid-column: 2 / -1` on the drawer (in `css-template.css`) is what makes the drawer indent to the bar's left edge and stretch across the numeric columns. `stopPropagation` on drawer clicks is mandatory — without it, selecting text inside the drawer bubbles up to the row handler and collapses it mid-drag.

The companion CSS lives in `css-template.css` (magnitude-bars + drawer section). The class names here (`dashboard-bar-row`, `dashboard-bar-track`, `dashboard-bar`, `dashboard-bar-tracked`/`-untracked`, `dashboard-bar-cell`, `dashboard-bar-drawer`, `dashboard-bar-row--other`) match that block exactly.

**When to use:** a column that is really "share of a total" — disk, counts, budget, progress. Add the stacked two-segment bar only when a within-category split (tracked/untracked, done/remaining) carries meaning; otherwise a single-segment bar reads cleaner.

---

## Master-detail selector strip

When a page would otherwise stack N verbose detail sections — one per project, per entity, per environment — render a strip of buttons instead, one per entity, and swap a single detail panel's `innerHTML` on click. Reuse the `.dashboard-chip-filter` button styling so it needs zero extra CSS. The section stays one screen tall no matter how many entities exist.

```js
// entities: [{ name, ...detail fields }]
const bar = dv.container.createDiv({ cls: "dashboard-sortable-chips" });
const panel = dv.container.createDiv();

function render(e) {
  // Build the detail view for one entity into the single shared panel.
  panel.innerHTML =
    `<div style="margin:2.6em 0 0.3em; font-size:1.35em"><strong>${e.name}</strong></div>` +
    `<div style="opacity:0.85">${e.summary || "<em>no detail</em>"}</div>`;
}

const initial = entities[0];
for (const e of entities) {
  const btn = bar.createEl("button", {
    cls: "dashboard-chip-filter" + (e === initial ? " is-active" : ""),
    text: e.name,
    attr: { type: "button" },
  });
  btn.addEventListener("click", () => {
    bar.querySelectorAll("button.dashboard-chip-filter").forEach((b) => b.classList.remove("is-active"));
    btn.classList.add("is-active");
    render(e);
  });
}

render(initial);
```

**When to use:** "N entities each with a verbose detail view" — projects and their vendored skills, environments and their configs, datasets and their fields. One selected detail at a time keeps the page scannable; a stack of N full sections does not. For a short list of terse facts, a plain table still wins — reach for master-detail once each entity's detail is more than a couple of cells.

**Fold in the sibling baseline section.** If the page also carries a standalone section rendering the same detail *shape* for a global, default, or baseline scope — user-level config beside per-project config, shared schema beside per-dataset schema — make it the strip's first entry rather than a separate block. Two blocks means two copies of the same cell builders, and the copies drift. Normalize into a uniform entry list so `render()` never branches on entity kind, and give the baseline entry the fields the entities lack:

```js
// Baseline first — it's what the entities stack on, so it also opens by default.
const entries = [];
if (data.global) {
  entries.push({
    ...data.global,                               // spread FIRST — a raw `links` array
    chip: "🌐 User-level",                        // in the payload must not clobber the
    title: "<strong>🌐 User-level (global)</strong>",  // built markup below (not a link — no single path)
    note: "Active in every project. Not repeated in the per-entity counts above.",
    links: (data.global.links || []).map(([label, abs]) => flink(abs, "", `<code>${label}</code>`)),
    empty: "No user-level roles or skills are active.",
  });
}
for (const p of data.projects) {
  entries.push({
    ...p,
    chip: p.name,
    title: flink(p.path, "", `<strong>${p.name}</strong>`),
    links: p.manifest_rel ? [flink(p.path, p.manifest_rel, `<code>${p.manifest_rel}</code>`)] : [],
    empty: "Nothing vendored into this project.",
  });
}

const initial = entries[0];
```

Per Design Principle 2, push the baseline entry unconditionally — don't gate it on its data being non-empty, or its `empty` message is unreachable and the chip vanishes precisely when the baseline emptied out. A `note:` field on the baseline entry is what carries the framing sentence the deleted section's prose used to.

Make the strip read as a selector: highlight the active chip and title the detail with its name. A reader who doesn't recognise the buttons reads the page as showing only the default entry, so where those cues are not enough, add a subtitle ("Pick a chip to see…").

---
