# R package vignettes

Packaging, scope, and build rules for `.qmd` and `.Rmd` files under `vignettes/`. Load when creating, converting, or revising a package vignette. The narrative belongs to `software-documentation` (its tutorial-authoring reference for guided learning, its procedure for method explanations); `.qmd` syntax, chunk options, callouts, and cross-references belong to `quarto`. README files, roxygen help pages, and pkgdown articles are not vignettes.

## Format and engine

- **Preserve what the package uses.** Keep an existing vignette's `.Rmd` or `.qmd` format, engine, and conventions during a revision. Do not apply Quarto-only syntax to a retained `.Rmd` source.
- **Choose a new vignette's format from the package's build setup.** A Quarto vignette needs its `vignette:` metadata block with `VignetteEngine{quarto::html}`, plus `VignetteBuilder: quarto` and `quarto` in `Suggests` in `DESCRIPTION`. Start from [`vignette-quarto-defaults.yml`](vignette-quarto-defaults.yml); when revising, established project settings win over that block.
- **Convert only on request** or where an established project policy requires it. Prose work alone does not authorize deleting a source file or changing package metadata.

For an authorized conversion:

1. Check the target engine's current package requirements.
2. Update front matter, chunk syntax (`{r, eval=FALSE}` becomes `#| eval: false`), and `DESCRIPTION` together. Preserve other builders and dependencies still in use.
3. Verify the replacement through the package's vignette build before removing the original.
4. If the required metadata change is out of scope, keep the original and report the blocker.

## Scope of a vignette assignment

- **Allowed files:** `.qmd` or `.Rmd` files under `vignettes/` and the assets the task requires.
- **Leave package code alone.** Do not modify `R/`, `tests/`, `NAMESPACE`, or data directories. Touch `DESCRIPTION` only for the engine or dependency change an authorized migration or a requested new Quarto vignette requires.
- **Revise existing vignettes; create a new one only when asked.**
- **Rename a file only when its name is misleading,** and flag the rename before doing it.
- **Flag stale calls.** When a vignette calls a function that is not in the current package namespace, mark it **[STALE API]** and report it; do not silently rewrite the call.
- **Keep non-executed chunks non-executed** (`eval=FALSE` or `eval: false`) unless execution is verified.

## Verification

Use the package's existing render or build command for the retained format. Inspect execution settings first, so a render does not start an unexpected download or simulation. For `.qmd`, a document-level check is:

```bash
quarto render vignettes/<filename>.qmd --to html
```

A document render does not establish package-build compatibility: the `quarto::html` engine fixes its own HTML styling and ignores most `format: html` overrides. After an engine migration, also run the package vignette build. Keep the project's output location and artifact-retention policy.

Report the revised source, the render or build result and artifact location, a short changelog, and any skipped render check, stale API, or preserved non-executed chunk.
