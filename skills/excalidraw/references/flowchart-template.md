# Flowchart Template

Use this template when a user asks for a workflow, pipeline, agent handoff,
process map, decision flow, or subsystem flowchart in Excalidraw.

## Layout Recipe

1. Define the main flow stages before drawing.
2. Group stages into subsystem lanes only when the grouping adds meaning.
3. Choose a target row density:
   - 1-3 shapes: one row.
   - 4 shapes: one row if there is enough width.
   - 5 shapes: split as `3 + 2`.
   - 6 shapes: split as `3 + 3` or `4 + 2`.
   - More than 6 shapes: create multiple subsystem lanes or a second diagram.
4. Expand the canvas and subsystem boxes before reducing font size.
5. Place shapes using bounding-box spacing, including diamonds and ovals.
6. Add arrows after shapes are placed, then resize lanes to preserve routing
   space.
7. After moving or resizing shapes, recompute arrow endpoints so every arrow
   touches its source and target shape.
8. Recenter all bound text after every shape, font, or line-break change.

## Default Geometry

Use these as starting values, then adapt to content:

| Element | Suggested size |
| --- | --- |
| Process rectangle | `280-340 x 82-96` |
| Decision diamond | `200-240 x 130-150` |
| Start/end oval | `150-220 x 76-90` |
| Subsystem lane height, one row | `170-220` |
| Subsystem lane height, two rows | `320-420` |
| Horizontal gap between shapes | `100-180` |
| Vertical gap between row bounding boxes | `70-100` |
| Font size inside shapes | `18-20` |
| Section title font size | `18-22` |
| Diagram title font size | `28-34` |

## Shape Semantics

- Start or end: horizontal `ellipse`.
- Process or action: `rectangle`.
- Decision or gate: `diamond`.
- Subsystem, phase, or lane: dashed or muted `rectangle`.
- Annotation: free-floating `text` only when it carries essential diagram
  structure.

Use a shape only when it carries meaning. Prefer free-floating labels for
headings and captions. Do not add footnotes, caveats, or legend-like notes
inside the diagram by default; keep them in surrounding prose unless requested.

## Text Template

For every bound text element:

```text
fontSize: 18
fontFamily: 5
textAlign: center
verticalAlign: middle
height: lineCount * fontSize * 1.25
y: container.y + (container.height - text.height) / 2
```

Line-break rules:

- Use `\n` only between words.
- Keep labels to 2 lines when possible.
- Prefer wider shapes over smaller fonts.
- Recheck vertical centering after every text edit.

## Connector Template

Use straight arrows only when the connector is exactly horizontal or vertical:

```json
"points": [[0, 0], [140, 0]]
```

Use elbow arrows for non-straight routing:

```json
"points": [[0, 0], [0, 72], [220, 72], [220, 144]],
"elbowed": true
```

Apply the same connector style to equivalent relationships.
After moving or resizing any connected shape, update the arrow start and end
points to the new shape boundary. Treat visible endpoint gaps as defects.
When a node fans out to several downstream targets, route those arrows through
a shared start point and a short trunk before branching.

## Multi-Row Section Pattern

For a five-step subsection, prefer:

```text
[A] --------> [B] --------> [C]
                  |
                  v
              <Decision> --> (End)
```

Rules:

- Keep the top row at 3 shapes.
- Keep the second row at 2 shapes.
- Align the second row under the relevant upstream shape, not as an isolated
  outlier.
- Leave at least 70-80 px between the top-row bounding boxes and the second-row
  diamond or oval.
- Route top-to-bottom transitions with elbows.

## Serpentine Pattern (long pipelines)

When a linear pipeline exceeds ~8 nodes, do not run it down one axis — it
produces a tall strip that fits no screen or page. Snake it across rows so the
frame stays landscape (see `flowchart-layout-rules.md` → Aspect Ratio):

```text
row 1 (L->R):  [1] -> [2] -> [3] -> [4] -> [5] -> [6]
                                                    |
row 2 (R->L):  [12] <- [11] <- [10] <- [9] <- [8] <- [7]
                |
row 3 (L->R):  [13] -> [14] -> ...
```

Recipe:

- Place ~5–6 nodes per row across the full canvas width; alternate row
  direction (L→R, then R→L, then L→R). Columns share a fixed `X[]` grid so
  nodes stack vertically between rows.
- Connect the end of one row to the start of the next with a single vertical
  turn arrow (the shared column at the row's end).
- Fold optional branches and loops into local detours rather than adding rows:
  - a conditional skip drops from the branch node into the inter-row corridor,
    runs horizontally, and rejoins the merge node downstream;
  - a review/retry loop (e.g. build → audit → revise) becomes a compact
    horizontal band in its own row beside the node it serves, with the
    terminal/`pass` targets in the adjacent row.
- Give every node the same centre in its grid column so turn arrows are
  straight verticals, and keep the inter-row corridor (~250-300 px) clear for
  detour routing.
- Honour reading order (`flowchart-layout-rules.md` → Reading Order): entry
  top-left, success terminal bottom-right. A snake ends bottom-left on an even
  row count, so use an odd row count or flip the final row to L→R and let branch
  arrows reach its terminal; park failure terminals (stop, escalation) in a
  side column, not the bottom-right slot.

## Final Checklist

- Entry is top-left, success terminal is bottom-right; failure terminals sit on
  a side column, not the bottom-right slot.
- The rendered aspect ratio is landscape-ish, not a runaway column or strip;
  pipelines over ~8 nodes are snaked across rows.
- The diagram uses the available width without crowding.
- No row has more than 4 major shapes (a full-width serpentine spine may reach
  5-6; the cap targets crowded subsystem sections).
- Multi-row sections have balanced density.
- Diamonds and ovals are measured by bounding box for spacing.
- Text inside every shape is vertically centered.
- Font size is readable and proportionate to available shape area.
- Diagram text uses Excalifont by default unless another font is requested.
- Subsystem boxes fully contain shapes, labels, and arrow routing space.
- Every arrow endpoint touches its source or target shape.
- Multi-arrow fan-out from one node uses a shared start point before branching.
- Non-straight connectors are elbows; straight connectors are only horizontal
  or vertical.
- No footnote or legend-like caveat is included unless the user requested one.
