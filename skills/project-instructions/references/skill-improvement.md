# Skill Improvement Section

Include a short skill-improvement loop when a repo uses agent skills, local roles, or vendored skill inventories. The loop preserves reusable process lessons while blocking one-off project preferences from becoming shared skill guidance.

Use it only when agents in the repo are expected to load, evaluate, author, or improve skills.

## Recommended text

````markdown
## Skill self-improvement

During project work, watch for improvements to loaded or obviously relevant skills. Raise a candidate only when the lesson is reusable across projects, repositories, or workflows.

Do not edit skill files while handling the project task. Finish the requested task first unless missing or incorrect skill guidance blocks correctness.

Raise a skill improvement candidate only when all of these hold:

- The lesson would help future agents in more than one project context.
- The change is specific enough to become a rule, checklist item, example, or trigger.
- The guidance is not already covered by another skill.
- The issue is not a one-off preference, temporary state, or repo-local convention.

When candidates exist, include this section in the final response:

```markdown
### Skill Improvement Candidates

- Skill: `<skill-name>`
- Gap: what reusable guidance was missing or unclear
- Proposed change: one general rule, checklist item, example, or trigger
- Evidence: what happened in this task
- Reuse test: at least two other project types or workflows where this would help
- Not repo-local because: why this is not a one-off preference, temporary state, or repo-local convention
- Suggested placement: section name, example block, checklist, or frontmatter trigger
```

Only update skill files after explicit approval. Keep approved edits small, general, and non-duplicative. For project-specific improvements, prefer project instructions or a project-local skill; update shared skills only for broadly reusable guidance.
````

## Placement

Put this near workflow guidance, usually after `Key Commands` or `Workflow`. Do not place it under `References`; it is an active behavior rule.

## Omit when

- The repo does not use or maintain agent skills.
- The instruction file is already near the 200-line budget and skill work is rare.
- A parent `AGENTS.md` or `CLAUDE.md` already provides this exact loop.
