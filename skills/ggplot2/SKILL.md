---
name: ggplot2
description: >
  Use when authoring or revising R ggplot2 figures (publications, reports,
  notebooks). Trigger when ggplot, geom_, aes, theme_, scale_, facet,
  patchwork, cowplot, ggrepel, viridis, palette, or ggsave appear. Not for
  R code style (use r-discipline) or Quarto (use quarto).
theme: r
version: v0.1.0
---

# ggplot2

## Scope

Operational rules for static R ggplot2 figures: layer composition, palettes, themes, multi-panel layouts, labels, and export. Apply whenever a ggplot2 figure is being built, debugged, restyled, or prepared for publication.

## Non-Goals

- Use a different plotting toolkit for base R graphics, lattice / trellis, Python (matplotlib / plotly / seaborn), or interactive web plots (plotly, htmlwidgets).
- Use a tables skill for `gt` / `kableExtra` output and a statistics skill for the modelling underneath the figure.
- Use a spatial-visualisation skill (or `sf` + `ggplot2::coord_sf()` directly) for maps and choropleths — explicitly deferred at brief gate 3b.
- Use `data-visualization` for toolkit-agnostic design rationale (chart form, palette, narrative, accessibility, tables) — this skill carries the R-syntactic rules; that one carries the why.
- Use `r-discipline` for general R code style, NAMESPACE, and package checks.
- Use `r-vignettes` for R package vignette prose (loaded alongside this skill when the figure lives in a vignette).
- Use `quarto` for Quarto document mechanics (chunk options, cross-refs, project config).

## Operating rules

Each rule fires on an observable trigger and has an observable correct state.

1. **Use `aes()` for mappings; keep constants outside.** A variable-to-aesthetic mapping (`colour = species`) goes inside `aes()`. A constant (`colour = "steelblue"`) goes outside, on the geom call. A constant placed inside `aes()` becomes a one-level mapping and produces the wrong colour with a spurious legend. This is the single most common ggplot2 mistake [@wickham-2024](references/bibliography.md#^wickham-2024); check it first when colours, shapes, or fills look wrong.

2. **Use `geom_col()` for pre-computed heights; `geom_bar()` only for counts.** `geom_bar()` defaults to `stat_count` and counts rows. When the data already contains the bar heights, use `geom_col()` (or `geom_bar(stat = "identity")`, but `geom_col()` reads more clearly) [@wickham-2024](references/bibliography.md#^wickham-2024). Mismatch surfaces as a single tall bar at height = n.

3. **Use `linewidth`, not `size`, on lines / borders / ribbons; pin `ggplot2 >= 3.5.0`.** The `size` aesthetic was split in ggplot2 3.4: line/polygon-border/ribbon thickness moved to `linewidth`; `size` retains its meaning on `geom_point`, `geom_text`, and other glyph geoms. Code that sets `size = …` on `geom_line`, `geom_hline`, `geom_smooth`, `geom_ribbon`, or polygon borders emits a deprecation warning. Set the project floor to `ggplot2 (>= 3.5.0)` in `DESCRIPTION` / `renv.lock` so the legend-internals rewrite (3.5) is also resolved [@ggplot2-news](references/bibliography.md#^ggplot2-news). When porting older snippets, search and replace `size =` on line geoms.

4. **Check top-down through the grammar when debugging.** When a plot is wrong, walk the stack: **data → mappings (`aes`) → layers → scales → coord → facets → theme**. Almost every "wrong colour / wrong shape / weird legend" bug localises in one of the first three. Do not swap the geom before checking the mapping [@wickham-2010](references/bibliography.md#^wickham-2010).

5. **Fix broken groups at the layer, not the plot.** Symptoms — sawtooth lines, a "fill aesthetic dropped" warning, all-grey bars — usually mean the default grouping (interaction of all mapped discretes) does not match the intended series. Add `aes(group = <var>)` to the *affected layer*, not the plot call, so other layers keep their own grouping [@wickham-2024](references/bibliography.md#^wickham-2024). Continuous variables mapped to `fill` on `geom_bar` need either `aes(group = ...)` or to be discretised first.

6. **Default to perceptually-uniform palettes; never ship `scale_*_hue()` to publication.** The ggplot2 default discrete scale (`scale_*_hue()`) is not colour-blind safe and collapses to one shade of grey in B&W [@wickham-2024](references/bibliography.md#^wickham-2024). Pick by structure:
   - Continuous, no midpoint → `scale_*_viridis_c()` (or `option = "magma" | "plasma" | "cividis"`).
   - Continuous, divergent → `scale_*_gradient2(low, mid, high, midpoint)`.
   - Discrete, ≤8 levels → `scale_*_viridis_d()` or `scale_*_brewer(palette = "Set2"|"Dark2")`.
   - Greyscale output → `scale_*_grey()` (discrete) or `scale_*_gradient(low, high)` (continuous).
   - Custom set → `scale_*_manual()` or `scale_*_gradientn()`.
   See `references/decision-trees.md` for the full palette decision tree and family-by-question chart.

7. **Set `na.value` explicitly on continuous colour scales.** The default grey for `NA` often *looks* like the low end of the scale and silently corrupts the reading. Set `na.value = "transparent"`, `na.value = NA`, or a vivid contrast colour when missingness itself carries meaning [@wickham-2024](references/bibliography.md#^wickham-2024).

8. **Match multi-panel composition to data structure, not aesthetic.**
   - Same data, panels by one variable, single story → `facet_wrap()` / `facet_grid()`.
   - Different ggplot2 objects, single page, want operator syntax and free alignment → `patchwork` (`+`, `|`, `/`, `plot_layout(guides = "collect")`) [@patchwork-docs](references/bibliography.md#^patchwork-docs).
   - Want cowplot themes, want `save_plot()`, or must mix a base R plot → `cowplot::plot_grid()` [@cowplot-docs](references/bibliography.md#^cowplot-docs).
   Faceting requires a discrete facet variable — discretise continuous variables with `cut_interval` / `cut_width` / `cut_number` first [@wickham-2024](references/bibliography.md#^wickham-2024). Full decision tree and patchwork operator cheatsheet in `references/decision-trees.md`.

9. **Start from a complete theme with `base_size`; override only what the style guide demands.** `theme_set(theme_bw(base_size = 10))` at the top of a script gives the whole document a consistent font hierarchy (titles ≈1.2× base, tick labels ≈0.8×) [@wickham-2024](references/bibliography.md#^wickham-2024). Override individual elements (`plot.title`, `panel.grid.minor`, `legend.position`) only when the journal style demands it. `element_blank()` removes the element *and* its space; a colour-less element (`colour = NA, fill = NA`) renders nothing but holds the space — use the second when plots must line up. Recipe and theme-element map in `references/theme-and-export.md`.

10. **Save with explicit dimensions; default to a vector device.** `ggsave(file, plot, width, height, units, dpi)` — always set `width` and `height` explicitly for publication; the on-screen device size is not what reviewers see [@wickham-2024](references/bibliography.md#^wickham-2024). Vector devices (`.pdf`, `.svg`) are the default; switch to raster (`.png`, `.tiff`, `dpi = 300` print, `600` high-res, `96` web) only when the plot has tens of thousands of overplotted glyphs or the target is MS Office. For `patchwork`/`cowplot` compositions, prefer `cowplot::save_plot()` over `ggsave()` — it handles compound figure sizing more predictably [@cowplot-docs](references/bibliography.md#^cowplot-docs). For fonts, default to `"sans"` / `"serif"` / `"mono"` unless `extrafont` / `showtext` + `cairo_pdf` is already set up — embedded-font failures break journal submissions silently.

11. **Use `ggrepel` for dense labels; filter the data first and set a seed.** `geom_text` / `geom_label` overplot; switch to `ggrepel::geom_text_repel()` or `geom_label_repel()`. Pass `data = subset(df, label_me)` to label only the points worth naming — default behaviour labels every row, which is almost never desired in publication [@ggrepel-docs](references/bibliography.md#^ggrepel-docs). Label placement uses simulated annealing; without `set.seed()` or the `seed =` argument labels jitter between renders and break reproducibility. Raise `max.overlaps` (default 10, can be `Inf`) when every label must appear; add `coord_cartesian(clip = "off")` + `plot.margin` when labels are pushed outside the panel.

12. **Use redundant encoding for accessibility on small discrete scales.** When categorical levels are few (≤4), map the variable to both `colour` and `shape` (or `linetype`) so the plot reads in monochrome and under colour-vision deficiencies [@wickham-2024](references/bibliography.md#^wickham-2024). This is the cheapest accessibility win; combine with a colour-blind-safe palette (rule 6) rather than substituting for it.

## Workflow

1. **Determine the figure's question first.** Distribution? Relationship? Composition? Time series? Pick the geom family from `references/decision-trees.md` before writing code. The geom is not the chart type — the question is.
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
- Set dimensions, device, and `dpi` explicitly in the `ggsave()` / `save_plot()` call.
- Verify fonts in the exported file render on a machine without the local fonts (open in a PDF viewer that does not have the system fonts).

When fixing a broken plot, restate which grammar component(s) changed (rule 4) so the user can see why the fix worked.

## Output

For each figure or revision, deliver:

1. The complete ggplot2 code block, ready to run.
2. The `ggsave()` / `save_plot()` call with explicit dimensions and device.
3. A one-line caption / alt-text summary suitable for the surrounding document.
4. A short rationale only for non-obvious choices (palette family, faceting strategy, position adjustment). Do not narrate the obvious.

## References

- `references/decision-trees.md` — geom-family-by-question table, multi-panel composition decision tree (faceting vs patchwork vs cowplot), palette decision tree. Load when starting a new figure or when the choice of geom / composition / palette is not already settled.
- `references/theme-and-export.md` — element-tree map, publication-theme recipe, `ggsave()` / `save_plot()` device and DPI table, font caveat. Load when restyling for a specific journal / report or when exporting for publication.
- `references/bibliography.md` — maps every `[@key]` citation in this skill to a full APA reference plus a portable URL. Load to resolve a citation (e.g., for a report's reference list) or when this skill is used outside the brain.

## Related skills

- `r-discipline` — general R code style, NAMESPACE, package checks. Apply alongside this skill for any R code inside the ggplot2 script.
- `r-vignettes` — when the figure lives in an R package vignette under `vignettes/`.
- `quarto` — Quarto document mechanics around the figure (chunk labels, `fig-cap`, cross-refs).
- `tutorial-authoring` — narrative craft when the figure is part of a tutorial.
