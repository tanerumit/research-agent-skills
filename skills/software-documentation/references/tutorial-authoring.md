# Tutorial authoring

Use for tutorials, walkthroughs, vignettes, teaching notebooks, and workshops: readers complete one sequential worked example and learn to interpret its results. The subject may be a package, a method, or a technique. Use the task-guide reference when readers already have a goal and need the shortest path to it; use `maintained-references.md` for lookup material with no teaching sequence.

This reference owns the learning sequence. Method claims, assumptions, and applicability evidence inside a tutorial follow the scientific-explanation procedure in `SKILL.md`. Pair with `quarto` for `.qmd` syntax, chunk options, and callouts, and with `r-discipline` (vignettes reference) for R-package vignette packaging and build checks.

## Rules

1. **Name the audience and outcome before drafting.** State what the reader will accomplish, why it matters, and the assumed baseline: domain knowledge, software experience, and familiarity with the tool. Do not default to domain novices or to experts.
2. **Show the workflow before its steps.** Give a compact roadmap and preview the output before the first substantive code block.
3. **Build one sequential learning arc.** Every section advances the same worked example and makes the transition to the next step explicit.
4. **Put purpose before code.** Precede each code block with the reason for the step; keep the code minimal and runnable.
5. **Interpret every material output.** State what the reader should observe, what it means, and which decision or next step follows.
6. **Expose user decisions, not implementation internals.** Show the parameters the reader must choose; link reference documentation for exhaustive options.
7. **Keep domain guidance practical.** Define unavoidable terms on first use, state units with numbers, and express assumptions and caveats as brief consequences for use.
8. **Close the learning loop.** Recap what the reader can now do and point to the next tutorial or reference.

Address the reader directly in concise, practical language. Prefer qualified guidance ("this works well for most cases") over unsupported absolutes. Remove implementation history that does not help the reader act or understand.

## Structure scaffold

Adapt this sequence to the topic and format; the headings are not mandatory literal text.

1. **What this tutorial covers** — audience, two to four learning objectives as concrete outcomes, prerequisites, and estimated effort. No code or imports.
2. **Overview** — the workflow map, the expected output, and how that output is used.
3. **Prerequisites** — packages, data, credentials, and one-time setup.
4. **Worked steps** — for each step: an action-oriented heading ("Configure the model", not "Configuration"), purpose, minimal code, interpreted output, and a transition.
5. **Summary** — accomplishment, reusable capability, and next destination.
6. **Appendix, when useful** — parameter glossary, common pitfalls, or references that would interrupt the learning arc.

## Anti-patterns

| Problem | Fix |
|---|---|
| Code appears before the purpose is clear | State the goal and workflow before the first substantive block |
| Code block has no preceding explanation | Add brief context explaining why the step is needed |
| Function call exposes a wall of parameters | Keep user-decision parameters; link reference documentation |
| Output is printed but not interpreted | Explain what the reader should see and what it means |
| One monolithic code block carries the workflow | Split it into coherent steps with prose and transitions |
| Text explains implementation internals | Replace them with the result, choice, or consequence for the user |
| Feature tour with no worked example | Pick one realistic task and teach the features it needs |
| Headings are generic | Use action-oriented headings that name the step |
| Ending says only that the task is complete | Recap the capability and point to the next resource |

## Checks before publishing

The rules and scaffold above are the content checklist. Additionally confirm:

- All code runs in sequence from a clean session with the stated prerequisites. Use `scientific-workflows` when environment, execution order, or provenance needs repair; project testing policy sets verification depth.
- Non-evaluated code is used only where it depends on unavailable external state, and says so.
- Example data and inputs are realistic and representative.
- Console noise is suppressed so the interpreted output is what the reader sees.
- Every heading is followed by prose before the next heading or code block, and heading levels are not skipped.
- Parameter and output tables state units.

Report the audience, learning objective, structure, which code was executed, and any skipped check or unverified output. Keep tutorial-craft findings separate from format, vignette-packaging, and interface-reference findings.
