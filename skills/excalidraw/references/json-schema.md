# Excalidraw JSON Schema

Load before generating or validating a raw `.excalidraw` scene, or when a text element's font, an image reference, or the scene wrapper needs to be correct.

Element-type and font-map facts below are **source-code tier (observed)**: they come from the Excalidraw TypeScript source as of commit `fbff832` (2026-07-08), not a published stable spec. Re-check against the installed Excalidraw version if exact fidelity matters. The scene-wrapper keys are from Excalidraw's maintainer JSON-schema doc. See `## References`.

## Scene wrapper

A standalone `.excalidraw` file is plaintext JSON with a fixed set of top-level keys. This is also the payload that the Obsidian `.excalidraw.md` host file stores in compressed form (see `references/file-format.md`).

| Key | Value | Role |
|-----|-------|------|
| `type` | `"excalidraw"` (string literal) | schema-type discriminator |
| `version` | number | schema version for the whole file (doc example: `2`) — **not** the per-element `version` counter below |
| `source` | `"https://excalidraw.com"` (or the app/plugin URL) | originating application |
| `elements` | array of element objects | the ordered canvas content |
| `appState` | object | editor state (open-ended; e.g. `gridSize`, `viewBackgroundColor`) |
| `files` | object keyed by fileId | binary data for `image` elements |

A clipboard copy uses `type: "excalidraw/clipboard"` and keeps only `elements` and `files` (no `version`/`source`/`appState`).

`files` entries are keyed by a fileId hash; each carries `mimeType`, `id`, `dataURL` (base64), `created`, and `lastRetrieved` (epoch-ms). An `image` element references a fileId into this object — the element holds the reference and metadata, the bytes live in `files`.

## Element types

Every entry in `elements[]` is a flat, JSON-serializable object with a discriminating `type` string. The `ExcalidrawElement` union (observed, commit `fbff832`):

| `type` string(s) | Element | Notable extra properties |
|------------------|---------|--------------------------|
| `selection`, `rectangle`, `diamond`, `ellipse` | generic | none beyond the base |
| `text` | text | `fontSize`, `fontFamily` (numeric — see font map), `text`, `originalText`, `textAlign`, `verticalAlign`, `containerId`, `autoResize`, `lineHeight` |
| `line`, `arrow` | linear | `points`, `startBinding`, `endBinding`, `startArrowhead`, `endArrowhead` |
| `arrow` | arrow (linear subtype) | adds `elbowed` (boolean) |
| `freedraw` | freehand | `points`, `pressures`, `simulatePressure`, `strokeOptions` |
| `image` | image | `fileId` (`FileId \| null`), `status` (`"pending" \| "saved" \| "error"`), `scale`, `crop` |
| `frame`, `magicframe` | frame | `name` (`string \| null`) |
| `iframe`, `embeddable` | embedded content | (iframe carries optional `customData.generationData`) |

Common shape roles for diagram authoring: `rectangle` = processes/components, `ellipse` = entry/exit or external systems, `diamond` = decisions, `arrow` = connections, `line` = non-arrow connections, `text` = labels, `frame` = grouping containers.

## Common properties

All elements share `_ExcalidrawElementBase`:

| Property | Type | Description |
|----------|------|-------------|
| `id` | string | Unique identifier |
| `type` | string | Element type (see table above) |
| `x`, `y` | number | Position in pixels |
| `width`, `height` | number | Size in pixels |
| `angle` | number | Rotation in radians |
| `strokeColor` | string | Border color (hex) |
| `backgroundColor` | string | Fill color (hex or `"transparent"`) |
| `fillStyle` | string | `"hachure"`, `"cross-hatch"`, `"solid"`, `"zigzag"` |
| `strokeWidth` | number | 1, 2, or 4 |
| `strokeStyle` | string | `"solid"`, `"dashed"`, `"dotted"` |
| `roughness` | number | 0 (smooth), 1 (default), 2 (rough) |
| `opacity` | number | 0–100 |
| `roundness` | object \| null | corner rounding (see below) |
| `seed` | number | roughjs shape seed |
| `version` | integer | per-element mutation counter (distinct from scene `version`) |
| `versionNonce` | integer | regenerated each change; breaks `version` ties in collaboration |
| `index` | string \| null | fractional-index ordering string for multiplayer |
| `isDeleted` | boolean | tombstone flag |
| `groupIds` | array | group membership |
| `frameId` | string \| null | owning frame |
| `boundElements` | array \| null | bound children (e.g. bound text, arrows) |
| `updated` | number | last-change epoch-ms |
| `link`, `locked` | string \| null, boolean | hyperlink and lock state |

## Text-specific properties

| Property | Description |
|----------|-------------|
| `text` | The display text |
| `originalText` | Pre-wrap text (usually same as `text`) |
| `fontSize` | Size in pixels (16–20 recommended for diagram labels) |
| `fontFamily` | Numeric font id — see font map below; default `5` (Excalifont) |
| `textAlign` | `"left"`, `"center"`, `"right"` |
| `verticalAlign` | `"top"`, `"middle"`, `"bottom"` |
| `containerId` | ID of parent shape for bound text |
| `autoResize`, `lineHeight` | auto-resize flag and line-height multiplier |

## Font-family map

`fontFamily` is an **integer id, not a CSS font string**. The `FONT_FAMILY` constant (observed, `packages/common/src/constants.ts`, commit `fbff832`):

| id | font | id | font |
|----|------|----|------|
| 1 | Virgil | 6 | Nunito |
| 2 | Helvetica | 7 | Lilita One |
| 3 | Cascadia | 8 | Comic Shanns |
| 4 | *(absent — see below)* | 9 | Liberation Sans |
| 5 | **Excalifont (default)** | 10 | Assistant |

- Nine ids are active: `1, 2, 3, 5, 6, 7, 8, 9, 10`. Id `4` is deliberately skipped (historically Assistant / Obsidian custom font); the gap is preserved for backward compatibility, not reused.
- `DEFAULT_FONT_FAMILY = 5` (Excalifont). Write `fontFamily: 5` for text with no explicit font, or to mirror the app default.
- Internal fallback ids (`Xiaolai` = 100, generic sans-serif = 998, monospace = 999, `Segoe UI Emoji` = 1000) are **not user-selectable** — never write these as an element's `fontFamily`.
- Treat `5 = Excalifont` as the reliable anchor; re-verify the fuller map against the installed Excalidraw version if precise fidelity matters.

## Arrow-specific properties

| Property | Description |
|----------|-------------|
| `points` | Array of `[x, y]` coordinates |
| `startBinding` | Binding to start shape (see below) |
| `endBinding` | Binding to end shape |
| `startArrowhead` | `null` or an `Arrowhead` value (union below) |
| `endArrowhead` | `null` or an `Arrowhead` value (union below) |
| `elbowed` | boolean (arrow subtype) — orthogonal elbow routing |

The `Arrowhead` union (observed, `packages/element/src/types.ts`, commit `fbff832`) is: `"arrow"`, `"bar"`, `"circle"`, `"circle_outline"`, `"triangle"`, `"triangle_outline"`, `"diamond"`, `"diamond_outline"` (plus a `CardinalityArrowhead` group not enumerated here). Either endpoint may also be `null` for no head. Note `"dot"` is **not** a value in this union — do not write it; older tooling that emitted `"dot"` is stale against this commit.

## Binding format

```json
{ "elementId": "shapeId", "focus": 0, "gap": 2 }
```

## Rectangle roundness

```json
"roundness": { "type": 3 }
```

## References

Cited paths are repo-root-relative. The scene-wrapper keys are from Excalidraw's maintainer JSON-schema documentation; element-type and font-map facts are source-code tier (`observed`), pinned to Excalidraw commit `fbff832` (2026-07-08).

- Excalidraw JSON schema: scene wrapper (`type`/`version`/`source`/`elements`/`appState`/`files`), clipboard shape, `files` entry fields.
- Excalidraw element types: `_ExcalidrawElementBase` common properties and the `ExcalidrawElement` type union (`packages/element/src/types.ts`, commit `fbff832`).
- Excalidraw font map: `FONT_FAMILY` constant, the id-4 gap, and `DEFAULT_FONT_FAMILY = 5` (`packages/common/src/constants.ts`, commit `fbff832`).
