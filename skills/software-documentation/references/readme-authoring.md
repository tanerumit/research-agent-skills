# README authoring

Use for software READMEs, including non-scientific tools and repository directories. A README helps its reader decide what this is, whether it applies, and what to do next. `technical-writer` usually owns the artifact. This reference owns structure and reader decisions; `writing-revision` supplies sentence-level revision when needed.

## Select the type and reader

Name the primary reader and immediate decision before choosing sections. Use the following starting points, adapting them to the actual repository rather than filling every heading mechanically.

| Type | Reader decision | Useful contents |
|---|---|---|
| Tool or package | Should I adopt it, and how do I start? | Purpose, example, install, docs, license |
| Project root | Where do I start in this repository? | Purpose, entry points, setup, deeper docs |
| Subdirectory | What belongs here, and how does it fit? | Purpose, contents, parent and detail links |
| Configuration area | How do I restore or change this setup? | Ownership, local state, setup, conventions |

A configuration-area README can serve a returning maintainer. Include tracked versus ignored files and fresh-machine steps when that distinction affects recovery. Do not expose credentials or machine-specific private configuration as reusable examples. Subdirectory READMEs should orient briefly and link to the parent rather than repeat it.

## Draft in the order of reader decisions

1. Open with what the project or directory does, who it serves, and why it matters. Replace unsupported superlatives with verifiable facts.
2. Give the smallest useful example or entry point, including what success looks like. For an evaluating reader, a usage preview can precede installation. For a reader following commands, prerequisites must precede execution. Clearly label a preview if it cannot yet run; setup comes first when restoring a configuration area.
3. State essential installation or data-access requirements. Link lengthy environment setup and full workflows to their authoritative guides rather than duplicating them.
4. Link deeper documentation: tutorial, method explanation, configuration/API reference, and troubleshooting as relevant. The README is the entry point, not the whole site.
5. Include status, ownership, contribution, and license information when these affect adoption or the next action. Report facts from the repository; missing contribution guidance does not establish whether contributions are welcome.

For a scientific toolbox, an output figure and one sentence on intended use can help readers assess fit. Link to methods and evaluation evidence; do not force a literature review or derivation into the README. Identify meaningful limits without turning the opening into a long disclaimer.

## Optional elements

- **Badges:** include only signals the reader needs, such as supported release or build status; avoid duplicates and decorative collections. Directory READMEs usually need none.
- **Table of contents:** use when curated navigation adds value beyond the rendered heading outline. Verify anchors after edits; omit a TOC for a short document.
- **Images:** use when the visual output helps evaluate the tool. Supply a caption, alternative text, and text equivalents for essential commands or configuration. For a CLI, a copyable command and output block often serves better than a screenshot.
- **License:** link the actual license at the root. Surface consequential restrictions early when needed for adoption, without inventing legal interpretations. A directory normally inherits the repository license; mention a distinct license when one exists.
- **Contribution:** summarize the actual policy and link contributor guidance. Internal development process, refactor plans, and session updates belong in maintainer records.
- **Layout:** include a small directory or entry-point map only when it explains where the reader should go; avoid an exhaustive tree that merely repeats file names.

## Verify the result

Walk the reader's path from orientation to the next useful action. Check that:

- The lede identifies purpose and audience before a feature inventory or install command.
- Commands, supported versions, paths, and links match the current software; examples have explicit prerequisites and interpretable results.
- Important setup, usage, or limitations are not scattered across unlinked documents.
- The page avoids unsupported marketing, broken examples, stale TOCs, image-only instructions, and unnecessary duplication of deeper documentation.
- Content serves the named reader. Keep change history in its existing changelog or Git history, design rationale in design records, and work-in-progress in task records.

Use proportionate existing checks for changed commands and examples. Inspect side effects before executing examples; reuse applicable evidence and report anything unrun. Inspect rendered presentation when changed layout, images, or Markdown make it consequential. Do not require a new test suite or expensive scientific run for an orientation-only edit.

Return the revised README and material verification limits. Explain non-obvious structure choices only when useful; a routine edit needs no separate type matrix or audit report.

## Sources and provenance

The four-type choices above are authoring guidance, not a mandatory external standard.

- GitHub Docs. (2024). *About READMEs*.
  <https://docs.github.com/en/repositories/managing-your-repositories-settings-and-features/customizing-your-repository/about-readmes>
- Schneeman, R. (2013, revised). *Art of README*.
  <https://github.com/hackergrrl/art-of-readme>
- Littauer, R., & contributors. (2024). *Standard Readme specification (v2.0.0)*.
  <https://github.com/RichardLitt/standard-readme>
