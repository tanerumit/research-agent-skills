---
name: r-vignettes
description: >
  Use when creating, developing, converting, or revising R package vignettes
  under vignettes/. Trigger when .qmd vignettes, .Rmd conversion, vignette
  render commands, quarto defaults, or chunk conventions are involved.
  Invoke only for package vignettes, not README or reference docs.
theme: r
version: v0.2.0
---

# R Package Vignettes

## Scope

R package vignette scope and format rules: allowed files under `vignettes/`, `.qmd` format, Quarto defaults, chunk conventions, render command, and final deliverables.

## Non-Goals

- Use `tutorial-authoring` for tutorial narrative craft and pedagogy.
- Use `quarto` for general Quarto syntax and policy.
- Use `r-discipline` for R code changes inside package source or vignette chunks.
- Do not use this for README files, roxygen help pages, pkgdown articles, or API reference docs.
- Treat the role/skill boundary as delivery versus rules: writing roles own prose deliverables; this skill supplies R-vignette constraints.

Scope-and-format skill for vignettes living under `vignettes/` in an R package. The **craft** of writing a good tutorial — narrative arc, audience framing, structure template, anti-patterns — lives in `tutorial-authoring`. The **format** itself — Quarto front matter, chunk options, cross-references, callouts — lives in `quarto`. This skill enforces only what is specific to R-package vignettes.

## When to use

Activate **only** when the user explicitly asks to create, develop, or revise a vignette under `vignettes/`. Do not activate for README edits, roxygen help pages, pkgdown articles, or general documentation.

Always load alongside:

- `tutorial-authoring` — for the narrative and pedagogical craft.
- `quarto` — for `.qmd` formatting and policy.

## File-format rule

**All vignettes are `.qmd` (Quarto).** If revising an existing `.Rmd` file, convert it to `.qmd` as part of the revision and delete the original `.Rmd`.

When converting, update chunk options from the R Markdown form (`{r, eval=FALSE}`) to Quarto hashpipe (`#| eval: false`).

A `.qmd` vignette builds only when three pieces are in place together: `DESCRIPTION` declares `VignetteBuilder: quarto`, `DESCRIPTION` lists `quarto` in `Suggests`, and the vignette front matter carries `%\VignetteEngine{quarto::html}` in its `vignette:` block. Make the two `DESCRIPTION` edits as part of the conversion — this is the one sanctioned exception to the `DESCRIPTION` scope rule below. When the task explicitly forbids `DESCRIPTION` changes, keep the file as `.Rmd` and flag the blocked conversion instead of shipping a vignette the package cannot build.

## Required references

Before writing any content, read:

- [`references/quarto-defaults.yml`](references/quarto-defaults.yml) — YAML front matter and the hidden setup chunk used at the top of every vignette in this portfolio.
- [`references/chunk-conventions.md`](references/chunk-conventions.md) — chunk labels, callout boxes, tables, math conventions specific to R-vignette use.

## Scope rules

- **Allowed files:** only `.qmd` files under `vignettes/`.
- **Do not** modify R source under `R/`, tests under `tests/`, `NAMESPACE`, or data directories. Touch `DESCRIPTION` only for the vignette-engine keys named in the file-format rule (`VignetteBuilder: quarto`, `Suggests: quarto`).
- **Do not** create new vignettes unless explicitly requested. Revise existing ones.
- **Do not** rename files unless the current name is misleading — flag the rename explicitly before doing it.
- If a vignette calls a function not in the current package namespace, flag it as **[STALE API]** rather than silently fixing the call.
- Preserve existing `eval: false` chunks unless you can confirm the code runs.

## Verification

After revising, render to verify the vignette is self-contained and runs cleanly:

```bash
quarto render vignettes/<filename>.qmd --to html
```

The default front matter in `quarto-defaults.yml` includes `self-contained: true`, so the rendered `.html` is a single portable file. **Verify the render completes without errors before reporting done.**

Report skipped render checks, stale APIs, preserved non-executed chunks, and residual risk.

## Output

For each revised vignette, deliver:

1. The complete revised `.qmd` file.
2. A rendered standalone `.html` file in the same folder.
3. A changelog (≤20 lines) summarizing what changed and why.

## References

- `tutorial-authoring` — the narrative craft. Always loaded with this skill.
- `quarto` — Quarto policy (semantic line breaks, chunk labels, project config).
- `r-discipline` — for any R code inside vignette chunks.
