---
name: excalidraw
description: >
  Use when a system, architecture, method, or concept needs an Excalidraw
  diagram, especially Obsidian-compatible .excalidraw.md drawings. Trigger
  when relationships, causality, evidence artifacts, or spatial structure
  must carry the argument. Invoke when Mermaid or charts are not the right
  artifact.
theme: visualization
version: v0.2.1
---

# Excalidraw Creator

## Scope

Create or revise Excalidraw diagrams as visual arguments. Applies to diagram structure, visual vocabulary, color source, JSON scene generation, Obsidian-compatible file wrapping, and render/validate loops; file rendering and dependency setup stay in README/build tooling.

## Non-Goals

- Use `markdown-mermaid-writing` for text-native Mermaid diagrams embedded in Markdown docs.
- Use a data-visualization skill when the deliverable is an analytical chart from data.
- Use a presentation or writing role when the main deliverable is slide structure or prose, not the diagram artifact.
- Skip decorative art or brand exploration unless the request has an information-design goal.
- Treat the role/skill boundary as artifact ownership versus design rules: roles own the assignment; this skill governs the Excalidraw diagram.

## Operating Rules

- Read `references/color-palette.md` before choosing fills, strokes, text colors, and evidence artifact styling.
- Use diagrams to argue visually, not to arrange boxed text. The structure should communicate relationships, causality, hierarchy, or transformation.
- Match diagram depth to the task. Simple conceptual work can stay abstract; technical architecture and tutorial diagrams need concrete evidence artifacts.
- Research actual specifications before drawing technical systems, protocols, APIs, data formats, or framework integrations.
- Prefer free-floating labels unless a container carries meaning, groups related elements, or receives arrows.
- Use Excalifont as the default font for diagram text unless the user or target
  style explicitly asks for a different font.
- Connect every arrow endpoint to its source and target shape. After moving or
  resizing shapes, recompute arrow endpoints and verify alignment before
  handoff.
- Do not add footnotes, explanatory notes, or legend-like caveats inside the
  diagram by default. Put caveats in surrounding prose unless the user
  explicitly asks for an in-diagram legend or note. Subtitles and lane titles
  also belong outside the canvas when the spatial structure already carries
  the argument.
- In Obsidian vaults, deliver the final editable drawing as `.excalidraw.md` with Excalidraw plugin frontmatter and a `compressed-json` drawing block. Use raw `.excalidraw` JSON only as a temporary render artifact or when the user explicitly asks for raw Excalidraw JSON.
- Render or inspect the file before completion whenever local tooling is available.

## Workflow

1. Determine whether the diagram is simple/conceptual or comprehensive/technical.
2. Load only the references needed for that decision, starting with `references/diagram-principles.md`.
3. Map concepts to spatial patterns, visual hierarchy, evidence artifacts, and color semantics.
4. Generate valid `.excalidraw` JSON with stable element IDs, readable text, and intentional connectors.
5. Render or view the JSON scene, fix layout defects, and repeat until the visual structure carries the argument.
6. Wrap the finished scene in the target file format from `references/file-format.md`; for this vault, default to `.excalidraw.md`.
7. Report the target path, render status, skipped checks, and remaining risk.

## References

- `references/color-palette.md` — single source of truth for fills, strokes, text colors, and evidence artifact styling.
- `references/diagram-principles.md` — philosophy, depth assessment, research mandate, evidence artifacts, multi-zoom architecture, and container discipline.
- `references/design-workflow.md` — step-by-step design process and large/comprehensive diagram strategy.
- `references/visual-patterns.md` — pattern library, shape meaning, color semantics, aesthetics, layout, and text rules.
- `references/flowchart-layout-rules.md` — reusable flowchart readability rules for density, subsystem sizing, text centering, spacing, connector consistency, and validation.
- `references/flowchart-template.md` — concrete Excalidraw flowchart template recipe with default geometry, row patterns, text math, and connector templates.
- `references/file-format.md` — raw `.excalidraw` versus Obsidian `.excalidraw.md`, default target format, and wrapper validation.
- `references/json-rendering.md` — render commands, validation loop, and setup notes.
- `references/json-schema.md` — Excalidraw element types, common fields, text fields, arrows, bindings, and roundness.
- `references/element-templates.md` — copy-paste JSON templates for text, lines, markers, rectangles, bound text, and arrows.
- `references/quality-checklist.md` — final checklist for depth, evidence, conceptual clarity, structure, technical validity, and visual validation.
- `README.md` — renderer setup, dependencies, and operational build instructions.
- `build/` — local renderer tooling; treat it as implementation support, not skill guidance.

## Verification

- Render or view the JSON scene before completion when tooling is available.
- For Obsidian-facing output, confirm the final file is `.excalidraw.md`, contains `excalidraw-plugin: parsed`, and round-trips to valid Excalidraw JSON from its `compressed-json` drawing block.
- Check that the structure still communicates after hiding most labels; revise if boxes merely display text.
- Confirm color choices come from `references/color-palette.md`.
- Validate JSON shape and required Excalidraw fields before handing off the artifact.
- Report skipped rendering or inspection steps and any residual risk.
- Use `skill-maintenance` for future score-only reviews, behavioral checks, or remediation backlogs for this skill.

## Output

- Deliver a valid `.excalidraw.md` file in Obsidian vaults, unless the user explicitly requested raw `.excalidraw` JSON, and name the target path.
- Summarize the diagram argument, evidence artifacts used, render status, and remaining risk.
- Hand off Markdown-native diagrams to `markdown-mermaid-writing` and data charts to the relevant visualization skill.
