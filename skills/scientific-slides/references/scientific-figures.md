# Scientific figures and evidence

Load this reference when selecting or adapting charts, maps, diagrams, tables,
equations, code, or external evidence for slides.

## Select evidence before styling

For each takeaway, identify the minimum evidence required to make it credible:

| Takeaway | Evidence needed | Existing artifact | Adaptation | Caveat |
| --- | --- | --- | --- | --- |
| policy A is robust across scenarios | option-by-scenario performance | paper figure 4 | highlight A; split panels | excludes cost uncertainty |

Reuse verified project outputs where possible. Search the project figure,
results, plots, maps, and image directories before creating replacements.

## Adapt journal figures for projection

A publication figure and a slide figure have different jobs. Adapt rather than
paste when necessary:

1. preserve the data, units, uncertainty, scale, and provenance;
2. remove panels that do not support the slide's takeaway;
3. enlarge labels, marks, and annotations for room-scale viewing;
4. directly label important series or regions;
5. mute context and highlight only the comparison being discussed;
6. split complex figures across sequential slides or builds;
7. add a short source line and explain any transformation.

Never crop away a qualification, change a scale, suppress an inconvenient
scenario, or restyle uncertainty so it appears more precise.

## Charts and maps

- Match the chart to the comparison: position for precise comparison, length
  for categories, lines for ordered change, and spatial encoding for geography.
- State units and denominators. Define baselines, scenario periods, and
  normalization directly on the slide when they affect interpretation.
- Use direct annotations to explain the pattern; avoid forcing the audience to
  shuttle between marks and a distant legend.
- Keep reference lines, thresholds, and confidence intervals distinguishable.
- On maps, include only the orientation, scale, boundaries, and legend elements
  needed to interpret the result. State the projection when distortion matters.
- Avoid rainbow palettes, unnecessary three-dimensional effects, dual axes
  without a strong analytical reason, and smooth curves that imply unsupported
  interpolation.

## Progressive disclosure

Reveal a complex visual by reasoning step:

1. establish axes, geography, system, or baseline;
2. add the primary evidence;
3. introduce the comparison or uncertainty;
4. annotate the conclusion.

Every state must be understandable on its own. Use multiple slides instead of
animation when the exported PDF must preserve the sequence.

## Tables, equations, and code

- Replace dense tables with the comparison the audience needs. Highlight cells
  only when row and column context remains visible.
- Show an equation only when its structure advances the argument. Define terms
  near the equation and reveal derivations in meaningful steps.
- Keep code excerpts short enough to read and annotate the line that matters.
  Move full implementations to a repository, handout, or backup slide.
- Use diagrams for methods when the sequence, dependency, or system boundary is
  more important than implementation detail.

## Citations and provenance

- Cite borrowed figures and data on the slide, even when the full reference
  appears elsewhere.
- Label preliminary, unpublished, simulated, illustrative, or synthetic results
  explicitly.
- Distinguish “adapted from,” “data from,” and “reproduced from.”
- Keep source URLs or identifiers in project notes when a short slide citation
  is used.
- Preserve licenses and required attribution for images, maps, and templates.

## Evidence checks

- The slide title does not overstate what the figure supports.
- Axes, units, periods, scenarios, sample sizes, and uncertainty are visible.
- The visual transformation is reproducible or documented.
- An audience member can identify the comparison without a spoken legend tour.
- Colour and annotation do not hide negative, null, or uncertain findings.
- The source is cited and the present work is distinguishable from prior work.
