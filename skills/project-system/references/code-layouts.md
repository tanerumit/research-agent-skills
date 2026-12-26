# Code layouts

Use alongside [layout.md](layout.md), which owns shared project structure. Retain coherent existing project conventions unless migration has a concrete benefit. Choose the section by the code being maintained; environment selection is a separate decision.

| Project contents | Source | Tests | Package metadata |
|---|---|---|---|
| Analysis scripts | `scripts/r/`, `scripts/python/` | Project-specific | None required |
| R package | `R/` | `tests/testthat/` | `DESCRIPTION` |
| Python package | `src/<package>/` | `tests/` | `pyproject.toml` |
| R + Python packages | `R/`, `python/<package>/` | `tests/testthat/`, `python/tests/` | Both |

Create optional paths only when needed. Shared root files and `dev/` follow `layout.md`.

## Analysis scripts

Use Copier's `analysis` type without packaging and select `analysis_languages`: R, Python, both, or neither. A nonempty selection creates a Pixi environment and selected parse-check helpers in `dev/scripts/`; source folders `scripts/r/` and `scripts/python/` are created only when needed. The bundled scaffold supplies `pixi.toml` with `check` and `lint` tasks. Do not add `R/`, `src/`, `python/`, `DESCRIPTION`, or `pyproject.toml` until packaging is needed.

## R package

```text
R/                         # Package source
man/                       # roxygen2 output
tests/testthat.R
tests/testthat/             # test-<module>.R; committed _snaps/ baselines
vignettes/                 # Shipped long-form articles, when needed
inst/extdata/              # Bundled datasets
inst/extcode/              # Scripts users copy and run
DESCRIPTION
NAMESPACE                  # roxygen2 output
NEWS.md
.Rbuildignore
.lintr
<project_slug>.Rproj
_pkgdown.yml               # When using pkgdown
docs/                      # Generated pkgdown output
```

- Keep one conceptual module per file in `R/`; group related files with prefixes such as `wavelet_cwt.R`. Use `utils.R` or `utils_internal.R` for internals and `zzz.R` for globals. CRAN does not support subdirectories inside `R/`.
- Generate `man/` and `NAMESPACE` with `devtools::document()`; do not hand-edit them.
- Access bundled datasets through `system.file()`. Anything in `inst/` ships with the package; developer and exploratory scripts belong in `dev/scripts/`, not `inst/experiments/`.
- Prefer `.qmd` for new vignettes; retain `.Rmd` for compatibility.
- Reserve `docs/` for generated pkgdown output. Track it only when deploying GitHub Pages from `/docs`.

R ignore additions:

```gitignore
.Rproj.user/
.Rhistory
.RData
.Ruserdata
inst/doc/
*.Rcheck/
/docs
```

Remove `/docs` when deploying pkgdown from that directory. Keep testthat `_snaps/` baselines tracked.

## Python package or tool

```text
src/<package>/
    __init__.py
    __main__.py            # When runnable as a module
    <module>.py
tests/test_<module>.py
pyproject.toml
```

- Use `src/` to prevent accidental imports from the repository root during development.
- Consolidate metadata, build configuration, pytest, and ruff/black settings in `pyproject.toml` rather than adding `setup.cfg`, `pytest.ini`, or `.flake8`.
- Runtime test fixtures follow runner defaults and project configuration. Do not impose `--basetemp` to match developer scratch. Use `testing-policy` when changing fixture roots. A plugin replacing pytest's numbered roots with unique per-run roots loses `tmp_path_retention_count` and must prune its own stale roots; see [disposable-state.md](disposable-state.md). Deliberate developer scratch follows `layout.md`.

Tool caches live at `.tmp/cache/<tool>/`, so one `.tmp/` ignore rule covers them and cleanup has one root. Configure each tool where its settings live; the scaffold does this:

```toml
[tool.pytest.ini_options]
cache_dir = ".tmp/cache/pytest"   # relative to pytest's rootdir

[tool.ruff]
cache-dir = ".tmp/cache/ruff"

[tool.mypy]
cache_dir = ".tmp/cache/mypy"
```

Without `pyproject.toml` (the analysis scaffold), set `RUFF_CACHE_DIR` and `COVERAGE_FILE` in Pixi `[activation.env]`, under `.tmp/cache/ruff/` and `.tmp/cache/coverage/` respectively. Adopting this in an existing project is an explicit configuration change; afterwards remove the old root cache directory. Keep the root ignore entries below as a fallback for unconfigured invocations.

Python ignore additions:

```gitignore
__pycache__/
*.pyc
*.pyo
.eggs/
*.egg-info/
dist/
build/
.pytest_cache/
.mypy_cache/
.ruff_cache/
.venv/
```

## Combined R and Python packages

Use this arrangement when root `DESCRIPTION` and `pyproject.toml` coexist and each language is independently installable/published, or both are first-class in CI. If one only supplies developer utilities, use the primary language's layout and `dev/scripts/`. Consider separate repositories when both packages are independently publishable.

Apply the R and Python sections with these differences:

- Place Python source at `python/<package>/` and Python tests at `python/tests/`. R source stays in `R/`, with tests in `tests/testthat/`.
- Keep `DESCRIPTION` and `pyproject.toml` at the root. The scaffold also supplies `python/README.md`.
- Preserve `python/`: the bundled reticulate and Pixi wiring addresses it, and `.Rbuildignore` excludes it as one path. Changing to `src/` requires updating those consumers.
- Prefix developer script names by language where useful, such as `lint-r.R` and `lint-py.py`.
- Add `inst/` only for a packaged R side. `r-package` with `with_python: true` omits `vignettes/`; add it when the R package needs shipped articles. The pure R scaffold includes it.
- Combine the R and Python ignore additions; shared `.tmp/` handling stays in `layout.md`.

## Environment selection

Source layout does not require a particular runtime manager. An R package can use standard Windows R or a managed environment. The launcher selector `.agent-env.yml` expresses that choice separately; standard R uses only `manager: system-r`, without Pixi's `environment` or `manifest` keys.

When R and Python install together, prefer a root `pixi.toml` for a reproducible combined environment. The `r-package` scaffold with `with_python: true` supplies entry points: `pixi install`, `pixi run check`, `pixi run test-r`, `pixi run test-py`, and `pixi run lint`.
