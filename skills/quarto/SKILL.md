---
name: quarto
description: >
  Use when writing, editing, reviewing, or rendering Quarto .qmd documents or
  configuring a Quarto project. Trigger when semantic line breaks, chunk
  labels, hashpipe options, callouts, cross-references, figure/table captions,
  _quarto.yml, freeze/cache, citations, or minimal prose diffs are involved.
  Invoke when Quarto policy defaults must govern the edit, including revealjs
  slide decks: themes, fragments, notes, embedded apps, offline and PDF
  delivery, and deck checks. Not R package vignette packaging (`r-discipline`), code
  behavior inside chunks (language discipline skills), or deck narrative
  (`presentation-designer`, `scientific-slides`).
theme: writing
version: v1.3.0
---

# Quarto

> Written for Quarto CLI 1.9.x.

## Scope

Opinionated Quarto policy for `.qmd` files: document structure, semantic line breaks, chunk labels, hashpipe options, figure/table cross-references, accessibility captions, project-level config, render discipline, and minimal-diff prose edits.

## Non-Goals

- Use the Quarto documentation, routed by `references/quarto-reference-map.md`, for feature syntax this policy does not prescribe.
- Use `software-documentation` for teaching structure, reader-first narrative craft, method explanations, task guides, site information architecture, documentation lifecycle, and accessible content. This skill owns their Quarto implementation: navigation, search, redirects, semantic markup, and rendering. Consult current official Quarto documentation for these feature details; preserve project conventions unless the task calls for changing them.
- Use `r-discipline` (vignettes reference) for the packaging, engine, and build rules of an R package vignette; this skill still governs its `.qmd` syntax.
- Use language discipline skills for code behavior inside chunks.
- For slides, `presentation-designer` owns the deck narrative and `scientific-slides` research-talk craft. This skill owns Quarto slide source, extensions, themes, rendering, bundled Reveal dependencies, and the rendered deck's runtime behavior and checks (`references/revealjs.md`); never repair generated HTML.

## Document structure

- Set the title and output format on standalone documents. On project pages, keep shared options in `_quarto.yml` or directory `_metadata.yml` and override only page-specific values. Leave document metadata out of ordinary `_name.qmd` include fragments and render a consuming document to check the fragment in context.
- Use **ATX headings** (`#`), not underline style. Keep heading hierarchy sequential — no skipping levels.
- One sentence per line (semantic line breaks) for clean diffs.
- Separate code chunks from prose with blank lines above and below.

## Code chunks

- Always label chunks: `` ```{r chunk-label} `` or `` ```{python chunk-label} ``.
- Use **kebab-case** for chunk labels (`load-data`, not `load_data` or `loadData`).
- No duplicate chunk labels in a document.
- Set `#| echo: false` for chunks whose output matters but code does not (reports/publications).
- Set `#| warning: false` and `#| message: false` only when the suppressed output is genuinely irrelevant — never to hide real problems.
- Use hashpipe syntax for chunk options, not chunk header options like `` ```{r, echo=FALSE} ``.
- Match the hashpipe prefix to the cell language: `#|` for R, Python, and Julia; `%%|` for Mermaid; `//|` for Graphviz/DOT. A `#|` line in a Mermaid or Graphviz cell lands in the diagram source instead of the cell header.
- Chunk options use **dashes, not dots** (`fig-cap`, not `fig.cap`) — the most common R Markdown → Quarto migration error.
- Put **all `library()` calls in a single setup chunk** at the top, not scattered through the document. List required R/Python packages there so the reader knows what to install.

## Cross-references and figures

- Use Quarto cross-reference syntax: `@fig-label`, `@tbl-label`, `@sec-label`, `@eq-label`.
- Label figures and tables with `#| label: fig-xxx` / `#| label: tbl-xxx`.
- Always include `#| fig-cap:` for figures and `#| tbl-cap:` for tables — these are cell options, so they cover computed output only.
- Label an authored markdown table by wrapping it in `::: {#tbl-xxx}` with the caption as the div's last line, and label a section on its heading (`## Methods {#sec-methods}`). Forms: `references/quarto-reference-map.md`.
- Set `#| fig-alt:` for accessibility on all figures.

## Output and rendering

- Prefer project-level `_quarto.yml` for shared options (format, theme, TOC) over per-document YAML.
- **`freeze` and `cache` are different mechanisms — not interchangeable.** `freeze: true` skips re-execution at project render (results stored in `_freeze/`); `cache` memoizes chunk execution per engine. Use `freeze` for project-render stability; use `cache` for expensive chunks during interactive authoring.
- **Cell-level `#| cache: true` only works for R (knitr).** For Python/Julia and other engines it is silently ignored — set caching at document level via `execute:\n  cache: true` in YAML, and for Python install `jupyter-cache` (`pip install jupyter-cache`).
- Keep rendered output out of version control unless explicitly required.
- **Project files are ignored under hidden directories.** When the render path contains a dot-directory (for example `.tmp/`), `_quarto.yml` and `_variables.yml` silently do nothing and `{{< var >}}` renders as `?var:name` (observed with Quarto 1.9.38). There, load values through document `metadata-files:` and `{{< meta >}}`, and search the rendered output for `?var` and `?meta`.
- For `format: revealjs` output, load `references/revealjs.md` before adding notes, fragments, motion, media or embedded apps, offline or PDF delivery, and before calling a deck done; its checks gate completion.

## Section numbers

- Switch numbering on in project configuration (`number-sections`, `number-depth`), never by typing numbers into headings. A page or folder opts out with `number-sections: false` in its front matter or a `_metadata.yml`.
- House style ends every number with a dot (`1.`, `1.1.`). HTML has no option for it: add `.header-section-number::after { content: "."; }` to the theme, which covers headings and the contents list. Typst takes `section-numbering: "1.1.1."`, ignores `number-depth`, and needs `#show heading.where(level: N): set heading(numbering: none)` for each deeper level.
- Leave `crossref` unset: `crossref: false` with `number-sections: true` prints each number twice (Quarto 1.9.38). To keep figures and tables unnumbered, give them no `fig-`/`tbl-` ids.
- Put the page title in front matter. A title written as a first-level heading is numbered as a section.
- An empty span after a heading (`[]{#old-id}`), used to keep an old anchor, is safe in HTML and breaks Typst: the span's label replaces the heading's own. Keep such spans out of sources rendered to PDF.

## Prose style

- Write in present tense, active voice.
- Keep paragraphs short — prefer 3–5 sentences.
- Use callout blocks for asides, warnings, and tips instead of bold/italic emphasis. Five types are defined — `note`, `warning`, `important`, `tip`, `caution` — and a level-2 heading inside the div sets a custom title.
- Use Quarto's native citation syntax (`[@key]`) with a `.bib` file rather than inline references. Preserve the project's citation style and existing CSL configuration. Set a CSL file only when required by the project or publication, and verify that the referenced file exists.

## Change discipline

- **Minimal diff.** Touch only what is necessary. Do not reflow or reformat untouched prose.
- **No silent content changes.** Changes to methodology, results, or interpretation must be stated.
- When editing code chunks, follow the R or Python discipline skills as appropriate.

## Verification

- For document-local changes, render the affected document and inspect the changed output. When data or sourced code changes, render the consuming `.qmd` directly to bypass project freeze; add `--cache-refresh` if the execution cache could reuse stale results. A global render with `freeze: auto` can reuse results when external inputs change but the document source does not.
- For shared navigation or format changes, render the affected project and inspect the resulting navigation or representative pages in each affected output format.
- Check chunk labels are unique and kebab-case.
- Confirm figures and tables have labels, captions, and figure alt text where applicable.
- Check that warnings/messages are suppressed only deliberately.
- To view an SVG without a browser, compile a one-line `.typ` file containing `#image("<file>.svg")` with `quarto typst compile` to PNG; `--pages` selects pages of a longer document.
- Report skipped render checks and residual risk.

## Output

- State changed `.qmd` files, render command/result, chunk-label issues, cross-reference/citation status, and remaining risk.
- Separate Quarto policy issues from tutorial craft, R vignette constraints, or code behavior.

## References

- Using Quarto feature syntax beyond these policy defaults, such as cell-option prefixes, cross-reference labels, callout types, or document-level `execute:` defaults: `references/quarto-reference-map.md`
- Building, delivering or checking a revealjs deck: `references/revealjs.md`
- Capturing and checking every state of a served revealjs deck: `scripts/check-deck.cjs`; usage in `references/revealjs.md#verify`
- Tracing a source cited in `references/revealjs.md`: `references/bibliography.md`
- Starting a minimal Quarto deck with theme and reduced-motion wiring: copy all three files in `assets/revealjs/`
