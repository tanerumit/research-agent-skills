# Quarto reference map

Load when a `.qmd` task needs feature syntax the policy in `SKILL.md` does not prescribe. The authoritative reference is the Quarto documentation; this file routes to it and carries only the forms the policy itself mandates.

Written for Quarto CLI 1.9.x.

## Where to look

| Task | Documentation |
|---|---|
| Code cell options and execution | https://quarto.org/docs/computations/execution-options.html |
| Cross-references | https://quarto.org/docs/authoring/cross-references.html |
| Figures, subfigures, layout | https://quarto.org/docs/authoring/figures.html |
| Tables | https://quarto.org/docs/authoring/tables.html |
| Citations and footnotes | https://quarto.org/docs/authoring/citations.html |
| Callout blocks | https://quarto.org/docs/authoring/callouts.html |
| Divs, spans, and attributes | https://quarto.org/docs/authoring/markdown-basics.html |
| Article layout and page columns | https://quarto.org/docs/authoring/article-layout.html |
| Shortcodes | https://quarto.org/docs/authoring/shortcodes.html |
| Conditional content | https://quarto.org/docs/authoring/conditional.html |
| Diagrams (Mermaid, Graphviz) | https://quarto.org/docs/authoring/diagrams.html |
| YAML front matter and formats | https://quarto.org/docs/reference/formats/html.html |
| Reveal slides, notes, fragments, themes | https://quarto.org/docs/presentations/revealjs/ |
| Project configuration (`_quarto.yml`) | https://quarto.org/docs/projects/quarto-projects.html |
| Compute engines (knitr, jupyter, julia) | https://quarto.org/docs/computations/execution-options.html#engine-binding |
| Extensions | https://quarto.org/docs/extensions/ |
| Migration from R Markdown, bookdown, blogdown, xaringan, distill | https://quarto.org/docs/faq/rmarkdown.html |

Read a migration page only when converting an existing project, never when authoring a new document.

## Cell-option comment prefixes

The hashpipe prefix is the cell language's own comment character followed by `|`. Using `#|` in a Mermaid or Graphviz cell puts the option in the diagram source instead of the cell header.

| Cell language | Prefix |
|---|---|
| R, Python, Julia | `#|` |
| Mermaid | `%%|` |
| Graphviz / DOT, Observable JS | `//|` |

For example, `//| echo: false` hides source in an `{ojs}` cell.

## Cross-reference label forms

Each referenceable thing carries a type-prefixed label and is cited with `@`. The label lives in a different place depending on what is being labelled.

| Target | Where the label goes | Example |
|---|---|---|
| Computed figure | cell option | `#| label: fig-runoff` → `@fig-runoff` |
| Computed table | cell option | `#| label: tbl-gauges` → `@tbl-gauges` |
| Authored figure | image attributes | `![Caption](plot.png){#fig-runoff fig-alt="…"}` |
| Authored table | enclosing div | `::: {#tbl-gauges}` … `:::` |
| Section | heading attributes | `## Methods {#sec-methods}` → `@sec-methods` |
| Equation | after the display math | `$$…$$ {#eq-budget}` → `@eq-budget` |

An authored markdown table takes its caption from the last line inside the div:

```markdown
::: {#tbl-gauges}

| Gauge | Area (km²) |
| ----- | ---------- |
| A     | 1240       |

Catchment areas of the study gauges.
:::
```

Subfigures use a layout div whose final line is the group caption:

```markdown
::: {#fig-panels layout-ncol=2}
![Baseline](baseline.png){#fig-baseline}

![Stressed](stressed.png){#fig-stressed}

Runoff under baseline and stressed climates.
:::
```

## Callout types

Five types are defined: `note`, `warning`, `important`, `tip`, `caution`. A level-2 heading inside the div overrides the default title.

```markdown
::: {.callout-warning}

## Extrapolation beyond the calibration range

The emulator is unconstrained above 4 °C.

:::
```

## Document-level execution defaults

Set defaults once in the front matter and override per cell only where a cell genuinely differs.

```yaml
execute:
  echo: false
  warning: false
  message: false
```

Caching is engine-bound: cell-level `#| cache: true` applies to knitr (R) only. For every other engine set `execute: cache: true` at document level; the Jupyter engine additionally requires `jupyter-cache` (`pip install jupyter-cache`).
