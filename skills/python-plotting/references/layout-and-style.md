# Layout and style

## Start from the physical contract

Use the host project's accepted style when present. Set the final width and height before choosing a grid; adapt panel count and annotation density to that space. Use named millimetre dimensions converted at the boundary and point-based fonts and strokes.

Choose available fonts and verify glyphs used for units and equations. Mathtext handles ordinary mathematical notation without an external TeX installation. Treat paper and slide presets as separate contextual choices, not universal font-size rules. Keep the style context active through saving, especially for font embedding, SVG text policy, and savefig defaults.

For figures in the same layout family, centralize canvas dimensions, type scale, plot-area frame, helper grid, and outer padding in a named style preset. Document chart-specific exceptions and inspect their saved renders at final size; the preset's exact values are contextual choices, not standards.

## Choose geometry by structure

| Requirement | Starting primitive |
|---|---|
| Regular comparable panels | `plt.subplots(..., layout="constrained")` |
| Semantic panel names or repeated spans | `plt.subplot_mosaic(..., layout="constrained")` |
| Unequal widths, nested regions, dedicated legend slot | `GridSpec` |
| Exact externally imposed artist positions | Explicit axes geometry |

Activate constrained layout at creation. Keep subsequent manual positioning intentional: it can exclude axes from layout behavior. Do not follow constrained layout with `tight_layout`. For fixed-aspect panels, inspect whether the layout leaves excess gaps; consider a supported compressed layout if appropriate. Check the installed version before using newer APIs.

## Shared decorations

Gather legend handles explicitly in stable category order. Deduplicate by semantic identity and confirm repeated labels refer to the same style. Use `Axes.legend` outside a panel when the active layout supports it; do not assume every figure-level legend location is managed by the installed layout engine. A dedicated legend axes in the mosaic is a robust alternative:

```python
fig, axes = plt.subplot_mosaic(
    [["left", "right", "legend"]],
    gridspec_kw={"width_ratios": [1, 1, 0.6]},
    figsize=(width_inches, height_inches), layout="constrained",
)
# Draw both panels first; collect matching handles in the intended order.
handles, labels = axes["left"].get_legend_handles_labels()
axes["legend"].set_axis_off()
axes["legend"].legend(handles, labels, loc="center", frameon=False)
```

Treat the proportions as illustrative. Reserve only the room needed at final size. For a shared colorbar, pass the participating axes to `fig.colorbar(mappable, ax=[...])`; share it only when all panels use the same quantity, units, norm, and colormap. Otherwise give each scale a clear label.

Choose annotation coordinates by what the label belongs to.

| Label | Placement | Behaviour |
|---|---|---|
| Peak discharge | `ax.annotate("Peak", xy=(peak_date, peak_flow), xytext=(4, 4), textcoords="offset points")` | Tracks the observation as limits change, with a fixed gap in points. |
| Panel letter | `ax.text(0.02, 0.98, letter, transform=ax.transAxes, va="top")` | Stays in the panel corner as limits change. Assign letters to named data panels only. |
| Figure-wide source note | `fig.text(0.02, 0.02, source, va="bottom")` | Stays at a fraction of the full canvas. Reserve room for it in the layout. |

Inspect whether labels inside a panel obscure data and whether outside labels fit within the saved canvas. Share x and y only when those scales really match.

Keep legend entries and axis titles short enough to identify the encoded series and quantities at final size. Put methods, sample counts, provenance, and limitations in a caption or adjacent report text when they are needed to interpret the result; retain enough in-image context when the figure will circulate without that text. Keep panel labels and shared colorbar titles consistent across a multi-panel figure, then inspect the saved composition.

## Diagnose overlap after drawing

Call `fig.canvas.draw()` before asking the renderer for extents. Divide `artist.get_window_extent(renderer)` pixel dimensions by `fig.dpi` to obtain inches. Recompute after changing labels, limits, legends, or geometry. Extents are renderer-dependent and cannot establish that every export format is clean.

Fix the local cause: shorten labels without losing meaning, change tick density, reserve legend space, or revise grid ratios. Reducing every font is the last resort after checking final-size readability. Preserve structural axes and reference lines that explain the data; removing top/right spines is a contextual style choice rather than a requirement for heatmaps and boxed panels.

API authority: [constrained layout guide](bibliography.md#^layout).
