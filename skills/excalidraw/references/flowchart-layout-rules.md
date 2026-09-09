# Flowchart Layout Rules

Use this reference when creating or revising Excalidraw flowcharts, workflow
diagrams, agent pipelines, or architecture diagrams with process boxes,
decisions, subsystem lanes, and arrows.

These rules generalize layout corrections that make diagrams readable in
Obsidian and Excalidraw, especially when the diagram has multiple rows or
subsystems.

## Canvas And Density

- Use the available horizontal space before stacking shapes too tightly.
- Do not squeeze more than 3-4 major shapes into a single row.
- When a section needs multiple rows, keep row density balanced. Prefer `3 + 2`
  over `4 + 1` when there are five shapes.
- Do not place one shape alone outside the visible row structure when there is
  enough space to rebalance the section into multiple rows.
- Prefer expanding the diagram horizontally over reducing font size or
  compressing arrows.

## Reading Order

Readers scan a flowchart the way they read text: the entry belongs at the
top-left and the eye should end at the bottom-right.

- Place the **entry node at the top-left** and land the **primary / success
  terminal at the bottom-right**. The happy path runs top-left → bottom-right;
  a diagram that ends bottom-left or top-right reads backwards.
- Route **failure / exceptional terminals** (stop, escalation, reject, abort)
  to a side or edge — e.g. a left-hand "failure column" — never into the
  bottom-right slot, which is reserved for the success terminal.
- An exceptional edge that must reach an off-path terminal (e.g. a `block` exit
  crossing to a stop node) may wrap the outer margin rather than cut across the
  spine; keep it visually secondary.
- This constrains the serpentine below: alternating rows naturally end
  bottom-left on an **even** row count, so end the flow bottom-right by using an
  **odd** row count, or by flipping the final row to left→right and letting
  branch arrows (not the snake turn) reach its terminal.

## Aspect Ratio And Serpentine Layout

Diagrams are viewed on screens and pages, not infinite scrolls. Frame every
diagram to a landscape-ish aspect and never let one axis run away.

- Target a **landscape frame** by default — roughly 4:3 to 16:9, or an A4
  page ratio (1.41:1 landscape, 1:1.41 portrait). Before handoff, check the
  rendered `width / height`; if it falls outside ~0.6–1.9, rebalance.
- A purely top-down (or purely left-to-right) chain of many nodes is the usual
  cause of a runaway aspect. A ~20-node pipeline drawn as one column renders
  near 1:3.3 and fits no screen or page.
- For any linear pipeline longer than ~8 nodes, **snake the flow** across rows
  (boustrophedon): row 1 flows left→right, row 2 right→left, row 3 left→right,
  and so on. Connect rows with a short vertical turn at the row end. A
  full-width serpentine spine may carry ~5–6 nodes per row (the 3–4-per-row
  density cap above targets crowded subsystem sections, not a spine that spans
  the whole canvas); use enough rows to keep the frame landscape.
- Fold optional sub-sequences and loops into **local detours off the snake**
  rather than lengthening the main axis: a conditional branch drops into the
  inter-row corridor and rejoins downstream; a review/retry loop becomes a
  compact horizontal band beside or below the node it serves.
- This is distinct from the `>6 shapes → multiple lanes / second diagram` rule:
  a single long pipeline that must stay one diagram is snaked, not split.

## Subsystems And Lanes

- Subsystem boxes must fully contain all child shapes, text, and meaningful
  arrow routing space.
- Size subsystem boxes after placing the child elements.
- Preserve visible padding on all sides of a subsystem.
- Increase subsystem height when arrows are hard to read, not only when shapes
  overflow.
- Match subsystem width to the effective diagram width unless the section is
  intentionally narrower.

## Shape Sizing

- Keep process rectangles in the same row visually consistent.
- Use available real estate to increase shape width before wrapping text
  awkwardly.
- Use horizontal ovals for start and end states. Reserve circles for small point
  markers, timeline dots, or connection anchors.
- Diamond shapes may be taller than process rectangles when needed for readable
  decision text and visual balance.
- When applying spacing rules, use the full bounding box of diamonds and other
  non-rectangular shapes. Do not measure only from their visual center.

## Text

- Text inside shapes must be vertically centered against the container midpoint.
- Recompute bound text height after changing font size, line count, or shape
  size.
- Do not add footnotes, explanatory notes, or legend-like caveats inside the
  diagram by default. Put caveats in the surrounding Markdown or prose unless
  the user explicitly asks for an in-diagram note.
- Use readable font sizes that take advantage of available real estate.
- Increase shape size before reducing font size.
- Break lines between words, not inside words.
- If a label only fits by splitting a word, widen the shape, lower the font size
  as a last resort, or add another line.
- Keep bound text concise, usually 2 lines and 2-4 words per line.

## Spacing

- Maintain a clear minimum horizontal distance between neighboring shapes so
  arrows and labels remain readable.
- Maintain a clear minimum vertical distance between rows. For multi-row
  flowcharts, target at least 70-80 px between the bounding boxes of adjacent
  rows when arrows pass through the gap.
- Apply spacing thresholds to all shape bounding boxes, including diamonds,
  ellipses, and other non-rectangular shapes.
- If connectors feel cramped, increase lane height and reroute arrows instead
  of shrinking shapes.

## Connectors

- Every arrow endpoint must touch its source or target shape. Floating arrows
  with visible gaps are layout defects.
- After moving or resizing shapes, recompute connector endpoints and verify
  alignment against the shape boundary.
- When several arrows leave the same node in the same direction, start them
  from one shared connection point and diverge after a short trunk segment.
  This reduces visual clutter and makes fan-out structure explicit.
- Mirror this at fan-in: arrows converging on the same node should arrive at a
  shared connection point and merge from a short shared trunk.
- Use connector style consistently within a diagram.
- Use straight arrows only for purely horizontal or purely vertical
  relationships.
- Use elbow arrows for non-straight connectors.
- Do not mix diagonal and elbow connectors for equivalent relationships.
- Give elbow arrows enough vertical and horizontal routing space so bends do not
  crowd shapes.

### Decision Return Paths

A decision diamond with only a "yes / pass / accept" outflow is decorative — it
implies a gate without showing what the gate actually controls. If a decision
can reject, fail, or loop back, draw the return path explicitly:

- Use a dashed warning-red stroke (`#b91c1c`) for the fail/reject branch so it
  reads as exceptional, not part of the happy path.
- Route the return arrow on the *outside* of the spine (an elbow around the
  right or left edge), not back through it.
- Label both branches at the diamond (`pass` / `fail`, `yes` / `no`,
  `accept` / `revise`). Unlabeled decision outflows are ambiguous.
- The return target must be the node the reviewer would actually re-run, not
  a generic "back to start." If the gate sends work back to a specific step,
  the arrow lands there.

Apply this to review gates, lint passes, validation steps, retries, and any
diamond whose semantic purpose is "allow forward / send back."

## Validation

Before handoff, inspect or script-check:

- the entry node is top-left and the primary/success terminal is bottom-right;
  failure terminals sit on a side/edge, not in the bottom-right slot;
- the rendered aspect ratio is landscape-ish (~0.6–1.9), not a runaway column
  or strip; long pipelines are snaked across rows, not run down one axis;
- all child shapes fit inside their subsystem boxes;
- no row has more than 4 major shapes;
- multi-row sections have balanced density;
- bound text is vertically centered;
- no manual line break splits a word;
- no footnote or legend-like caveat is present unless requested;
- every arrow endpoint touches the expected source or target shape;
- non-straight connectors are elbow arrows;
- start and end nodes are horizontal ovals;
- minimum row and column gaps are measured from shape bounding boxes.
