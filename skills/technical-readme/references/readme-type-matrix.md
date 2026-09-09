# README type matrix

Load when starting a new README or auditing one and the type is unsettled. Maps each of the four README types to its default section set, the conditional sections that earn their place by project context, and the per-element include / omit calls for cosmetic content (TOC, badges, screenshots, license placement, contributing notes, tracked-vs-gitignored table, fresh-machine setup).

## The four README types

A README's contract is set by what its reader is trying to decide. The same lede / install / usage / link-out skeleton plays differently across the four types this skill covers ([@prana-2019](bibliography.md#^prana-2019); [@github-readmes-2024](bibliography.md#^github-readmes-2024); [@schneeman-2013](bibliography.md#^schneeman-2013)).

- **Tool / package README** — top of a code repository whose primary artifact is the package itself. Reader is evaluating whether to install or adopt. Exemplar: FastAPI [@fastapi-readme-2025](bibliography.md#^fastapi-readme-2025).
- **Project-root README** — top of a heterogeneous repository (workflows, scripts, data, docs). Reader is locating entry points and outward links. Exemplar: Homebrew [@homebrew-readme-2025](bibliography.md#^homebrew-readme-2025).
- **Subdirectory README** — top of a non-root folder. Reader arrived from elsewhere in the repo or from search; needs orientation and pointers to deeper detail.
- **Config-area README** — specialisation of the subdirectory case where the directory holds machine or tool configuration that a returning author must re-apply. Reader is a returning author rebuilding state, not a first-encounter consumer.

## Default section sets

The What / How floor is universal — every README answers what the thing is and how to get started ([@prana-2019](bibliography.md#^prana-2019); [@github-readmes-2024](bibliography.md#^github-readmes-2024)). Beyond the floor, the dominant sections shift by type. *D* marks default; *C* marks conditional (include when the project's context calls for it); *—* marks omit by default.

| Section | Tool / package | Project-root | Subdirectory | Config-area |
|---|---|---|---|---|
| Title + one-liner | D | D | D | D |
| Audience cue | D | D | C | C |
| Badges | C | C | — | — |
| Short description | D | D | D | D |
| Background / why | C | C | — | — |
| Table of contents | C | C | — | — |
| Tracked vs gitignored table | — | — | C | D |
| Fresh-machine setup | C | C | C | D |
| Install | D | C | — | C |
| Usage / quickstart | D | D | C | C |
| Configuration | C | C | C | D |
| API / reference | C (link-out preferred) | — | — | — |
| Entry points / commands | — | D | C | — |
| Directory map | — | C | D | C |
| Links to deeper docs | D | D | D | C |
| Screenshots / GIFs | C (UI-bearing only) | C (UI-bearing only) | — | — |
| Maintainers | C | C | — | — |
| Contributing | C | C | — | — |
| License | D | D | — | — |

Read the table as a starting point for the per-type skeleton in `template-skeletons.md`. The conditional cells are governed by the cosmetic decision rules below.

## Cosmetic element decision rules

### Badges

- **Tool / package, project-root:** include only when the badge answers a question the reader will ask — build status when build health is a buying signal, licence when the SPDX identifier is not elsewhere, package version for an installable ([@schneeman-2013](bibliography.md#^schneeman-2013); [@standard-readme-2024](bibliography.md#^standard-readme-2024); [@makeareadme-2018](bibliography.md#^makeareadme-2018)).
- **Subdirectory, config-area:** omit. The reader has arrived from inside the repo and the project-level badges are one click away on the root README.
- **Always omit:** badge gardens, "made with love" decorative badges, badges that duplicate information present in the title block [@schneeman-2013](bibliography.md#^schneeman-2013). Layout craft for badges (placement, sizing, grouping) routes to `frontend-design`.

### Table of contents

- **Tool / package, project-root:** include a manual TOC when the file exceeds ~100 lines and the author commits to maintaining it [@standard-readme-2024](bibliography.md#^standard-readme-2024). GitHub renders an auto-outline for any heading structure; a manual TOC earns its place only when curated link order beats heading order [@github-readmes-2024](bibliography.md#^github-readmes-2024).
- **Subdirectory, config-area:** omit. These types should not be long enough to need a TOC.

### Screenshots / GIFs

- **Tool / package, project-root, UI-bearing project:** include a single screenshot or short GIF that shows the artifact's primary visual output [@makeareadme-2018](bibliography.md#^makeareadme-2018). Visuals supplement, never substitute for, prose and code blocks [@schneeman-2013](bibliography.md#^schneeman-2013).
- **CLI or library project:** prefer a terminal recording or a code-snippet output block over a static screenshot. Lower maintenance cost, equal information density.
- **Subdirectory, config-area:** omit unless the directory itself produces a visual (e.g. an Obsidian theme directory whose contents are a visual style).

### License

- **All types, when the project publishes a licence:** include. Placement depends on permissiveness — bottom of the README for permissive licences (MIT, Apache, BSD); top or in the title block via SPDX identifier for non-permissive or unusual licences ([@standard-readme-2024](bibliography.md#^standard-readme-2024); [@schneeman-2013](bibliography.md#^schneeman-2013)).
- **Subdirectory, config-area:** the directory inherits the repo's licence; omit a Licence section.

### Contributing

- **Tool / package, project-root, when the project accepts external contribution:** include a short paragraph in the README pointing at `CONTRIBUTING.md` if one exists; otherwise enough text for a contributor to know whether PRs are welcome and on what terms ([@standard-readme-2024](bibliography.md#^standard-readme-2024); [@write-the-docs-2024](bibliography.md#^write-the-docs-2024)).
- **Tool / package, project-root, solo or closed projects:** omit. The default expectation in OSS is that absence of a contributing section means closed; do not paste decorative contributing notes.
- **Subdirectory, config-area:** omit. Repository-wide contribution conventions belong in `CONTRIBUTING.md` or the root README.

### Tracked-vs-gitignored table

- **Config-area:** include when the directory mixes tracked and gitignored content. The table tells a returning author whether their machine state matches the repo's state. Place it before the fresh-machine setup steps. Workshop convention; no external source prescribes this directly.
- **Subdirectory:** include conditionally when the directory mixes both and the distinction is non-obvious from a `git status` glance.
- **Tool / package, project-root:** omit. The distinction is rarely load-bearing at the project root.

### Fresh-machine setup section

- **Config-area:** include near the top, immediately after the lede and the tracked-vs-gitignored table. The dominant reader is a returning author rebuilding state. Workshop convention.
- **Tool / package, project-root:** include as an appendix or a linked sub-doc when the project has non-trivial machine setup beyond `pip install`; otherwise the standard Install section suffices.
- **Subdirectory:** include only when the directory has its own fresh-machine steps distinct from the repo's.

### Audience cue

- **Tool / package:** include in the first paragraph; the FastAPI form ("for building APIs with Python") is the model [@fastapi-readme-2025](bibliography.md#^fastapi-readme-2025).
- **Project-root:** include when the repo serves a non-obvious audience (research-internal, single-author meta-repo). Omit when the project name and one-liner make the audience self-evident.
- **Subdirectory, config-area:** conditional. Include when the reader's likely arrival path (search hit) does not carry repo-level context.

### Links to deeper docs

- **All types, when deeper docs exist:** include. The most common section pair across READMEs is *How + References* — the README explains enough to act, then points outward ([@prana-2019](bibliography.md#^prana-2019); [@github-readmes-2024](bibliography.md#^github-readmes-2024)). A README that becomes the doc site has stopped being a README ([@github-readmes-2024](bibliography.md#^github-readmes-2024); [@schneeman-2013](bibliography.md#^schneeman-2013)).

## When to deviate

The matrix is the default; the seed of every deviation is the reader's decision point. If the typical reader of *this* README does not match the type's default reader (e.g. a tool README whose primary audience is contributors rather than users), shift sections in the direction of the actual reader. Record the deviation and its reason in the patch summary; the rule is auditability, not orthodoxy.
