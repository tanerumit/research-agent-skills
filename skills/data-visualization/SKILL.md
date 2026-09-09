---
name: data-visualization
description: >
  Use when picking chart form, palette, tables, narrative, or accessibility
  for static journal figures. Trigger when chart type, palette, viridis,
  CVD, proportional ink, or table design appear. Invoke when chartjunk or
  redundant coding appear. Not plotting code (python-plotting, ggplot2).
theme: visualization
version: v0.2.0
---

# Data Visualization

## Scope

Design-layer rules for static data figures targeted at journal articles and technical reports: which chart form fits the analytical question, which palette to pick and why, how to keep the figure honest about magnitudes and accessible to colour-vision-deficient readers, and when a table is the better artefact. Apply during figure design or revision, alongside whatever toolkit produces the rendered output.

## Non-Goals

- Use `python-plotting` for Matplotlib and Seaborn figure mechanics: construction, multi-panel composition, physical sizing, typography, and export.
- Use `ggplot2` for R-specific syntax, geoms, scales, themes, faceting, and `ggsave()`.
- Use `seaborn` or `plotly` for their respective Python plotting APIs; this skill stays toolkit-agnostic on rendering.
- Use `frontend-design` or `obsidian-dashboards` for interactive web charts and vault dashboards.
- Use `excalidraw`, `markdown-mermaid-writing`, or `scientific-schematics` for architecture, system, or concept diagrams — not data-driven charts.
- Use `infographics` for AI-image-generated explanatory visuals not driven by a dataset.
- Use `cartographic-figures` for map projections, map furniture, layer hierarchy, and terrain representation. This skill still owns the palette, class-break, and accessibility decisions a map's quantitative layers depend on.

## Operating Rules

Each rule fires on an observable trigger and has an observable correct state. Source-backed claims cite into `references/bibliography.md`; the full reasoning lives in the backing wiki article and in `references/`.

1. **Pick chart form by the analytical question, not by the data type.** Decide first which question the figure answers — deviation, ranking, distribution, change over time, magnitude, part-to-whole, correlation, flow, spatial — then pick the chart form, constrained by the channel-effectiveness ranking ([@ft-visual-vocabulary](references/bibliography.md#^ft-visual-vocabulary); [@wilke-2019](references/bibliography.md#^wilke-2019)). Reject "I have two continuous variables, therefore scatter plot" reasoning. Load `references/chart-form-decision-tree.md` when the chart form is not already settled.

2. **Encode the most important quantity in the most accurate available channel.** Position along a common scale beats position on non-aligned scales beats length beats angle beats area beats luminance and colour saturation ([@cleveland-mcgill-1984](references/bibliography.md#^cleveland-mcgill-1984); [@munzner-2014](references/bibliography.md#^munzner-2014)). Use bar plots or dot plots for magnitude comparison across categories; use scatter plots for two-quantitative-variable relationships; reserve area, angle, and colour-as-magnitude for cases where precision is secondary or the encoding is structurally forced.

3. **Anchor length and area encodings at a meaningful baseline; do not blanket-anchor position-only encodings.** When the primary encoding is length or area (bar plot, stacked bar, area chart), set the baseline to zero on linear scales and to one on logarithmic scales — non-zero baselines distort magnitude under the proportional-ink rule ([@wilke-2019](references/bibliography.md#^wilke-2019); [@tufte-2001](references/bibliography.md#^tufte-2001)). When the primary encoding is position only (dot plot, scatter, line), no zero-baseline requirement applies; restrict the axis to the data range where it aids comparison [@healy-2018](references/bibliography.md#^healy-2018). Reject the "never truncate the y-axis" shortcut as wrong; the rule is encoding-conditional, not axis-conditional.

4. **Match palette class to the data structure.** Use sequential palettes for ordered or quantitative data (Viridis family, Cividis, ColorBrewer Blues, Crameri batlow), diverging palettes for data with a meaningful midpoint (ColorBrewer RdBu / PiYG, Crameri vik / roma), and qualitative palettes for unordered categorical data (ColorBrewer Dark2 / Set1, Okabe–Ito 8-colour) ([@wilke-2019](references/bibliography.md#^wilke-2019); [@brewer-harrower-colorbrewer-2.0](references/bibliography.md#^brewer-harrower-colorbrewer-2-0); [@crameri-2020](references/bibliography.md#^crameri-2020)). Load `references/palette-decision-tree.md` to pick within a class.

5. **Choose class breaks from the data's distribution; do not default to equal interval.** Whenever a quantitative variable is binned — choropleth classes, a stepped colourbar, a binned heatmap or scatter — check how the area or count actually divides before accepting evenly spaced breaks. Equal interval is the right default for a roughly uniform variable and the wrong one for a skewed one, where it concentrates most of the data in one class and leaves others empty; the map or chart then renders as one flat colour and the palette does no work ([@mgimond-statistical-maps](references/bibliography.md#^mgimond-statistical-maps); [@gisgeography-classification](references/bibliography.md#^gisgeography-classification)). Measure the largest class's share and switch to quantile or geometric-interval breaks when it exceeds roughly 40%. Snap the chosen breaks to readable values so the legend still carries numbers a reader can use. Load `references/class-breaks.md` when picking or defending a method.

6. **Reject rainbow and jet palettes for quantitative data.** Rainbow and jet are non-monotonic in lightness, create artificial banding, break under red–green CVD, and collapse to noise in greyscale ([@crameri-2020](references/bibliography.md#^crameri-2020); [@wilke-2019](references/bibliography.md#^wilke-2019)). Verify any quantitative palette passes three tests — perceptual uniformity, perceptual order, and greyscale-degradability — before shipping. Treat the label "perceptually improved rainbow" (e.g. Turbo) as failing perceptual uniformity even when perceptual order holds [@crameri-2020](references/bibliography.md#^crameri-2020).

7. **Encode redundantly; never let colour carry information alone.** Pair colour with shape, line type, position, or direct labels for every categorical encoding the reader must extract ([@wong-2011](references/bibliography.md#^wong-2011); [@wilke-2019](references/bibliography.md#^wilke-2019)). Verify under CVD simulation and greyscale conversion before declaring the figure done. WCAG 2.2 SC 1.4.1 (Use of Color, Level A) is the normative form for web-published figures and transfers to print by analogy; SC 1.4.11 (Non-text Contrast, Level AA) requires a 3:1 contrast ratio for graphical objects required to understand the content [@wcag-2.2](references/bibliography.md#^wcag-2-2). Load `references/accessibility-checklist.md` when restyling for accessibility or when CVD-safety is in question.

8. **Prefer Okabe–Ito for ≤ 8 categorical colours; switch to direct labelling beyond eight categories.** Okabe–Ito is the CVD-safe default for categorical encodings up to eight levels ([@wong-2011](references/bibliography.md#^wong-2011); [@wilke-2019](references/bibliography.md#^wilke-2019)). Stop asking colour to do more work than it can — when more than eight categories must be distinguished, label them directly rather than extending the palette.

9. **State the figure's single message in one sentence before designing it.** Name the comparison the figure makes and the audience it addresses; drop data dimensions tangential to that message even when they are available to plot ([@rougier-2014](references/bibliography.md#^rougier-2014); [@cairo-2016](references/bibliography.md#^cairo-2016); [@wilke-2019](references/bibliography.md#^wilke-2019)). Use direct labels, callouts, and explanatory captions to carry the message — captions name what is plotted, what the comparison is, and where to look ([@rougier-2014](references/bibliography.md#^rougier-2014); [@wilke-2019](references/bibliography.md#^wilke-2019)).

10. **Reject 3D except for actual 3D objects in interactive or rotating media.** 3D pies, 3D bars, isometric columns, and 3D perspective scatter plots distort encodings because the non-invertible 2D projection breaks the channel-effectiveness ranking ([@wilke-2019](references/bibliography.md#^wilke-2019); [@healy-2018](references/bibliography.md#^healy-2018); [@rougier-2014](references/bibliography.md#^rougier-2014)). Use small multiples (faceted panels) instead of 3D for adding a third variable.

11. **Erase decorative ink that does not encode data; preserve structural ink.** Remove chartjunk — heavy gridlines, redundant legends, ornamental frames, gradient backgrounds, drop shadows — without crossing into doctrinaire data-ink maximalism ([@tufte-2001](references/bibliography.md#^tufte-2001); [@wilke-2019](references/bibliography.md#^wilke-2019)). The empirical evidence (Bateman, Borgo, Anderson via ([@healy-2018](references/bibliography.md#^healy-2018); [@wilke-2019](references/bibliography.md#^wilke-2019))) contradicts the maximalist position for memorability and box-plot interpretability; apply Wilke's "within reason" caveat. The operational rule is "erase ink that does not encode data," not "maximise the data-ink ratio."

12. **Pick a table over a chart when the reader's task is lookup, audit, or precise reading of a small number of entries.** Pick a chart when the task is shape, trend, comparison across many, or distributional reading ([@few-2012](references/bibliography.md#^few-2012); [@wilke-2019](references/bibliography.md#^wilke-2019)). When both precise values and visual comparison matter, ship a chart in the body and the values in a table or supplement. Load `references/table-design.md` when authoring or revising a table.

13. **Verify the figure against the operational checklist before declaring it done.** Step through the eleven-point checklist in `references/operational-checklist.md` for any figure intended for publication. A figure ships only when every applicable item answers yes.

## Workflow

1. **State the message and audience.** Write one sentence naming the comparison the figure makes and who reads it. If this sentence cannot be written, stop — the figure is premature.
2. **Pick the chart form from the question.** Use `references/chart-form-decision-tree.md` to map the analytical question to a chart form. Apply rule 2 (channel-effectiveness ranking) as tiebreaker when more than one form fits.
3. **Pick the palette class and palette.** Use `references/palette-decision-tree.md`. Apply rule 6 (perceptual-uniformity, perceptual-order, greyscale-degradability tests) before committing, and rule 5 when the encoding is binned.
4. **Apply baseline, redundant-coding, and chartjunk rules.** Run rules 3, 7, 8, 10, 11 against the draft. Fix violations at the source rather than annotating them.
5. **Decide table-vs-chart at this point, not later.** Apply rule 12; reach for `references/table-design.md` if the answer is "table."
6. **Run the operational checklist.** `references/operational-checklist.md`; fix any "no" answers before handoff.

## Verification

Before declaring a figure done, verify each item below. **Success:** every applicable item passes and the figure is ready for handoff to the rendering toolkit. **Failure:** any item fails — fix at the source rather than annotate. **Residual risk:** items 1, 5, and 6 are the most common silent failures; re-check them after every restyling pass.

- Check that the message sentence from workflow step 1 matches what the figure visibly says.
- Verify the chart form answers the analytical question and beats alternatives on the channel-effectiveness ranking.
- Check the palette class matches the data structure (sequential / diverging / qualitative).
- For a binned encoding, check the largest class holds under ~40% of the data and no class is empty.
- Verify the palette passes the three tests: perceptual uniformity, perceptual order, greyscale-degradability.
- Check colour is redundantly coded with shape, line type, or direct labels for every information-carrying categorical encoding.
- Verify length and area encodings sit on a zero (linear) or one (log) baseline; check position-only encodings use the axis range that aids comparison.
- Reject any 3D effect that does not represent an actual 3D object.
- Remove decorative ink; keep axes, gridlines used for comparison, and structural separators.
- Verify a caption names what is plotted, what the comparison is, and where to look.
- Check the figure survives CVD simulation and greyscale conversion.

When restyling a figure, name which rules drove which edits so the rationale is auditable. Hand off to `skill-maintenance` for benchmark and score review when this skill itself is revised.

## Output

For each figure-design decision or revision, deliver:

1. The chart-form choice with the analytical question it answers.
2. The palette choice with the palette class and the three-test verification result.
3. The accessibility check outcome (CVD simulation pass, greyscale pass, redundant-coding present).
4. A short rationale for non-obvious choices (form selection between adjacent options, palette substitution, table-instead-of-chart calls). Cite the rule number and the source key.
5. When pairing with a rendering skill (`ggplot2`, `python-plotting`), hand off the design decisions; do not produce plotting code from this skill.

## References

- `references/chart-form-decision-tree.md` — analytical-question-to-chart-form map; the channel-effectiveness ranking (Cleveland–McGill / Munzner) as the cross-cutting tiebreaker for rules 1, 2, 3, 10. Load when starting a new figure or when more than one chart form fits the question.
- `references/palette-decision-tree.md` — sequential / diverging / qualitative selection; perceptual-uniformity, perceptual-order, and greyscale-degradability tests; named palettes (Viridis family, Cividis, Okabe–Ito, ColorBrewer, Scientific Colour Maps). Load when picking or replacing a palette, or when assessing rule 4 or rule 6.
- `references/class-breaks.md` — classification methods, the largest-class diagnostic, readable-break snapping, class count, and area weighting for spatial data. Load when assessing rule 5 or choosing a binning method.
- `references/accessibility-checklist.md` — CVD prevalence, redundant-coding patterns, WCAG 2.2 SC 1.4.1 and SC 1.4.11 mapping to chart artefacts, element-size caveats. Load when restyling for accessibility, when reviewing rule 7 or rule 8, or when the figure must clear an accessibility gate.
- `references/table-design.md` — when to choose a table over a chart, and the Few + Wilke convergent table-design rules (no vertical lines, no internal horizontal lines, right-aligned numbers, captions above, sort by comparison). Load when authoring or revising a table or assessing rule 12.
- `references/operational-checklist.md` — eleven-point pre-ship checklist synthesising rules 1–12 with Rougier's "Ten Simple Rules" backbone. Load when running rule 13 (figure verification before handoff).
- `references/bibliography.md` — APA 7 entries plus portable URLs for every `[@key]` used in this skill and sibling references. Load when resolving a citation for a report's reference list or when this skill is used outside the brain.

## Related skills

- `python-plotting` — Python Matplotlib and Seaborn figure mechanics, sizing, and export. Loadable as a peer; cite this skill for the design decision, that one for the rendering.
- `ggplot2` — R-specific syntax and mechanics. Loadable as a peer; defer R-specific palette and theme functions to ggplot2 and cite this skill for the toolkit-agnostic rationale.
- `seaborn`, `plotly` (vendored) — Python statistical and interactive plotting mechanics.
- `tutorial-authoring` — when the figure is part of a tutorial.
- `quarto` — Quarto document mechanics around the figure (chunk labels, `fig-cap`, cross-references).
