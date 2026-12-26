# Excalidraw File Format

Use this reference after the diagram scene is designed and before final handoff.

## Default target format

In this brain repo and other Obsidian vaults, the final editable artifact should be:

```text
<name>.excalidraw.md
```

This is the current Obsidian Excalidraw plugin format. It contains Markdown frontmatter plus a compressed drawing block. Raw `.excalidraw` JSON opens in Obsidian, but the plugin may show a "convert to latest Excalidraw format" prompt.

Use raw `.excalidraw` only when:

- the user explicitly asks for raw Excalidraw JSON;
- the file is a temporary render/input artifact;
- the target environment is Excalidraw web or another non-Obsidian consumer.

## Plugin version — read, do not hard-pin

The `.excalidraw.md` format is **not frozen**: files saved by plugin 2.2.0+ are explicitly not backward compatible with earlier releases. Do not copy a fixed version string into scenes or code. Instead, read the *installed* version at runtime from the vault's plugin manifest:

```text
.obsidian/plugins/obsidian-excalidraw-plugin/manifest.json  →  "version"
```

At the time of writing the current release is `2.25.2` (2025-07-05; minimum Obsidian app 1.8.7) — treat this as a snapshot to verify, not a value to pin. The wrapper script (below) already reads the manifest; prefer it over any literal version in this file.

## Obsidian wrapper shape

The plugin nests all Excalidraw markup under a `# Excalidraw Data` heading, with the compressed scene inside `%%` comment delimiters (which hide it from the Markdown reading view):

````markdown
---
excalidraw-plugin: parsed
tags: [excalidraw]
---
==Switch to EXCALIDRAW VIEW in the MORE OPTIONS menu of this document.==

# Excalidraw Data
## Text Elements
## Element Links
## Embedded Files
%%
## Drawing
```compressed-json
<LZString-compressed scene JSON, chunked at 256 characters>
```
%%
````

The `## Element Links` and `## Embedded Files` headings are part of the documented 2.2.0+ structure; include them (they may be empty) rather than omitting them.

Set the scene `source` to the installed plugin release URL, using the version read from the manifest — for example `https://github.com/zsviczian/obsidian-excalidraw-plugin/releases/tag/<installed-version>`.

## The compression transform

The `## Drawing` payload is the scene wrapper JSON (see `references/json-schema.md`) transformed by this pipeline (observed, from the plugin's `compression-worker.ts`):

1. Serialize the scene to a JSON string.
2. Compress with `LZString.compressToBase64`.
3. Chunk the base64 result into **256-character lines**, separated by `\n\n`.
4. Emit under a fenced block whose language identifier is `compressed-json`.

Decompression reverses this: strip all `\n`/`\r`, then call `LZString.decompressFromBase64`.

## Conversion procedure

1. Build and validate a normal Excalidraw scene object (read the plugin version from the manifest for the `source` URL):

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://github.com/zsviczian/obsidian-excalidraw-plugin/releases/tag/<installed-version>",
  "elements": [],
  "appState": {
    "theme": "light",
    "viewBackgroundColor": "#ffffff",
    "gridSize": null
  },
  "files": {}
}
```

2. Apply the compression transform above (`LZString.compressToBase64` + 256-char chunking).
3. Write the compressed output into the `compressed-json` block.
4. Embed the drawing from Markdown. The plugin's documented embed syntax is `WIDTHxHEIGHT|alignment`:

```markdown
![[path/to/drawing.excalidraw.md|100x100|left]]
```

   Obsidian's generic `|100%` width sizing also works as a local convention, but it is not the plugin's documented embed form.

Use the helper script when available:

```bash
node skills/excalidraw/scripts/wrap-obsidian-excalidraw.mjs \
  artifacts/media/example/example.excalidraw \
  artifacts/media/example/example.excalidraw.md
```

The script reads the installed Obsidian Excalidraw plugin version from `.obsidian/plugins/obsidian-excalidraw-plugin/manifest.json`, in the current folder or else in the vault that `BRAIN_ROOT` names, and reuses the plugin's local `LZString` compressor from `main.js`. It extracts the compressor by slicing the `var LZString=function(){…return i}();` IIFE and re-exporting it, which is resilient to `main.js` reordering across releases — an earlier version keyed on a neighbouring `const unpackExcalidraw` declaration and broke on plugin 2.25.2, where that token moved ahead of the compressor. If a future release renames the IIFE close, update the `endMarker` in the script rather than pinning a version. To hand-edit the raw JSON, the plugin's "Decompress Excalidraw JSON in Markdown View" setting exposes the uncompressed scene; re-enable compression after editing.

## Validation

For `.excalidraw.md` output, verify:

- the file has `excalidraw-plugin: parsed` frontmatter;
- there is exactly one `compressed-json` drawing block;
- the block decompresses to JSON with `type: "excalidraw"`;
- the scene has a non-empty `elements` array;
- the Markdown file embedding the diagram points at `.excalidraw.md`, not raw `.excalidraw`.

If compression tooling is unavailable, deliver raw `.excalidraw` only as a fallback and explicitly report that Obsidian may request conversion.

## References

Cited paths are repo-root-relative. Obsidian file-format and compression facts are from the `obsidian-excalidraw-plugin` repository (release 2.25.2, 2025-07-05); the compression-pipeline details are source-code tier (`observed`).

- Obsidian Excalidraw plugin: `.excalidraw.md` host-file structure, `excalidraw-plugin: parsed` and export frontmatter keys, the `compressed-json` / LZString / 256-char-chunk transform, version-currency and backward-compatibility notes, embed syntax.
