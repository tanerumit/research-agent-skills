# Section ordering

Load when picking the section order for a new README, when revising the order of an existing one, or when operating rules 4–6 of `SKILL.md` are in question. The default order is Standard README's [@standard-readme-2024](bibliography.md#^standard-readme-2024); the operative principle is Schneeman's cognitive funnelling [@schneeman-2013](bibliography.md#^schneeman-2013); the two cross-source disagreements (Install vs Usage; License placement) are resolved by README type.

## The canonical order

Standard README v2.0.0 prescribes for a tool / library README [@standard-readme-2024](bibliography.md#^standard-readme-2024):

1. Title
2. Banner (optional)
3. Badges (optional)
4. Short description (required)
5. Long description (optional)
6. Table of contents (required when file > ~100 lines)
7. Security (optional)
8. Background (optional)
9. Install (required)
10. Usage (required)
11. Extra sections (optional)
12. API (optional)
13. Maintainers (optional)
14. Thanks (optional)
15. Contributing (required)
16. License (required, "must be last section")

Make-a-README operationalises the same shape in a slightly less formal form [@makeareadme-2018](bibliography.md#^makeareadme-2018). Write the Docs offers the closest vendor-neutral consensus on roughly the same structure [@write-the-docs-2024](bibliography.md#^write-the-docs-2024).

## The principle underneath the order

Schneeman's *cognitive funnelling*: present the broadest, fastest-to-evaluate information first (name, one-liner, audience cue), then progressively narrow as the reader commits more reading time (usage → API → install → license) [@schneeman-2013](bibliography.md#^schneeman-2013). Treude et al.'s task-orientation evidence supports the principle at the navigation layer — readers search by task and benefit from documentation organised around what they want to do [@treude-2015](bibliography.md#^treude-2015).

The rule that follows: order by reader decision points, not by completeness. A correct section list in the wrong order buries the decision the reader is trying to make.

## Disagreement 1 — Install before Usage, or after?

Standard README and Make-a-README put Install before Usage ([@standard-readme-2024](bibliography.md#^standard-readme-2024); [@makeareadme-2018](bibliography.md#^makeareadme-2018)). Schneeman puts Install *after* Usage, on the grounds that the reader decides whether to install based on seeing usage first [@schneeman-2013](bibliography.md#^schneeman-2013).

**Default by README type:**

- **Tool / package README** (FastAPI exemplar [@fastapi-readme-2025](bibliography.md#^fastapi-readme-2025)): Usage before Install. The reader is choosing between candidate libraries; they evaluate fit by reading the usage snippet, then install. Follows Schneeman.
- **Project-root README:** Usage before Install when the repo's entry points are commands the reader runs without installing anything; Install before Usage when the repo is installed before any command works.
- **Subdirectory README:** rarely both apply; if the directory is not installed independently, Usage stands alone.
- **Config-area README:** Install (or its analogue — the tracked-vs-gitignored table plus fresh-machine steps) before Usage. The reader has already committed to the repo and is setting up a fresh machine; the Install analogue is the dominant content [@standard-readme-2024](bibliography.md#^standard-readme-2024).

Apply the rule explicitly. Do not silently inherit either source's default.

## Disagreement 2 — License at the bottom, or higher?

Standard README is categorical: License "must be last section" [@standard-readme-2024](bibliography.md#^standard-readme-2024). Schneeman dissents: "most modules put this at the very bottom, but this might actually be better to have higher up; you're likely to exclude a module VERY quickly if it has a license incompatible with your work" [@schneeman-2013](bibliography.md#^schneeman-2013).

**Default by license permissiveness:**

- **Permissive licences (MIT, Apache 2.0, BSD-2-Clause, BSD-3-Clause):** bottom of the README. Follows Standard README.
- **Non-permissive or unusual licences (AGPL, GPL where the reader's context cares, custom, restrictive commercial):** top of the README, or in the title block via an SPDX identifier (`# myproject (AGPL-3.0)`). Follows Schneeman.
- **Subdirectory, config-area READMEs:** omit a Licence section; the directory inherits the repo's licence.

The principle: place the licence where the reader who would be excluded by it sees it before they invest reading time.

## Per-type ordering

### Tool / package README

1. Title (+ optional SPDX identifier when licence is non-permissive)
2. Badges (only those passing the include rule from `readme-type-matrix.md`)
3. Short description with audience cue in the first paragraph
4. (Optional) Background — only when the project's existence is non-obvious
5. Usage / quickstart with a minimal working example
6. Install
7. (Optional) Configuration
8. Link to deeper docs (often a doc-site URL)
9. (Optional) API summary (link out preferred over inlining)
10. Contributing (link to `CONTRIBUTING.md` if it exists)
11. License (bottom)

### Project-root README

1. Title
2. Short description naming what the repo is for
3. (Optional) Audience cue when the repo is non-obvious
4. Entry points / commands or workflows
5. (Optional) Directory map / repo layout
6. Links to deeper docs (the dominant section; the README's job is to point outward without duplicating)
7. (Optional) Quick install / setup
8. (Optional) Contributing
9. License

### Subdirectory README

1. Title
2. One-sentence description of what the directory contains
3. Directory map (what is in here)
4. How its contents relate to the project root
5. Links to deeper docs for any non-trivial element

### Config-area README

1. Title
2. One-sentence description of the config area's purpose
3. Tracked-vs-gitignored table
4. Fresh-machine setup steps
5. (Optional) Per-tool configuration notes
6. Conventions and maintenance discipline for the area

## When to deviate

The orderings above are defaults calibrated to typical readers. The further the actual reader is from the typical reader (e.g. a tool README whose primary audience is contributors not consumers; a project-root README that is also the doc landing page), the more the order should respond to the actual reader.

The principle is constant — cognitive funnelling for first-encounter readers, decision-point ordering for returning readers — but the section list and order are not. Record any deliberate deviation and its reason in the patch summary; auditability beats orthodoxy.
