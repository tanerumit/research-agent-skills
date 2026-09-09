# Operational checklist

Load when running `SKILL.md` rule 12 (figure verification before handoff). Eleven-item pre-ship checklist; a figure ships only when every applicable item answers yes. The checklist synthesises this skill's rules 1–11 with Rougier's "Ten Simple Rules for Better Figures" procedural backbone ([@rougier-2014](bibliography.md#^rougier-2014); [@wilke-2019](bibliography.md#^wilke-2019); [@cairo-2016](bibliography.md#^cairo-2016); [@crameri-2020](bibliography.md#^crameri-2020); [@wcag-2.2](bibliography.md#^wcag-2-2)).

## Pre-ship checklist

Walk the checklist in order; do not skip ahead. Items 1 and 2 gate the entire design — failures there mean the figure is not ready for refinement.

### 1. Audience and message

State in one sentence the comparison the figure makes and the audience that reads it. If the sentence cannot be written, stop — the figure is premature and needs scope before design ([@rougier-2014](bibliography.md#^rougier-2014); [@cairo-2016](bibliography.md#^cairo-2016)).

### 2. Chart form follows question

The chart form matches the analytical question (deviation, ranking, distribution, change over time, magnitude, part-to-whole, correlation, flow, spatial). Verify against the table in `chart-form-decision-tree.md` ([@ft-visual-vocabulary](bibliography.md#^ft-visual-vocabulary); [@wilke-2019](bibliography.md#^wilke-2019)). When more than one form fits, apply the channel-effectiveness ranking as tiebreaker ([@cleveland-mcgill-1984](bibliography.md#^cleveland-mcgill-1984); [@munzner-2014](bibliography.md#^munzner-2014)).

### 3. Encoding follows perception

The most important quantity is encoded in the most accurate available channel: position along a common scale > position along non-aligned scales > length > angle > area > luminance > saturation / hue ([@cleveland-mcgill-1984](bibliography.md#^cleveland-mcgill-1984); [@munzner-2014](bibliography.md#^munzner-2014)). Less-accurate channels are reserved for secondary information or structurally forced cases.

### 4. Proportional ink

If the primary encoding is length or area, the baseline sits at zero (linear scale) or one (log scale) ([@wilke-2019](bibliography.md#^wilke-2019); [@tufte-2001](bibliography.md#^tufte-2001)). If the primary encoding is position only, the axis range is restricted only when it improves comparison legibility [@healy-2018](bibliography.md#^healy-2018). The rule is encoding-conditional, not axis-conditional.

### 5. Palette class fits the data

Sequential palette for ordered or quantitative data without a midpoint; diverging palette for data with a meaningful midpoint; qualitative palette for unordered categorical data ([@wilke-2019](bibliography.md#^wilke-2019); [@brewer-harrower-colorbrewer-2.0](bibliography.md#^brewer-harrower-colorbrewer-2-0); [@crameri-2020](bibliography.md#^crameri-2020)). The palette passes the three tests in `palette-decision-tree.md`: perceptual uniformity, perceptual order, greyscale-degradability.

### 6. No reliance on colour alone

Every information-carrying categorical encoding has at least one redundant non-colour channel (shape, line type, position, direct label) ([@wong-2011](bibliography.md#^wong-2011); [@wcag-2.2](bibliography.md#^wcag-2-2); [@wilke-2019](bibliography.md#^wilke-2019)). The figure survives CVD simulation and greyscale conversion. WCAG SC 1.4.1 and SC 1.4.11 mappings hold (see `accessibility-checklist.md`).

### 7. No 3D unless representing actual 3D objects

3D pies, 3D bars, isometric columns, and 3D perspective scatter plots are absent unless the figure represents an actual 3D object (anatomical structure, topographic relief, protein backbone) in an interactive or rotating medium ([@wilke-2019](bibliography.md#^wilke-2019); [@rougier-2014](bibliography.md#^rougier-2014)). For adding a third variable, small multiples replace 3D.

### 8. Captions and direct labels carry the message

The caption names what is plotted, what the comparison is, and where to look; numerical values that matter are stated rather than eyeballed; direct labels replace legend lookups where the chart permits ([@rougier-2014](bibliography.md#^rougier-2014); [@cairo-2016](bibliography.md#^cairo-2016); [@wilke-2019](bibliography.md#^wilke-2019)). The reader can extract the figure's claim without reading the surrounding text.

### 9. Medium-appropriate sizing

The figure is sized for its destination — extended-viewing journal article versus brief-glance slide. Slides need thicker lines, larger text, stronger contrast, less detail than journal figures ([@rougier-2014](bibliography.md#^rougier-2014); [@wilke-2019](bibliography.md#^wilke-2019)). A journal figure does not lift directly into a presentation slide.

### 10. Data-ink discipline, within reason

Decorative ink (gradient backgrounds, drop shadows, ornamental frames, 3D effects, redundant legends, gratuitous gridlines) is erased; structural ink (axes, comparison gridlines, panel separators) is preserved ([@tufte-2001](bibliography.md#^tufte-2001); [@wilke-2019](bibliography.md#^wilke-2019)). Apply Wilke's "within reason" caveat — do not push to data-ink maximalism where the empirical evidence pushes back (Bateman / Borgo / Anderson, via ([@healy-2018](bibliography.md#^healy-2018); [@wilke-2019](bibliography.md#^wilke-2019))).

### 11. Tables not charts when lookup is the task

A table replaces the chart when the reader's task is lookup, audit, or precise reading of a small number of entries ([@few-2012](bibliography.md#^few-2012); [@wilke-2019](bibliography.md#^wilke-2019)). When a table is used, the rules in `table-design.md` apply: no vertical lines, no internal horizontal lines, right-aligned numbers, captions above, sort by comparison.

## Decision points within the checklist

- **Stop at item 1 if the message sentence cannot be written.** The figure needs scope before design; iterate with the author / analyst on what the figure must say.
- **Re-loop to item 2 if items 3 or 4 fail.** A failure in encoding accuracy or proportional ink often means the wrong chart form was picked — re-enter `chart-form-decision-tree.md` rather than patch the encoding.
- **Re-loop to item 5 if item 6 fails on a quantitative palette.** A failure of redundant coding on a quantitative encoding usually means the palette is doing too much work — pick a different palette class.
- **Re-loop to item 11 if items 2–10 produce a chart that the reader will use only for lookup.** The artefact-class decision is not final until the message-and-audience pass at item 1 confirms the use case.

## See also

- `chart-form-decision-tree.md` for item 2 and item 3 (chart form + channel ranking).
- `palette-decision-tree.md` for item 5 (palette class and the three tests).
- `accessibility-checklist.md` for item 6 (CVD-safety and WCAG mapping).
- `table-design.md` for item 11 (when and how).
- `bibliography.md` for full citations.
