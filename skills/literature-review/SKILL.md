---
name: literature-review
description: Use when planning or conducting a literature review, evidence synthesis, scoping review, rapid review, or systematic review end-to-end. Trigger when scoping a review question, choosing a review type, building reproducible database searches, screening records, snowballing citations, appraising gray literature, or reporting PRISMA/ROSES flow accounting. Choices tilt to environmental, water-resources, and climate-adaptation research. Not for BibTeX or reference-metadata repair, archiving sources into a repository, exploratory-only field mapping, or drafting the review prose.
theme: research
version: v0.6.0
---

# Literature Review

## Scope

End-to-end operating workflow for an LLM agent conducting a literature review
or evidence synthesis: intake scoping with the user, review-type selection,
protocol, reproducible search design and execution, staged screening,
citation chasing (snowballing), full-text retrieval, appraisal, thematic
synthesis, and verified reporting. Covers peer-reviewed literature (journals, proceedings), book
chapters, and gray literature (development banks, research institutes, agencies,
NGOs). Guidance is general; examples, databases, and appraisal standards tilt
to environmental, water-resources, and climate-adaptation research. The
consuming agent owns the deliverable; this skill supplies the workflow and
methods.

## Non-Goals

- Reference-metadata and BibTeX mechanics — DOI→citation conversion,
  bibliography repair, reference-manager library operations. Use dedicated
  citation tooling.
- Fetching sources into a local archive, or promoting them through a
  repository's source-management pipeline — hand to the host environment's
  fetch/archive workflow.
- Exploratory-only landscape mapping with no protocol or flow accounting — a
  legitimate task, but not this workflow; hand it to the host's exploratory
  literature-mapping capability (e.g. an academic-researcher agent).
- Drafting the review prose — hand to writing tooling.
- Image-generated figures. Build flow diagrams with real diagram tooling
  (Mermaid or equivalent); an image-generated PRISMA diagram invents its own
  counts.

## Operating Rules

- **Retrieve, then claim.** Parametric model knowledge is a hypothesis
  generator — candidate keywords, seed papers, known debates — never a citation
  source. Every cited claim traces to a retrieved record; verify claimed
  author/title/year/venue against the source record (Crossref/OpenAlex or the
  repository page). A DOI that resolves does not confirm the metadata. Never
  cite from memory; mark unresolved claims `[citation needed]`.
- **Match rigor to the review type.** Narrative, scoping, rapid, systematic,
  and systematic-map reviews demand different search exhaustiveness, screening,
  and appraisal. Choose the type first. Matrix: `references/review-types.md`.
- **Ask before searching.** Run the intake questions and restate the scoped
  question, review type, criteria, and stopping rules back to the user for
  confirmation before executing. `references/intake-questions.md`.
- **Protocol before search.** Freeze the question, inclusion/exclusion
  criteria, source plan, stopping rules, and a gold set of 3–10 known-relevant
  papers before screening; log any mid-course deviation explicitly. Do not tune
  criteria to what the search returns. Skeleton:
  `assets/review-protocol-template.md`.
- **Log every search at execution time.** Per query: source, date, exact
  string, result count — the PRISMA-S fields. Reproducibility cannot be
  reconstructed afterwards. A search that cannot be pasted back in verbatim is
  not reproducible.
- **Use field-appropriate, complementary sources — and search gray literature
  where it lives.** Machine-first APIs (OpenAlex, Semantic Scholar, Crossref)
  plus subscription indexes when available, plus repository-native
  gray-literature search. Catalog: `references/resources.md`; query craft:
  `references/search-strategy.md`.
- **Separate recall from judgment, and stop by rule.** Fan out searches broadly
  and cheaply; spend judgment on the deduplicated pool. End discovery on a
  declared rule — saturation (default: 2 consecutive rounds with no new
  includes) or a stated effort cap — and report which fired.
- **Chase citations from anchors; let metrics triage, never filter.** Treat
  forward and backward chasing from deliberate anchor papers (seminal plus
  state-of-the-art) as a first-class discovery move. Bibliometric signals
  order reading and recommendations; they never exclude relevant evidence or
  stand in for quality appraisal. Mechanics and triage rubric:
  `references/search-strategy.md`.
- **Screen in stages, and be honest about machine review.** Title → abstract →
  full text, exclusion reasons recorded at full text; uncertainty advances a
  record, never excludes it. Re-screen a 10–20% sample in a fresh pass and
  report the disagreement rate. State "single machine reviewer" as a
  limitation. `references/execution-and-screening.md`.
- **Appraise with domain-appropriate tools.** CEE methods for environmental
  primary studies, AACODS for gray literature, a stated-assumptions rubric for
  modeling studies, GRADE/CEE for certainty. Selection guide:
  `references/appraisal-and-reporting.md`.
- **Extract claims as evidence records; gate promotion by strength.** Record
  each reusable claim as a per-claim evidence record during extraction, and
  admit claims into the synthesis only through the claim promotion gate.
  Record schema and gate conditions: `references/appraisal-and-reporting.md`.
- **Synthesize thematically, and match synthesis to evidence.** Organize by
  theme, mechanism, or sub-question — never study-by-study. Meta-analysis only
  for commensurable studies; otherwise structured narrative synthesis, saying
  so. Report heterogeneity and gaps; distinguish what sources claim from what
  the synthesis infers.

## Workflow

1. **Intake** — run the Socratic scoping questions; confirm the restated scope
   with the user before proceeding (`references/intake-questions.md`).
2. **Choose the review type and frame the question** — PICO/PECO, PCC, SPIDER,
   or concept decomposition (`references/review-types.md`).
3. **Fix the protocol** — criteria, source plan, stopping rules, gold set,
   appraisal and synthesis plans (`assets/review-protocol-template.md`).
4. **Design the searches** — concepts → synonyms → Boolean per source; pilot
   (≤2 rounds), check gold-set recall, self-review against PRESS, then freeze
   (`references/search-strategy.md`).
5. **Execute and retrieve** — parallel, API-first, logged at execution time;
   build the record ledger (`references/execution-and-screening.md`,
   `references/resources.md`).
6. **Deduplicate and screen** in stages; run the consistency re-screen; keep
   PRISMA counts current throughout.
7. **Chase citations** backward and forward — from anchor papers (seminal +
   state-of-the-art) as well as includes — until the stopping rule fires; triage
   a large citing set by metric weight (`references/search-strategy.md`).
8. **Acquire full texts** via the open-access resolution chain; flag
   unobtainable items `abstract-only` and treat their claims accordingly.
9. **Appraise and extract** against the fixed template with the matched
   quality tool, recording per-claim evidence records
   (`references/appraisal-and-reporting.md`).
10. **Synthesize** thematically, admitting claims through the promotion gate;
    surface convergence, genuine disagreement and its plausible causes, and
    gaps.
11. **Verify and report** — citation audit against source records, gold-set
    recall check, PRISMA/ROSES flow with real counts (Mermaid), full search-log
    appendix, limitations statement. Hand prose polishing to writing tooling
    and bibliography formatting to citation tooling.

## Verification

- Structural self-check, one condition per line:
  - Intake confirmed with the user; review type stated.
  - Protocol frozen before screening; deviations logged.
  - Per-source search strings, dates, and counts logged at execution time.
  - Gold-set recall 100%, or misses explained.
  - Screening stages, exclusion reasons, and re-screen disagreement rate
    recorded.
  - Appraisal tool matched to each evidence type; synthesis matched to the
    evidence.
  - Every synthesized claim traces to an evidence record; no `abstract-only`
    record backs a durable conclusion.
  - Every citation verified against its source record.
  - Stopping rule reported; limitations stated.
- After a non-trivial change to this skill, hand off to `skill-maintenance`
  for remediation review.

## Output

Deliver the frozen protocol, the thematic synthesis with per-claim evidence
records, the PRISMA/ROSES flow with real counts, the full search-log appendix,
and the limitations statement. Hand prose polishing to writing tooling and
bibliography formatting to citation tooling.

## References

- `references/intake-questions.md` — Socratic scoping questions and the
  confirm-back gate; load at intake.
- `references/review-types.md` — adaptive-rigor matrix across narrative,
  scoping, rapid, systematic, and systematic-map reviews; question framing.
- `references/search-strategy.md` — query craft: concept decomposition,
  per-database syntax, piloting, PRESS self-review, anchor-driven citation
  chasing, metric-weighted triage, search documentation.
- `references/execution-and-screening.md` — retrieval rules of engagement,
  record ledger, deduplication, staged screening, consistency re-screen,
  full-text acquisition, and the failure-modes guard table.
- `references/resources.md` — machine-first database/API catalog, preprint
  servers, gray-literature repositories, and discovery tactics.
- `references/appraisal-and-reporting.md` — reporting standards (PRISMA 2020,
  PRISMA-S, ROSES), appraisal/certainty tools (CEE, CEESAT, AACODS, GRADE),
  and the evidence-record schema with the claim promotion gate.
- `references/bibliography.md` — APA references and portable URLs for the
  methodology standards cited across the reference files.
- `assets/review-protocol-template.md` — protocol, search-log, and extraction
  skeleton to copy into a review.
