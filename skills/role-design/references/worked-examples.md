# Worked role/skill boundary examples

Load when a role-versus-skill call resembles one of these settled cases. The decision tests they apply live in §3 of `roles-and-skills.md`.

## Quarto → skill, not a role

Quarto is a publishing framework spanning many deliverable types. The expertise (frontmatter, chunk options, cross-references, citations, callouts, extensions, migration from Rmd) is consumed by `academic-writer`, `technical-writer`, `dataviz-designer`, and others. Multiplicity test fires clearly. The `quarto` skill holds the knowledge; content-appropriate roles load it.

*The former `quarto-guru` role was retired for this reason.*

## PowerPoint → skill; presentation design → role

PowerPoint is a file format. The work is "design a presentation" — narrative arc, slide discipline, audience fit. That work exists whether the output is `.pptx`, RevealJS, or `.qmd` slides. So the **role** is `presentation-designer` (tool-agnostic, deliverable-defined) and the **skill** is `pptx` (format-specific file production), loaded when that format is the chosen deliverable.

## Git → skill, not a role

Managing repository state looks like a work domain of its own, and a `git-steward` role held it until 2026-12-07. The operational conventions (branch policy, commit patterns, landing, recovery) live in the `git-workflow` skill, which every session already applies inline, and the role's rules only deferred to that skill. The cases it reserved for itself (ownership ambiguity, divergence, approved recovery) depend on the commissioning session's knowledge of whose changes are whose and on the owner's approval, so delegating them added a hop without adding authority. A role that holds no decision its skill does not already carry is retired; the skill stays.

## R → role and skills

A programming language shapes implementation/review/test work distinctively, so it earns roles (`r-developer`, `r-reviewer`, `r-tester`) when those workloads justify separate routing. The language-specific expertise (style, idioms, change discipline, NAMESPACE, S3 — the "how to write R" knowledge) consolidates into `r-discipline`. Narrower extensions split off only when a role needs them selectively: `rlang-patterns` (tidy evaluation), `r-oop` (S3/S4/S7/vctrs class design), `tdd-workflow` (cross-language test discipline).

## Model validation + uncertainty quantification → one role, not two

Model validation and UQ overlap heavily: both choose skill metrics, design calibration/validation splits, name failure regimes, and report defensible bounds. Initial portfolio had `model-validator` and `uncertainty-analyst` as separate roles with near-identical skill stacks; the duplication added no specialization, so the two merged into `model-validator`. Validation is the work; uncertainty quantification is part of how the work earns its conclusions. The combined role loads supporting skills (`hydrologic-modeling`, `time-series`, `python-plotting`) that carry the domain-specific techniques.

## Release management → orchestration role (hypothetical)

If you later add a role that coordinates `r-developer` → `r-tester` → `technical-writer` to cut a release, that role should declare `subclass: orchestration`. It produces no artifact itself — its output is a successfully-coordinated chain. Verification is about whether all upstream deliverables met their combined contract (tests green, CHANGELOG updated, version tagged, branch merged cleanly). Handoff is load-bearing; Rules are thin because the child roles carry the work.

## Tool-defined workflow → role (not a skill) despite tool name

A hypothetical `terraform-operator` is named for a tool but would earn role status: Terraform's `plan`/`apply` cycle defines the workflow, verification, and done condition. The tool has a notion of correct output (`plan` shows no drift; `apply` succeeds idempotently). Tiebreaker in §3 of `roles-and-skills.md` covers this case.
