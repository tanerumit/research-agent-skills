---
name: python-plotting
description: Use when creating or revising static scientific figures in Python with Matplotlib, including Seaborn, xarray, GeoPandas, and Cartopy plots. Trigger when plt.subplots, subplot_mosaic, GridSpec, shared legends or colorbars, figure size, typography, date axes, map axes, or clipped artists appear. Invoke when exporting PDF, SVG, PNG, or TIFF for a paper, report, or slide. Not for chart-selection, palette rationale, or map design (data-visualization), interactive graphics (plotly), or R code (ggplot2).
theme: visual-design
version: v0.4.0
---

# Python Plotting

## Scope

Build reproducible static figures with Matplotlib's object-oriented API: implementation, panel composition, typography, physical size, and export. Seaborn, xarray, GeoPandas, and Cartopy are covered where they draw onto Matplotlib axes.

## Non-Goals

- What the figure should show and how it encodes it, including map design: `data-visualization`. Settle the form, scales, colours, and treatment of uncertainty there, then build here.
- Interactive graphics: `plotly`. R: `ggplot2`.
- Reprojection, regridding, masking, and nodata: `python-geospatial`.
- Model fitting and the computation of intervals: the analysis. Plot the results supplied; never invent an interval.

## Rules

1. **Fix the delivery contract first.** Read the project's plotting conventions and the destination's requirements: physical size, formats, background, fonts. With no destination given, proceed on stated working assumptions. A paper, a report, and a slide are three different sizes.
2. **Design at final size.** Set width and height before drawing, converting millimetres with `mm / 25.4`. Give text, line widths, and annotation offsets in points. Fix crowding by simplifying or rearranging panels, not by enlarging a canvas that will be shrunk later.
3. **Separate preparation from drawing.** Pass plot-ready arrays or tables to functions that take an `Axes`. Check shapes, alignment, units, category order, and the missing-value policy before drawing.
4. **Keep state local.** Use explicit `Figure` and `Axes` objects and `plt.rc_context` for style. Keep the context open through saving, because some settings are read at save time. In a batch script, select a headless backend before importing pyplot, and close each figure after its last export.
5. **Use one layout engine.** Prefer `layout="constrained"` with `subplots`, `subplot_mosaic`, or `GridSpec`. Never call `tight_layout` on a constrained figure: it switches the engine off. For fixed-aspect panels such as maps, try `layout="compressed"`.
6. **Call other libraries at axes level.** Use Seaborn functions that take `ax=`, `DataArray` plot methods with `ax=`, and `GeoDataFrame.plot(ax=...)`. Use a figure-level or faceting call only when it owns the whole figure, then size and export the figure it returns.
7. **Map identity to style explicitly.** Give each category its colour, marker, and line type by name, the same in every figure. Never let palette order assign meaning. Share one `norm` and colormap across panels that are compared.
8. **Share only what is shared.** Share axes for the same quantity and transform. Use one legend or colour bar only when the encoding really is common to the panels.
9. **Make text portable.** Prefer installed fonts and Mathtext. Enable external TeX only when it is required and available. Decide deliberately between editable SVG text and outlined text. Rasterize dense data artists only, keeping text and axes as vectors.
10. **Export deliberately.** Use `fig.savefig`. Set raster resolution from the target. Tight bounding-box export changes the physical dimensions, so leave it off when the size is fixed. Set the background explicitly.
11. **The saved file is the check.** Open each delivered format at its intended size. Creating the file proves nothing about how it looks.
12. **Use real APIs.** Call existing project helpers and documented functions. Check the installed version before using a newer one.

## File names

Follow the host project's convention. Otherwise name a standalone figure so that it can be identified outside the report: `<dataset>_<variable>_<plot>.png`. Use the dataset ID when one dataset is plotted and `comparison` for several. Add `_captioned` before the extension for a variant with an embedded caption.

## Procedure

1. Read the code that produces the figure, the data it expects, and the delivery contract.
2. Confirm the design is settled; if the comparison or encoding is open, use `data-visualization`.
3. Prepare the data: aligned arrays, explicit intervals, category styles, shared scales.
4. Set the final dimensions and the local style, and choose the layout primitive.
5. Draw the panels. Load the reference for the kind of plot:
   - bars, interval lines, scatter, heatmaps, and time axes: `references/plot-patterns.md`;
   - maps and gridded data: `references/maps-and-gridded-data.md`.
6. Add shared legends, colour bars, and panel labels: `references/layout-and-style.md`.
7. Export inside the style context and inspect the saved files: `references/export-and-review.md`.

## Verification

- The figure regenerates from documented inputs with the narrowest command.
- Physical dimensions and raster resolution match the contract.
- Each format was opened at intended size and checked for clipping, overlap, missing glyphs, legend placement, masks, and matching scales across compared panels.
- Plotted values, units, and interval definitions agree with the prepared data.
- The `data-visualization` accessibility checks were applied when an encoding changed.

Pass only when every delivered format was opened and showed no defect. Otherwise report the defect, or name each format that was not inspected.

## Output

Give the plotting source, the paths of the generated files, their dimensions and formats, the command that was run, what the inspection found, and the assumptions left open.

## References

- Plotting bars, lines with intervals, scatter, heatmaps, or time axes: `references/plot-patterns.md`
- Plotting maps or gridded data with Cartopy, xarray, or GeoPandas: `references/maps-and-gridded-data.md`
- Arranging panels, sharing legends or colour bars, setting typography, or fixing overlap: `references/layout-and-style.md`
- Exporting a figure and inspecting the saved files: `references/export-and-review.md`
- Tracing the API documentation behind a pattern: `references/bibliography.md`
