---
name: excalidraw
description: >
  Use when a system, architecture, method, or concept needs an Excalidraw
  diagram, especially Obsidian-compatible .excalidraw.md drawings. Trigger
  when relationships, causality, evidence artifacts, or spatial structure
  must carry the argument. Not for standalone HTML/SVG diagrams
  (diagram-design), Mermaid in Markdown (markdown-mermaid-writing), or data
  charts.
theme: visual-design
version: v0.2.1
---

# Excalidraw Creator

## Scope

Create or revise Excalidraw diagrams as visual arguments. Applies to diagram structure, visual vocabulary, color source, JSON scene generation, Obsidian-compatible file wrapping, and render/validate loops; file rendering and dependency setup stay in README/build tooling.

## Non-Goals

- Use `markdown-mermaid-writing` for text-native Mermaid diagrams embedded in Markdown docs.
- Use `diagram-design` for a standalone HTML or SVG diagram. Choose this skill when the deliverable is an editable Excalidraw drawing or the request names Excalidraw.
- Use `data-visualization` when the deliverable is an analytical chart from data.
- Use `scientific-slides` when the main deliverable is slide structure, and the writing skill for that document when it is prose.
- Skip decorative art or brand exploration unless the request has an information-design goal.

## Operating Rules

- Read `references/color-palette.md` before choosing fills, strokes, text colors, and evidence artifact styling.
- Use diagrams to argue visually, not to arrange boxed text. The structure should communicate relationships, causality, hierarchy, or transformation.
- Match diagram depth to the task. Simple conceptual work can stay abstract; technical architecture and tutorial diagrams need concrete evidence artifacts.
- Research actual specifications before drawing technical systems, protocols, APIs, data formats, or framework integrations.
- Prefer free-floating labels unless a container carries meaning, groups related elements, or receives arrows.
- Use Excalifont as the default font for diagram text unless the user or target style explicitly asks for a different font.
- Connect every arrow endpoint to its source and target shape. After moving or resizing shapes, recompute arrow endpoints and verify alignment before handoff.
- Do not add footnotes, explanatory notes, or legend-like caveats inside the diagram by default. Put caveats in surrounding prose unless the user explicitly asks for an in-diagram legend or note. Subtitles and lane titles also belong outside the canvas when the spatial structure already carries the argument.
- In Obsidian vaults, deliver the final editable drawing as `.excalidraw.md` with Excalidraw plugin frontmatter and a `compressed-json` drawing block. Use raw `.excalidraw` JSON only as a temporary render artifact or when the user explicitly asks for raw Excalidraw JSON.
- Render or inspect the file before completion whenever the renderer is set up; `references/json-rendering.md` says what to do when it is not.

## Workflow

1. Determine whether the diagram is simple/conceptual or comprehensive/technical.
2. Load only the references needed for that decision, starting with `references/diagram-principles.md`.
3. Map concepts to spatial patterns, visual hierarchy, evidence artifacts, and color semantics.
4. Generate valid `.excalidraw` JSON with stable element IDs, readable text, and intentional connectors.
5. Render or view the JSON scene, fix layout defects, and repeat until the visual structure carries the argument.
6. Wrap the finished scene in the target file format from `references/file-format.md`; for this vault, default to `.excalidraw.md`.
7. Report the target path, render status, skipped checks, and remaining risk.

## References

- Deciding how deep the diagram goes and what evidence it needs: `references/diagram-principles.md`
- Working through the design before generating JSON, or planning a large or comprehensive diagram: `references/design-workflow.md`
- Matching a concept to a visual pattern, shape, layout or text treatment: `references/visual-patterns.md`
- Choosing fills, strokes, text colors, or evidence artifact styling: `references/color-palette.md`
- Laying out or repairing a flowchart, workflow, pipeline or architecture diagram with boxes, lanes and arrows: `references/flowchart-layout-rules.md`
- Starting a new flowchart from ready geometry and connector recipes: `references/flowchart-template.md`
- Generating or validating a raw scene, or fixing a font, image reference, binding or scene wrapper: `references/json-schema.md`
- Writing the JSON for a text, line, marker, rectangle or arrow element: `references/element-templates.md`
- Choosing between raw `.excalidraw` and Obsidian `.excalidraw.md`, or checking the wrapper: `references/file-format.md`
- Rendering and inspecting a scene, or working without the renderer: `references/json-rendering.md`
- Checking the finished diagram: `references/quality-checklist.md`
- Rendering a raw `.excalidraw` scene to PNG: `scripts/render_excalidraw.py`; it loads `scripts/render_template.html` and the locally built bundle `excalidraw-bundle.js` beside it.
- Wrapping a raw scene as `.excalidraw.md`: `scripts/wrap-obsidian-excalidraw.mjs`
- Setting up the renderer, its dependencies, or its bundle: `README.md`; `build/` holds the pinned npm inputs, which are implementation support, not skill guidance.

## Verification

- Render or view the JSON scene before completion when tooling is available.
- For Obsidian-facing output, confirm the final file is `.excalidraw.md`, contains `excalidraw-plugin: parsed`, and round-trips to valid Excalidraw JSON from its `compressed-json` drawing block.
- Check that the structure still communicates after hiding most labels; revise if boxes merely display text.
- Confirm color choices come from `references/color-palette.md`.
- Validate JSON shape and required Excalidraw fields before handing off the artifact.
- Report skipped rendering or inspection steps and any residual risk.

## Output

- Deliver a valid `.excalidraw.md` file in Obsidian vaults, unless the user explicitly requested raw `.excalidraw` JSON, and name the target path.
- Summarize the diagram argument, evidence artifacts used, render status, and remaining risk.
- Hand off Markdown-native diagrams to `markdown-mermaid-writing` and data charts to `data-visualization`.
