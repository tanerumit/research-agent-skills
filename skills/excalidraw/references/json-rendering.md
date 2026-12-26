# Json Rendering

## JSON References

Use `references/json-schema.md` for required Excalidraw fields, element types, arrow bindings, and roundness. Use `references/element-templates.md` for copy-paste element templates. Pull colors from `references/color-palette.md` based on each element's semantic purpose. Use `references/file-format.md` after rendering to choose the final handoff format.

---

## Render & Validate

You cannot judge a diagram from JSON alone. After generating or editing the Excalidraw JSON scene, render it to PNG, view the image, and fix what you see in a loop until it is right. This is a core part of the workflow, not a final check.

For Obsidian vault output, render the raw JSON scene first, then wrap the final scene as `.excalidraw.md` using `references/file-format.md`. The renderer consumes JSON scenes; the Obsidian wrapper is the final editable artifact.

### How to Render

Run the renderer from this skill's directory, the one holding `SKILL.md`. Runtimes link that directory under different paths, so resolve it rather than assuming one:

```bash
python <skill-dir>/scripts/render_excalidraw.py <path-to-scene.excalidraw>
```

This outputs a PNG next to the raw `.excalidraw` scene file. Then use the **Read tool** on the PNG to actually view it. If the final deliverable is `.excalidraw.md`, keep the raw `.excalidraw` scene only as a temporary render artifact unless the user asks to retain it.

The renderer spins up a local HTTP server on `127.0.0.1` and points headless Chromium at the locally built `excalidraw-bundle.js` next to it. No esm.sh round-trip, so renders take a couple of seconds instead of minutes (or timing out).

### The Loop

After generating the initial JSON, run this cycle:

**1. Render & View** — Run the render script, then Read the PNG.

**2. Audit against your original vision** — Before looking for bugs, compare the rendered result to what you designed in Steps 1-4. Ask:
- Does the visual structure match the conceptual structure you planned?
- Does each section use the pattern you intended (fan-out, convergence, timeline, etc.)?
- Does the eye flow through the diagram in the order you designed?
- Is the visual hierarchy correct — hero elements dominant, supporting elements smaller?
- For technical diagrams: are the evidence artifacts (code snippets, data examples) readable and properly placed?

**3. Check for visual defects:**
- Text clipped by or overflowing its container
- Text or shapes overlapping other elements
- Arrows crossing through elements instead of routing around them
- Arrows landing on the wrong element or pointing into empty space
- Labels floating ambiguously (not clearly anchored to what they describe)
- Uneven spacing between elements that should be evenly spaced
- Sections with too much whitespace next to sections that are too cramped
- Text too small to read at the rendered size
- Overall composition feels lopsided or unbalanced

**4. Fix** — Edit the JSON to address everything you found. Common fixes:
- Widen containers when text is clipped
- Adjust `x`/`y` coordinates to fix spacing and alignment
- Add intermediate waypoints to arrow `points` arrays to route around elements
- Reposition labels closer to the element they describe
- Resize elements to rebalance visual weight across sections

**5. Re-render & re-view** — Run the render script again and Read the new PNG.

**6. Repeat** — Keep cycling until the diagram passes both the vision check (Step 2) and the defect check (Step 3). Typically takes 2-4 iterations. Don't stop after one pass just because there are no critical bugs — if the composition could be better, improve it.

### When to Stop

The loop is done when:
- The rendered diagram matches the conceptual design from your planning steps
- No text is clipped, overlapping, or unreadable
- Arrows route cleanly and connect to the right elements
- Spacing is consistent and the composition is balanced
- You'd be comfortable showing it to someone without caveats

### When the renderer is unavailable

The renderer needs Playwright with Chromium and the bundle `excalidraw-bundle.js` in `scripts/`. The bundle is built locally and gitignored, so a fresh clone does not have it; the renderer exits with an error naming what is missing. Setup downloads a browser and about 186 MiB of npm packages: run it when the owner asks for it or has already approved rendering setup, following the skill's `README.md` § Setup. Otherwise validate the JSON shape, deliver the file, and report that rendering was skipped and why.

---
