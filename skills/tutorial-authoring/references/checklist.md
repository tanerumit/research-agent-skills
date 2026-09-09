# Tutorial Checklist

Work through every item for each tutorial.

## Structure Scaffold

Adapt this sequence to the topic and format rather than treating the headings
as mandatory literal text:

1. **What this tutorial covers** — audience, two to four learning objectives,
   prerequisites, and estimated effort.
2. **Overview** — the workflow map, expected output, and how that output is used.
3. **Prerequisites** — packages, data, credentials, and one-time setup.
4. **Worked steps** — action-oriented heading, purpose, minimal code,
   interpreted output, and transition for each step.
5. **Summary** — accomplishment, reusable capability, and next destination.
6. **Appendix, when useful** — parameter glossary, common pitfalls, or
   references that would interrupt the learning arc.

## Anti-Pattern Catalogue

| Problem | Fix |
|---|---|
| Code appears before the purpose is clear | State the goal and workflow before the first substantive block |
| Code block has no preceding explanation | Add brief context explaining why the step is needed |
| Function call exposes a wall of parameters | Keep user-decision parameters and link to reference documentation |
| Output is printed but not interpreted | Explain what the reader should see and what it means |
| One monolithic code block carries the workflow | Split it into coherent steps with prose and transitions |
| Text explains implementation internals | Replace internals with the result, choice, or consequence for the user |
| Terms appear without definition | Add a plain-language gloss on first use |
| Overview or roadmap is missing | Preview the workflow and expected output before the worked steps |
| Headings are generic | Use action-oriented headings that name the step |
| Ending says only that the task is complete | Recap the capability and point to the next resource |

## Content and narrative

- [ ] **Opening paragraph** states what the tutorial does and who it's for — no code, no imports.
- [ ] **Learning objectives** listed as concrete outcomes.
- [ ] **Overview section** gives a bird's-eye map before any code.
- [ ] Every **section heading** is action-oriented ("Configure the model", not "Configuration").
- [ ] Every **code chunk** is preceded by plain-language context.
- [ ] Every **output** is followed by interpretation ("This tells us…").
- [ ] **Transitions** between sections connect the previous step to the next.
- [ ] **Technical terms** defined in plain language on first use.
- [ ] **No developer internals** leak into narrative (no internal function names, no "we refactored X").
- [ ] Tutorial **ends with a summary** and forward pointer.

## Domain coherence

- [ ] Units stated wherever numbers appear.
- [ ] Statistical or domain-specific concepts explained in one sentence for a non-specialist.
- [ ] Configuration options described by what they represent in practice, not just by code names.
- [ ] Caveats noted honestly but briefly — one sentence, not a paragraph.

## Code quality

- [ ] All chunks **runnable in sequence** from a clean session with prerequisites loaded.
- [ ] Skipped/non-evaluated chunks (`eval: false`, `skip`, etc.) used only when the code depends on unavailable external state; always explained.
- [ ] Function arguments limited to user-decision parameters. Others hidden behind a pointer to reference docs.
- [ ] Verbose console noise suppressed via global execute options or per-chunk overrides.
- [ ] Example data and inputs realistic and representative.
- [ ] Chunk labels follow the format's conventions.

## Formatting and style

- [ ] Front matter / metadata follows the format's standard template.
- [ ] Hidden setup chunk present immediately after front matter.
- [ ] Consistent heading hierarchy: `##` major steps, `###` sub-steps. No skipped levels.
- [ ] Callout boxes / admonitions used sparingly per format conventions.
- [ ] No orphan headings (heading always followed by prose before next heading or chunk).
- [ ] Cross-references use the format's anchor / link syntax.
- [ ] Parameter / output tables use units in descriptions.
