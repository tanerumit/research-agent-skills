# Per-scope state pills

One property, several configuration scopes. Load when a column's value depends on environment, profile, or config scope rather than on the row alone. Cell builders, the status palette, and multi-value stacking: `recipes-cells.md`.

## The pattern

Some properties are facts about the row *in a scope*, not about the row: whether a capability is enabled, which environment ships it, what a per-profile setting resolves to. Two config files routinely answer differently for the same row, so a collapsed single badge is wrong for one scope on every diverging row. Render one pill per scope, stacked so a narrow column stays readable.

Each pill carries the scope, the state, and the *route* — the rule that produced the state. Tint carries the state, so it skims and filters; the route word carries the why; the tooltip names the scope's source file and the entities responsible.

**Declare each scope's marker; do not derive it from the label.** `label.charAt(0)` works until two scopes share a first letter — `Claude`/`Codex`, `dev`/`docker`, `local`/`legacy` — and then two pills render identically. The failure is invisible on the scope set you wrote it for, so spell the marker out, as a whole word when no short form is unambiguous.

```js
// Scope roster: explicit marker per scope, plus its source file for the tooltip.
const SCOPES = [
  { key: "repo", label: "Repo", marker: "R" },
  { key: "user", label: "User", marker: "U" },
];
const scopeSource = new Map((idx.scopes || []).map(s => [s.label, s.source]));

const MODES = {
  direct:   { label: "on",  cls: "on",     route: "explicit", why: "listed in this scope's config" },
  inherited:{ label: "on",  cls: "weak",   route: "inherited", why: "pulled in by something this scope enables" },
  lazy:     { label: "on demand", cls: "lazy", route: "trigger", why: "reachable only when a trigger fires" },
  off:      { label: "—",   cls: "off",    route: "",         why: "this scope does not reach it" },
};
const RANK = { direct: 0, inherited: 1, lazy: 2, off: 3 };
const attr = (s) => String(s).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");

function scopePills(entries) {
  // Absent data is state (Principle 2) — say "unknown" and name the repair
  // rather than defaulting to the innocuous "off".
  if (!entries || !entries.length) {
    return `<span class="dashboard-load dashboard-load--off" title="No data in the manifest — rebuild it">?</span>`;
  }
  const pills = entries.map(e => {
    const m = MODES[e.mode] || MODES.off;
    const s = SCOPES.find(x => x.label === e.scope) || { label: e.scope, marker: e.scope };
    const via = (e.via || []).length ? ` (${e.via.join(", ")})` : "";
    const title = attr(`${s.label} scope — ${m.why}${via}. Source: ${scopeSource.get(e.scope) || "not found"}`);
    const route = m.route ? `<span class="dashboard-load-route">${m.route}</span>` : "";
    return `<span class="dashboard-load dashboard-load--${m.cls}" title="${title}">`
         + `<span class="dashboard-load-scope">${s.marker}</span>${m.label}${route}</span>`;
  });
  return `<div class="dashboard-load-stack">${pills.join("")}</div>`;
}
```

**Sort by state rank, not badge text**, or "on" sorts before "on demand" and the column reads as meaningless. Pass a `sortValues` matrix with the rank in this column and `null` elsewhere — the sortable view falls back to plain text on `null` cells, so other columns keep sorting normally (`recipes-tables.md`). Reduce several scopes to one rank with `Math.min(...entries.map(e => RANK[e.mode] ?? 3))`.

**Give every state a legend entry, including the two authors forget:** the `—` for "not in this scope" and the `?` for stale data (`review-checklist.md`).

**When to use:** any column whose value depends on environment, profile, or config scope. **Don't use** when one scope is authoritative and the rest merely shadow it — that is a single-value column, and a stack of identical pills is noise.

CSS: `css-template.css` § *9a. Per-scope state pills*.
