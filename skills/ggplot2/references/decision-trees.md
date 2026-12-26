# ggplot2 decision trees

Load when starting a new figure or when the geom, composition, or palette choice is not already settled. Used by `SKILL.md` rules 6 and 8.

## Geom family by question

The figure's *question* (not the data type) drives the geom family. Pick from this table before writing code [@wickham-2024, chs. 8–9].

| Question of the figure                          | Geom family                                                            |
|-------------------------------------------------|------------------------------------------------------------------------|
| Relationship between two continuous variables   | `geom_point`, then `geom_smooth` if a trend is wanted                  |
| Distribution of one continuous variable         | `geom_histogram`, `geom_density`, `geom_freqpoly`                      |
| Distribution by group                           | `geom_boxplot`, `geom_violin`, `geom_jitter` (overlay)                 |
| Counts by category                              | `geom_bar` (counts) or `geom_col` (pre-computed values)                |
| Composition of a whole, by category             | `geom_bar(position = "fill")` or `geom_area(position = "fill")`        |
| Time series                                     | `geom_line` (+ `geom_ribbon` for uncertainty)                          |
| 2D density / heatmap                            | `geom_tile`, `geom_raster`, `geom_density_2d`, `geom_bin_2d`           |
| Labels on a subset of points                    | `geom_text` / `geom_label`, or `ggrepel::geom_text_repel`              |
| Reference geometry (thresholds, baselines)      | `geom_hline`, `geom_vline`, `geom_abline`, or `annotate(...)`          |

The full function index is [@ggplot2-reference](bibliography.md#^ggplot2-reference).

### Individual vs collective geoms

Geoms divide into **individual** (one graphical object per row — `geom_point`, `geom_text`, `geom_tile`, `geom_raster`) and **collective** (many rows combined into one object — `geom_boxplot`, `geom_violin`, `geom_polygon`, `geom_density`, `geom_smooth`, `geom_ribbon`). Lines/paths fall between: each segment ties two rows together [@wickham-2024](bibliography.md#^wickham-2024).

The practical consequence is the `group` aesthetic and the *aesthetics-must-match* rule: when rows feeding one collective object disagree on an aesthetic, ggplot2 reverts to a default rather than blend. For lines, the colour of segment *i* comes from observation *i*; the final point's colour is not used. The fix when this matters is to interpolate the data manually before plotting.

### Bars: position adjustment is rhetorical

For a bar chart with `fill` mapped to a second variable [@wickham-2024](bibliography.md#^wickham-2024):

- `position = "stack"` (default) — stacked bars; reads *"total size, with composition."*
- `position = "dodge"` — side-by-side; reads *"comparison across groups within each x."*
- `position = "fill"` — bars normalised to 1; reads *"composition only, totals discarded."*

The choice is the question the figure is answering. Stack is the right default only when the absolute total is the primary message.

For nonnegative vertical bars on a linear scale, use `scale_y_continuous(expand = expansion(mult = c(0, 0.05)))` when the bars should meet the panel edge at zero. This removes padding below the bars and leaves 5% of the data range above them.

### Percentage labels

Match the formatter to the units in the plotted column. For a fraction such as `0.25`, use `scale_y_continuous(labels = scales::label_percent())`. For an already-scaled percentage such as `25`, use `scale_y_continuous(labels = scales::label_percent(scale = 1))`. Both display `25%`. Bars normalised with `position = "fill"` use the fraction formatter.

## Multi-panel composition

```
                    ┌─ Same data, panels by a variable,
                    │  single story / single comparison?
                    │                                       → facet_wrap(~ var) / facet_grid(rows ~ cols)
Multi-panel? ───────┤
                    │  Different ggplot2 objects, share a page,
                    │  want operator syntax and free alignment? → patchwork
                    │
                    │  Need cowplot themes? Need save_plot()?
                    └─ Need to mix in a base R plot?           → cowplot::plot_grid()
```

### Faceting

`facet_wrap(~ var)` lays a 1D ribbon of panels wrapped into 2D. `facet_grid(rows ~ cols)` lays a 2D grid where rows share a y-scale and columns share an x-scale [@wickham-2024](bibliography.md#^wickham-2024).

- `scales = "fixed"` (default) — patterns across panels are comparable.
- `scales = "free"` / `"free_x"` / `"free_y"` — patterns within each panel are comparable, at the cost of cross-panel comparability.
- `facet_grid(space = "free")` — sizes each panel proportionally to its scale's range; useful for categorical y-axes with very different numbers of categories per row.
- A layer missing the faceting variable appears in *every* panel — the idiomatic way to add a reference line or background-context layer that repeats across panels [@wickham-2024](bibliography.md#^wickham-2024).

### patchwork

Operator API [@patchwork-docs](bibliography.md#^patchwork-docs):

- `p1 + p2` — compose; patchwork picks a grid heuristically.
- `p1 | p2` — force a single row.
- `p1 / p2` — force a single column.
- `p1 | (p2 / p3)` — nest for complex layouts.
- `plot_layout(ncol = ..., guides = "collect")` — explicit grid + legend deduplication.
- `plot_annotation(tag_levels = "A")` — sub-figure labels (A, B, C…).

The killer feature is **alignment**: patchwork aligns plotting regions across the composition, even when individual plots have different axis-label widths or contain facets [@wickham-2024](bibliography.md#^wickham-2024). That alignment is what makes the result feel publication-ready.

### cowplot

Reach for cowplot specifically when [@cowplot-docs](bibliography.md#^cowplot-docs):

1. You want `theme_cowplot()`, `theme_minimal_grid()`, or `theme_minimal_hgrid()` (publication-tuned themes; cowplot ≥ 1.0 no longer alters the default ggplot2 theme, so themes must be set explicitly).
2. You want `plot_grid(p1, p2, labels = c("A", "B"))` for fine-grained label control, or `save_plot()` for predictable export of compound figures.
3. You must mix a base R plot beside ggplot2 plots in the same grid.

## Palette implementation

`data-visualization` owns palette choice and accessibility; this table implements the selected encoding. Do not substitute an ordered ramp for nominal categories merely because both accept discrete inputs.

| Selected design | ggplot2 implementation |
|---|---|
| Named nominal palette (e.g. Okabe–Ito) | `scale_colour_manual(values = named_colours)` |
| Sequential continuous ramp | `scale_colour_viridis_c()` (or matching fill scale) |
| Meaningful diverging midpoint | `scale_colour_gradient2(low, mid, high, midpoint)` |
| Ordered discrete ramp | `scale_colour_viridis_d()` or selected sequential Brewer palette |
| Explicit custom gradient | `scale_colour_gradientn(colours = ..., values = ...)` |

Keep named mappings and scale limits consistent across panels. Use direct labels, shape, linetype, or faceting for distinctions colour alone cannot reliably convey. Inspect at export size, including grayscale when required by the output medium.

### Building custom gradients

When no pre-built palette fits [@wickham-2024](bibliography.md#^wickham-2024):

- `scale_*_gradient(low, high)` — two-colour linear interpolation.
- `scale_*_gradient2(low, mid, high, midpoint)` — three-colour with a meaningful midpoint.
- `scale_*_gradientn(colours = c(...), values = c(...))` — n-colour interpolation; the way to pass colours from `colorspace::heat_hcl(7)`, `scico::scico(7, palette = "batlow")`, or any other palette package.

Specify colours via **HCL or Munsell** colour spaces rather than RGB hex when constructing sequential ramps: holding hue constant while varying chroma and luminance produces a perceptually ordered ramp [@wickham-2024](bibliography.md#^wickham-2024). The `munsell` and `colorspace` packages provide selection helpers that drop directly into `scale_*_gradient*()` calls.

### Multi-plot colour consistency

When the same categorical variable is colour-mapped across multiple separate `ggplot()` calls (not facets), use `limits = c(...)` on the discrete scale to fix the level order — otherwise the colour assignment shifts when some levels are absent from one plot.
