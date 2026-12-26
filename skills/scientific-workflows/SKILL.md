---
name: scientific-workflows
description: >
  Use when scientific computational pipelines need cross-cutting hygiene.
  Trigger when fixture design, provenance manifests, source/cache/output
  separation, smoke-test gates, expected outputs, generated-artifact
  boundaries, baseline manifests, check_baseline scripts, numerical output
  drift, or accepting a changed pipeline result are involved, or when an
  analysis, model run, or notebook must rerun later or on another machine:
  lock files, task runners, CI smoke runs, input manifests, handoff archives.
  Not for Pixi specifics (`pixi-env`) or Snakemake rule mechanics (`snakemake`).
theme: workflows
version: v0.9.0
---

# Scientific Workflows

## Scope

Cross-cutting hygiene for scientific pipelines: fixture design, provenance, authored/generated boundaries, source/cache/output separation, smoke tests, expected output contracts, acceptance checks across engines, optional numerical baselines for recurring regression risks, and the reproducibility surface: rerun commands, environment locks, input manifests, CI smoke runs, and handoff or archive packaging.

Use it when designing or reviewing fixtures for tests or CI, separating source inputs from generated artifacts and caches, defining provenance, expected outputs, smoke tests or acceptance checks, or choosing targeted regression checks before a refactor, environment switch, or library upgrade.

## Non-Goals

- Use `testing-policy` to select proportionate verification; this skill supplies pipeline evidence methods.
- Use `snakemake` for Snakemake rule mechanics, wildcards, ruleorder, profiles, and DAG layout.
- Use `pixi-env` for Pixi manifests, solves, and lock repair.
- Use domain skills (`hydromt`, `wflow`, `climate-projections`, and others) for hydrological metrics, climate calendars, geospatial metadata, or model-specific validation.

## First Moves

1. Map every output artifact to its (inputs, params, command, environment, version). Gaps are the provenance bug.
2. Identify the smallest fixture that exercises every interface boundary (script signature, file format, schema). Bigger is not better.
3. Decide what the smoke test gates: parse-only, dry-run, or short end-to-end. Pick the cheapest that catches the risk.
4. When defining a stage's inputs, expected products, or validation status, load `references/workflow-contract.md` for the stage contract and distinguish pipeline evidence from domain qualification.
5. When the task is rerunning elsewhere or later (environments, lock files, task runners, CI, input manifests, handoff or archive), load `references/reproducibility.md` first.
6. Before acting on a timing read from a pipeline log, comparing two arms' speed, or ruling on a cost/benefit trade-off from a fixture run, load `references/performance-diagnosis.md`.

## Rules

- Keep authored source, small fixtures, external data catalogs, and generated outputs in **distinct** locations. A reader should know what is authored vs generated at a glance.
- Prefer a tiny representative fixture over a committed generated product. Fixtures must catch interface regressions, not prove scientific validity.
- Validate schemas, dimensions, names, units, and existence before validating scientific meaning.
- Snapshot commands, config files, environment IDs, and input manifests next to outputs that inform decisions.
- Make failure modes explicit when external data, licenses, mounts, or proprietary catalogs are required.
- Avoid manual post-processing of generated figures or tables unless scripted or documented.
- Keep smoke tests cheap enough to run regularly; use full runs only when smoke cannot cover the risk.
- **Keep a validation baseline out of the write path.** A tree used as a comparison baseline is never also the target of long-running jobs; run into a scratch location and promote after the gates pass.
- **A no-op parameter value does not imply a no-op result.** Before reusing, aliasing, or skipping a computation because a parameter is the identity (a factor of `1.0`, a delta of `0`, an empty filter, an unperturbed member), confirm the callee actually short-circuits on it; if it does not, measure the round-trip on real data.
- **Match prepared data on what can change the results.** Reuse extracted or cached data when its source, method revision, units, and variable, spatial and temporal coverage meet the need. Record other differences, such as an exact region outline, a model configuration, or a code hash, as provenance, not as a reason to rebuild; when it is unclear whether one changes the values, check before reusing.
- **A `--dry-run` or parse-only gate is blind to runtime-only references.** For a move or rename refactor, add an execution-level smoke (one real stage invocation) to any gate whose correctness depends on a path outside the declared `input:`/`output:` DAG.

The reasoning and the incident behind each bold rule live in `references/incident-evidence.md`; load it when a rule's scope is contested, when applying one to an unfamiliar case, or before revising one.

## Fixture Design

Load `references/workflow-contract.md` when designing or reviewing a fixture; it carries the size, representativeness, schema-pairing, and fail-loud criteria and the incident behind the producer rule.

- Derive a fixture from the real producer whenever it stands in for another component's output: copy the header, schema, or wire format from a real sample or generate it with that component. Where a real sample cannot be committed, assert the fixture's header against the producer's own format table. A hand-written imitation agrees with the consumer and with nothing else, so it stays green exactly when the producer changes the format.

## Numerical Baselines

Choose checks that could detect a consequential error in the affected result. Use existing diagnostics, reference results, or physical invariants where sufficient; `testing-policy` owns check selection and tolerances. Introduce a maintained baseline only for a recurring regression risk that simpler checks cannot adequately cover, or when the delivery contract requires one. Stable outputs alone do not require a manifest or per-output hashes.

For a chosen baseline, load `references/fingerprint-policy.md` before designing its checks or judging an update. Preserve these safeguards:

- For manifest-based checks, keep recording and checking separate; checking never creates a reference, and a missing required manifest is a hard failure.
- Investigate unexpected differences before updating the reference; do not widen tolerances or re-record merely to make a check pass.
- Explain material differences and accepted updates in the existing task, commit, or delivery record; a separate diff document is unnecessary.

## Verification

Run the review checklist in `references/workflow-contract.md` for onboarding, licensing, portability, generated-versus-authored, cache, CI-gating, and provenance checks. Always confirm the three that guard against silently wrong results:

- **Fixture provenance:** every fixture standing in for another component's output derives from that component, not from what the consumer expects.
- **Identity assumptions:** every reuse, alias, or skip justified by an identity parameter has a checked short-circuit or a measured round-trip.
- **Baseline integrity:** every comparison baseline can still be verified after an interrupted run.

Report skipped fixture, provenance, smoke-test, licensing, or generated-artifact checks and residual risk.

## Output

- State the fixture boundary, authored/generated artifact policy, smoke-test gate, expected outputs, and provenance evidence.
- Separate pipeline hygiene issues from engine-specific DAG mechanics or domain validation.
- Route Pixi environment repair to `pixi-env` and DAG details to `snakemake`.
- When baselines are in play, state the manifest path, covered targets, check command, diff result, and accepted updates — and separate that regression evidence from scientific validation.

## References

- Designing or reviewing a fixture or a stage contract: `references/workflow-contract.md`
- Contesting a rule's scope, or revising a rule: `references/incident-evidence.md`
- Acting on a pipeline timing, an A/B speed comparison, or a fixture-scale cost/benefit ruling: `references/performance-diagnosis.md`
- Rerunning work later or on another machine: `references/reproducibility.md`
- Designing a baseline manifest, authoring a `check_baseline`-style script, or judging an accepted output change: `references/fingerprint-policy.md`
