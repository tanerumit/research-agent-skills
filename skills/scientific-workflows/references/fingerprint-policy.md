# Fingerprint Policy

Load after a maintained baseline has been chosen under `SKILL.md` § Numerical Baselines, when designing its checks or judging an update. These methods do not require a manifest for every workflow or a hash for every output.

## Target scope

- Cover the smallest set of decision-relevant outputs that can reveal the stated regression risk. Prefer end targets; include a selected intermediate or realization only when aggregation would hide a consequential failure. Do not enumerate every produced file by default.
- Reuse existing comparisons and reference results before adding a manifest. If a manifest is needed, version it beside the workflow's existing development artifacts.
- For stochastic outputs, distinguish a paired seeded realization from a distributional claim; use `testing-policy` for suitable comparisons. Check figures through their plotted data and relevant labels or alignment; file size alone does not validate a figure.

## Optional fingerprint methods

- **Arrays and scientific tables.** Selected summaries such as shape, valid count, range, mean, and spread can provide cheap regression signals. They cannot detect permutations or incorrect coordinate alignment, even when the summary is hashed. Where that risk matters, check the relevant coordinates, units, ordering, or selected aligned values directly.
- **Deterministic text or structured data.** Normalized text or sorted parsed JSON/YAML can be compared directly; use a digest only when it simplifies the existing checker.
- **Binary scientific formats.** Compare meaningful content through the native reader rather than hashing container bytes with volatile timestamps or history attributes.

## Tolerance policy

Use `testing-policy` § Verify numerical claims independently and its scientific-checks reference to choose tolerances before interpreting a difference. Exact equality fits deterministic identities; numerical tolerances depend on precision, scale, and intended use. An environment change does not automatically make a small difference harmless. Investigate unexplained drift, including possible nondeterminism, and explain material changes before accepting them.

## Update discipline

- Update a chosen baseline with the change that explains the new expected result.
- Record material differences, their explanation, and accepted updates in the existing task, commit, or delivery record. Do not create a separate diff document solely for this policy.
- Recheck when a change could invalidate the baseline's claim or a required gate calls for it; a milestone or merge alone does not require another run.

## Helper-script shape

When a manifest-based helper is needed, keep recording and checking separate and explicit:

- `record` — compute fingerprints for the selected outputs and write the manifest on explicit request, never as a side effect of `check`.
- `check` — compare current results against the committed reference under the chosen tolerances; fail on an unexplained mismatch or missing required reference. Identify the affected output, variable, and comparison so the failure guides diagnosis.

If a dedicated helper is needed, place it according to the project's conventions. Reuse an existing test or comparison command when it already supplies the required check.

## Anti-patterns

- **Hashing every output by default** — maintenance cost without a stated regression risk.
- **Treating summary equality as scientific equivalence** — alignment and local errors can remain hidden.
- **Widening a tolerance after a failure without justification** — hides regressions or nondeterminism.
- **Re-recording the manifest "to make CI green"** — silently accepts the regression. Justify, then update.
- **`check` auto-recording when the manifest is missing** — the same failure mode in different clothes.
