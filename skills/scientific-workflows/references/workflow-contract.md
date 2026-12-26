# Workflow Contract

## Stage Contract

Every workflow stage should make these explicit:

- Inputs and their source of truth.
- Parameters and config files.
- Software environment and engine versions.
- Command or rule that produces outputs.
- Expected output files and schemas.
- Validation evidence.
- Provenance recorded next to outputs.

For a multi-source scientific calculation, also record the exact source files, variable and unit mappings, calendars, identity keys used to pair records, requested and effective periods, and any excluded observations. Check run settings against the input provenance before reducing data. Domain skills own the scientific meaning of those fields.

Derive tables, figures, and summaries from one checked result calculation. Keep the prepared result and its denominators available so plotted values can be checked back against a table. List an unsupported product with its reason instead of emitting a blank figure or silently omitting it.

Report validation status separately: **prototype-tested** means controlled fixtures or known answers pass; **real-data exercised** means the code ran on named real inputs with stated checks; **scientifically qualified** means the method and inputs support the intended claim. One status does not imply the next. Preserve the input revision, comparison population, and tolerance when citing a reconciliation count.

## Cached output selection

When a stage caches derived results, include requested output names and their source mappings in its effective identity, even when those selections require identical acquired inputs. Raw-input reuse does not establish that a cached result contains the requested outputs.

Verify with fixed inputs, code and environment: change the output selection without changing acquisition requirements, then check that the derived identity and actual output schema refresh while reusable raw inputs remain unchanged. Restore the original selection and confirm its identity and output set return. Check unchanged derived quantities for numerical consistency. This catches, for example, requesting a derived index alone versus that index plus an input variable already acquired for its calculation.

## Fixture Design

Good scientific fixtures are:

- Small enough for version control and CI (kilobytes, not gigabytes).
- Structurally representative: same coordinate system, units, calendar, missing-value convention as production data.
- Paired with expected output names or lightweight schema checks (not numerical regression baselines unless intentional).
- Designed to fail loudly on interface drift, quietly on scientific accuracy; they catch interface regressions, not prove scientific validity.
- **Derived from the real producer whenever the fixture stands in for another component's output.** Copy a header, schema, or wire format from a real sample, or generate it with that component; a hand-written imitation puts the *consumer's* assumption on both sides of the test, so the fixture agrees with the consumer and with nothing else. Such a test stays green precisely when the producer changes the format — the one event it exists to catch — and its greenness then reads as evidence the seam is healthy. Where a real sample cannot be committed, pin the format at its source instead: assert the fixture's header against the producer's own format table, so the fixture fails when that table moves. (Evidence: a pipeline renamed its CSV headers from `<label>_basavg` to `<code>_<id>`; the downstream reducer's matcher was never updated and wrote two of three shipped result tables empty, while 68 unit tests passed — the fixture had synthesized the retired header itself. The defect surfaced when a user read the deliverable.)

## Review Checklist

- Confirm a fresh user can find the entrypoint and run the smallest config.
- Check whether the smallest test config avoids private or proprietary data.
- Keep machine-local paths in catalogs or environment variables, not hardcoded scripts.
- Keep generated outputs gitignored unless intentionally versioned.
- Exclude caches and workflow locks from source control.
- Make CI exercise parse, dry-run, or smoke-run behavior.
- Confirm committed results can be traced to config, environment, and code.
- Confirm every fixture standing in for another component's output derives from that component: a real sample, its generator, or an assertion against its format table.
- For every reuse, alias, or skip justified by an identity parameter, confirm the callee short-circuits, or that the reuse was measured against a real run on the indicators the step does *not* conserve.
- Confirm every comparison baseline can still be verified after an interrupted run; a run must not write into it.
- For a chosen baseline, confirm its checks cover the stated regression risk, fail on a missing required reference, and explain material differences and accepted updates in the existing record.
