# Julia version pinning for Wflow.jl 1.x

## The 1.12.x JIT hang (Wflow.jl#884)

Wflow.jl 1.x's `Project.toml` declares `julia = "1.10"` (the floor), but Julia 1.12.x has a JIT compilation bug that hangs Wflow.jl init right after the `leaf_area_index` cyclic-parameter binding. There's no error message — `julia.exe` sits at ~1 GB resident indefinitely. Tracked upstream as Wflow.jl#884.

## Recommended pin

**Julia 1.11.7** — upstream's recommendation. Manage via `juliaup`:

```bash
juliaup add 1.11.7
# in Snakefile shell rules:
julia +1.11.7 --project=. --threads 4 -e "using Wflow; Wflow.run()" <toml>
```

Mirror the floor in the project's `Project.toml`:

```toml
[compat]
Wflow = "1"
julia = "1.11"
```

Julia 1.10.x may also work since Wflow.jl 1.0.x's compat allows it; smoke-test before relying on it.

## Why not pixi-managed Julia

Conda-forge does not ship win-64 Julia at all (linux-64 / osx-64 only) as of late 2025, and even there it skips 1.11.x — only 1.10 and 1.12 are packaged. So `pixi` cannot manage Julia on Windows, and on Linux/macOS it can't manage 1.11. juliaup is the only working setup until conda-forge fills these gaps.

## Detecting the hang from snakemake

A hung wflow run looks like a long-running rule with no output. Check:

```bash
# Process is alive but consuming no CPU after the first ~30 s of init
tasklist | grep julia.exe        # Windows
ps -auxf | grep julia            # Linux/macOS
```

If Julia is at ~1 GB RAM and the snakemake log stops growing past the init banner, you're hitting #884. Kill it, switch to `julia +1.11.7`, re-run.
