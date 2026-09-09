---
name: quarto
description: >
  Use when writing, editing, reviewing, or rendering Quarto .qmd documents or
  configuring a Quarto project. Trigger when semantic line breaks, chunk
  labels, hashpipe options, callouts, cross-references, figure/table captions,
  _quarto.yml, freeze/cache, citations, or minimal prose diffs are involved.
  Invoke when Quarto policy defaults must govern the edit. Not R package
  vignettes (`r-vignettes`) or code behavior inside chunks (language
  discipline skills).
theme: quarto
version: v1.2.0
---

# Quarto

> Written for Quarto CLI 1.9.x.

## Scope

Opinionated Quarto policy for `.qmd` files: document structure, semantic line breaks, chunk labels, hashpipe options, figure/table cross-references, accessibility captions, project-level config, render discipline, and minimal-diff prose edits.

## Non-Goals

- Use the Quarto documentation, routed by `references/quarto-reference-map.md`, for feature syntax this policy does not prescribe.
- Use `tutorial-authoring` for teaching structure and reader-first narrative craft.
- Use `r-vignettes` when the `.qmd` is specifically an R package vignette.
- Use language discipline skills for code behavior inside chunks.
- Treat the role/skill boundary as policy versus deliverable: writing roles own documents; this skill supplies Quarto defaults.

Policy skill. Prescriptive rules for `.qmd` files in this portfolio; it is the only Quarto skill, so it also routes feature questions to the official documentation via `references/quarto-reference-map.md`.

## Document structure

- Always include a YAML header with at minimum: `title`, `format`.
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

## Prose style

- Write in present tense, active voice.
- Keep paragraphs short — prefer 3–5 sentences.
- Use callout blocks for asides, warnings, and tips instead of bold/italic emphasis. Five types are defined — `note`, `warning`, `important`, `tip`, `caution` — and a level-2 heading inside the div sets a custom title.
- Use Quarto's native citation syntax (`[@key]`) with a `.bib` file rather than inline references. Set `csl: apa.csl` to match the brain's APA-7 citation standard.

## Change discipline

- **Minimal diff.** Touch only what is necessary. Do not reflow or reformat untouched prose.
- **No silent content changes.** Changes to methodology, results, or interpretation must be stated.
- When editing code chunks, follow the R or Python discipline skills as appropriate.

## Verification

- Render or specify the relevant `quarto render` command when changed chunks, cross-references, citations, or outputs need validation.
- Check chunk labels are unique and kebab-case.
- Confirm figures and tables have labels, captions, and figure alt text where applicable.
- Check that warnings/messages are suppressed only deliberately.
- Report skipped render checks and residual risk.

## Output

- State changed `.qmd` files, render command/result, chunk-label issues, cross-reference/citation status, and remaining risk.
- Separate Quarto policy issues from tutorial craft, R vignette constraints, or code behavior.
- Use `skill-maintenance` for future score-only reviews, behavioral checks, or remediation backlogs for this skill.

## References

- `references/quarto-reference-map.md` — load when a task needs Quarto feature syntax beyond these policy defaults: the task-to-documentation map, cell-option prefixes per engine, cross-reference label placement, callout types, and document-level `execute:` defaults.
