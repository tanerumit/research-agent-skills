# Description craft

Load this before drafting or revising a skill's `description`. `SKILL.md`
carries the invariants; this file carries the calibration and the forensics.

## Lean assertive, not hedged

Skills fail by undertriggering far more often than overtriggering. Keep
triggers concrete and lean slightly assertive rather than hedged — a
description that never fires is worse than one that occasionally over-fires.

## Spend the character budget on distinct cues

The ~600-character budget and the four-to-five-cue target trade off against
each other, so spend the budget on distinct cues:

- Keep each cue separate (`bridge a collection, ingest a collection, sync a
  collection`). Slash-joined phrases (`bridge/ingest/sync a collection`) read
  as a single cue and lose credit.
- Trim the near-miss exclusion list before dropping cues when space is tight.

## Check domain coverage against the domain, not the caller

A skill is usually authored while serving one live workflow, so that workflow's
stages, rule names, and file layout are the nearest material to hand — and the
result can pass every path-locality check while still answering only the
questions one pipeline asks.

- Name what a practitioner would expect the skill to cover, then confirm the
  body covers it, using the backing article or source set as the yardstick
  rather than the calling workflow.
- Draw triggers from domain terms a stranger would type, never from a caller's
  private rule, file, or stage names.
- Declare a genuine single-workflow scope in the `description` and Scope, and
  name the skill accordingly.

Motivation: the 2026-08-04 `climate-projections` review found a domain-named
skill whose triggers were one project's Snakemake rule names and whose
reference documented that project's Snakefile, while downscaling, bias
adjustment, and scenario framing — all already synthesized in its own backing
article — were absent.
