---
name: literature-review
description: >
  Use when planning or running a literature review for a manuscript, review
  paper, proposal, or method choice in hydrology, water resources, climate
  adaptation, or decision making under uncertainty. Trigger when framing a
  review question, choosing narrative, rapid, scoping, or systematic mode,
  building and logging database searches, screening records, chasing
  citations, extracting evidence, or reporting a PRISMA or ROSES flow. Not
  for BibTeX or metadata repair (`citation-management`), evidence from an
  existing Zotero library (`zotero-research`), archiving sources into Brain
  (`source-fetching`), appraising one claim or study (`claim-evaluation`), or
  drafting the review prose (`scientific-writing`).
theme: research
version: v0.6.0
---

# Literature Review

## Scope

A working procedure for literature reviews in hydrology, water resources, climate adaptation, and decision making under uncertainty: from the question to a synthesis whose every claim traces to a retrieved source. It serves manuscript background sections, standalone review papers, proposals, and method choices inside a project.

Do the commissioned stage only. A request for a protocol or a search strategy stops there; it does not start screening or synthesis.

## Non-Goals

- A quick list of papers on a topic, with no review to document: `scholar-search`.
- BibTeX, metadata repair, and bibliography checks: `citation-management`.
- Reading the owner's library for collected papers, notes, and highlights: `zotero-research`.
- Archiving sources into Brain: `source-fetching` and `source-promotion`, only when the approved plan includes it.
- Appraising a single claim or study: `claim-evaluation`. This skill decides which sources enter a review and how their claims are recorded.
- Open-ended idea mapping with no question or records: `scientific-exploration`.
- The review prose: `scientific-writing`, from the settled findings this skill hands over.

## Choose the mode

Pick one mode before searching; it sets how much of each stage applies.

| | Narrative | Rapid | Scoping | Systematic |
|---|---|---|---|---|
| Use for | Manuscript background, related work, context for a method | A project decision by a deadline: which method, what is known | Mapping a field, its methods, and its gaps for a proposal or review paper | A standalone review answering a defined effect, performance, or practice question |
| Protocol | Question, concepts, and bounds in a few lines | One page; restrictions stated | Full | Full; frozen before screening |
| Search | Zotero, OpenAlex, citation chasing from anchors | OpenAlex, one subscription index if available, targeted gray literature | Scopus, Web of Science, OpenAlex, gray repositories | As scoping, plus citation chasing as a recall check |
| Screening | A core set of 20 to 40 sources, chosen by tier; keep the list | Core set first, then a single pass at title and abstract and full text | Staged, in the ledger | Staged, in the ledger, with a consistency sample and exclusion reasons |
| Appraisal | Note the limits of the sources a claim rests on | Key studies only | Only if the question needs it | Required |
| Report | One methods sentence and the limits | Search log and the shortcuts taken | Flow counts, PRISMA-ScR | Flow counts, PRISMA 2020 or ROSES |

A narrative review is still a documented one: it keeps the search log and the invariants below. Scoping answers a different question from systematic; it is not a cheaper substitute. When the budget cannot support the chosen mode, say so before starting and agree a narrower question or a stated restriction.

## Invariants

These hold in every mode.

1. **Retrieve, then claim.** Model memory proposes keywords, anchor papers, and debates. It is never a citation source. Every cited claim traces to a retrieved record whose author, title, year, and venue were checked against Crossref or OpenAlex; a DOI that resolves does not confirm the metadata. Mark an unresolved claim `[citation needed]`.
2. **Fix the criteria before screening.** Log every later change with its reason and the records it affects. Never adjust eligibility to obtain a preferred result.
3. **Log each search when it runs.** Source, date, exact query, settings, and counts, with the retrieved records saved. The same query returns different records later.
4. **Claim only the process that ran.** A repeated pass by the same agent is a consistency check, not independent dual screening. Report who screened, what was capped, and what was not reached.
5. **Admit claims through the evidence gate.** A synthesized claim points to an evidence record, and material read only as an abstract never supports a durable conclusion.

## Stages

| Stage | Do | Output | Done when | Reference |
|---|---|---|---|---|
| 1. Protocol | Settle the purpose, mode, question, criteria, sources, and stopping rules | `protocol.md` | The owner's open choices are resolved and the criteria are written | `references/protocol.md` |
| 2. Search | Build queries per source, pilot against known anchors, run, save the records | `search-log.md`, `records/` | Every planned source is run or listed as outstanding | `references/search.md`, `references/sources.md` |
| 3. Screen | Deduplicate, screen in stages, chase citations, fetch full texts | `ledger.csv` | Every record has a status, and flow counts reconcile | `references/screening.md` |
| 4. Extract and appraise | Record each reusable claim with its source location and limits | `evidence.md` | Each included source has its records and, where required, an appraisal | `references/evidence-and-appraisal.md` |
| 5. Synthesize | Group, compare, and state what the evidence supports and where it disagrees | `synthesis.md` | Each conclusion cites evidence IDs and carries its scope | `references/synthesis-and-reporting.md` |
| 6. Report | Write the methods statement, flow, limits, and AI-use disclosure; verify citations | Methods text, flow diagram | The checks under Verification pass | `references/synthesis-and-reporting.md` |

Keep these files in one review folder: under the board task when there is one (`dev/tasks/<id>/review/`), otherwise where the project keeps analysis records. Start `protocol.md` from `assets/review-protocol-template.md`.

## Verification

Check the commissioned stage, not an imagined finished review.

- **Protocol or search design:** planned searches are labelled planned; no count is invented.
- **Search and screening:** each logged query has its date, counts, and saved records; the anchors were retrieved or each miss is explained; ledger counts reconcile with the flow.
- **Synthesis:** every conclusion cites evidence records read in full text, or in the named parts that carry the claim, and keeps their scope, baseline, and uncertainty.
- **Before delivery:** every citation identity is verified, and the amendments, caps, unreached sources, search cutoff, reviewer arrangement, and AI use are stated as they happened.

## Output

Deliver the commissioned stage with its records, and state what was and was not completed. Hand prose to `scientific-writing` and the bibliography to `citation-management`. Draw the flow diagram with Mermaid from the ledger counts; never generate it as an image.

## References

The stage table says when to load each reference.

- Settling the question, mode, criteria, effort, or an amendment: `references/protocol.md`
- Building, running, logging or extending a search: `references/search.md`
- Choosing databases, venues, or gray-literature repositories: `references/sources.md`
- Deduplicating, screening, fetching full texts, or counting the flow: `references/screening.md`
- Extracting evidence, appraising a study, or stating confidence: `references/evidence-and-appraisal.md`
- Synthesizing, pooling, or reporting the review: `references/synthesis-and-reporting.md`
- Tracing a source cited in the other references: `references/bibliography.md`
- Starting the protocol file in the review folder: copy `assets/review-protocol-template.md`
