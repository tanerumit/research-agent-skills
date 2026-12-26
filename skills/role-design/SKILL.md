---
name: role-design
description: >
  Use when deciding whether a capability should be a role or skill, or when
  authoring/refactoring role files. Trigger when creating, revising, splitting,
  or merging roles, subclasses, handoffs, pipelines, descriptions, or role/skill
  boundaries. Invoke when about to edit agent role files. Use role-maintenance
  for quality reviews and audits of existing roles.
theme: agents
version: v0.11.1
---

# Role Design

## Scope

Design bounded agent responsibilities and author role files for the active runtime or repository profile. This skill has edit authority over owned roles. `role-maintenance` owns independent review and behavioural evidence, `skill-design` owns skill files, and the repository bridge owns activation and manifest wiring.

## The decision test

Apply when creating a capability or changing its ownership. A small edit does not reopen a settled boundary.

- Expertise consulted by multiple roles belongs in a **skill**.
- A bounded deliverable with authority over approach and completion belongs in a **role**.
- When both apply, put the shared expertise in a skill and keep a role only if it adds distinct decision authority. Use a mode of an existing role when that covers the need without another routing hop.

## Role subclasses

Declare one primary responsibility. When a workflow requires independent evaluation, keep it apart from the authority to rewrite its subject.

- **Execution:** produces the primary artifact; input usually `original` or `all`; verification checks the artifact.
- **Orchestration:** sequences and integrates work; input usually `all`; handoffs and combined-output verification are essential.
- **Evaluation:** returns findings or judgment; input usually `previous`; verification traces findings to evidence.

## Rules

1. Include guidance only when it changes a consequential decision, prevents a credible failure, or supplies knowledge the agent lacks. Bind a skill instead of copying its rules, and write no persona prose.
2. Routing follows the description, not the body. When scope changes, change the description first, and keep it distinct from the neighbouring roles.
3. Write concrete actions and observable outcomes. State how the role verifies its output and what it does on failure or uncertainty.
4. Treat frontmatter as an adapter contract. Require only the fields the active runtime or profile consumes, and keep custom metadata out of runtime-reserved keys: bindings go under `skill_bindings:`, never `skills:`. Use YAML the runtime accepts; a multiline binding condition must mean the same to the checker and the generated profiles, and a parser disagreement is a tooling defect.
5. Bind situational expertise `when …`. Make a binding unconditional only when the role cannot act without the skill. Where a profile separates role loading from root activation, use its role-only binding unless the root thread also needs the skill.
6. Mirror non-empty `skill_bindings:` in `## Skills`, one bullet per entry in the same order, and keep body handoffs identical to the frontmatter list.
7. Where a profile defines provider-neutral capability tiers, choose by blast radius and let the runtime adapter resolve the model. Outside such a profile, name no tiers or model mappings.

## Workflow

1. **Decide whether the role should exist.** For creation, substantial redesign or any review, choose keep, tighten, demote to a mode of an existing role, merge into a neighbour, or retire. Decide from the decision test, whether real tasks reach the role (the usage report in `skill-maintenance` counts dispatches), whether a neighbour already holds its deliverable and authority, and what the extra routing hop costs. Load `references/lifecycle.md` for the signals. A small edit to a role that is plainly in use skips this step. Merging, demoting or retiring needs the owner's decision and the repository bridge for wiring.
2. **Read and scope.** Read the role, its bound skills, its handoff receivers and the neighbouring descriptions. Identify the requested outcome and any accepted findings. In the brain checkout, load `references/brain-profile.md` before decisions it governs. For creation or redesign, sketch one representative task, its expected result, and a plausible result that looks complete but fails; shape the role to prevent that failure. Load `references/roles-and-skills.md` for an unresolved boundary or subclass question, and `references/worked-examples.md` when the case resembles a settled one.
3. **Shape the contract.** For creation or substantial refactoring, load `references/role-template.md` and design routing, authority, bindings, handoffs, verification and output together. A small edit revises the affected guidance and reads only the template sections it touches.
4. **Apply the change.** Before removing useful guidance, confirm where it now lives. Apply release bookkeeping when the repository profile defines it.
5. **Self-check.** Run the completion checks, then read the changed parts against the shared [defect list](../skill-design/references/content-defects.md) and `references/roles-and-skills.md` § 6, one defect at a time. Fix what you find. A `role-maintenance` review is needed only for an independent read, a claim about behaviour, or the owner's request; switching skills does not make the author independent. After a changed description, subclass or boundary, run `role-maintenance`'s selection probe and report its result with the change. Paid runs need the owner's authorization, which a repository profile may grant as a standing one; without it, report routing as untested. An edit that leaves all three unchanged needs no probe.

## Completion checks

- Required adapter fields are present and the YAML is valid; the description agrees with the body; every binding and handoff resolves and is mirrored.
- Available conformance checks pass, with required failures repaired and advisory findings judged.
- The reading cost is proportionate, counting unconditional bindings and mandatory references.
- The report states what changed, the checks run, any changed routing, subclass or handoff decision, and that disk inspection does not show a fresh session adopting the edit.

## References

- How is a role file laid out, and what does each frontmatter field do? `references/role-template.md`
- Is this a role, a skill or both, which subclass, and which anti-patterns should the self-check look for? `references/roles-and-skills.md`
- Has a boundary like this one been settled before? `references/worked-examples.md`
- Should this role be retired, merged, split or demoted to a mode? `references/lifecycle.md`
- What does the brain checkout require for paths, metadata, tiers, history and wiring? `references/brain-profile.md`
