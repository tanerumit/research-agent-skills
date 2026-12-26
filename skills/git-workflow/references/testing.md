# Testing Git Workflow

Load when selecting checks for this skill or its runtime. `testing-policy` owns proportional selection and reuse of valid evidence for the same final candidate, inputs, and environment. For prose-only changes, use relevant static link/schema checks; do not run both runtime trees by default.

Select checks from the behavior changed and its affected consumers, including relevant evidence already recorded for the candidate. Editing a shared runtime, preset, hook, or session file alone does not require the full suite.

For a bounded fix, run the affected helper and consumer tests. For example, a merged-branch cleanup fix needs deletion-safety and affected advisory/atomic landing regressions; unrelated allocation, provisioning and versioning checks need not run again when their claims remain valid.

Run both complete test trees when the change alters shared lifecycle behavior with broad effects, its affected consumers cannot be bounded confidently, or an explicit repository gate requires them. State that reason before starting:

```powershell
python -m pytest skills/git-workflow/tests skills/git-workflow/scripts/tests -q --durations=10
```

The repository's default `testpaths` does not discover these skill-local trees. Neither has package markers, so a test file needs a name that the other tree does not use; pytest refuses to collect two files with the same name.

- `tests/` covers in-process versioning, preset, seed, provision, and launcher behavior.
- `scripts/tests/` drives the worktree lifecycle, atomic task-lane state machine, and hooks through subprocess entry points.

Report the selected scope and result. When both complete trees are required, passing one tree alone does not satisfy that gate. A targeted run makes claims only about its selected behavior; broaden when new evidence exposes wider impact.
