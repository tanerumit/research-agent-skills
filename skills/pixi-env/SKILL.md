---
name: pixi-env
description: >
  Use when a pixi-managed environment needs setup, change, or repair in a
  polyglot repo — conda-forge vs PyPI placement, pinning r-base and R
  packages, external juliaup Julia, CI. Trigger when pixi.toml, Pixi tables in
  pyproject.toml, pixi.lock, solve or install failures, R library-path
  mismatches, remotes::install_github tasks, or win-64/linux-64 multi-platform
  locks appear. Invoke when adding a GitHub Actions matrix for a pixi repo. Not
  for reproducibility principles
  (`reproducible-computing`), workflow DAGs (`snakemake`), or language
  internals (`python-discipline`, `r-discipline`).
theme: tooling-cli
version: v0.3.0
---

# Pixi Environment Management

## Scope

Operational rules for pixi-managed polyglot environments: dependency placement
across conda-forge and PyPI, the R toolchain inside pixi plus R packages
installed outside the lock, Julia managed externally by juliaup, multi-platform
lock solving, task-runner entry points, and CI for such repos. Assumes a Pixi
manifest plus `pixi.lock` at the repo root as the environment's source of
truth. The manifest may be `pixi.toml` or Pixi tables in `pyproject.toml`;
refer to whichever layout the repository already uses. This skill owns *how
pixi realizes* an environment contract; what must be reproducible and why is
owned by `reproducible-computing`.

## Non-Goals

- Use `reproducible-computing` for the reproducibility contract itself:
  what to pin, provenance, manifests, handoff and archive levels.
- Use `snakemake` for DAG design, rules, profiles, and workflow schema —
  even when the pixi task merely wraps a `snakemake` call.
- Use `python-discipline` / `r-discipline` for code running inside the
  environment; this skill stops at the environment boundary.
- Skip repos whose environment owner is conda/mamba, venv/uv, or renv alone —
  principles may transfer, but the rules here assume pixi commands and file
  layout.

## Operating Rules

1. **Place dependencies conda-first.** Default to `[dependencies]`
   (conda-forge); use `[pypi-dependencies]` only for packages absent from or
   broken on conda-forge. One solver should own the binary stack (C libs,
   GDAL/NetCDF, BLAS); the PyPI layer resolves on top of it and cannot fix a
   conflicting native dependency.
2. **On Windows, prefer conda-forge binaries over PyPI source distributions.**
   An sdist that needs a compiler will pass on the machine that has MSVC and
   fail on a clean machine or CI runner.
3. **Pin interpreters and toolchains at the minor level** in `pixi.toml`
   (e.g. `python = "3.11.*"`, `r-base = "4.4.*"`). R packages install into an
   `r-base`-version-specific library path, so a floating `r-base` silently
   invalidates every installed R package at the next solve.
4. **Prefer conda-forge `r-<name>` for R packages.** When a package is not on
   conda-forge, install it via a dedicated pixi task calling
   `remotes::install_github()` (or `install_version()`) with an explicit tag,
   ref, or version — never a floating default branch. These installs live
   *outside* `pixi.lock`; the pinned ref in the task definition is their only
   reproducibility anchor, so treat it as load-bearing.
5. **Manage Julia outside pixi via juliaup** — conda-forge has no win-64 Julia
   build. Pin the Julia environment with `Project.toml`/`Manifest.toml` and an
   install task running `Pkg.instantiate()`. Diagnose "julia not found" as a
   PATH/juliaup problem, not a pixi one.
6. **Declare every target platform in `platforms = [...]`.** Pixi solves the
   lock for all declared platforms from any machine. When a dependency exists
   on only one platform, scope it under `[target.<platform>.dependencies]`
   instead of dropping the platform from the list.
7. **Route entry points through `[tasks]`** and document `pixi run <task>` (or
   `pixi shell`) as the only supported invocation, so a bare `python` or
   `Rscript` from an unactivated shell cannot become a support case.
8. **Change dependencies through `pixi add` or a manifest edit followed by
   `pixi install`, and keep the manifest and `pixi.lock` in one atomic
   change.** Never hand-edit `pixi.lock`; a lock that no longer matches the
   manifest is worse than no lock. Delegate commit mechanics to `git-workflow`.
9. **Install with `pixi install --locked` in CI and on collaborator machines**
   so manifest-lock drift fails loudly instead of triggering a silent
   re-solve. Use `--frozen` only when intentionally reproducing the existing
   lock despite a changed manifest; it does not validate that the lock is
   current.
10. **Keep post-install tasks idempotent.** `remotes` installs and
    `Pkg.instantiate()` should converge when re-run, so a partially failed
    setup is repaired by running the install task again, not by deleting the
    environment.
11. **Declare env vars a dependency reads at *import* time in
    `[activation.env]`.** Some libraries latch a switch when their module is
    first imported — `gcsfs`'s `GCSFS_EXPERIMENTAL_ZB_HNS_SUPPORT`, thread
    counts read by `numexpr`/OpenMP, `TOKENIZERS_PARALLELISM` — so an
    `os.environ.setdefault(...)` in application code is correct only while it
    stays above every import that reaches the library, including transitive
    ones. Activation covers every process in the environment (workflow jobs,
    ad-hoc probes, pytest) and removes the ordering surface entirely. Read a
    `# noqa: E402` guarding such a line as the signal to move the value to
    `[activation.env]`; keep the module-level `setdefault` afterwards as a
    fallback for runs outside pixi, where it costs nothing under activation.
    These vars are not part of `pixi.lock`, so adding one leaves a
    `--locked` install green.

## Failure Modes

| Symptom | Likely cause | Fix |
|---|---|---|
| Solve fails for one declared platform only | Dependency has no build for that platform | Scope it under `[target.<platform>.dependencies]`; keep the platform declared (rule 6) |
| R package load error or "not available for R version x.y" after a re-solve | `r-base` floated to a new minor version | Pin `r-base` minor (rule 3), re-solve, re-run the R install task |
| PyPI dependency tries to compile during install | sdist with no wheel for the platform | Move it to conda-forge (rule 1) or find a wheel-providing version |
| Works in `pixi shell`, fails under `pixi run` (or vice versa) | Activation scripts / env vars differ between the two paths | Put required env vars in `[activation.env]` so both paths agree |
| Two entry points run the same code at wildly different speed | An import-time env switch is declared in some modules but not all | Move it to `[activation.env]` (rule 11) so every process in the env agrees |
| `Rscript --vanilla` cannot find an installed package | Package went to a user library, not the pixi env library | Install from inside the pixi task so `.libPaths()` resolves to the env library |
| Julia steps fail on CI or a fresh machine | juliaup absent, or Julia not on PATH | Install Julia in CI explicitly (see `references/ci-setup.md`); document juliaup as a prerequisite |
| "lockfile not up to date" on `--locked` install | Manifest edited without re-solving | Run `pixi install` locally and keep the manifest + `pixi.lock` in one atomic change (rule 8) |

## Workflow

1. Read the active Pixi manifest (`pixi.toml` or Pixi tables in
   `pyproject.toml`): platforms, features/environments, tasks, and which
   languages live inside the env versus outside it (juliaup Julia,
   remotes-installed R packages).
2. Classify the request: dependency add/upgrade → rules 1–4; platform issue →
   rule 6; breakage → Failure Modes table; CI setup or repair → load
   `references/ci-setup.md`.
3. Apply the change, re-solve with `pixi install`, and run the narrowest
   documented task as a check.
4. Keep the manifest and `pixi.lock` in the same atomic change, defer commit
   behavior to `git-workflow`, and update install docs when the setup procedure
   changed.
5. Verify per below; hand persistent reproducibility gaps to
   `reproducible-computing` as explicit debt.

## Verification

- `pixi install --locked` succeeds from a clean shell — no manifest-lock
  drift.
- The smallest smoke task runs via `pixi run`.
- The lock covers every platform declared in `platforms = [...]`.
- Every out-of-lock install (R `remotes`, Julia `Manifest.toml`) is pinned to
  an explicit version, tag, or ref recorded in the repo.
- Structural handoff: `skill-maintenance` score-only review when this skill is
  revised.

## Output

- State the dependency placement decisions made, the re-solve result, and the
  narrowest check that was run.
- Report what remains outside the lock (R `remotes` refs, Julia
  `Manifest.toml`) and anything unpinned or platform-skipped as residual risk.
- Hand off reproducibility-contract gaps to `reproducible-computing` and
  workflow mechanics to `snakemake`.

## References

- `references/ci-setup.md` — GitHub Actions patterns for pixi repos:
  `setup-pixi`, lock-keyed caching, external Julia, Windows/Linux matrix.
  Load when adding or fixing CI.
- `reproducible-computing` — reproducibility contract, artifact surface, and
  levels the environment must serve.
- `snakemake` — workflow mechanics when pixi tasks wrap Snakemake entry
  points.
