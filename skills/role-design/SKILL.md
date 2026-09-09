---
name: role-design
description: >
  Use when deciding whether a capability should be a role or skill, or when
  authoring/refactoring agent role files.
  Trigger when creating, revising, judging, splitting, merging, or auditing
  roles, subclasses, handoffs, pipelines, role descriptions, or role/skill
  boundaries.
  Invoke before editing agent role files.
theme: agent-system
version: v0.11.1
---

# Role Design

## Scope
This skill covers the design of agent roles: deciding *whether* a capability
belongs as a role at all, *which subclass* it is (execution, orchestration,
evaluation), and producing a well-formed role file for the active runtime or
repository profile. Authoring skill files is out of scope — use
`skill-design`. The full expository reference is
`references/roles-and-skills.md`; this file holds the operational minimum.

## Non-Goals

- Use `skill-design` for skill files.
- Use `role-maintenance` for role scoring, benchmarking, or quality diagnosis.
- Use the target repository's bridge capability for manifest, theme,
  activation, or repository-side wiring. In the brain checkout, load
  `references/brain-profile.md`.
- Do not collapse cross-cutting expertise into a role when multiple roles should consult it as a skill.

## The role/skill distinction

A **role** has workshop and produces a deliverable — it is routed to by the pipeline or Claude Code's Task tool. A **skill** is reference material consulted while doing work — it is loaded inside a role.

Resolve role and skill locations from the active runtime or repository profile;
do not assume `agents/` or `skills/` elsewhere.

## The decision test

Before drafting a role file, run both tests. If the answers conflict, the capability is probably split across both layers.

**Test A — Multiplicity.** *Can multiple different roles legitimately consult this expertise for different kinds of deliverables?* If yes → **skill**.

**Test B — Workflow.** *Does this produce a bounded deliverable with decision authority over approach, structure, and completion?* If yes → **role**.

When both fire, multiplicity wins. Cross-cutting expertise is a skill even if it also has a "deliverable" shape.

## Role subclasses

Declare one. Do not mix.

- **Execution** — produces the primary artifact (code, documents, analyses, figures). Majority of roles. Pipeline input: `original` or `all`. Verification often executable. Examples: `r-developer`, `academic-writer`, `geospatial-data-analyst`.
- **Orchestration** — decomposes tasks, sequences work across roles, integrates outputs. Pipeline input: `all`. `handoff` is load-bearing. Verification is about combined-output correctness.
- **Evaluation** — assesses outputs and returns judgment, critique, or verdict. Pipeline input: `previous`. Verification is traceability. Examples: `r-reviewer`, `critical-thinker`, `model-validator`.

A role muddled across subclasses — an "auditor that also rewrites" — should be split.

## Templates

Annotated role templates live in dedicated reference files — load before drafting:

- `references/role-template.md` — role frontmatter (`name`, `subclass`, `theme`, `description`, `model`, optional `tools`, `pipeline`, `skill_bindings`, `handoff`), section skeleton, frontmatter rules, the runtime-reserved-key rule, drift rule, verification notes. Typical length 60–95 lines.
- For skill files, use `skill-design` and its skill-template reference.

These are the single source of truth for the templates. Do not draft from memory — the annotations matter.

## Rules for writing a role

- Run the decision test before drafting. If multiplicity test fires, stop — this is a skill, use `skill-design` or hand off to someone who will.
- One role, one subclass. Declare it in the body; do not mix.
- The `description` field alone decides routing. Body must not contradict it.
- Every rule in the body is imperative and testable.
- Prefer positive instructions. Opus 4.7 follows negative commands literally and attaches them to the next clause — `do X instead of Y` works better than `don't do Y`. State what the role should do, not just what to avoid.
- Every role declares a verification method — never omit the section.
- Treat frontmatter as an adapter contract. Require only fields the active
  runtime or repository profile consumes; keep routing metadata and body scope
  aligned.
- Brain-only metadata must never occupy a key a supported runtime reserves —
  `name`, `description`, `model`, `tools`, `skills`. Runtimes cross-read each
  other's role directories, so a canonical file exposed unconverted doubles as
  a runtime file. Unknown keys are ignored with a warning and are safe; a
  reserved key holding a non-conforming value type is a hard load error that
  drops the role silently. Rename instead: `skill_bindings:`, not `skills:`.
  Full rationale in `references/role-template.md` § Frontmatter rules.
- When a profile defines provider-neutral capability tiers, choose by blast
  radius and let the runtime adapter resolve the concrete model. Do not invent
  tier names or tracked model mappings outside such a profile.
- Skills are loaded, not replicated. If a rule already lives in a skill, reference the skill — do not copy its content.
- Mirror frontmatter `skill_bindings:` in the body `## Skills` section — a bullet per entry, in the same order; the section is required whenever the list is non-empty.
- **Bind `always` only when the role cannot act without the skill; bind everything situational `when …`.** Under a manifest-scoped activation model an unconditional binding usually does double duty: it guarantees the skill for that role *and* promotes it into the main thread's always-on set for the whole repository, so one specialist's `always` charges every session in that repository the skill's description — including sessions that never invoke the role. A `when …` binding stays reachable through the runtime's path-read fallback at no standing context cost. When the role genuinely cannot act without a skill the main thread never needs, say both things at once if the profile supports it — the brain spells this `always (role-only)`: unconditional for the role, unpromoted for the repository. Where the profile separates the two, bare `always` is a claim that the *root* thread needs the skill, not only the role; if you cannot name root demand for it, bind role-only.
- Routing sanity check: the `description` must uniquely distinguish this role from existing roles in `agents/`.
- Apply release bookkeeping only when the target repository profile defines it.

## Workflow

1. Clarify the capability: deliverable, trigger, decision authority.
2. Run the decision test (A and B). If skill → stop and defer to `skill-design`.
3. Declare subclass. Note its design implications (what the role leans on).
4. Draft `description`; stress-test against false positives and false negatives.
5. Write Scope and Non-goals.
6. Identify skills to load, with trigger conditions.
7. Sketch handoffs if the role participates in a chain.
8. Write Rules — subclass-grounded, imperative, testable.
9. Write Workflow as the default sequence.
10. Specify Verification: method, success, failure, escalation.
11. Write Output structure.
12. Cross-check: description, subclass, skills, handoff, and body are internally consistent.

## Verification

- Confirm `name`, quoted `description`, `subclass`, `pipeline`, `skill_bindings`, `handoff`, scope, non-goals, rules, workflow, verification, and output contract are present when applicable.
- Confirm no frontmatter key collides with a runtime-reserved key — in particular that the binding list is `skill_bindings:` and not `skills:`.
- Check descriptions uniquely route against existing roles and quote YAML-sensitive punctuation.
- Confirm role skills are loaded by reference rather than copied.
- Confirm frontmatter–body closure: a non-empty `skill_bindings:` list has a body `## Skills` section with a matching bullet per entry, and any `## Handoffs` section names the same roles as frontmatter `handoff`.
- Run or request `role-maintenance` scoring after non-trivial role changes.
- Report skipped checks, unresolved boundary issues, and residual risk.

## Output

- State role path, subclass, routing description, loaded skills, handoff contract, verification method, and remaining risk.
- Hand off skill-file edits to `skill-design` and quality review to `role-maintenance`.

## Progressive disclosure

Three reference files, loaded as needed:

- `references/role-template.md` — load before drafting or refactoring a role. Annotated skeleton, frontmatter rules, drift rule, verification notes.
- `references/brain-profile.md` — load only for a detected brain checkout;
  adds artifact paths, metadata, tier mapping, history, and wiring policy.
- Skill authoring templates live under `skill-design`.
- `references/roles-and-skills.md` — methodology guide, load when the current task falls outside the operational minimum above. Covers full subclass design implications, decision-test tiebreakers, the operational difference table, worked examples, anti-patterns, and role/skill lifecycle (retirement, merge, split, demotion).
