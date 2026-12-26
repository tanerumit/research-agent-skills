---
name: data-visualization
description: >
  Use when designing or reviewing an analytical figure, map, or table:
  choosing the chart form, axes and scales, colour and class breaks, how
  uncertainty and ensemble spread are shown, labels, and accessibility.
  Trigger for hydrographs, flow duration curves, climate-change signals,
  scenario comparisons, stress-test response surfaces, any figure with a band
  or error bar, and map figures: study-area and basin maps, choropleths,
  projection choice, scale bar, north arrow, locator inset, graticule,
  hillshade, or elevation tint. Not plotting code (python-plotting, ggplot2,
  plotly), spatial data handling (python-geospatial), dashboard layout
  (analytical-dashboards), or generic chart styling (dataviz, Claude only).
theme: visual-design
version: v0.2.0
---

# Data Visualization

## Scope

Design decisions for a figure, map, or table that carries data: what it should show and how it should encode it. The decisions hold for any toolkit and for static and interactive output.

## Non-Goals

- Writing the plot: `python-plotting`, `ggplot2`, or the vendored `plotly`. They also own physical size, typography, and export.
- Reprojection, masking, nodata, and file formats: `python-geospatial`. Executing a map layout in QGIS: `qgis`. Map design itself is covered here.
- Dashboard structure and controls: `analytical-dashboards`. Page layout and interaction: the `frontend-designer` role.
- Generic chart styling, such as business charts, stat tiles and brand palettes: the `dataviz` skill bundled with Claude Code. Scientific figures and maps stay here. Other runtimes have no `dataviz`; use this skill there.
- Diagrams that are not driven by a dataset: `diagram-design`.
- What a climate ensemble or scenario means scientifically: `climate-projections`. This skill covers how to draw it without overstating it.

## Rules

1. **Write the message first.** One sentence naming the comparison the figure makes and who reads it. If that sentence cannot be written, the figure is not ready to design.
2. **Lengths and areas are honest.** Bars and filled areas start at zero. A dot, line, or scatter plot may restrict its axis to the data range.
3. **Colour never carries information alone.** Pair it with position, shape, line type, or a direct label.
4. **Every band, bar, and whisker is named.** The caption says what the spread is, which statistic and level, and how many members or samples. An ensemble range is not a confidence interval.
5. **Panels meant to be compared share their scales.** Say so when they do not.
6. **Missing data is shown as missing.** Leave gaps in lines and mark masked cells; do not interpolate across them silently. When a dataset lacks a variable, leave out the figures and tables that need it. Never fill them from another dataset unless the label says so: a reader comparing sources takes every panel as a property of the dataset it names.
7. **Check the figure as rendered,** at its intended size.

## Procedure

For a new figure, follow every step. For a revision or a review, do the affected steps.

1. **Message and reader.** Write the sentence from rule 1. Drop variables that do not serve it.
2. **Table or figure.** Use a table when the reader looks up or audits exact values; a figure for shape, trend, or comparison across many values. When both matter, put the figure in the body and the values in a table or supplement.
3. **Chart form.** Choose from the question the figure answers, not from the data types. Put the most important quantity on position along a common scale. Load `references/chart-forms.md`, which includes the standard figures for hydrology, climate, and stress testing. When the figure is a map, load `references/maps.md` and follow its procedure for projection, layers, and furniture; add `references/terrain.md` for elevation or hillshade.
4. **Axes and scales.**
   - Use a log axis for quantities that span orders of magnitude, such as streamflow when low flows matter. State the transform on the axis.
   - Express change against a named baseline, with the period and the units (absolute or percent).
   - Prefer small multiples with shared axes to a second y-axis or a third dimension.
5. **Colour.** Match the palette class to the data: sequential for ordered values, diverging around a meaningful midpoint, qualitative for unordered categories. For binned colour, choose the breaks deliberately. Load `references/colour-and-classes.md`.
6. **Uncertainty and spread.** Decide what kind of spread is shown and which form shows it. Load `references/uncertainty-and-ensembles.md` whenever a figure has a band, an error bar, a box, or several scenarios or ensemble members.
7. **Labels and caption.**
   - Label series directly where the layout allows, instead of a legend.
   - State units on the axes.
   - The caption names what is plotted, the comparison, the data's period and source, and any qualification needed to read it correctly.
   - Remove ink that encodes nothing: heavy gridlines, frames, shadows, gradients. Keep axes and the gridlines a reader needs for comparison.
8. **Review.** Load `references/tables-and-review.md` for the review list and for table design.

## Output

Give the design decisions and the reason for any that are not obvious: the form, the scales, the palette and breaks, and how spread is shown. Hand the decisions to the plotting skill; do not write plotting code here. For a review, list findings by figure with the fix, and say which checks were done on the rendered figure and which only on its source.

Use `assets/figure-spec.yml` only when a figure's decisions need a separate record that someone will review.

## References

- Choosing a chart form, a baseline or the treatment of missing data, or drawing a standard hydrology, climate, or stress-test figure: `references/chart-forms.md`
- Choosing colours for climate variables, scenarios or categories, or class breaks for binned colour: `references/colour-and-classes.md`
- Showing a band, error bar, box, ensemble or set of scenarios, or captioning its spread: `references/uncertainty-and-ensembles.md`
- Designing a map: `references/maps.md`
- Showing elevation or hillshade: `references/terrain.md`
- Designing a table, or reviewing a finished figure: `references/tables-and-review.md`
- Tracing a source behind the guidance: `references/bibliography.md`
- Keeping a separate record of one figure's decisions: `assets/figure-spec.yml`
