# Cell recipes

What goes *inside* a table cell: link builders, multi-value stacking, value pills, the status-glyph vocabulary, and honest existence signals. Read when deciding how a single cell renders.

The reusable building blocks for an Obsidian dashboard. Each recipe is self-contained: drop into a ` ```dataviewjs ` block, point at your data, render.

All snippets assume:

- `cssclasses: [dashboard]` in the page frontmatter.
- `css-template.css` installed as a snippet and enabled.
- `sortable-view.js` saved at a known vault path (substitute `<sortable-path>` below with that path, e.g. `_views/sortable`).

The link/HTML cell builders every block reuses live in **Common cell builders** below — keep those definitions at the top of any block emitting HTML cells.

---

## Common cell builders

The link builders and the HTML-stripper that most row builders reuse. Keep these at the top of any `dataviewjs` block that emits HTML cells. All are **string** builders — they concatenate into a cell's `innerHTML`, including the sortable view's cells (which are all `innerHTML`).

```js
// Text and quoted attributes are data; callers pass unescaped strings.
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, c => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[c]);

// Internal link (Obsidian binds click on .internal-link[data-href]).
const link = (path, label) =>
  `<a data-href="${esc(path)}" href="${esc(path)}" class="internal-link">${esc(label)}</a>`;

// External link (off-vault http(s) destinations: GitHub, vendor docs, etc.).
const xlink = (url, label) =>
  `<a href="${esc(url)}" target="_blank" rel="noopener" class="external-link">${esc(label)}</a>`;

// Off-vault FILE link (a target outside the vault — a project folder, a config
// file on disk). The internal-link/data-href pattern can't resolve it; use an
// absolute file:// URI + .external-link. fileUri joins a base dir + relative
// path (rel = "" links the base dir itself).
function fileUri(base, rel = "") {
  const root = String(base).replace(/\\/g, "/");
  if (!/^(?:[A-Za-z]:\/|\/)/.test(root)) {
    throw new Error("fileUri requires an absolute base path");
  }
  const path = rel ? root.replace(/\/+$/, "") + "/" + String(rel).replace(/\\/g, "/") : root;
  // Encode path segments, preserving only drive-colon and UNC host syntax.
  const parts = path.split("/").map(encodeURIComponent);
  if (/^[A-Za-z]:\//.test(path)) parts[0] = path.slice(0, 2);
  return path.startsWith("//")
    ? new URL("file://" + parts.slice(2).join("/")).href
    : new URL("file:///" + parts.join("/").replace(/^\/+/, "")).href;
}
const flink = (base, rel, label) =>
  xlink(fileUri(base, rel), label);

// Inert parsing decodes entities once, retaining literal <...> in labels.
function plain(html) {
  const template = document.createElement("template");
  template.innerHTML = String(html ?? "");
  for (const el of template.content.querySelectorAll("*")) {
    el.prepend(" ");
    el.append(" ");
  }
  return template.content.textContent.replace(/\s+/g, " ").trim();
}
```

Link labels are literal text, never nested HTML. Compose intentional cell markup around the returned anchor. `plain()` decodes entities for sorting, search, and chip matching; use the same helper in row builders and the sortable view. URLs must be appropriate destinations chosen by the caller; escaping protects HTML syntax, not URL scheme policy. `fileUri` accepts native absolute paths (drive, POSIX, or UNC), with an optional relative child path; pass raw paths, not pre-encoded URIs.

**`file://` links open from `innerHTML` — the click handler is delegated.** Obsidian catches clicks on `a.external-link` at the container, so an absolute `file:///…` anchor opens the target in the OS whether it was set via `innerHTML` (the `flink` string above, incl. inside a sortable-view cell) or built with `createEl`. The one thing that does **not** open is a **relative** `<a href>` — always build an absolute `file:///` URI (that's what `fileUri` enforces).

`createEl` is an equivalent alternative, not a requirement: when you're already assembling a cell or panel as DOM nodes (a hand-built table, a master-detail panel), append the anchor rather than concatenating a string — same result.

```js
// DOM-append variant — for cells/panels you're already building with createEl.
const extFileLink = (parent, base, rel, label) =>
  parent.createEl("a", {
    text: label, cls: "external-link",
    href: fileUri(base, rel),
    attr: { target: "_blank", rel: "noopener" },
  });
```

**When to use:** every dashboard emitting link cells loads `link`/`xlink`/`plain`. Use `flink` for off-vault targets in string-built cells (the common case — sortable-view rows included); reach for `extFileLink` only when the surrounding cell is already built as DOM.

---

## Multi-line cell helper (stack scalar / array values uniformly)

YAML and Dataview frontmatter fields can be scalar or list-valued depending on the file. Use a single `stack()` helper so every cell that *could* become a list renders one entry per line when that happens — without per-cell branching.

```js
// Scalar values pass through unchanged so chip filters' plain-text
// exact-match still hits. Arrays of two-or-more land in a vertical
// stack; single-element arrays unwrap to scalar.
function stack(value) {
  if (value == null) return "";
  if (Array.isArray(value)) {
    if (value.length === 0) return "";
    if (value.length === 1) return String(value[0]);
    return `<div class="dashboard-role-stack">${
      value.map(v => `<span>${String(v)}</span>`).join("")
    }</div>`;
  }
  return String(value);
}

// In the row builder:
rows.push([
  link(item.path, item.name),
  stack(item.theme),         // scalar today, list-safe forever
  stack(item.pipeline.input),
  stack(item.pipeline.runs),
]);
```

CSS for the wrapper (already present in this skill's `css-template.css` under the role-stack rule — reuse or alias):

```css
.dashboard .dashboard-role-stack {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
}
```

**When to use:** every catalogue / index table cell whose source field is a YAML value the author can legitimately make a list (themes, modes, triggers, owners). Set the convention proactively at table-build time so future frontmatter changes don't require dashboard edits.

**Don't use on chip-filter source columns** without also updating the chip filter — `plain()` extracts the concatenated text from a stacked cell, which won't match a single chip value. If a column drives a chip filter *and* might go multi-value, pass the per-row chip value via `rowChipValues` (canonical value) and let the visible cell stack.

---

## Tagged value pills (score, grade, status)

Small inline pill carrying a value plus a state-driven colour: `74 C` (score), `90d` (age), `🟢 owned` (source).

```js
function gradeClass(grade) {
  if (!grade) return "info";
  if (grade.startsWith("A") || grade.startsWith("B")) return "ok";
  if (grade.startsWith("C")) return "warn";
  return "crit";
}

function scorePill(score, grade) {
  if (score == null) return `<span class="dashboard-pill dashboard-pill--na">—</span>`;
  const cls = gradeClass(grade);
  return `<span class="dashboard-pill dashboard-pill--${cls}">${score} ${grade}</span>`;
}

// In the row builder:
const cell = scorePill(item.score, item.grade);
```

**When to use:** any column whose value carries an implicit state. Use sparingly — one or two coloured columns per table at most, otherwise the table goes carnival.

---

## Status palette (which glyph means what)

A small fixed vocabulary keeps every status column on the dashboard legible at a glance. Explain each glyph with a word beside it, hover text or the callout legend, and reuse the same glyphs everywhere.

| Semantic | Glyph | Notes |
|---|---|---|
| **owned / active** | `🟦` | Blue square. Use for the "primary / under your authorship" state. |
| **external / passive / vendor-locked** | gray inline-block swatch (recipe below) | Visually neutral; never reads as alarm. |
| **missing / critical / lint violation** | `🔴` | Reserve for actual failure; not a soft "needs attention". |
| **warning / partial** | `🟠` | Mid-tier issue (e.g. no items declared, but no broken refs). |
| **thin / informational debt** | `📝` | Soft signal — present-but-shallow content. |
| **info / neutral** | `🔵` | Optional fourth severity tier when a column needs it. |
| **not applicable / exempt** | `—` (em dash) | Render plain text; no glyph. |

**Don't introduce new colours without documenting the semantic.** Purple, orange, brown, yellow squares all exist in the emoji palette but a reader cannot guess their meaning. Pick from the vocabulary above, and explain any new marker a genuinely new state needs.

### Gray external swatch (inline-block, size-matched to 🟦)

The closest neutral large-square in Unicode is `⬜`, which most fonts render slightly larger and outlined rather than filled. Use a CSS-styled inline-block span instead so the size and fill match the colored emoji squares.

```js
// Reusable swatch constant (drop near the top of any dataviewjs block).
const EXT_SWATCH = `<span style="display:inline-block;width:0.95em;height:0.95em;background:#c0c0c0;border-radius:2px;vertical-align:-0.15em;margin:0 0.15em"></span>`;
```

When the swatch sits in a **filterable cell** (the cell is matched against a chip's `data-chip-value` via the sortable view's `plain()` extraction), the swatch alone produces an empty plain-text — no match. Pair it with an offscreen hidden text token:

```js
// Filter-friendly cell: visible swatch + offscreen text token that the
// chip filter's exact-match comparison can hit.
const EXT_CELL = EXT_SWATCH +
  `<span style="position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden">external</span>`;
```

The chip's `data-chip-value` then matches the plain-text "external", not the glyph.

**Symmetric margins.** Set `margin: 0 0.15em` on the swatch so left/right spacing matches the natural side-bearing of emoji glyphs in adjacent rows.

**When one property varies by configuration scope** — enabled per environment, resolved per profile — a single glyph cannot answer for every scope. Use the per-scope pill stack in `recipes-scope-pills.md` instead.

---

## Honest-signal link cell ("X exists?" → render X's name)

For columns that answer "is the backing artifact declared?", render the actual artifact name as a link when present, and reserve the failure glyph for genuine absence. Avoid generic positive indicators (`🟢`, `✓`) — they hide bad pointers (broken paths, wrong artifact kind) that a real link would expose.

```js
// background: in frontmatter may be a path string, a Dataview-parsed
// wikilink Link object, or a list of either. Normalize and render.
function backingCell(bg) {
  const list = bg == null ? [] : (Array.isArray(bg) ? bg : [bg]);
  if (list.length === 0) {
    return `<span title="no backing declared — lint violation">🔴</span>`;
  }
  const links = [];
  for (const entry of list) {
    let path, label;
    if (entry && typeof entry === "object" && entry.path) {
      path = entry.path;
      label = entry.display || entry.path.split("/").pop().replace(/\.md$/, "");
    } else {
      path = String(entry);
      label = path.split("/").pop().replace(/\.md$/, "");
    }
    links.push(`<a data-href="${esc(path)}" href="${esc(path)}" class="internal-link" title="backing: ${esc(path)}">${esc(label)}</a>`);
  }
  return `<span class="dashboard-backing-links">${links.join(", ")}</span>`;
}
```

**When to use:** any column expressing "does this artifact have a declared backing reference" — wiki articles, design docs, ADRs, audit reports, parent specs. The principle generalizes beyond backing fields: any "does X exist?" column should prefer rendering X's name (or the count of Xs as a click-through) over a generic positive checkmark.

**Faint/unresolved style.** If the declared path doesn't exist on disk yet (forward-pointer pattern), let Obsidian apply its native `is-unresolved` class. The link itself signals the gap; no extra glyph needed.

---
