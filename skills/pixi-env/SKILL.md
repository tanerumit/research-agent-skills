---
name: pixi-env
description: >
  Use when setting up, changing or diagnosing a Pixi environment, including dependency placement, multi-platform solves, locked installs, activation, out-of-lock R or Julia setup, and Pixi tasks in CI. Use scientific-workflows for reproducibility policy, snakemake for workflow DAGs, and python-discipline or r-discipline for language-level changes.
theme: software
version: v0.4.1
---

# Pixi Environment Management

## Scope

Operational rules for pixi-managed polyglot environments: dependency placement across conda-forge and PyPI, the R toolchain inside pixi plus R packages installed outside the lock, Julia managed externally by juliaup, multi-platform lock solving, task-runner entry points, and CI for such repos. Assumes a Pixi manifest plus `pixi.lock` at the repo root as the environment's source of truth. The manifest may be `pixi.toml` or Pixi tables in `pyproject.toml`; refer to whichever layout the repository already uses. This skill owns *how pixi realizes* an environment contract; what must be reproducible and why is owned by `scientific-workflows`.

## Non-Goals

- Use `scientific-workflows` for the reproducibility contract itself: what to pin, provenance, manifests, handoff and archive levels.
- Use `snakemake` for DAG design, rules, profiles, and workflow schema — even when the pixi task merely wraps a `snakemake` call.
- Use `python-discipline` / `r-discipline` for code running inside the environment; this skill stops at the environment boundary.
- Skip repos whose environment owner is conda/mamba, venv/uv, or renv alone — principles may transfer, but the rules here assume pixi commands and file layout.

## Operating Rules

1. **Place dependencies conda-first.** Default to `[dependencies]` (conda-forge); use `[pypi-dependencies]` only for packages absent from or broken on conda-forge. One solver should own the binary stack (C libs, GDAL/NetCDF, BLAS); the PyPI layer resolves on top of it and cannot fix a conflicting native dependency.
2. **On Windows, prefer conda-forge binaries over PyPI source distributions.** An sdist that needs a compiler will pass on the machine that has MSVC and fail on a clean machine or CI runner.
3. **Pin interpreters and toolchains at the minor level** in `pixi.toml` (e.g. `python = "3.11.*"`, `r-base = "4.4.*"`). R packages install into an `r-base`-version-specific library path, so a floating `r-base` silently invalidates every installed R package at the next solve.
4. **Prefer conda-forge `r-<name>` for R packages.** When a package is not on conda-forge, install it via a dedicated pixi task calling `remotes::install_github()` at a full commit SHA (resolve tags to SHAs), or `install_version()` with a fixed version and recorded repository source. These installs live *outside* `pixi.lock`: pin their transitive dependencies through Pixi where possible, otherwise through a separately resolved lock or fixed repository snapshot. Set `upgrade = "never"` to prevent implicit upgrades; this alone does not pin missing dependencies. Use `dependencies = FALSE` only when all required dependencies are already provisioned. Install to an explicit environment library and verify `.libPaths()` and effective versions.
5. **Manage Julia outside pixi via juliaup** — conda-forge has no win-64 Julia build. Record the Julia interpreter version used to resolve `Project.toml`/`Manifest.toml`; select that version locally and in CI, with an install task running `Pkg.instantiate()`. Diagnose "julia not found" as a PATH/juliaup problem, not a pixi one.
6. **Keep every supported platform declared.** For a platform-specific solve failure, identify the conflicting constraints or missing build and the tasks that need the dependency on each OS. Use target-specific dependencies when the task is platform-specific or has a working alternative on the other targets. For a shared requirement, look for compatible builds or pins and report any platform where the task still cannot run.
7. **Route entry points through `[tasks]`** and document `pixi run <task>` (or `pixi shell`) as the only supported invocation, so a bare `python` or `Rscript` from an unactivated shell cannot become a support case.
8. **Change dependencies through `pixi add` or a manifest edit followed by `pixi install`, and keep the manifest and `pixi.lock` in one atomic change.** Never hand-edit `pixi.lock`; a lock that no longer matches the manifest is worse than no lock. Delegate commit mechanics to `git-workflow`.
9. **Install with `pixi install --locked` in CI and on collaborator machines** so manifest-lock drift fails loudly instead of triggering a silent re-solve. Use `--frozen` only when intentionally reproducing the existing lock despite a changed manifest; it does not validate that the lock is current.
10. **Keep post-install tasks idempotent.** `remotes` installs and `Pkg.instantiate()` should converge when re-run, so a partially failed setup is repaired by running the install task again, not by deleting the environment.
11. **Declare env vars a dependency reads at *import* time in `[activation.env]`**, not in a module-level `os.environ` line whose correctness depends on import order. Load `references/activation-env.md` before applying this rule.
12. **Clear a package-exported variable with an empty value in `[target.<platform>.activation.env]`**, which Pixi applies after package activation scripts. Every win-64 manifest clears `SSL_CERT_DIR` this way. Load `references/activation-env.md` for the case and its verification.

## Failure Modes

| Symptom | Likely cause | Fix |
|---|---|---|
| Solve fails for one declared platform only | Missing build or incompatible constraints | Trace the dependency to its consuming tasks before choosing a platform-specific fix (rule 6). |
| R package load error or "not available for R version x.y" after a re-solve | `r-base` floated to a new minor version | Pin `r-base` minor (rule 3), re-solve, re-run the R install task |
| PyPI dependency tries to compile during install | sdist with no wheel for the platform | Move it to conda-forge (rule 1) or find a wheel-providing version |
| Works in `pixi shell`, fails under `pixi run` (or vice versa) | The effective variable may differ by activation path | Compare its value in both invocations and identify who sets it. Load [the activation guide](references/activation-env.md) to choose how to set or clear it, then check its value using the failing invocation. |
| `WARN ignoring SSL_CERT_DIR: no certificates found` on pixi calls from an activated Windows shell | conda-forge `openssl` activation exports its empty `Library\ssl\certs` | Set `SSL_CERT_DIR = ""` under `[target.win-64.activation.env]` (rule 12) |
| Two entry points run the same code at wildly different speed | An import-time env switch is declared in some modules but not all | Move it to `[activation.env]` (rule 11) so every process in the env agrees |
| R cannot load package | Wrong library | Set and verify install/search paths explicitly (rule 4) |
| Julia steps fail on CI or a fresh machine | juliaup absent, or Julia not on PATH | Install Julia in CI explicitly (see `references/ci-setup.md`); document juliaup as a prerequisite |
| "lockfile not up to date" on `--locked` install | Manifest edited without re-solving | Run `pixi install` locally and keep the manifest + `pixi.lock` in one atomic change (rule 8) |

## Workflow

1. Read the active Pixi manifest (`pixi.toml` or Pixi tables in `pyproject.toml`): platforms, features/environments, tasks, and which languages live inside the env versus outside it (juliaup Julia, remotes-installed R packages).
2. Classify the request: dependency add/upgrade → rules 1–4; platform issue → rule 6; breakage → Failure Modes table; CI setup or repair → load `references/ci-setup.md`.
3. For an install failure, reproduce the original command and environment first, preserving locked mode when used. Re-solve only when the fix calls for a dependency change and inspect the lock diff. For task or activation changes, exercise the affected entry point against the existing lock.
4. Keep the manifest and `pixi.lock` in the same atomic change, defer commit behavior to `git-workflow`, and update install docs when the setup procedure changed.
5. Verify per below; hand persistent reproducibility gaps to `scientific-workflows` as explicit debt.

## Verification

- From a clean shell, install the affected environment with `pixi install --locked -e <env>` and run its smallest task that exercises the change with `pixi run --locked -e <env> <task>`. Omit `-e` when targeting the default environment. For a platform repair, identify where that task actually ran and which targets have only solve evidence.
- The lock covers every platform declared in `platforms = [...]`.
- Out-of-lock installs satisfy rules 4–5: verify installed R source identities, dependency versions and library paths, plus Julia's interpreter and manifest, against the recorded contract. A passing `--locked` install covers only Pixi's lock.

## Output

- State the dependency placement decisions made, the re-solve result, and the narrowest check that was run.
- Report what remains outside the lock (R `remotes` refs, Julia `Manifest.toml`) and anything unpinned or platform-skipped as residual risk.
- Hand off reproducibility-contract gaps to `scientific-workflows` and workflow mechanics to `snakemake`.

## References

- Adding or fixing CI: `references/ci-setup.md`
- Applying rule 11 or 12, or diagnosing an activation-variable failure: `references/activation-env.md`
- Deciding what reproducibility the environment must serve: the `scientific-workflows` skill
- Wrapping Snakemake entry points in pixi tasks: the `snakemake` skill
