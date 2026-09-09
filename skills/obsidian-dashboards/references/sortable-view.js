// Sortable + searchable + chip-filterable + keyboard-accessible table view.
//
// Drop this file at  <your-dashboards-folder>/_views/sortable/view.js  and
// invoke from any dataviewjs block:
//
//   await dv.view("<your-dashboards-folder>/_views/sortable", {
//     columns: ["Item", "Size", "Updated", "..."],
//     rows: [["<a ...>item</a>", "1.8 MB", "2026-07-24", "..."], ...],
//     // Optional matrix aligned with rows/columns. A cell can sort by its raw
//     // value (number, timestamp, 0/1 flag) while the visible cell keeps its
//     // formatted HTML — so "1.8 MB" sorts above "900 KB", not below it. Use
//     // null for cells that should fall back to plain-text collation.
//     sortValues: [[null, 1887436, 1774310400000, ...], ...],
//     searchPlaceholder: "Filter rows…",
//
//     // Optional chip filtering — exact-match, ANDs with the text search.
//     // Two ways to supply the per-row chip value (priority order):
//     //   1. rowChipValues — explicit per-row string aligned with `rows`
//     //      (use when the value isn't shown in any visible column).
//     //   2. chipColumn    — column index whose plain text is the value.
//     chipColumn: 1,
//     rowChipValues: ["python", "r", "wiki", …],
//
//     // Inline chip strip rendered above the table. Skip this when an
//     // external/shared chip strip drives the filter via `eventChannel`.
//     chips: [{ label: "python", value: "python", count: 4 }, …],
//     chipColumnLabel: "themes",
//
//     // Cross-block event channel — listen on `document` for
//     // `dashboard-filter:<channel>` events with `detail.value`. Hydrates
//     // from window.__dashboardFilters[channel] on first render. Use to
//     // keep multiple tables on one page in sync with a single shared
//     // chip strip dispatched from elsewhere on the page.
//     eventChannel: "theme",
//
//     // Additional cross-block filters that AND with `eventChannel`. Each
//     // entry binds another channel + per-row value source. Use when the
//     // page has multiple chip strips that should compose (e.g. theme ×
//     // source).
//     extraFilters: [
//       { channel: "source", rowValues: ["owned", "external", …] },
//       // or { channel: "source", column: 2 }
//     ],
//
//     // Cross-block text-search channel — when set, the local <input> is
//     // suppressed and the table listens for `dashboard-filter:<channel>`
//     // events whose detail.value is the query string. Pair with a shared
//     // search input block above the dashboard so one input drives every
//     // subscribing table.
//     searchChannel: "search",
//   });
//
// Each cell is an HTML string. For internal links:
//   `<a data-href="${path}" href="${path}" class="internal-link">${label}</a>`
// For external links:
//   `<a href="${url}" target="_blank" rel="noopener" class="external-link">${label}</a>`
//
// Features:
//   - live filter input across all visible cells (HTML stripped before match)
//   - row count display ("5 of 42")
//   - click-to-sort with ▲/▼ arrow + accent on active column
//   - keyboard support: TH is tabbable; Enter/Space toggles sort
//   - aria-sort attribute updated for screen readers
//   - chip filter strip (inline) or cross-block event channel
//   - self-cleaning document listeners (safe across Dataview re-renders)

const {
  columns, rows, sortValues, searchPlaceholder,
  chips, chipColumn, chipColumnLabel,
  rowChipValues, eventChannel,
  extraFilters,
  // Optional cross-block text-search channel. When set, the local <input>
  // is suppressed and the table listens for `dashboard-filter:<searchChannel>`
  // events whose detail.value is the query string. Pair with a shared search
  // input block above the dashboard (see references/recipes-filters.md).
  searchChannel,
} = input;

// Normalize `extraFilters`. Each entry binds an additional cross-block
// channel that ANDs with `eventChannel` on top of the chip filter. Provide
// the per-row value either as `rowValues: [...]` (parallel array) or
// `column: <index>` (extract from a visible column).
const extras = (Array.isArray(extraFilters) ? extraFilters : []).filter(f => f && f.channel);

const root = dv.container;
root.addClass("dashboard-sortable");

function plain(html) {
  return String(html == null ? "" : html)
    .replace(/<br\s*\/?>/gi, " ")
    .replace(/<[^>]*>/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

// Pair each row with a chip value once. Either supplied explicitly via
// `rowChipValues`, or derived from a visible column via `chipColumn`.
// Each extra filter gets its own per-row value map so we can AND across
// channels at render time.
const items = rows.map((row, i) => {
  const extraValues = {};
  for (const f of extras) {
    extraValues[f.channel] = Array.isArray(f.rowValues)
      ? String(f.rowValues[i] ?? "")
      : (Number.isInteger(f.column) ? plain(row[f.column]) : "");
  }
  return {
    row,
    // Optional typed values remain invisible while driving comparison. Each
    // entry mirrors a visible row; a null cell falls back to normalized text,
    // so a column with sortValues sorts numerically/chronologically while its
    // visible cell keeps its formatted HTML.
    sortValues: Array.isArray(sortValues) && Array.isArray(sortValues[i])
      ? sortValues[i]
      : [],
    plainCells: row.map(plain),
    chipValue: Array.isArray(rowChipValues)
      ? String(rowChipValues[i] ?? "")
      : (Number.isInteger(chipColumn) ? plain(row[chipColumn]) : ""),
    extraValues,
  };
});

const controls = root.createDiv({ cls: "dashboard-sortable-controls" });
// Local <input> only when no external search channel drives the filter.
let search = null;
if (!searchChannel) {
  search = controls.createEl("input", {
    attr: { type: "search", placeholder: searchPlaceholder || "Filter rows…" },
    cls: "dashboard-sortable-search",
  });
}
const count = controls.createEl("span", { cls: "dashboard-sortable-count" });

// Inline chip strip — only when no external `eventChannel` drives the filter.
let chipStrip = null;
if (!eventChannel && Array.isArray(chips) && chips.length) {
  chipStrip = root.createDiv({ cls: "dashboard-sortable-chips" });
  chipStrip.createEl("button", {
    cls: "dashboard-chip-filter is-active",
    text: `All ${chipColumnLabel || ""}`.trim() + ` · ${rows.length}`,
    attr: { type: "button", "data-chip-value": "" },
  });
  for (const c of chips) {
    chipStrip.createEl("button", {
      cls: "dashboard-chip-filter",
      text: `${c.label} · ${c.count}`,
      attr: { type: "button", "data-chip-value": c.value },
    });
  }
  chipStrip.addEventListener("click", (e) => {
    const btn = e.target.closest("button.dashboard-chip-filter");
    if (!btn) return;
    const v = btn.getAttribute("data-chip-value") || "";
    state.chipValue = v;
    chipStrip.querySelectorAll("button.dashboard-chip-filter").forEach(b => {
      b.classList.toggle("is-active", (b.getAttribute("data-chip-value") || "") === v);
    });
    render();
  });
}

const table = root.createEl("table", { cls: "dataview table-view-table dashboard-sortable-table" });
const thead = table.createEl("thead");
const headRow = thead.createEl("tr");
columns.forEach((label, i) => {
  const th = headRow.createEl("th", { cls: "dashboard-sortable-th" });
  th.setAttribute("data-col", String(i));
  th.setAttribute("tabindex", "0");
  th.setAttribute("role", "button");
  th.setAttribute("aria-sort", "none");
  th.createSpan({ text: label });
  th.createSpan({ cls: "dashboard-sortable-arrow" });
  th.addEventListener("click", () => toggleSort(i));
  th.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " " || e.key === "Spacebar") {
      e.preventDefault();
      toggleSort(i);
    }
  });
});

const tbody = table.createEl("tbody");

let state = {
  sortIdx: -1,
  sortDir: 1,
  items: items.slice(),
  chipValue: "",
  extraValues: {},   // per-channel selected value for `extraFilters`
  searchQuery: "",   // populated either from local <input> or via `searchChannel`
};

// Hydrate from any pre-existing global filter set by another block on the page.
if (eventChannel) {
  const initial = window.__dashboardFilters && window.__dashboardFilters[eventChannel];
  if (initial) state.chipValue = String(initial);
}
for (const f of extras) {
  const v = window.__dashboardFilters && window.__dashboardFilters[f.channel];
  if (v) state.extraValues[f.channel] = String(v);
}
if (searchChannel) {
  const v = window.__dashboardFilters && window.__dashboardFilters[searchChannel];
  if (v) state.searchQuery = String(v).trim().toLowerCase();
}

function cmp(a, b) {
  // Nulls sort last; raw numbers (from sortValues) compare directly; otherwise
  // fall back to numeric-aware string collation.
  if (a == null && b == null) return 0;
  if (a == null) return 1;
  if (b == null) return -1;
  if (typeof a === "number" && typeof b === "number") return a - b;
  const an = parseFloat(a), bn = parseFloat(b);
  const aIsNum = !isNaN(an) && /^-?\d+(\.\d+)?$/.test(a);
  const bIsNum = !isNaN(bn) && /^-?\d+(\.\d+)?$/.test(b);
  if (aIsNum && bIsNum) return an - bn;
  return String(a).localeCompare(String(b), undefined, { numeric: true, sensitivity: "base" });
}

function render() {
  // Source of the query depends on whether a local input or a shared
  // searchChannel is wired up. Local wins when both exist (defensive).
  const q = search ? search.value.trim().toLowerCase() : state.searchQuery;
  let data = state.items;
  if (state.chipValue) {
    const want = state.chipValue.toLowerCase();
    data = data.filter(it => it.chipValue.toLowerCase() === want);
  }
  // AND across every active extra-filter channel.
  for (const f of extras) {
    const want = (state.extraValues[f.channel] || "").toLowerCase();
    if (!want) continue;
    data = data.filter(it => (it.extraValues[f.channel] || "").toLowerCase() === want);
  }
  if (q) {
    data = data.filter(it => it.plainCells.some(c => c.toLowerCase().includes(q)));
  }
  if (state.sortIdx >= 0) {
    data = data.slice().sort(
      (a, b) => state.sortDir * cmp(
        a.sortValues[state.sortIdx] ?? a.plainCells[state.sortIdx],
        b.sortValues[state.sortIdx] ?? b.plainCells[state.sortIdx]
      )
    );
  }
  tbody.empty();
  for (const it of data) {
    const tr = tbody.createEl("tr");
    if (it.chipValue) tr.setAttribute("data-chip", it.chipValue);
    for (const cell of it.row) {
      const td = tr.createEl("td");
      td.innerHTML = cell == null ? "" : String(cell);
    }
  }
  count.setText(`${data.length} of ${state.items.length}`);
  headRow.querySelectorAll(".dashboard-sortable-th").forEach((th, idx) => {
    const arrow = th.querySelector(".dashboard-sortable-arrow");
    if (idx === state.sortIdx) {
      arrow.setText(state.sortDir > 0 ? " ▲" : " ▼");
      th.setAttribute("data-sorted", state.sortDir > 0 ? "asc" : "desc");
      th.setAttribute("aria-sort", state.sortDir > 0 ? "ascending" : "descending");
    } else {
      arrow.setText("");
      th.removeAttribute("data-sorted");
      th.setAttribute("aria-sort", "none");
    }
  });
}

function toggleSort(i) {
  if (state.sortIdx === i) state.sortDir = -state.sortDir;
  else { state.sortIdx = i; state.sortDir = 1; }
  render();
}

// Debounce keystrokes so a large table doesn't re-render per character.
let searchTimer = null;
if (search) search.addEventListener("input", () => {
  window.clearTimeout(searchTimer);
  searchTimer = window.setTimeout(render, 125);
});

// Dataview can replace a container without any filter event ever firing.
// Observe that lifecycle so document listeners are removed immediately (belt
// and braces on top of the per-listener `isConnected` guards below).
const cleanups = [];
const dispose = () => {
  window.clearTimeout(searchTimer);
  for (const cleanup of cleanups.splice(0)) cleanup();
};
const lifecycle = new MutationObserver(() => {
  if (!root.isConnected) {
    lifecycle.disconnect();
    dispose();
  }
});
lifecycle.observe(document.body, { childList: true, subtree: true });

// Cross-block search channel — refilter when a shared search input above
// the dashboard dispatches `dashboard-filter:<searchChannel>`. Self-cleaning.
if (searchChannel) {
  const evt = `dashboard-filter:${searchChannel}`;
  const handler = (ev) => {
    if (!root.isConnected) {
      document.removeEventListener(evt, handler);
      return;
    }
    state.searchQuery = String((ev.detail && ev.detail.value) || "").trim().toLowerCase();
    render();
  };
  document.addEventListener(evt, handler);
  cleanups.push(() => document.removeEventListener(evt, handler));
}

// Cross-block channel — refilter on chip changes from a shared chip strip.
// Self-cleaning: the listener removes itself once dv.container is detached
// (which happens whenever Dataview re-runs the block).
if (eventChannel) {
  const evt = `dashboard-filter:${eventChannel}`;
  const handler = (ev) => {
    if (!root.isConnected) {
      document.removeEventListener(evt, handler);
      return;
    }
    state.chipValue = String((ev.detail && ev.detail.value) || "");
    render();
  };
  document.addEventListener(evt, handler);
  cleanups.push(() => document.removeEventListener(evt, handler));
}

// One self-cleaning listener per extra channel (e.g. a second chip strip
// that ANDs with the primary theme strip).
for (const f of extras) {
  const evt = `dashboard-filter:${f.channel}`;
  const handler = (ev) => {
    if (!root.isConnected) {
      document.removeEventListener(evt, handler);
      return;
    }
    state.extraValues[f.channel] = String((ev.detail && ev.detail.value) || "");
    render();
  };
  document.addEventListener(evt, handler);
  cleanups.push(() => document.removeEventListener(evt, handler));
}

render();
