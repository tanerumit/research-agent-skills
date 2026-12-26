---
title: My Dashboard at a glance
tags:
  - dashboard
cssclasses:
  - dashboard
---

# My Dashboard at a glance

> [!abstract] What this is
> One-line statement of what this dashboard surfaces.
>
> **Jump to:** [Items](#Items) · [Wiring](#Items%20%E2%86%94%20Other%20wiring) · [Problems](#Problems)
> **Other dashboards:** [[11-wiki/index|← Index]] · [[other-dashboard|Other]]
>
> 🔴 missing target or required field · 📝 short description

```dataviewjs
// Optional snapshot. Render as stat cards, not a table. Skip if the page
// has nothing top-line worth surfacing — three to five cards is the sweet
// spot.
const items = dv.pages('"items"');

const stats = [
  { value: items.length, label: "Items" },
];

const wrap = dv.container.createDiv({ cls: "dashboard-stats" });
for (const s of stats) {
  const card = wrap.createDiv({ cls: "dashboard-stat" + (s.warn ? " dashboard-stat--warn" : "") });
  card.createDiv({ cls: "dashboard-stat-value", text: String(s.value) });
  card.createDiv({ cls: "dashboard-stat-label", text: s.label });
}
```

```dataviewjs
// Optional shared chip strip — use when the page has 2+ tables sharing a
// categorical dimension (theme, domain, owner). Drop this block if you only
// have one table; pass `chips:` directly to the sortable view instead.
const items = dv.pages('"items"').array();
const counts = new Map();
for (const p of items) counts.set(p.theme || "—", (counts.get(p.theme || "—") || 0) + 1);
const total = [...counts.values()].reduce((a, b) => a + b, 0);
const sorted = [...counts.entries()].sort((a, b) => (b[1] - a[1]) || a[0].localeCompare(b[0]));

const channel = "theme";
const eventName = `dashboard-filter:${channel}`;
const filters = (window.__dashboardFilters ||= {});
const strip = dv.container.createDiv({ cls: "dashboard-shared-filter" });

function addChip(label, value) {
  strip.createEl("button", {
    cls: "dashboard-chip-filter",
    text: label,
    attr: { type: "button", "data-chip-value": value },
  });
}
addChip(`All themes · ${total}`, "");
for (const [label, count] of sorted) addChip(`${label} · ${count}`, label);

function showSelection(value) {
  strip.querySelectorAll("button.dashboard-chip-filter").forEach(button => {
    const active = button.getAttribute("data-chip-value") === value;
    button.classList.toggle("is-active", active);
    button.setAttribute("aria-pressed", String(active));
  });
}
showSelection(filters[channel] || "");

// Follow the filter until a redraw replaces this block or the note closes.
const life = new AbortController();
document.addEventListener(eventName, event => {
  if (strip.parentElement) showSelection(String(event.detail?.value ?? ""));
  else life.abort("replaced");
}, { signal: life.signal });
dv.component.register(life.abort.bind(life));

strip.addEventListener("click", event => {
  const button = event.target.closest("button.dashboard-chip-filter");
  if (!button || !strip.contains(button)) return;
  const value = button.getAttribute("data-chip-value") || "";
  filters[channel] = value;
  document.dispatchEvent(new CustomEvent(eventName, { detail: { value } }));
});
```

## Items

```dataviewjs
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, c => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[c]);
const link = (path, label) =>
  `<a data-href="${esc(path)}" href="${esc(path)}" class="internal-link">${esc(label)}</a>`;

const rows = dv.pages('"items"')
  .array()
  .sort((a, b) => a.file.name.localeCompare(b.file.name))
  .map(p => [
    link(p.file.path, p.file.name),
    esc(p.theme || "—"),
    esc(p.description || ""),
  ]);

await dv.view("<your-dashboards-folder>/_views/sortable", {
  columns: ["Item", "Theme", "Description"],
  rows,
  searchPlaceholder: "Filter items…",
  chipColumn: 1,            // Theme is column 1
  eventChannel: "theme",    // subscribe to the shared chip strip above
});
```

## Items ↔ Other wiring

```dataviewjs
// Per-item view: each row is an item with related "others" rendered as
// inline chips. Conditions other than `always` show in muted italics;
// `always` is implicit.
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, c => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[c]);
const link = (path, label) =>
  `<a data-href="${esc(path)}" href="${esc(path)}" class="internal-link">${esc(label)}</a>`;

const availableTargets = new Set(dv.pages('"others"').array().map(page => page.file.path));
const targetPath = name => "others/" + name + "/index.md";

function chip(otherName, cond) {
  const path = targetPath(otherName);
  const isMissing = !availableTargets.has(path);
  const icon = isMissing ? "🔴 " : "";
  const body = isMissing
    ? `<code>${esc(otherName)}</code>`
    : link(path, otherName);
  const condHtml = !cond || cond === "always" ? "" : ` <span class="dashboard-chip-cond">${esc(cond)}</span>`;
  const cls = "dashboard-chip" + (isMissing ? " dashboard-chip--missing" : "");
  return `<span class="${cls}">${icon}${body}${condHtml}</span>`;
}

const items = dv.pages('"items"').array().sort((a, b) => a.file.name.localeCompare(b.file.name));
const rowsWithTheme = items.map(it => {
  const related = (it.related || []).map(r => chip(r.name, r.cond));
  // Wrap the chip list when crowded so cells don't force the column wide.
  const cell = related.length === 0
    ? '<em class="dashboard-chip-cond">none declared</em>'
    : `<div class="dashboard-chip-list">${related.join("")}</div>`;
  return { row: [link(it.file.path, it.file.name), cell], theme: it.theme || "—" };
});

await dv.view("<your-dashboards-folder>/_views/sortable", {
  columns: ["Item", "Related"],
  rows: rowsWithTheme.map(x => x.row),
  rowChipValues: rowsWithTheme.map(x => x.theme),  // theme isn't a visible column
  eventChannel: "theme",
  searchPlaceholder: "Filter by item or relation…",
});
```

## Problems

```dataviewjs
// One table for every detectable issue. Push rows with sev = critical |
// warning | info. Issue text stays short; push elaboration to the
// Reading guide below.
const SEV_RANK = { critical: 0, warning: 1, info: 2 };
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, c => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[c]);
const link = (path, label) =>
  `<a data-href="${esc(path)}" href="${esc(path)}" class="internal-link">${esc(label)}</a>`;

const items = dv.pages('"items"').array();
const availableTargets = new Set(dv.pages('"others"').array().map(page => page.file.path));
const targetPath = name => "others/" + name + "/index.md";
const rows = [];

for (const it of items) {
  const itemHtml = link(it.file.path, it.file.name);
  const theme = it.theme || "—";

  for (const { name } of (it.related || [])) {
    if (!availableTargets.has(targetPath(name))) {
      rows.push({ sev: "critical", theme, item: itemHtml, issue: "🔴 missing target",
                  detail: "<code>" + esc(name) + "</code>" });
    }
  }

  // Critical example — adapt to your domain.
  if (it.someRequiredField == null) {
    rows.push({ sev: "critical", theme, item: itemHtml, issue: "🔴 missing field",
                detail: "<code>someRequiredField</code> not set" });
  }

  // Info example.
  const desc = it.description == null ? "" : String(it.description);
  if (desc.length < 60) {
    const detail = desc.length === 0 ? "<em>missing</em>" : desc.length + " chars (min 60)";
    rows.push({ sev: "info", theme, item: itemHtml, issue: "📝 short description", detail });
  }
}

const wrap = dv.container.createDiv();
const okCallout = wrap.createDiv({ cls: "callout", attr: { "data-callout": "success" } });
okCallout.createDiv({ cls: "callout-title" })
  .createDiv({ cls: "callout-title-inner", text: "All clear" });
okCallout.createDiv({ cls: "callout-content" })
  .createEl("p", { text: "No issues for the active filter." });
okCallout.style.display = "none";

let table = null, tbody = null;
if (rows.length > 0) {
  rows.sort((a, b) =>
    SEV_RANK[a.sev] - SEV_RANK[b.sev] ||
    String(a.issue).localeCompare(String(b.issue)) ||
    String(a.item).localeCompare(String(b.item))
  );
  table = wrap.createEl("table", { cls: "dataview table-view-table" });
  const hr = table.createEl("thead").createEl("tr");
  for (const c of ["Item", "Issue", "Detail"]) hr.createEl("th", { text: c });
  tbody = table.createEl("tbody");
  for (const r of rows) {
    const tr = tbody.createEl("tr", { cls: "row-" + r.sev, attr: { title: r.sev, "data-chip": r.theme } });
    tr.createEl("td").innerHTML = r.item;
    tr.createEl("td").innerHTML = r.issue;
    tr.createEl("td").innerHTML = r.detail;
  }
}

// Subscribe to the shared chip strip — toggle row visibility on theme.
function applyFilter(want) {
  want = (want || "").toLowerCase();
  let visible = 0;
  if (tbody) {
    for (const tr of Array.from(tbody.children)) {
      const t = (tr.getAttribute("data-chip") || "").toLowerCase();
      const show = !want || t === want;
      tr.style.display = show ? "" : "none";
      if (show) visible++;
    }
  }
  if (table) table.style.display = (visible === 0 && want) ? "none" : "";
  okCallout.style.display = (rows.length === 0 || (want && visible === 0)) ? "" : "none";
}
applyFilter(window.__dashboardFilters && window.__dashboardFilters.theme);

const eventName = "dashboard-filter:theme";
// Follow the filter until a redraw replaces this block or the note closes.
const life = new AbortController();
document.addEventListener(eventName, event => {
  if (wrap.parentElement) applyFilter(event.detail?.value);
  else life.abort("replaced");
}, { signal: life.signal });
dv.component.register(life.abort.bind(life));
```

> [!note]- Reading guide (click to expand)
> **Theme chips** filter all tables together. Click `All themes` to reset.
>
> **Items.** One row per item. Click through to open.
>
> **Wiring.** Which "others" each item relates to. Items with nothing related show "none declared".
>
> **Problems.** Sorted by severity. Critical = something downstream is silently broken. Info = soft signals (orphan, thin description).
