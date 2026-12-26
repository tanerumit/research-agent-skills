---
name: skill-design
description: >
  Use when creating or editing an owned agent skill, refining its description
  and scope, reorganizing instructions and references, or applying accepted
  review findings. Not for independent skill assessment or benchmarking
  (skill-maintenance), role authoring (role-design), or editing vendored bodies.
theme: agents
version: v0.17.0
---

# Skill Design

## Scope

Author reusable operational guidance that changes how an agent performs a task. This skill has edit authority over owned skill artifacts. `skill-maintenance` owns independent review and behavioural evidence; repository bridges own activation, manifests, themes and vendoring. Vendored bodies stay unchanged.

## Rules

1. Include an instruction only when it changes a consequential decision, prevents a credible failure, or supplies knowledge the agent lacks. Give each rule one home: the place where it is acted on.
2. Describe when the skill applies, with recognizable tasks and the near-misses that belong elsewhere. The body delivers what the description promises; declare a narrower scope when that is intended.
3. Write concrete actions, decision conditions and observable outcomes. State the default first and any exception as a condition. When completeness matters, name the bounded set to cover.
4. Keep the operating path and safety-critical invariants in `SKILL.md`. Put detail in a reference that a named step loads when its decision is reached.
5. Reuse existing capabilities through explicit handoffs, and name one owner for each shared decision.
6. Keep distributable resources package-local, with portable citations. Repository-scoped skills may point at local operational targets.
7. For machine-read metadata, use the consumer's accepted syntax. Fix a checker that disagrees with its consumer instead of authoring around it.
8. Retain a runnable check with any numerical example that shapes implementation; a date stamp is not verification.

## Procedure

1. **Decide whether the skill should exist.** For creation, substantial redesign or any review, choose keep, tighten, merge into a neighbour, or retire. Decide from: whether it is ever loaded (the usage report in `skill-maintenance`), whether every task of its kind also loads a neighbour (the inseparable-pair test in `references/content-defects.md`), how much of the body is default behaviour, and what its process costs per use. A small edit to a skill that is plainly in use skips this step. Merging or retiring needs the owner's decision and the repository bridge for wiring.
2. **Read and scope.** Read the target, its affected references and their consumers. Identify the requested outcome and any accepted findings. In the brain checkout, load `references/brain-profile.md` before decisions it governs. For a small edit, revise the affected guidance and check its consumers. For creation or redesign, sketch one representative task, its expected result, and a plausible result that looks complete but fails; shape the procedure to prevent that failure. If role versus skill ownership is unclear, use `role-design`.
3. **Shape the contract.** Load `references/skill-template.md` for body structure and `references/description-craft.md` before changing the description. Draft the description first when creating a skill or changing its scope.
4. **Apply the change.** Load `references/executable-placement.md` for code placement or dependencies, `references/reciprocity.md` when two skills can direct the same decision or a handoff carries a consequential result, and `references/size-and-splitting.md` when size or repeated loading is a concern. Before removing useful guidance, confirm where it now lives. Trace consequential claims to inspected evidence when research informed the skill.
5. **Self-check.** Run the Checks below, then read the changed parts against `references/content-defects.md`, one defect at a time. Fix what you find. A `skill-maintenance` review is needed only for an independent read, a claim about behaviour, or the owner's request; switching skills does not make the author independent. After a changed description, scope or near-miss, run `skill-maintenance`'s [smoke probe](../skill-maintenance/references/behavioral-benchmarks.md) and report its result with the change. Paid runs need the owner's authorization, which a repository profile may grant as a standing one; without it, report routing as untested. An edit that leaves all three unchanged needs no probe.

## Checks

- `name`, `description`, directory name and runtime-required metadata are valid; intended tasks and near-misses agree with the stated scope.
- Changed links and dependencies resolve; available conformance checks pass, with required failures repaired and advisory warnings judged.
- The expected reading path is proportionate. About 2,000 words per body or reference prompts review; over 4,000 is a strong split signal. Justify a useful overrun briefly.
- Changed examples and helpers are verified, and repository bookkeeping and wiring are done.

## Output

The changed files and a report of what changed, the checks run, and that disk inspection does not show a fresh session adopting the edit.

## References

- How should the body and package be laid out? `references/skill-template.md`
- Will the description route the right tasks here and the near-misses away? `references/description-craft.md`
- Which defects should the self-check look for? `references/content-defects.md`
- Is the reading cost too high, and should something split? `references/size-and-splitting.md`
- Who owns a decision two skills share, and what must a handoff carry? `references/reciprocity.md`
- Where should code live, and what must a script declare? `references/executable-placement.md`
- What does the brain checkout require for metadata, history, citations and wiring? `references/brain-profile.md`
- In the brain, which domain type is a skill, and which evidence sources and wiki destination fit it? `references/skill-domain-types.md`
