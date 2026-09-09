# Project layout — Python package / tool

Python-specific additions on top of the generic template (`layout.md`). If the
project also carries co-equal R code, use `layout-hybrid.md` instead — a hybrid
project keeps its Python package under `python/`, not `src/` (see that file for
why).

---

## Full Python project template

```
<project>/
├── src/
│   └── <package>/
│       ├── __init__.py
│       ├── __main__.py           # If runnable as a module
│       └── <module>.py
│
├── tests/
│   └── test_<module>.py
│
├── dev/                          # Generic template (see layout.md)
│
├── pyproject.toml                # Metadata + tool config (build, pytest, ruff)
│
├── README.md
├── LICENSE
├── .gitignore
├── AGENTS.md
└── CLAUDE.md
```

---

## Python-specific conventions

- **`src/`-layout** — placing the importable package under `src/` prevents
  accidental imports from the repo root during development and is current best
  practice for new packages. (Hybrid projects are the deliberate exception; see
  `layout-hybrid.md`.)
- **`pyproject.toml`** — single config file for metadata, build system, pytest,
  and ruff/black. Prefer consolidating tool config here over `setup.cfg`,
  `pytest.ini`, `.flake8`.
- **Runtime test fixtures** — generate under the gitignored project-root
  `.tmp/` (e.g. `pytest --basetemp=.tmp/<run-name>`) rather than committing
  them, and rather than inventing a second scratch root.

---

## Python `.gitignore` baseline

```gitignore
# Bytecode
__pycache__/
*.pyc
*.pyo

# Build artifacts
.eggs/
*.egg-info/
dist/
build/

# Tool caches
.pytest_cache/
.mypy_cache/
.ruff_cache/

# Scratch (one place, see layout.md)
.tmp/

# Environments
.venv/
```
