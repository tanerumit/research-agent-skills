# User-facing and structural design

Load before presenting a consequential change to settings, commands, outputs, or file layout for a decision, and when a long design needs a reading order. Explicit user and repository formatting comes first.

## What to document

Cover each applicable item once, in the design or a justified authoritative companion. Leave out what does not apply; do not add empty sections.

- **Replacement scope and execution:** what is added, kept, changed, or retired; the affected consumers; the flow from input to result; who produces what; dependencies; rerun behaviour; migration.
- **Public contracts and defaults:** current against proposed commands, interfaces, configuration, output formats, and names.
  - State what each parameter and variable means, with units.
  - Separate default products, opt-in products, and products that are only conditionally available.
  - Distinguish an omitted setting, an explicit default, an invalid value, and missing input data.
  - Say which configuration file owns each setting, and why that boundary suits its consumers.
- **Artifact layout:** an annotated tree or compact inventory of the affected paths.
  - Show only affected branches.
  - Separate repository files from generated products, and proposed paths from implemented ones.
  - For a new family of files, give its readers, sample contents where needed, and why separate files are justified.
- **Decision state:** the rationale, the consequences, the unresolved choices, and what has actually been approved.

A tree shown only in chat does not establish the layout contract. Change paths, names, counts, and defaults together in the same revision.

## The before-and-after decision view

Turn the content above into a comparison the owner can inspect before dependent implementation starts.

- Lead with one ordinary user task, shown with the current and the proposed settings or commands.
- Use the exact proposed names and show their meanings, including variables that a setting selects implicitly.
- Show default and failure behaviour with representative omitted, explicit, and invalid inputs. A configuration fallback is not the same as silently substituting missing data.
- Put configuration examples under the filename that owns them.
- For a layout change, show before-and-after paths with the purpose, the producer, and the consumer of each.
- Present the recommendation, the real alternatives, the tradeoffs, and the decisions still open together. Label current, proposed, agreed, and implemented accurately.

**Format.** For a substantial change across settings, workflows, or file layout, default to one self-contained, shareable HTML comparison unless the user or repository specifies another format. A small change can use a compact inline comparison.

- Link the comparison in the conversation before asking for decisions. A file that was created but never shared is not a completed presentation.
- The authoritative contract stays in the design or task record; the HTML is a view of it, not a second source of requirements.
- Follow the project's placement and preview conventions, and say when browser rendering could not be verified.
- Keep the same view current as choices settle and implementation changes. At completion, reconcile it with actual behaviour and share the link again.
- Never label a proposed file or setting as available because it appears in an example.

Technical checks or a reviewer's agreement do not settle a user preference.

## Reading order for a long design

- Start with the proposal, the intended result, and why it matters; then the consequential choices; then implementation detail.
- Group detail by reader question: behaviour and boundaries, contract and outputs, alternatives and consequences, validation and limits, unresolved decisions.
- Add a diagram when relationships are hard to follow; the prose must still be understandable without it.
- Add linked contents when length makes navigation hard. Number sections only when local convention or stable citations need it.
- Keep schemas, formulas, units, defaults, and thresholds in clearly labelled technical sections. A simpler overview must not weaken the contract or hide a scientific caveat.
- Put inspection commands, Git state, and session chronology in the evidence or revision record, not in the main narrative.
- Ask for a decision only when one is actually outstanding.

## Presentation checks

- Prose uses one source line per paragraph or list item; code, URLs, and identifiers are left intact.
- Comparisons use a compact table, or labelled entries when a table would be unwieldy.
- Contents links and changed anchors resolve.
- Rendering was previewed where available, especially for diagrams and dense layouts. Inspecting the source alone is not a visual check; say which was done.
