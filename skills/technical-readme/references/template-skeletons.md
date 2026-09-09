# Template skeletons

Load when drafting a fresh README and a per-type scaffold speeds the first pass. These are **starting points**, not finished templates — every skeleton needs specialisation for the project's actual reader, the actual sections it owes, and the include / omit calls from `readme-type-matrix.md`. Workshop convention: use the skeleton to avoid re-deriving the section list, then delete or merge sections that do not earn their place.

## Tool / package README

Default reader: a developer evaluating whether to install or adopt the package. Order follows Schneeman's funnel — usage before install ([@schneeman-2013](bibliography.md#^schneeman-2013); [@fastapi-readme-2025](bibliography.md#^fastapi-readme-2025)).

```markdown
# <project-name>

<!-- Optional: SPDX identifier in title if licence is non-permissive (e.g. AGPL-3.0). -->

<!-- Optional badges. Each must pass the include rule in readme-type-matrix.md. -->
[![build](badge-url)](link) [![pypi](badge-url)](link)

<one-paragraph description: what the package does, who it is for, what makes it
different. Replace adjectives with verifiable facts.>

## Usage

<minimal working example — runnable as written. Show the typical use, not the
exhaustive surface.>

```language
<code example>
```

## Install

```bash
<install command>
```

<one paragraph of requirements / supported versions if needed.>

## Documentation

<link to the deeper doc site. If there is no separate doc site, this section is
where API summary, configuration, and FAQ go — but keep each to a paragraph plus
a link out.>

## Contributing

<one paragraph; if a CONTRIBUTING.md exists, link to it and stop.>

## License

<licence name and SPDX identifier; link to LICENSE file.>
```

## Project-root README

Default reader: someone arriving at the repo root for the first time, locating entry points and outward links. The README points outward rather than duplicating ([@homebrew-readme-2025](bibliography.md#^homebrew-readme-2025); [@github-readmes-2024](bibliography.md#^github-readmes-2024)).

```markdown
# <repo-name>

<one-paragraph description of what the repo is for. Name the audience if it is
non-obvious (research-internal, single-author meta-repo).>

## Entry points

<the commands or workflows a reader runs to do useful work with this repo. The
Homebrew "What Packages Are Available?" command surface is the model
[@homebrew-readme-2025].>

```bash
<example command>
```

## Layout

<optional: directory map. Include when the repo's layout is not self-evident.>

```
repo/
├── <dir>/   # <one-line purpose>
└── <dir>/
```

## Documentation

<link out to deeper docs without duplicating them. The Homebrew "More
Documentation" pattern.>

- [<deeper doc 1>](link)
- [<deeper doc 2>](link)

## Contributing

<optional; one paragraph or a link to CONTRIBUTING.md.>

## License

<licence name and SPDX identifier; link to LICENSE file.>
```

## Subdirectory README

Default reader: someone who arrived from elsewhere in the repo or from search; needs orientation and pointers to deeper detail. Short — these should rarely exceed ~50 lines.

```markdown
# <directory-name>

<one-sentence description of what the directory contains.>

## Contents

<directory map or short list. What is in here?>

```
<dirname>/
├── <subdir>/   # <one-line purpose>
└── <file>      # <one-line purpose>
```

## Related

- Parent: [<repo root>](../README.md)
- Deeper docs: [<link>](link)
```

## Config-area README

Default reader: a returning author setting up a fresh machine or auditing the area's state. The dominant content is the tracked-vs-gitignored table and the fresh-machine steps, not install or usage [@schneeman-2013](bibliography.md#^schneeman-2013). Workshop convention for both the table and the fresh-machine section placement.

```markdown
# <config-area-name>

<one-sentence description of what this config area governs (e.g. "Obsidian vault
configuration: plugins, themes, and snippets that build the brain's working
surface").>

## Tracked vs gitignored

| Path | Tracked | Note |
|---|---|---|
| `<path>` | yes | <why tracked> |
| `<path>` | no  | <why gitignored: local state, machine-specific, large, derived> |

<!-- Workshop convention: the table tells a returning author whether their
machine state matches the repo's state before they make changes. -->

## Fresh-machine setup

<step-by-step setup for a new machine. Numbered, each step a single action.>

1. <step>
2. <step>
3. <step>

## Conventions

<how this area is maintained. What gets added here vs. elsewhere. How upgrades
or drift get reconciled.>
```

## How to use a skeleton

1. Pick the skeleton matching the README type from `readme-type-matrix.md`.
2. Fill in the placeholders with the specific project's content.
3. Walk the include / omit decisions from `readme-type-matrix.md` for each optional section in the skeleton; delete the sections that do not earn their place.
4. Re-order if the project's reader does not match the type's default reader; record the deviation per `section-order.md`'s closing rule.
5. Walk `audit-checklist.md` before declaring the draft ready.

Treat these skeletons as the starting line, not the finish line. A README that ships unchanged from the skeleton has failed the audience-cue rule almost by definition.
