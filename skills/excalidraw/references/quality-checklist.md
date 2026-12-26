# Quality Checklist

Apply checks relevant to the diagram's purpose and delivery size. Use consistent geometry for equivalent roles; variation must communicate meaning.

## Content and evidence

- Confirm labels, relationships, and load-bearing technical details against the supplied source, code, or authoritative specifications. Identify assumptions.
- Include code, payloads, examples, or multiple levels of detail when readers need them; a compact overview need not contain implementation evidence.
- Ensure the visual structure communicates the intended sequence, dependency, comparison, or containment. Equal boxes are appropriate for equivalent entities.

## Structure and legibility

- Use containers for entities or meaningful grouping; remove decorative boxes. There is no target percentage of enclosed text.
- Check flow, hierarchy, spacing, and all relationship endpoints. Bind arrows to their intended targets and recheck after moves or resizes. Shared fan-out trunks are useful when they improve traceability; avoid ambiguous joins.
- Keep subsystem children inside their parent with visible padding. Show relevant decision outcomes explicitly and distinguish actors from artifacts where needed.
- Check readable text, no mid-word wrapping, no unintended overlap, and no clipping at the final delivery size. Use shape and label distinctions beyond colour.

## Excalidraw defaults

- Excalifont (`fontFamily: 5`) unless the brief requires another font.
- `roughness: 1` for the hand-drawn style; `0` for a requested crisp style and text.
- Default to `opacity: 100`; use transparency only for a clear purpose and verify contrast against the actual background.
- Validate element IDs and reciprocal bindings, including cross-section arrows.

## Visual validation

Render and inspect when the renderer is available, then correct observed issues. If unavailable, check JSON structure, bindings, and geometry, and report the unverified visual result. Structural checks do not establish render quality.
