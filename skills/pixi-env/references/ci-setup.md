# CI setup for pixi repos

GitHub Actions patterns for repos whose environment is owned by pixi, possibly
with an external juliaup-managed Julia and R packages installed outside the
lock. Load this when standing up CI or repairing a failing pipeline.

## Principles

- The CI job should execute the repo's documented smoke task, not just lint —
  `reproducible-computing`'s rule that CI must run a workflow smoke test
  applies here; pixi is the mechanism.
- Install with `locked` mode so CI catches manifest ↔ lock drift instead of
  papering over it with a fresh solve. Use `frozen` only when deliberately
  reproducing the existing lock despite a changed manifest.
- Cache the pixi environment keyed on `pixi.lock`; R package installs are slow
  on Windows runners and dominate uncached job time.
- Run every step through `pixi run <task>` so CI exercises the same entry
  points collaborators use.

## Skeleton

```yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:

jobs:
  smoke:
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4

      - uses: prefix-dev/setup-pixi@v0.9.3
        with:
          cache: true          # cache key derives from pixi.lock
          locked: true         # fail on manifest/lock drift

      # Only when the repo uses Julia (juliaup-managed locally):
      - uses: julia-actions/setup-julia@v2
        with:
          version: '1'         # or read the compat bound from Project.toml
      - uses: julia-actions/cache@v2
      - run: pixi run install-julia   # task wrapping Pkg.instantiate()

      # Only when R packages are installed outside the lock:
      - run: pixi run install-r      # idempotent remotes:: task, pinned refs

      - run: pixi run smoke          # the documented smoke/test task
```

Pin action versions to a verified current release when authoring and configure
Dependabot for GitHub Actions so pinned versions receive update proposals. The
versions above were verified on 2026-07-18; verify against the actions' release
pages rather than assuming they remain current.

## Platform matrix notes

- Match the matrix to `platforms = [...]` in `pixi.toml`. A platform declared
  in the manifest but never exercised in CI is a standing "works on my
  machine" risk.
- `fail-fast: false` — Windows and Linux fail for different reasons
  (path separators, sdist compiles, case sensitivity); let both finish so one
  run reveals both problems.
- Windows runners are markedly slower for R-heavy environments. If job time
  becomes the constraint, run the full matrix on `main` pushes and
  Linux-only on pull requests, and say so in the workflow file.

## External-language steps

- **Julia:** the pixi cache does not cover Julia. Cache Julia artifacts and
  packages separately (`julia-actions/cache`), and keep `Manifest.toml`
  committed so `Pkg.instantiate()` restores an exact environment.
- **R outside the lock:** run the repo's R install task after `setup-pixi`,
  never `Rscript -e "install.packages(...)"` inline in the workflow — the
  pinned refs must live in one place (the pixi task), not be duplicated in CI
  YAML.

## Debugging CI-only failures

1. Reproduce with a locked install locally: `pixi install --locked` in a clean
   clone (not your working checkout).
2. If only one OS fails, check the Failure Modes table in `SKILL.md` —
   platform-scoped dependencies and sdist compiles are the usual causes.
3. If the failure is in an out-of-lock step (R remotes, Julia instantiate),
   check whether an unpinned ref moved upstream; pin it and re-run.
