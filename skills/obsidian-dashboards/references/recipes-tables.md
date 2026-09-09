# Table recipes

Row ordering, aggregation, the Problems table, and narrow-width behavior. Read when building or fixing a table's rows rather than its cells.

The reusable building blocks for an Obsidian dashboard. Each recipe is self-contained: drop into a ` ```dataviewjs ` block, point at your data, render.

All snippets assume:

- `cssclasses: [dashboard]` in the page frontmatter.
- `css-template.css` installed as a snippet and enabled.
- `sortable-view.js` saved at a known vault path (substitute `<sortable-path>` below with that path, e.g. `_views/sortable`).

The link/HTML cell builders every block reuses live in `recipes-cells.md` § *Common cell builders* — keep those definitions at the top of any block emitting HTML cells.

---

## Severity-tier sort (worst-first default ordering)

When a row carries several status signals, pick a four-tier severity scale and sort by the worst tier present. Convention used across all dashboards:

```js
const SEV_OK = 3, SEV_INFO = 2, SEV_WARN = 1, SEV_CRIT = 0;

const rowsWithMeta = [];
for (const item of items) {
  const aSev = /* compute from signal A */;
  const bSev = /* compute from signal B */;
  const cSev = /* compute from signal C */;

  // Worst tier wins (smaller = worse).
  const worstSev = Math.min(aSev, bSev, cSev);

  rowsWithMeta.push({ row: [...], worstSev, name: item.name });
}

// Default sort: critical → warning → info → ok, then alpha within tier.
rowsWithMeta.sort((a, b) =>
  a.worstSev - b.worstSev ||
  a.name.localeCompare(b.name)
);
```

**When to use:** any table where multiple status columns coexist and the reader needs to see real problems first. The `Math.min` reduction is intentionally aggressive — one critical signal moves the whole row to the top.

---

## Typed sort values

A cell often *displays* a formatted string — `"1.8 MB"`, a human date, a ✓ badge — but should *sort* on the raw number, timestamp, or 0/1 flag behind it. Pass the sortable view a parallel `sortValues` matrix: one entry per cell, same shape as `rows`. A non-null entry is the value that column sorts on; a `null` entry falls back to plain-text collation of the rendered cell.

```js
const rows = [
  [link(a.path, a.name), fmt(a.bytes), a.mtimeText, a.done ? "✓" : ""],
  [link(b.path, b.name), fmt(b.bytes), b.mtimeText, b.done ? "✓" : ""],
];

// Parallel matrix: null → plain-text collation; a value → sort key.
const sortValues = [
  [null, a.bytes, a.mtimeMs, a.done ? 1 : 0],
  [null, b.bytes, b.mtimeMs, b.done ? 1 : 0],
];

await dv.view("<sortable-path>", {
  columns: ["Item", "Size", "Modified", "Done"],
  rows,
  sortValues,
  searchPlaceholder: "Filter…",
});
```

Without this, the size column sorts lexically: `"1.8 MB"` lands before `"900 KB"` because `"1"` < `"9"`. Feeding the raw byte count as the sort key fixes it; the cell still shows `"1.8 MB"`. Leave the first column `null` — a link cell has no numeric order, so plain-text collation of the label is the right default.

**When to use:** any column whose display form and sort order diverge — formatted sizes, human dates over raw timestamps, boolean badges, graded pills over their numeric score. The view supports `sortValues` natively; you do not need to pre-sort the rows.

---

## Aggregate-by-operation rows

When one operation re-fetches/re-builds many items at once, group by the operation's unit (e.g. an upstream repo) and render the items inside as a wrapping chip list. Drop columns that are properties of the unit (commit, last-pulled-date) into the row's `title` tooltip rather than dedicated columns.

```js
// Group items by their operation unit.
const byUnit = new Map();
for (const it of items) {
  const unit = it.upstream || "—";
  if (!byUnit.has(unit)) byUnit.set(unit, { skills: [], pulled: new Set(), commits: new Set() });
  const e = byUnit.get(unit);
  e.skills.push(it);
  if (it.pulled) e.pulled.add(it.pulled);
  if (it.commit) e.commits.add(it.commit);
}

const t = dv.container.createEl("table", { cls: "dataview table-view-table" });
const hr = t.createEl("thead").createEl("tr");
for (const c of ["Upstream", "Items", "Age"]) hr.createEl("th", { text: c });
const tbody = t.createEl("tbody");

for (const [unit, e] of byUnit.entries()) {
  const oldest = [...e.pulled].sort()[0];
  const days = oldest ? Math.floor((Date.now() - Date.parse(oldest)) / 86400000) : null;
  const title = `pulled ${[...e.pulled].sort().join(" → ")} · commit ${[...e.commits].join(", ")}`;

  const tr = tbody.createEl("tr", { attr: { title } });
  // Off-vault links go in the operation cell when relevant.
  tr.createEl("td").innerHTML = unit !== "—"
    ? xlink("https://github.com/" + unit, unit)
    : "—";
  const itemsTd = tr.createEl("td");
  itemsTd.innerHTML = `<span class="dashboard-repo-count">${e.skills.length}</span><div class="dashboard-chip-list">${
    e.skills.sort((a, b) => a.name.localeCompare(b.name))
      .map(s => `<span class="dashboard-chip">${link(s.path, s.name)}</span>`).join("")
  }</div>`;
  tr.createEl("td", { text: days == null ? "—" : days + "d" });
}
```

**When to use:** anywhere one user action affects many items at once. Pre-compute the aggregation; never render N redundant rows where one would do. The hover-tooltip preserves the dropped columns without widening the table.

---

## Problems table

One unified `Item | Issue | Detail` table for every detectable issue. Severity in the icon. Sorted critical → warning → info, then by issue label. Empty state = success callout. Issue text stays short (one or two words plus the icon); push elaboration to the page's Reading guide.

```js
const SEV_RANK = { critical: 0, warning: 1, info: 2 };

const rows = [];
for (const it of items) {
  const itemHtml = link(it.file.path, it.file.name);

  if (/* critical condition */ false) {
    rows.push({ sev: "critical", item: itemHtml, issue: "🔴 short label", detail: "<code>X</code> vs <code>Y</code>" });
  }
  if (/* warning condition */ false) {
    rows.push({ sev: "warning", item: itemHtml, issue: "🚫 short label", detail: "..." });
  }
  if (/* info condition */ false) {
    rows.push({ sev: "info", item: itemHtml, issue: "📝 short label", detail: "..." });
  }
}

if (rows.length === 0) {
  const ok = dv.container.createDiv({ cls: "callout", attr: { "data-callout": "success" } });
  ok.createDiv({ cls: "callout-title" }).createDiv({ cls: "callout-title-inner", text: "All clear" });
  ok.createDiv({ cls: "callout-content" }).createEl("p", { text: "No problems detected." });
} else {
  rows.sort((a, b) =>
    SEV_RANK[a.sev] - SEV_RANK[b.sev] ||
    String(a.issue).localeCompare(String(b.issue)) ||
    String(a.item).localeCompare(String(b.item))
  );
  const t = dv.container.createEl("table", { cls: "dataview table-view-table" });
  const hr = t.createEl("thead").createEl("tr");
  for (const c of ["Item", "Issue", "Detail"]) hr.createEl("th", { text: c });
  const tbody = t.createEl("tbody");
  for (const r of rows) {
    const tr = tbody.createEl("tr", { cls: "row-" + r.sev, attr: { title: r.sev } });
    tr.createEl("td").innerHTML = r.item;
    tr.createEl("td").innerHTML = r.issue;
    tr.createEl("td").innerHTML = r.detail;
  }
}
```

**Severity vocabulary:**

| Severity | Icons | When |
|---|---|---|
| critical | 🔴 ⚠ | Silently breaks something downstream. Top of fix order. |
| warning  | 🚫 🟠 | Required state missing or drift suspected. Verify intent. |
| info     | 🟠 📝 | Soft signals — orphan, thin description, unused. Not blocking. |

**One signal only.** Don't add a severity dot column AND a row stripe AND an icon. The icon in the Issue cell is enough.

---

## Responsive column-drop

On a narrow viewport, a wide table or bar grid overflows and forces a horizontal scroll. Rather than let it spill, drop the low-priority columns at a breakpoint and re-lay-out the remainder. This is almost entirely a CSS concern — the dataviewjs builder emits every column/cell as usual, and a `@media (max-width: 760px)` block in `css-template.css` sets `display: none` on the low-priority cells and reshapes the grid to fewer tracks.

The only builder-side note: give each droppable cell a stable class the media query can target (the magnitude-bars recipe already does this — `dashboard-bar-cell--pct`, `dashboard-bar-cell--files`), and keep the drawer on `grid-column: 2 / -1` so it restretches correctly once the grid narrows.

See the responsive `@media` block in `css-template.css` — it hides the low-priority numeric cells and reshapes `dashboard-bar-row` to fewer tracks.

**When to use:** any wide table or bar grid that must stay readable on a phone or a narrow split pane. Drop columns that are secondary (percentages, file counts, timestamps) before ones that carry the row's identity or primary magnitude.

---
