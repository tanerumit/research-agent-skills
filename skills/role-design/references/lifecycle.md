# Role and skill lifecycle

Load when deciding whether to retire, merge, split, or demote a role, merge or split a skill, or push skill content into sibling files. Design methodology stays in `roles-and-skills.md`.

Use these signals to investigate a lifecycle decision, not as automatic split/merge rules. Apply the parent skill's authority and deliverable test; retain a useful artifact or an existing role mode when that is sufficient.

## When to retire a role

- Its trigger signal no longer fires (no real task invokes it).
- When it does fire, the router consistently picks another role instead.
- Its entire scope has been absorbed by an adjacent role with better triggering.

Before retiring, identify incoming handoffs, bindings, manifests, and generated consumers. Route removal and migration through the active repository bridge (`agent-system` in Brain) and Git policy. Migrate live references, remove activation, and verify consumer/reference closure before claiming retirement. Retain the rationale in the existing history or task record; historical records need not be rewritten. This guide grants no deletion authority.

## When to merge two roles

- Their descriptions overlap enough that the router can't distinguish them reliably.
- They have the same subclass and mostly the same skills loaded.
- Their Rules and Workflows duplicate each other with minor variations.

Choose the surviving contract by deliverable and authority, then migrate its consumers through the same bridge. An alias preserves old references only when the runtime or bridge supports and verifies that alias; a note alone cannot do so.

## When to split a role

- It now needs separately commissioned deliverables or independent evaluation authority that an existing mode cannot preserve.
- Its Rules have bifurcated into two non-overlapping clusters.
- Different real tasks consistently use only half of its Workflow.

## When to demote a role to a mode

- Another role already covers its context and could carry it as a named mode.
- The role has no skills and no handoffs — probably too narrow to stand alone.
- Example: `python-developer`, `python-reviewer`, `python-tester` demoted into modes of `python-engineer` when the Python workload didn't justify three separate agents.

## When to merge two skills

- Representative tasks repeatedly require the same expertise and reveal no useful routing distinction between the skills.
- They are loaded together in every role that uses either.
- Their rules refer back and forth to each other.

## When to split a skill

- Operating modes inside it have diverged (different rules for different tasks).
- Reference material within one SKILL.md has grown larger than the actual rules.
- Multiple roles load only parts of it, and the parts barely overlap.

## When to push skill content into sibling files (progressive disclosure)

Push detail out of SKILL.md when the material is:

- **reference-style** (lookup tables, syntax cheat-sheets, command dictionaries)
- **optional** (needed only for specialized tasks)
- **format-heavy** (templates, script scaffolds, long examples)

Keep in SKILL.md what every consuming role needs on every invocation: scope, triggers, rules, and a small set of canonical patterns.

## Updating this guide

Revise affected guidance when a decision proves wrong in practice. Follow the repository's existing history and release policy rather than adding a second log.
