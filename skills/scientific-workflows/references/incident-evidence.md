# Incident evidence

Load when a rule has contested scope, when applying one to an unfamiliar case, or before revising one. Each entry gives the reasoning behind a rule and the incident that motivated it. The safety rules themselves stay in `SKILL.md` § Rules; the timing and trade-off rules are in `performance-diagnosis.md`.

## Baseline out of the write path

An interrupted job that half-writes the baseline costs more than time: it makes the baseline unverifiable, so the gate goes missing exactly when a diff needs explaining.

Incident: three killed background runs in one session left a manifest-pinned target half-written and an OS handle held on a fixture file, blocking every gate on that tree; the same repo already kept its *reference* tree as a snapshot for precisely this reason.

## Faster arm first in an A/B

An A/B on a remote store open placed the expected-fast arm first and still won by ≥14×. The run was interpreted as excluding warming without a third run; the first write-up then divided a completed phase timing by the other arm's total elapsed and overstated the ratio until it was caught in review. This incident motivates an initial diagnostic ordering, not a general stopping rule: that ordering alone does not establish repeatability or exclude other changing conditions.

## Decompose one step before optimizing

A ~12 s gap in a Snakemake log read as model deserialization and opened an effort-2 item to merge three rules, which required reworking a documented rebuild-trigger cascade; decomposing one rule measured 6.5 s import, 0.8 s read, 0.9 s write — relocating the fix to an existing effort-1 antivirus-exclusion item needing no code change.

## Scale the workload before a trade-off ruling

A proposal to merge three pipeline rules measured a fixed ~9 s saving on a toy basin and read as merely marginal. At production scale the saving stays ~9 s — it is almost entirely one saved interpreter import — while the merge's cost, redoing an expensive grid-resampling step whenever a fragile external catalog lookup fails, grows with basin size. The fixture-scale reading said "not worth it"; the scaled reading said "actively wrong", and a standing invitation to merge was withdrawn from the code.

## No-op parameter, not a no-op result

Exact parameters say nothing about the transform. A fitted, resampled, or quantile-mapped step rewrites its input at *every* parameter value, because the mapping is empirical-to-fitted, not a scaling. Read the callee for an early return; if there is none, measure the round-trip on real data. Expect the artifact to be invisible in the summary statistic the step conserves and large in the ones it does not.

Incident: a stress-test design ruled that the grid's identity member could reuse the unperturbed baseline's result, reasoning that `× 1.0` and `+ 0.0` are exact in floating point. The factors were exact; the perturbation ran every cell through an unconditional Gamma quantile mapping. Monthly means were preserved to `+0.0000%`, so the mean-like indicator agreed — while the tail was compressed and five of eleven hydrological indicators moved by a *factor*, low flows worst at −70% and +128%. The reuse would have fabricated those.

## Match prepared data on what can change the results

A reuse check that also compares incidental context fails safe but rebuilds data that would come out the same. Ask of each field whether it can change the produced values. Coverage is a test for enough extent, not for equal extent, and a method revision changes when the numbers can, not with every code edit. The derived-output rule in `workflow-contract.md` still holds: requested outputs do change the result, so they belong in the key.

Incident: a regional case could not reuse climate data another case had already extracted, and repeated a 3.5-hour extraction. The reuse record required an identical region outline, which shifts with model resolution, and an identical code hash, which had changed through edits to catalogue handling only.

## Dry-run blind to runtime-only references

A dry-run or parse-only gate resolves only the declared `input:`/`output:` DAG. It does not see `params:` string paths, `shell:` or interpreter command bodies, `source()` and `include` calls, or CLI bootstrap `sys.path` walks. After a move or rename, a green dry-run on such a gate is a false negative that fails only at the first real run, so the gate needs one real stage invocation.
