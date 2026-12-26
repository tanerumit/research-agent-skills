---
name: ggplot2
description: >
  Use when authoring or revising R ggplot2 figures (publications, reports,
  notebooks). Trigger when ggplot, geom_, aes, theme_, scale_, facet,
  patchwork, cowplot, ggrepel, viridis, palette, or ggsave appear. Not for
  R code style (use r-discipline) or Quarto (use quarto).
theme: visual-design
version: v0.1.1
---

# ggplot2

## Scope

Operational rules for static R ggplot2 figures: layer composition, palettes, themes, multi-panel layouts, labels, and export. Apply whenever a ggplot2 figure is being built, debugged, restyled, or prepared for publication.

## Non-Goals

- Use `python-plotting` for static Python figures (Matplotlib, Seaborn), `plotly` or htmlwidgets for interactive web plots, and a different toolkit for base R graphics or lattice / trellis.
- `gt` / `kableExtra` syntax and the modelling underneath the figure are out of scope; no owned skill covers table packages. `data-visualization` covers table design.
- Use `data-visualization` for map design: projection, classification, and map elements. This skill has no map-specific syntax; render R maps with `geom_sf()` and `coord_sf()` directly, and apply its scale, theme, layout, and export rules to them as to any other figure.
- Use `data-visualization` for toolkit-agnostic design rationale (chart form, palette, narrative, accessibility, tables) — this skill carries the R-syntactic rules; that one carries the why.
- Use `r-discipline` for general R code style, NAMESPACE, package checks, and vignette packaging when the figure lives in a vignette.
- Use `quarto` for Quarto document mechanics (chunk options, cross-refs, project config), and `software-documentation` for the narrative of a tutorial that contains the figure.

## Operating rules

Each rule fires on an observable trigger and has an observable correct state.

1. **Use `aes()` for mappings; keep constants outside.** A variable-to-aesthetic mapping (`colour = species`) goes inside `aes()`. A constant (`colour = "steelblue"`) goes outside, on the geom call. A constant placed inside `aes()` becomes a one-level mapping and produces the wrong colour with a spurious legend. This is the single most common ggplot2 mistake [@wickham-2024](references/bibliography.md#^wickham-2024); check it first when colours, shapes, or fills look wrong.

2. **Choose the bar layer by what each row represents.** With one row per observation, `geom_bar(aes(x = basin))` counts rows at each basin. Mapping `weight` sums the weights within each group. With one row per basin and a precomputed total, use `geom_col(aes(x = basin, y = total))`. Passing both `x` and `y` to the default `geom_bar()` raises the error that `stat_count()` requires a single positional aesthetic. [@wickham-2024](references/bibliography.md#^wickham-2024)

3. **Match the thickness aesthetic to the geom.** Use `linewidth` for strokes on lines, ribbons and polygon borders in ggplot2 3.4.0 and later. Use `size` for point and text size. Check the supported ggplot2 version before adopting a version-specific feature. Raise the project minimum only when the figure requires that feature. [ggplot2 release notes](references/bibliography.md#^ggplot2-news)

4. **Check top-down through the grammar when debugging.** When a plot is wrong, walk the stack: **data → mappings (`aes`) → layers → scales → coord → facets → theme**. Almost every "wrong colour / wrong shape / weird legend" bug localises in one of the first three. Do not swap the geom before checking the mapping [@wickham-2010](references/bibliography.md#^wickham-2010). When a summary changes after setting axis limits, check which observations reached the statistic. Use `coord_cartesian()` with `xlim` or `ylim` to zoom while retaining the full data for the calculation. When the analysis should exclude observations, filter the input explicitly before plotting.

   If only the outlines of basin polygons change colour, check which aesthetic the layer maps. Use `aes(fill = runoff)` with `scale_fill_viridis_c()` for the interiors. Lines and polygon borders use `colour` and a matching `scale_colour_*()`. Point shapes 21–25 support both an outline (`colour`) and an interior (`fill`).

5. **Fix broken groups at the layer, not the plot.** Symptoms — sawtooth lines, a "fill aesthetic dropped" warning, all-grey bars — usually mean the default grouping (interaction of all mapped discretes) does not match the intended series. Add `aes(group = <var>)` to the *affected layer*, not the plot call, so other layers keep their own grouping [@wickham-2024](references/bibliography.md#^wickham-2024). Continuous variables mapped to `fill` on `geom_bar` need either `aes(group = ...)` or to be discretised first.

6. **Implement the palette selected under `data-visualization`.** That skill owns palette semantics and accessibility. Use `scale_*_manual()` for its named categorical palette (for example Okabe–Ito for small nominal sets), `scale_*_viridis_c()` for a selected sequential ramp, and `scale_*_gradient2(..., midpoint = ...)` for a meaningful divergence. Preserve stable category-to-colour mappings across panels and exports. `references/decision-trees.md` maps design choices to R scale syntax.

7. **Set `na.value` explicitly on continuous colour scales.** The default grey for `NA` often *looks* like the low end of the scale and silently corrupts the reading. Set `na.value = "transparent"`, `na.value = NA`, or a vivid contrast colour when missingness itself carries meaning [@wickham-2024](references/bibliography.md#^wickham-2024).

8. **Match multi-panel composition to data structure, not aesthetic.**
   - Same data, panels by one variable, single story → `facet_wrap()` / `facet_grid()`. Facet directly on distinct numeric settings when each identifies a meaningful panel, such as a warming level. Bin values when intervals answer the question or individual values would produce too many panels.
   - Different ggplot2 objects, single page, want operator syntax and free alignment → `patchwork` (`+`, `|`, `/`, `plot_layout(guides = "collect")`) [@patchwork-docs](references/bibliography.md#^patchwork-docs).
   - Want cowplot themes, want `save_plot()`, or must mix a base R plot → `cowplot::plot_grid()` [@cowplot-docs](references/bibliography.md#^cowplot-docs).

   See `references/decision-trees.md` for composition options.

9. **Start from a complete theme with `base_size`; override only what the style guide demands.** `theme_set(theme_bw(base_size = 10))` at the top of a script gives the whole document a consistent font hierarchy (titles ≈1.2× base, tick labels ≈0.8×) [@wickham-2024](references/bibliography.md#^wickham-2024). Override individual elements (`plot.title`, `panel.grid.minor`, `legend.position`) only when the journal style demands it. `element_blank()` removes the element *and* its space; a colour-less element (`colour = NA, fill = NA`) renders nothing but holds the space — use the second when plots must line up. Recipe and theme-element map in `references/theme-and-export.md`.

10. **Save with explicit dimensions; default to a vector device.** `ggsave("figure.pdf", plot = p, width = 90, height = 70, units = "mm")` — always set `width` and `height` explicitly for publication; the on-screen device size is not what reviewers see [@wickham-2024](references/bibliography.md#^wickham-2024). Vector devices (`.pdf`, `.svg`) are the default; switch to raster (`.png`, `.tiff`, `dpi = 300` print, `600` high-res, `96` web) only when the plot has tens of thousands of overplotted glyphs or the target is MS Office. For `patchwork`/`cowplot` compositions, prefer `cowplot::save_plot()` over `ggsave()` — it handles compound figure sizing more predictably [@cowplot-docs](references/bibliography.md#^cowplot-docs). For fonts, default to `"sans"` / `"serif"` / `"mono"` unless `extrafont` / `showtext` + `cairo_pdf` is already set up — embedded-font failures break journal submissions silently.

11. **Use `ggrepel` for dense labels; filter the data first and set a seed.** `geom_text` / `geom_label` overplot; switch to `ggrepel::geom_text_repel()` or `geom_label_repel()`. Pass `data = subset(df, label_me)` to label only the points worth naming — default behaviour labels every row, which is almost never desired in publication [@ggrepel-docs](references/bibliography.md#^ggrepel-docs). Label placement uses simulated annealing; without `set.seed()` or the `seed =` argument labels jitter between renders and break reproducibility. Raise `max.overlaps` (default 10, can be `Inf`) when every label must appear; add `coord_cartesian(clip = "off")` + `plot.margin` when labels are pushed outside the panel.

12. **Implement accessible category distinctions.** Follow `data-visualization` for redundant encoding at any category count. Map `shape` or `linetype`, add direct labels, or facet when too many categories make a combined legend unreadable. Verify the final-size output; a safe palette alone is insufficient.

## Workflow

1. **Determine the figure's question first.** Distribution? Relationship? Composition? Time series? Use `data-visualization` to choose the chart form, then map it to geoms in `references/decision-trees.md`. The geom is not the chart type — the question is.
2. **Build the layered draft.** `ggplot(data, aes(...))` + minimal geoms, default scales, default theme. Get the data flowing through before styling.
3. **Iterate one component at a time.** Swap a scale, swap a coord, swap a theme — never several at once. The grammar's independence claim ([@wickham-2010](references/bibliography.md#^wickham-2010)) makes this localised; multi-component changes hide which one broke things.
4. **Apply the rules above.** Especially rules 1, 3, 5, 6 — these are the load-bearing correctness checks.
5. **Compose into multi-panel only after each panel works alone.** Faceting first if it fits; patchwork / cowplot when panels are independent plots.
6. **Theme and export last.** Pick a complete theme, override the few elements the style demands, then `ggsave()` / `save_plot()` with explicit dimensions.

## Verification

Before declaring a figure done, verify:

- Run a sample render with `ggplot2::ggsave("preview.png", plot, width = ..., height = ..., dpi = 150)` and open it. The on-screen RStudio device is not authoritative.
- Check that no deprecation warnings emit at print time. A warning about `size = ...` on a line geom means rule 3 was missed.
- Verify no spurious one-level legend and no all-grey bars (rule 1 / rule 5 violations).
- Check that the palette is readable in greyscale (print preview or `colorspace::desaturate()` on a screenshot) when the figure may be photocopied or printed B&W.
- Check the exported dimensions and format. For raster output, also check the resolution.
- Verify fonts in the exported file render on a machine without the local fonts (open in a PDF viewer that does not have the system fonts).

When fixing a broken plot, restate which grammar component(s) changed (rule 4) so the user can see why the fix worked.

## Output

For each figure or revision, deliver:

1. The complete ggplot2 code block, ready to run.
2. The export call with explicit dimensions, a filename or device that selects the intended format, and the resolution for raster output.
3. A one-line caption / alt-text summary suitable for the surrounding document.
4. A short rationale only for non-obvious choices (palette family, faceting strategy, position adjustment). Do not narrate the obvious.

## References

- Starting a new figure, or choosing a geom, panel composition, or palette scale: `references/decision-trees.md`
- Restyling for a specific journal or report, or exporting for publication: `references/theme-and-export.md`
- Resolving a `[@key]` to a full APA reference and portable URL, or using this skill outside the brain: `references/bibliography.md`
