# Rendering from a precomputed manifest

How to get heavy derivation off the render path, and what the resulting snapshot semantics oblige the page to say. Read when a block would otherwise scan the vault or read many files live (Design Principle 9).

## Precompute manifest, render from JSON

A `dataviewjs` block runs on every note open **and every vault metadata change**, so any scanning it does is paid again and again. When a block's work is identical every render and independent of what the reader is viewing — a whole-vault `dv.pages("")` tag count, an `adapter.read` of every file to size a column, a role↔skill wiring graph — move it into a build step that writes a small JSON manifest, and render from that. (Design Principle 9.)

**Build step** — a script that already runs when your vault is built (Python, Node, a scheduled job, whatever fits): walk the files once, emit `<dashboard-dir>/<name>.json` with a `generated_at` stamp.

**Render block** — read the manifest, degrade all-or-nothing if it's missing:

```dataviewjs
let data;
try {
  data = JSON.parse(await app.vault.adapter.read("<path>/<name>.json"));
} catch (e) {
  dv.paragraph("_No manifest yet — run_ `<your refresh command>` _to generate one._");
  return;   // top-level return is legal — the block body is an async function
}
// … render from `data`: map rows, feed the sortable view, build stat cards …

// Surface freshness so a stale snapshot is visible, not silent:
const generated = dv.luxon.DateTime.fromISO(data.generated_at || "").setLocale("en-GB");
const generatedText = generated.isValid ? generated.toFormat("d LLL yyyy, HH:mm") : "unknown";
dv.paragraph(`_Generated ${generatedText} · refresh with_ \`<your refresh command>\``);
```

**Tradeoff — snapshot, not live.** The dashboard now shows the last build; a note added since won't appear until the next refresh. That's the same model as any generated index — make it honest by showing `generated_at` and the refresh command (above), and by using the all-or-nothing fallback rather than a per-item live-read fallback (a per-item fallback silently reintroduces the cost the moment the manifest is stale). In exchange, the block stops re-executing on unrelated vault edits and each render is a single small read.

**When to precompute vs. stay live:** precompute when the block scans the whole vault, reads many files, or does O(files) work every render, or when several sibling blocks would each repeat the same scan. Stay live for a handful of `dv.pages('"one-folder"')` counts where freshness matters more than the cost.

**When many blocks on a page need the same data,** each block reads the one manifest independently (a small JSON read is cheap) — that still beats each block re-deriving from a vault scan, and keeps the blocks decoupled.

---
