---
name: python-plotting
description: >
  Use when authoring, revising, debugging, or composing static publication
  figures in Python with Matplotlib. Trigger when plt.subplots,
  subplot_mosaic, GridSpec, multi-panel labels, figure size, typography, or
  clipping appear. Invoke when exporting PDF, SVG, PNG, or Seaborn plots for a
  paper or technical report. Not for chart-selection rationale (use
  `data-visualization`), R figures (use `ggplot2`), interactive graphics (use
  `plotly`), or exploratory statistical plotting alone (use `seaborn`).
theme: visualization
version: v0.3.0
---

# Python Publication Figures

## Scope

Author and revise reproducible static figures in Python, centered on
Matplotlib's object-oriented API. Own figure construction, multi-panel
composition, typography, physical sizing, and export. Use Seaborn as a
Matplotlib-compatible plotting layer when it reduces statistical-plot
boilerplate.

## Non-Goals

- Use `data-visualization` for chart form, visual encoding, palette rationale,
  accessibility strategy, and table-versus-chart decisions.
- Use `seaborn` for exploratory statistical graphics and its API surface.
- Use `plotly` for interactive HTML graphics.
- Use `ggplot2` for R plotting code.
- Use `cartographic-figures` for map projections, map furniture, layer
  hierarchy, raster/vector alignment, and terrain representation.
- Do not hard-code journal dimensions, file formats, or resolution tables.
  Read the current target-journal guidance when a submission target is known.

## Operating Rules

1. **Design at final physical size.** Set figure width and height in inches
   before adding artists. Convert a journal width once at the boundary
   (`millimetres / 25.4`) and keep it as a named constant. Judge fonts,
   linewidths, markers, and spacing at that size.

2. **Use the object-oriented API.** Create `Figure` and `Axes` explicitly and
   call methods on them. Limit `matplotlib.pyplot` to figure creation, style
   contexts, and lifecycle operations. Pass an `Axes` into helper functions
   instead of relying on current global state.

3. **Keep data preparation separate from drawing.** Compute summaries,
   intervals, ordering, units, and masks before plotting. A plotting function
   should receive plot-ready data and should not silently change the
   statistical estimand.

4. **Localize style.** Apply typography and line defaults with
   `matplotlib.rc_context()` or an explicit style context. Avoid mutating
   process-wide `rcParams` in imported modules or notebooks where later cells
   may inherit the state.

5. **Compose panels with one layout system.** Prefer
   `layout="constrained"` with `subplots`, `subplot_mosaic`, or `GridSpec`.
   Do not call `tight_layout()` on the same figure because it disables
   constrained layout. Use `subplot_mosaic` when semantic panel names improve
   the code; use `GridSpec` when spans or nested geometry require it
   ([@matplotlib-constrained-layout](references/bibliography.md#^matplotlib-constrained-layout)).

6. **Measure artists in physical units, not axes fractions, while the layout is
   still settling.** Constrained layout resizes axes as artists are added, so an
   axes-relative measurement of something built early is measured against an
   axes that no longer exists — the same legend can report one width before the
   main artists are drawn and a materially different one after. Take
   `artist.get_window_extent(renderer)` and divide by `fig.dpi` to get inches,
   then convert with the panel size the figure was designed to. Reach for a
   measurement at all only when one element must be sized against another;
   otherwise let the layout engine place things.

7. **Make panel semantics explicit.** Share axes only when their scales are
   genuinely comparable. Add panel labels in axes coordinates, keep ordering
   stable, and use one legend or colorbar for a shared encoding. Avoid repeated
   legends that compete with the data.

8. **Treat Seaborn as an axes-level layer by default.** For custom multi-panel
   figures, call Seaborn functions that accept `ax=`. Use figure-level Seaborn
   functions only when their faceting owns the complete figure, then operate on
   the returned figure object for sizing and export.

9. **Label quantities, not implementation details.** Use concise labels with
   units, define uncertainty in the caption, and show sample size when it
   affects interpretation. Keep panel titles descriptive; reserve the figure
   title for manuscript or report composition unless the target format needs
   one.

10. **Export from the `Figure`.** Call `fig.savefig(...)`, not
    `plt.savefig(...)`. Prefer PDF or SVG for line art and text; use PNG or TIFF
    when the delivery target requires raster output. Set raster DPI explicitly,
    and inspect transparency, font embedding, and bounding-box behavior in the
    actual exported file ([@matplotlib-savefig](references/bibliography.md#^matplotlib-savefig)).

11. **Render before declaring success.** Save at least one vector deliverable
    when supported and one raster preview. Open the outputs and inspect them at
    final size for clipping, overlaps, unreadable text, inconsistent line
    weight, rasterized labels, and excess whitespace. Re-run the relevant
    `data-visualization` accessibility checks when color or redundant encoding
    changed.

## Workflow

1. Identify the target medium, required dimensions, required formats, and
   existing project plotting conventions. Use current journal instructions
   when a journal is named.
2. Confirm that chart form, encodings, and uncertainty semantics are already
   decided; otherwise use `data-visualization` first.
3. Prepare plot-ready data separately from the drawing functions.
4. Choose the layout primitive and define the figure's final physical size.
5. Build each panel through functions that accept `Axes` and return the artists
   needed for shared legends, colorbars, or tests.
6. Apply localized style, consistent labels, and semantic panel lettering.
7. Export the required vector/raster deliverables from the `Figure`.
8. Open the exported files, inspect them at final size, and revise until the
   verification checks pass.

## Verification

- Run the narrowest script, notebook cell, or document render that generates
  the figure from clean inputs.
- Confirm the saved dimensions and raster resolution match the declared target.
- Open every delivery format; verify labels, legends, annotations, and colorbars
  are present and unclipped.
- Inspect the figure at final physical size rather than relying on an enlarged
  notebook or IDE preview.
- Confirm no plotting code depends on implicit current axes or leaked global
  style state.
- Run `skill-maintenance` remediation review before activating a substantial
  revision of this skill.
- Hand manifest and activation wiring to `brain-agent-system`.

## Output

Provide the complete runnable plotting code, the generated figure files or
their paths, the target dimensions and formats, and the validation command
actually run. State any unverified journal requirement or rendering risk.

## References

- `references/matplotlib-patterns.md` — load when implementing a new figure,
  multi-panel layout, localized style, panel labels, or publication export.
- `references/bibliography.md` — portable sources for Matplotlib behavior and
  the vendored guide that informed this focused rewrite.
