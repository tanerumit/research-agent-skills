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
> **Other dashboards:** [[wiki/index|← Index]] · [[other-dashboard|Other]]
>
> 🟢 owned · 🔶 external · ⚠ name mismatch · 🟠 orphan · 📝 thin description

```dataviewjs
// Optional snapshot. Render as stat cards, not a table. Skip if the page
// has nothing top-line worth surfacing — three to five cards is the sweet
// spot.
const items = dv.pages('"items"');

const stats = [
  { value: items.length, label: "Items" },
  { value: 0,            label: "Problems", warn: false },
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

## Items

```dataviewjs
const link = (path, label) =>
  `<a data-href="${path}" href="${path}" class="internal-link">${label}</a>`;

const rows = dv.pages('"items"')
  .array()
  .sort((a, b) => a.file.name.localeCompare(b.file.name))
  .map(p => [
    link(p.file.path, p.file.name),
    p.theme || "—",
    p.description || "",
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
const link = (path, label) =>
  `<a data-href="${path}" href="${path}" class="internal-link">${label}</a>`;

function chip(otherName, isMissing, cond) {
  const icon = isMissing ? "🔴" : "🟢";
  const body = isMissing
    ? `<code>${otherName}</code>`
    : link("others/" + otherName + "/index.md", otherName);
  const condHtml = !cond || cond === "always" ? "" : ` <span class="dashboard-chip-cond">${cond}</span>`;
  const cls = "dashboard-chip" + (isMissing ? " dashboard-chip--missing" : "");
  return `<span class="${cls}">${icon} ${body}${condHtml}</span>`;
}

const items = dv.pages('"items"').array().sort((a, b) => a.file.name.localeCompare(b.file.name));
const rowsWithTheme = items.map(it => {
  const related = (it.related || []).map(r => chip(r.name, false, r.cond));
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
const link = (path, label) =>
  `<a data-href="${path}" href="${path}" class="internal-link">${label}</a>`;

const items = dv.pages('"items"').array();
const rows = [];

for (const it of items) {
  const itemHtml = link(it.file.path, it.file.name);
  const theme = it.theme || "—";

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

const handler = (ev) => {
  if (!wrap.isConnected) {
    document.removeEventListener("dashboard-filter:theme", handler);
    return;
  }
  applyFilter(ev.detail && ev.detail.value);
};
document.addEventListener("dashboard-filter:theme", handler);
```

> [!note]- Reading guide (click to expand)
> **Theme chips** filter all tables together. Click `All themes` to reset.
>
> **Items.** One row per item. Click through to open.
>
> **Wiring.** Which "others" each item relates to. Items with nothing related show "none declared".
>
> **Problems.** Sorted by severity. Critical = something downstream is silently broken. Info = soft signals (orphan, thin description).
