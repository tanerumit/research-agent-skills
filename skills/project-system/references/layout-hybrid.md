# Project layout — hybrid R + Python

Rules for projects where R and Python are co-equal — an R package with a real
Python binding, or a pipeline where both languages produce published artifacts.
Builds on the generic template (`layout.md`) and combines the R
(`layout-r.md`) and Python (`layout-python.md`) additions.

---

## When hybrid treatment applies

Use hybrid rules when **both** hold:

- A `DESCRIPTION` (R) **and** `pyproject.toml` (Python) coexist at the root.
- Each language is independently published / installable, or both are
  first-class in the project's CI.

If one language only supplies utility scripts for the other, treat the project
as that language's primary template and keep utility scripts in `dev/scripts/`.
Consider splitting into two repos if both sides are independently publishable.

---

## Python under `python/`, not `src/`

A hybrid project places its Python package at **`python/<package>/`**, not
`src/<package>/`. This is a deliberate divergence from the pure-Python
src-layout:

- It keeps the Python tree visibly parallel to the R `R/` tree at the root.
- The R package's `.Rbuildignore` excludes `^python$` cleanly as one path.
- `reticulate` and `pixi` wiring in the shipped templates address `python/`.

Adopting src-layout in a hybrid project would move the package and break that
wiring, so the hybrid template pins `python/`. A pure-Python project has no such
constraint and uses `src/` (see `layout-python.md`).

---

## Directory rules

- `R/` and `python/` coexist at the root with no conflict.
- Tests split by language: `tests/testthat/` for R; `python/tests/` for Python.
- `dev/scripts/` holds both languages side by side; prefix by language so
  intent is obvious (`lint-r.R`, `lint-py.py`).
- `DESCRIPTION` (R) and `pyproject.toml` (Python) both sit at the root.
- `inst/` appears when the R side is a package (`R/` + `DESCRIPTION`), not loose
  scripts. `vignettes/` is **not** scaffolded for hybrid projects (add it by hand
  if the R side ships CRAN-style vignettes); it is scaffolded only for the pure
  `r` project type.

---

## Example hybrid layout

```
<project>/
├── R/
├── man/
│
├── python/
│   └── <package>/
│       ├── __init__.py
│       └── <module>.py
│   ├── tests/
│   │   └── test_<module>.py
│   └── README.md
│
├── tests/
│   ├── testthat.R
│   └── testthat/                 # R tests
│
├── inst/
│   ├── extdata/
│   └── extcode/
│
├── dev/                          # Generic template (see layout.md)
│
├── DESCRIPTION
├── NAMESPACE
├── NEWS.md
├── pyproject.toml
├── pixi.toml                     # Unified R + Python environment
│
├── README.md
├── LICENSE
├── .gitignore
├── .Rbuildignore
├── <project_slug>.Rproj
├── AGENTS.md
└── CLAUDE.md
```

---

## `.gitignore` baseline

Combine the R and Python baselines from `layout-r.md` and `layout-python.md`.
The `.tmp/` entry appears once; all other entries are language-specific and
do not conflict.

---

## Environment management

When both languages install together, prefer `pixi.toml` at the root. It makes
R + Python reproducible in one step (`pixi install`) and provides common task
entry points (`pixi run check`, `pixi run test-r`, `pixi run test-py`,
`pixi run lint`). The bundled hybrid template scaffolds `pixi.toml` by default.
