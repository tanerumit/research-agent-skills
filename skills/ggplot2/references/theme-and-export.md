# Themes and export

Load when restyling for a specific journal / report style, or when preparing a figure for publication export. Used by `SKILL.md` rules 9 and 10.

## The four-part theme model

ggplot2's theme system has four ingredients [@wickham-2024](bibliography.md#^wickham-2024):

1. **Theme elements** — named hooks like `plot.title`, `axis.ticks.x`, `legend.position`, `panel.grid.major`, `strip.text`. Roughly 40 of them, grouped under `plot.*`, `axis.*`, `legend.*`, `panel.*`, `strip.*`.
2. **Element functions** — `element_text()`, `element_line()`, `element_rect()`, `element_blank()`. These describe *how* to draw the element.
3. **`theme()`** — overrides element values: `theme(plot.title = element_text(face = "bold", size = 12))`.
4. **Complete themes** — `theme_grey()` (default), `theme_bw()`, `theme_minimal()`, `theme_classic()`, `theme_linedraw()`, `theme_light()`, `theme_dark()`, `theme_void()`. Each sets every element to coordinated values [@wickham-2024](bibliography.md#^wickham-2024).

Element functions **inherit**: setting `axis.text = element_text(size = 9)` affects both `axis.text.x` and `axis.text.y` unless they are overridden explicitly. All complete themes accept `base_size`, which scales the whole element tree (titles ≈1.2× base, tick labels ≈0.8×). Use `base_size` for a consistent font hierarchy rather than setting each element separately [@wickham-2024](bibliography.md#^wickham-2024).

### Element tree map

| Family       | Common elements                                                                                | Notes                                                                          |
|--------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------|
| `plot.*`     | `plot.background`, `plot.title`, `plot.subtitle`, `plot.caption`, `plot.margin`, `plot.tag`    | The outer frame.                                                               |
| `axis.*`     | `axis.line`, `axis.text`, `axis.title`, `axis.ticks`, `axis.ticks.length`                       | Each has `.x` / `.y` variants.                                                 |
| `legend.*`   | `legend.background`, `legend.key`, `legend.text`, `legend.title`, `legend.position`, `legend.direction`, `legend.box` | **ggplot2 3.5 reorganised this family substantially** [@ggplot2-news](bibliography.md#^ggplot2-news); legacy snippets may need adjustment. |
| `panel.*`    | `panel.background`, `panel.border`, `panel.grid.major`, `panel.grid.minor` (with `.x`/`.y`), `panel.spacing` | The drawing area.                                                              |
| `strip.*`    | `strip.background`, `strip.text`, `strip.text.x`, `strip.text.y`, `panel.spacing.x` / `.y`     | `strip.text.y` only affects `facet_grid()`; `facet_wrap()` uses only `strip.text.x` [@wickham-2024](bibliography.md#^wickham-2024). |

### `element_blank()` vs colour-less element

- `element_blank()` removes the element **and** reclaims its space.
- An `element_rect(colour = NA, fill = NA)` or `element_line(colour = NA)` renders nothing but **still occupies the same space**.

Use the second variant when multiple plots must line up despite some panels lacking a particular element (e.g. legend positions need to match across a patchwork composition where one plot has no legend).

## Publication theme recipe

Start from a complete theme close to the target style; override only the elements the style guide demands [@wickham-2024](bibliography.md#^wickham-2024):

```r
plot +
  theme_bw(base_size = 10) +
  theme(
    plot.title       = element_text(face = "bold", size = 12),
    panel.grid.minor = element_blank(),
    panel.grid.major = element_line(colour = "grey80", linewidth = 0.2),
    legend.position  = "bottom",
    axis.ticks       = element_line(colour = "grey50", linewidth = 0.2)
  )
```

For repeated use across a script or document, set once at the top:

```r
theme_set(theme_bw(base_size = 10))
```

Override per-plot only when a specific figure needs deviation. This is more maintainable than per-plot theme blocks and yields a consistent document.

### Common publication-figure moves

- `panel.grid.minor = element_blank()` — reduce non-data ink.
- `panel.grid.major.x = element_blank()` — for horizontal bar charts where the x-grid is noise.
- `legend.position = "bottom"` — keeps the plotting region close to rectangular; matches most journal columns.
- `strip.background = element_rect(fill = "grey95", colour = NA)` — softer facet strips.

### Alternative complete themes

If the built-in set doesn't fit [@ggplot2-extensions-gallery](bibliography.md#^ggplot2-extensions-gallery):

- `cowplot::theme_cowplot()`, `theme_minimal_grid()`, `theme_minimal_hgrid()` — publication-tuned, cowplot's signature.
- `ggthemes` — Tufte, Economist, FiveThirtyEight, WSJ, Stata.
- `hrbrthemes` — typography-forward; expects specific fonts installed.
- `ggdark` — dark-mode variants of complete themes.

## Export

### `ggsave()` and `save_plot()`

`ggplot2::ggsave()` saves the last-rendered plot, picks a device from the filename extension, and accepts `width`, `height`, `units` (default `"in"`), and `dpi`. Supports `.pdf`, `.svg`, `.eps`, `.png`, `.jpg`, `.tiff`, `.wmf` [@wickham-2024](bibliography.md#^wickham-2024).

**Always set `width` and `height` explicitly** for any output intended for publication or external sharing. The on-screen RStudio device size is not what reviewers see.

```r
ggsave("figure-3.pdf", plot, width = 90, height = 70, units = "mm")
ggsave("figure-3.png", plot, width = 90, height = 70, units = "mm", dpi = 600)
```

For `patchwork` or `cowplot::plot_grid()` compositions, prefer `cowplot::save_plot()` over `ggsave()` — it handles compound-figure sizing more predictably [@cowplot-docs](bibliography.md#^cowplot-docs):

```r
cowplot::save_plot("figure-4.pdf", composed, base_width = 180, base_height = 120, units = "mm")
```

### Device choice

| Device   | Use when                                                                       | Notes                                                            |
|----------|--------------------------------------------------------------------------------|------------------------------------------------------------------|
| `.pdf`   | Default for journal submission                                                 | Vector, infinitely scalable, small files for line art.            |
| `.svg`   | Web embedding, editable in Inkscape / Illustrator                              | Vector. Same advantages as PDF; better for web.                  |
| `.eps`   | Older journals that require EPS                                                | Vector. Largely superseded by PDF.                               |
| `.png`   | MS Office targets, web, or >10⁴ overplotted glyphs                             | Raster. `dpi = 300` print, `dpi = 600` high-res, `dpi = 96` web. |
| `.tiff`  | Some journals require TIFF for raster                                          | Raster. Larger files; same `dpi` guidance as PNG.                |
| `.jpg`   | Avoid for figures with sharp edges or text                                     | Raster with lossy compression; only for photographic content.    |

Vector is the default; switch to raster only when the figure has tens of thousands of overplotted glyphs (a vector PDF of a 100,000-point scatter is huge and slow to open) or when the target rendering pipeline handles vectors poorly (MS Office).

### Font embedding

PDFs from the default `pdf` device may reference fonts the reviewer's machine does not have, producing silent font substitution at the journal.

- Safe default: stick to `"sans"`, `"serif"`, `"mono"` and don't fight it.
- When a specific typeface is required: use `extrafont` or `showtext` + the `cairo_pdf` device. The ggplot2 book treats this as "particularly challenging" [@wickham-2024](bibliography.md#^wickham-2024), so allow setup time and verify the exported PDF in a fresh viewer.
- Verify the final PDF on a machine without your system fonts before declaring done.

## Version-pin reminder

Before exporting, confirm the project pins `ggplot2 (>= 3.5.0)` (in `DESCRIPTION` `Imports:`, `renv.lock`, or the environment manifest). This both finalises the `size` → `linewidth` split (3.4) and the legend-internals rewrite (3.5), so deprecation warnings don't surface mid-render [@ggplot2-news](bibliography.md#^ggplot2-news). Snippets copied from older blog posts, Stack Overflow answers, or older book editions are the common source of stale `size = ...` on line geoms — search and replace before merging.
