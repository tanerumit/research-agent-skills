# Skill template

Load when creating a skill or reshaping its structure. Small edits do not need it. The house pattern below is the default; omit a part only when the skill has nothing to put in it.

## Frontmatter

```yaml
---
name: skill-name-in-kebab-case
description: >
  Use when [recognizable tasks or contexts]. Not for [nearest request that
  belongs elsewhere] (other-skill) or [second near-miss] (another-skill).
---
```

Use the directory name for `name`; write the description with `description-craft.md` in this directory. Add other metadata only when the active runtime or repository profile defines it; the brain's `theme`, `version` and `background` follow `brain-profile.md` in this directory.

## House pattern

```markdown
# Skill name

## Scope

Two to four lines: the outcome, what the skill does not cover, and who owns the neighbouring work.

## Rules

1. Short, numbered, each stated once. No rule restates what a capable agent does anyway; each states the owner's default and, as a condition, its exception.

## Procedure

1. Establish the inputs. Load `references/<topic>.md` when <condition>.
2. Apply the method, with its consequential branches. At <the decision the owner's conventions settle>, load `references/<owner-cases>.md`.
3. Check the result and name the next action or handoff.

## Checks

Only checks the procedure does not already state.

## Output

The shape of the deliverable and what the report must state.

## References

- <situation or condition>: `references/<topic>.md`
- <or the question the reference answers>? `references/<owner-cases>.md`
```

What the skeleton does not show:

- **Procedure:** a step that needs detail names the reference to load at that step, so the load condition sits where the decision is made.
- **References:** the complete index of the package's references. Each entry opens with the situation or the question that calls for the reference, then names the file; it never opens with the file name or summarizes the file's contents. Either form works; use one within a list. Examples: "Choosing a change-point method or setting its penalty: `references/change-point-detection.md`" or "Which change-point method and penalty fit? `references/change-point-detection.md`". When a step already loads the reference, keep the entry to a few words and leave the exact condition to the step. A reference that no step names is routed by its entry alone, so the entry must be specific enough to act as its condition. A reference-oriented skill can organize its body around such entries.
- **Owner-specific cases:** real conventions, defaults and recent decisions go in references, loaded by the step whose decision they inform. They are the main thing a skill adds beyond general competence.

## Supporting resources

- `references/` holds decision guides, owner cases and worked examples.
- `scripts/` holds skill-private deterministic helpers. Use `executable-placement.md` in this directory before choosing between a skill, host or shared code owner.
- `assets/` holds files reused directly in outputs.

Prefer one discriminating example to several generic ones. For external citations, bundle enough metadata and a portable URL to resolve the claim; use the repository's convention, otherwise ordinary Markdown links and a sibling `bibliography.md`. Declare required capabilities explicitly.
