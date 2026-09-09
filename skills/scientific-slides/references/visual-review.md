# Visual review

Load this reference after a draft deck can be rendered. Review the delivered
pixels as well as the source structure.

## Render-inspect-revise loop

1. Render or export the deck using the format's supported workflow.
2. Create a montage or thumbnail grid for whole-deck inspection.
3. Inspect flagged slides at full resolution.
4. Record issues by slide, severity, and fix.
5. Correct the source, rerender, and recheck changed slides plus their
   neighbours.
6. Repeat until the acceptance criteria pass.

Do not treat a successful compile or export as visual validation.

## Review in three passes

### Pass 1 — deck flow

Use a montage to check:

- opening, section transitions, and conclusion are visually identifiable;
- density and layout variety follow the narrative;
- no section is disproportionately long or visually monotonous;
- repeated elements remain stable;
- figures and results dominate the intended portion of the talk.

### Pass 2 — slide integrity

Inspect each slide for:

- clipped, overlapping, or off-canvas elements;
- fragile wrapping, widows, and crowded citations;
- readable title, body, axes, legends, labels, and annotations;
- correct image aspect ratio and adequate resolution;
- alignment, margins, spacing, and z-order;
- sufficient contrast and non-colour state cues;
- meaningful focal point and obvious reading order.

### Pass 3 — scientific integrity

Check:

- title and annotation match the evidence;
- numbers agree with source results;
- units, denominators, periods, scenarios, and uncertainty are present;
- citations and image provenance are correct;
- adaptations do not change scientific meaning;
- limitations and preliminary status are not visually minimized.

## Issue log

```markdown
| Slide | Severity | Category | Evidence | Fix | Status |
| ---: | --- | --- | --- | --- | --- |
| 7 | block | overlap | caption covers x-axis at export | shorten caption and restore lower margin | open |
```

Use these severities:

- **Block** — wrong result, missing attribution, unreadable evidence, clipped
  content, broken media, or delivery failure.
- **Major** — ambiguous hierarchy, low contrast, inconsistent semantics, or a
  slide that cannot be understood at presentation scale.
- **Minor** — small alignment, spacing, or polish issue that does not obstruct
  meaning.

Fix block issues before major issues. Recheck the rendered output after every
structural fix because text reflow and media replacement can create new defects.

## Environment checks

- Inspect at both thumbnail scale and the expected viewing distance.
- Test the actual aspect ratio and projection/background conditions when known.
- Verify fonts, embedded media, links, equations, and animations on the delivery
  computer or an equivalent clean environment.
- Confirm the PDF fallback preserves essential information when builds or media
  are unavailable.
- Check speaker notes and presenter view separately from audience output.

## Acceptance criteria

- No block or major issues remain.
- Every slide has an intentional focal point and readable evidence.
- The design system is consistent without making all slides identical.
- All citations and scientific qualifiers are present in the rendered artifact.
- Source and exported fallback open correctly and show the expected slide count.
- Any untested venue, font, media, or accessibility risk is named explicitly.
