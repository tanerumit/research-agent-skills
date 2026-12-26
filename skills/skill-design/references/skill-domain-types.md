---
title: Skill domain types & source profiles
updated: 2026-12-16
---

# Skill domain types & source profiles

> [!abstract] TL;DR
> How to classify a skill's **domain type** (tool / method / framework / dataset, or meta) and what evidence each type needs. Consult when classifying a domain skill, choosing evidence sources, or proposing an authorized wiki destination. Classification does not start research or require wiki backing.

## Context

The wiki taxonomy (`.lint-config` in the wiki folder) has three topic folders: `!meta`, `tools` and `water-climate`. They say where an article lives, not what kind of subject it is; an article's `kind:` field records that. This doc gives the rubric for the domain type and couples it to a source strategy for ordinary artifact authoring.

Classification is a **signal, not a contract**: the author re-checks the candidate type against existing siblings and may reclassify. The rubric biases the first guess; it does not bind it.

## Meta vs domain

The first cut. **Meta** skills are brain agent-system machinery and authoring/communication craft that operates the brain itself — they back `11-wiki/!meta/` (e.g. `console-formatting`, `scientific-writing`). **Domain** skills are real-world subject-matter knowledge — they back an article in `11-wiki/tools/` when the subject is one named piece of software, and in `11-wiki/water-climate/` otherwise.

This split is almost always obvious from the topic, so the intake **auto-classifies** it and only asks when genuinely ambiguous (e.g. a skill about a research workflow itself). It carries a second consequence beyond folder placement: it gates the Zotero archive (see *Source profiles* below).

## Domain-type decision rubric

| Type | Test question | Signals | Examples |
|---|---|---|---|
| **Tool** | Is the skill about operating *one named piece of software*? | install / configure / run; a package, CLI, model implementation, library | `ggplot2`, `wflow`, `hydromt`, `excalidraw` |
| **Method** | Is it a *technique / procedure portable across tools*? | apply / compute / interpret; an algorithm or analytical approach | `change-point-detection`, `robustness-metrics`, `time-series-modeling` |
| **Framework** | Is it a *higher-level process that sequences methods toward a decision*? | scope / structure / apply; a staged methodology | `climate-stress-testing`, decision scaling / CRIDA |
| **Dataset** | Is the skill about a *specific named body of data*? | fetch / clean / join; a data product | CMIP6, ERA5 |

**Tie-breaker (the method/tool blur).** When a technique is tightly bound to one implementation (e.g. `abcd-model`), classify by *what the skill teaches*: the technique → **method**; operating the specific software → **tool**.

## Source profiles by type

Each type implies an *essential* source profile — the must-have evidence base and whether a scholarly search is warranted. Reuse sufficient existing evidence; the suggested source mix does not require a new search or a formal brief.

| Type | Must-have (primary) | Then (secondary) | Scholarly search? | Pre-seeded `research_split` |
|---|---|---|---|---|
| **Tool** | user manual / official docs, API reference, technical specs | worked examples, application notes | rarely — only if the underlying method needs grounding | `technical-only` |
| **Method** | originating & methodological papers, textbook treatment, assumptions/limits literature | reference implementations, benchmark studies | **yes — core** | `scholarly+technical` (or `scholarly-only`) |
| **Framework** | foundational papers / official guidance defining it, canonical case studies | practitioner guides, gray-literature guidance | **yes — core**, often + gray-lit | `scholarly+technical` |
| **Dataset** | data paper / dataset documentation, technical spec, provenance & versioning | access / API docs, known-issues & caveats | sometimes — the data paper *is* scholarly | `technical-only` (+ the data paper) |

## Zotero archive-first coverage rule

The owner's Zotero library is a **scholarly** archive of their research domains (water resources, climate risk, adaptation). Seeding a research run from it (`archive_first`) pays off only when the library plausibly holds relevant sources. The rule:

> **`archive_first` fires iff the scholarly lane fires AND the skill's subject falls within the owner's research-domain coverage.**

Consequences:

- A **technical-only** run (e.g. a tool skill like `excalidraw`) has nothing to seed from a scholarly library → `archive_first` **off**, even though the skill is domain-classified.
- A **meta** skill → **off** (no scholarly lane; out of library scope).
- A **domain method / framework** in the owner's research areas, with a scholarly lane → **on** (e.g. `time-series-modeling`).
- Coverage is a heuristic the driver approximates from subject-vs-research-domains; a subject outside those areas (general-purpose craft/tooling) → **off** even when domain. Adjust this recommendation when actual library coverage suggests otherwise.

This refines the older "domain ⇒ archive_first" heuristic: the predicate is *library coverage*, not the meta/domain label alone.

## Maintaining this file

- **Adding or renaming a topic folder** is a taxonomy change — that is a decision-record decision first (and an edit of the wiki's `.lint-config`), then reflect it here.
- **Adjusting a source profile or the coverage rule** is a convention refinement — edit this authoritative reference and bump `updated:`; do not maintain duplicate rubrics.
- The workflow *behavior* that consumes this (research-lane dispatch, `archive_first` wiring) is contract in the workflow spec — change it there, not here.
