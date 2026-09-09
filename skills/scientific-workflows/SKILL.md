---
name: scientific-workflows
description: >
  Use when scientific computational pipelines need cross-cutting hygiene.
  Trigger when fixture design, provenance manifests, source/cache/output
  separation, smoke-test gates, expected outputs, generated-artifact
  boundaries, baseline manifests, check_baseline scripts, numerical output
  drift, or accepting a changed pipeline result are involved. Invoke when
  pipeline reliability spans more than one engine.
theme: sci-workflows
version: v0.8.0
---

# Scientific Workflows

## Scope

Cross-cutting hygiene for scientific pipelines: fixture design, provenance, authored/generated boundaries, source/cache/output separation, smoke tests, expected output contracts, acceptance checks across engines, and numerical baseline manifests that lock formal outputs across refactors, dependency changes, and reruns.

## Non-Goals

- Use `snakemake` for Snakemake rule mechanics, wildcards, ruleorder, profiles, and DAG layout.
- Use `reproducible-computing` for environment locks, machine portability, CI setup, and archival packaging.
- Use domain skills for hydrological metrics, climate calendars, geospatial metadata, or model-specific validation.
- Treat the role/skill boundary as delivery versus rules: project roles own implementation plans; this skill supplies pipeline hygiene checks.

Cross-cutting hygiene for scientific pipelines. Distinct from `snakemake` (DAG mechanics) and `reproducible-computing` (environment management): this skill owns **fixtures, provenance, the boundary between authored source and generated artifacts, and numerical baselines** — locking output values, detecting drift, justifying every accepted update. Use with domain skills (`hydromt`, `wflow`, `climate-projections`).

## When To Use

- Designing or reviewing fixtures for tests/CI in a scientific repo.
- Separating source inputs, generated artifacts, caches, and published outputs.
- Defining provenance, expected outputs, smoke tests, or acceptance checks.
- Making a workflow rerunnable across machines without tribal knowledge.
- Locking pipeline outputs with a baseline manifest before a refactor, environment switch, or library upgrade — and reviewing whether a manifest update was justified or accidentally accepted.

## Skip When

- Tuning the Snakemake DAG itself (rule wildcards, ruleorder, expand) → use `snakemake`.
- Pinning conda/Julia/R environments → use `reproducible-computing`.
- Domain-specific data validation (units, calendars, hydrological metrics) → use the relevant domain skill.

## First Moves

1. Map every output artifact to its (inputs, params, command, environment, version). Gaps are the provenance bug.
2. Identify the smallest fixture that exercises every interface boundary (script signature, file format, schema). Bigger is not better.
3. Decide what the smoke test gates: parse-only, dry-run, or short end-to-end. Pick the cheapest that catches the risk.

## Core Contract

Every workflow stage should make these explicit:

- Inputs and their source of truth.
- Parameters and config files.
- Software environment and engine versions.
- Command or rule that produces outputs.
- Expected output files and schemas.
- Validation evidence.
- Provenance recorded next to outputs.

## Rules

- Keep authored source, small fixtures, external data catalogs, and generated outputs in **distinct** locations. A reader should know what is authored vs generated at a glance.
- Prefer a tiny representative fixture over a committed generated product. Fixtures must catch interface regressions, not prove scientific validity.
- Validate schemas, dimensions, names, units, and existence before validating scientific meaning.
- Snapshot commands, config files, environment IDs, and input manifests next to outputs that inform decisions.
- Make failure modes explicit when external data, licenses, mounts, or proprietary catalogs are required.
- Avoid manual post-processing of generated figures or tables unless scripted or documented.
- Smoke tests must be cheap enough to run regularly. Use full runs only when smoke cannot cover the risk.
- Keep a validation baseline out of the write path: a tree used as a comparison baseline is never also the target of long-running jobs. Run into a scratch location and promote after the gates pass. An interrupted job that half-writes the baseline costs more than time — it makes the baseline unverifiable, so the gate goes missing exactly when a diff needs explaining. (Evidence: three killed background runs in one session left a manifest-pinned target half-written and an OS handle held on a fixture file, blocking every gate on that tree; the same repo already kept its *reference* tree as a snapshot for precisely this reason.)
- Spend one diagnostic probe on an unexplained performance asymmetry before building process around it. When one class of job runs many times slower than its siblings and the run strategy starts adapting — bounded calls, background jobs, skipped rungs — the accumulated workarounds outcost the single measurement that would have explained the cause.
- When that probe becomes an A/B, run the arm you expect to be **faster** first, so cache, connection, and index warming works against your hypothesis instead of for it: a margin that survives an unfavourable order needs no third run to defend it. Report like against like — a completed timing divided by a killed one is a lower bound, and wall-clock elapsed that includes interpreter start and config parsing is a different quantity from the phase you instrumented. State the ordering, its direction, and which quantity each number is. (Evidence: an A/B on a remote store open placed the expected-fast arm first and still won by ≥14×, so warming was excluded without a third run; the first write-up then divided a completed phase timing by the other arm's total elapsed and overstated the ratio until it was caught in review.)
- **Decompose one step's process before optimizing a per-step cost read off a pipeline log.** In an engine that spawns a fresh interpreter per step, a step's wall-clock is interpreter start + imports + IO + compute, and on small inputs the import fraction is both constant and frequently dominant — so a number that reads as "this stage is slow" can be an environment problem wearing a pipeline problem's clothes. Split those four before proposing a design change: when imports dominate, the fix is environment configuration (a scanner exclusion, a leaner import graph, a warm worker), which is typically an order of magnitude cheaper than the refactor the raw number motivates. Treat a gap between a step's banner and its first library message in a *concurrent* run log as an upper bound on that step, never a phase timing. (Evidence: a ~12 s gap in a Snakemake log read as model deserialization and opened an effort-2 item to merge three rules, which required reworking a documented rebuild-trigger cascade; decomposing one rule measured 6.5 s import, 0.8 s read, 0.9 s write — relocating the fix to an existing effort-1 antivirus-exclusion item needing no code change.)
- **Scale the workload before ruling on a design trade-off, not just before trusting a timing.** A fixture is sized for speed, so its cost proportions are deliberately unrepresentative: fixed costs (interpreter start, imports, setup, one-off IO) are inflated, and costs that scale with data volume or run length are suppressed. That is fine for correctness and fatal for a cost/benefit ruling. Ask separately how the change's **benefit** and its **cost** each scale — when one is fixed and the other grows, the fixture gives you the right number and the wrong sign. (Evidence: a proposal to merge three pipeline rules measured a fixed ~9 s saving on a toy basin and read as merely marginal. At production scale the saving stays ~9 s — it is almost entirely one saved interpreter import — while the merge's cost, redoing an expensive grid-resampling step whenever a fragile external catalog lookup fails, grows with basin size. The fixture-scale reading said "not worth it"; the scaled reading said "actively wrong", and a standing invitation to merge was withdrawn from the code.)
- **A no-op parameter value does not imply a no-op result.** When a design treats some value as the identity — a factor of `1.0`, a delta of `0`, an empty filter, an unperturbed member — confirm the callee actually short-circuits on it before reusing, aliasing, or skipping the computation. Exact parameters say nothing about the transform: a fitted, resampled, or quantile-mapped step rewrites its input at *every* parameter value, because the mapping is empirical→fitted rather than a scaling. Read the callee for an early return; if there is none, measure the round-trip on real data. Expect the artifact to be invisible in the summary statistic the step conserves and large in the ones it does not. (Evidence: a stress-test design ruled that the grid's identity member could reuse the unperturbed baseline's result, reasoning that `× 1.0` and `+ 0.0` are exact in floating point. The factors were exact; the perturbation ran every cell through an unconditional Gamma quantile mapping. Monthly means were preserved to `+0.0000%`, so the mean-like indicator agreed — while the tail was compressed and five of eleven hydrological indicators moved by a *factor*, low flows worst at −70% and +128%. The reuse would have fabricated those.)
- A `--dry-run`/parse-only gate is **blind** to runtime-only references — `params:` string paths, `shell:`/interpreter command bodies, `source()`/`include` calls, and CLI bootstrap `sys.path` walks. For a move/rename refactor, add an **execution-level smoke** (one real stage invocation) to any gate whose correctness depends on a path outside the declared `input:`/`output:` DAG; a green dry-run there is a false negative that only fails at first real run.

## Fixture Design

Good scientific fixtures are:

- Small enough for version control and CI (kilobytes, not gigabytes).
- Structurally representative: same coordinate system, units, calendar, missing-value convention as production data.
- Paired with expected output names or lightweight schema checks (not numerical regression baselines unless intentional).
- Designed to fail loudly on interface drift, quietly on scientific accuracy.
- **Derived from the real producer whenever the fixture stands in for another component's output.** Copy a header, schema, or wire format from a real sample, or generate it with that component; a hand-written imitation puts the *consumer's* assumption on both sides of the test, so the fixture agrees with the consumer and with nothing else. Such a test stays green precisely when the producer changes the format — the one event it exists to catch — and its greenness then reads as evidence the seam is healthy. Where a real sample cannot be committed, pin the format at its source instead: assert the fixture's header against the producer's own format table, so the fixture fails when that table moves. (Evidence: a pipeline renamed its CSV headers from `<label>_basavg` to `<code>_<id>`; the downstream reducer's matcher was never updated and wrote two of three shipped result tables empty, while 68 unit tests passed — the fixture had synthesized the retired header itself. The defect surfaced when a user read the deliverable.)

## Numerical Baselines

When a pipeline's formal outputs must stay stable from one merge to the next, lock them with a fingerprint manifest: a committed JSON of per-output summary fingerprints, re-checked by a script. The manifest is the contract; the discipline is in how it updates.

- Fingerprint **only formal pipeline-end targets** (`rule all` or the engine's equivalent). Skip intermediates and `temp()` fan-outs; add one representative fan-out sample only when interface drift in that path is a real risk.
- Keep `record` and `check` as **separate explicit commands**. `check` never falls back to recording a missing or stale manifest — missing-manifest is a hard failure; anything softer silently masks regressions.
- Same machine, same environment: fingerprints match **exactly**. A mismatch is genuine nondeterminism — find the unseeded RNG, threading nondeterminism, or order-dependent reduction. Tolerance is not a band-aid for nondeterminism.
- Manifest updates are part of the merge that justifies them, never silent or opportunistic. Any accepted drift beyond same-machine identity carries a written diff note: which files, variables, and statistics changed, and why that is acceptable. Never re-record "to make CI green".
- Intrinsically stochastic outputs (ensemble spread, Monte Carlo) get statistical acceptance tests designed as part of the science, not bit-equality fingerprints. Qualitative outputs (figures) get interface fixtures, not baselines. One-off notebooks get neither — the manifest pays off only for rerunnable pipelines.

Per-format fingerprint recipes, tolerance rules, helper-script shape, and anti-patterns: `references/fingerprint-policy.md`.

## Verification

- **Onboarding**: can a fresh user find the entrypoint and run the smallest config?
- **Data licensing**: does the smallest test config run without private/proprietary data?
- **Portability**: are machine-local paths confined to catalogs or env vars (not hardcoded)?
- **Generated vs authored**: are generated outputs gitignored unless intentionally versioned?
- **State pollution**: are caches and workflow locks (e.g., `.snakemake/`) excluded from source control?
- **Fixture provenance**: does every fixture standing in for another component's output derive from that component — real sample, generator, or an assertion against its format table — rather than being hand-written to match what the consumer expects?
- **Identity assumptions**: for every place the pipeline reuses, aliases, or skips a computation because a parameter is the identity, has the callee been checked for an actual short-circuit — and has the reuse been measured against a real run on the indicators the step does *not* conserve?
- **Baseline integrity**: can every comparison baseline still be verified after an interrupted run, or does the run write into it?
- **CI gating**: does CI exercise at least parse, dry-run, or smoke-run behavior?
- **Provenance**: can you reconstruct the (config, env, code) tuple that produced any committed result?
- **Baseline coverage**: does the manifest cover only formal end targets, does `check` fail hard on a missing manifest, and does every accepted update have its diff note?
- Report skipped fixture, provenance, smoke-test, licensing, or generated-artifact checks and residual risk.

## Output

- State the fixture boundary, authored/generated artifact policy, smoke-test gate, expected outputs, and provenance evidence.
- Separate pipeline hygiene issues from engine-specific DAG mechanics or domain validation.
- Hand off environment portability to `reproducible-computing` and DAG details to `snakemake`.
- When baselines are in play, state the manifest path, covered targets, check command, diff result, and accepted updates — and separate that regression evidence from scientific validation.

## References

- `references/workflow-contract.md` — core stage contract, fixture design criteria, and review checklist.
- `references/fingerprint-policy.md` — load when designing a baseline manifest, authoring a `check_baseline`-style script, or judging an accepted output change: per-format fingerprints, tolerance rules, update discipline, anti-patterns.
