# Execution, Screening, and Retrieval

Operational detail for workflow stages 5–8: running the frozen search
strategy, building the record ledger, deduplicating, screening, snowballing,
and acquiring full texts. Query design lives in `search-strategy.md`; the
source catalog in `resources.md`.

## Retrieval rules of engagement

- **Fan out in parallel** across sources; log each query (source, date, exact
  string, result count) at execution time — the PRISMA-S fields
  [@rethlefsen-2021](bibliography.md#^rethlefsen-2021).
- **Prefer APIs over scraping**: OpenAlex, Semantic Scholar, Crossref first —
  structured metadata, reproducible queries. Google Scholar has no API; use it
  for recall spot-checks and snowballing, never as the sole documented source.
- **Search gray literature where it lives**: repository-native search
  (World Bank OKR, ADB, CGSpace, …) plus scoped web queries
  (`site:` + `filetype:pdf`). Log these the same way.
- **Respect rate limits**; batch requests; use polite-pool headers (e.g.
  OpenAlex `mailto`) where supported.

## Record ledger

Capture per record, into a structured table (CSV/JSON) — this is the screening
corpus and the PRISMA count ledger:

| Field | Note |
|---|---|
| title, authors, year, venue | as returned by the API/repository record |
| DOI / URL | DOI when it exists; canonical repository URL otherwise |
| abstract | for screening |
| source-of-discovery | which query or snowball round surfaced it |
| retrieval date | |
| screening status + reason | updated per stage below |

## Deduplication

1. Match on DOI first.
2. Then on normalized title + year + first author (case-folded,
   punctuation-stripped).
3. Preprint/published pairs: keep the published version; note the pair.
4. Log counts before and after — the PRISMA flow needs them.

## Staged screening

1. **Title screen** — liberal: exclude only clear misses; record a one-line
   reason category.
2. **Abstract screen** — apply the written criteria strictly; **uncertainty
   advances a record to full text, it never excludes**.
3. **Full-text screen** — retrieve the full text (below), apply criteria,
   record the specific exclusion reason per rejected record (required at this
   stage by PRISMA 2020 [@page-2021](bibliography.md#^page-2021)).

### Consistency re-screen (machine analogue of dual screening)

Re-screen a random 10–20% sample in a fresh pass — fresh context, criteria
only, no memory of the first verdicts — and report the disagreement rate. Flag
disagreements for the user. State in the limitations: "single machine
reviewer, N% double-screened, X% disagreement."

## Snowballing (citation chasing)

Chase citations from anchor and key included papers in both directions
[@wohlin-2014](bibliography.md#^wohlin-2014), screening every surfaced
candidate through the stages above. Anchor selection, backward/forward
mechanics, and metric-weighted triage of a large citing set:
`search-strategy.md`.

- Iterate rounds until the declared stopping rule fires (default saturation:
  2 consecutive rounds with no new includes). Log each round's yield.
- Citation counts are a discovery aid, not an inclusion criterion — do not
  drop recent or gray items for being lightly cited.

## Full-text acquisition

Resolution order:

1. OpenAlex / Unpaywall open-access location (`best_oa_location`).
2. Publisher page (if accessible); preprint version (EarthArXiv, ESS Open
   Archive, arXiv, SSRN) — note version differences from the published record.
3. Repository copy (CORE, BASE, institutional repositories).
4. Gray literature: the issuing organization's repository is the canonical
   copy.
5. **Unobtainable** → keep in the ledger flagged `abstract-only`; either
   screen on abstract with that limitation declared, or exclude as "full text
   unavailable" (a PRISMA-recognized reason). Never summarize a paper whose
   full text was not read — abstract-level claims are labeled as such.

Archive retrieved files per the host environment's source-management workflow;
cleaning (PDF→markdown, HTML extraction) happens with the environment's
conversion tooling.

## Failure modes and guards

| Failure | Guard |
|---|---|
| Fabricated or memory-sourced citations | Retrieve-then-claim; final citation audit against source records |
| Metadata drift (right paper, wrong year/venue) | Verify against the Crossref/OpenAlex record |
| Search looks broad but misses the field's core | Gold-set recall check at pilot and at closeout |
| Criteria drift during screening | Frozen protocol; deviations logged explicitly |
| Abstract-level claims dressed as full-text findings | `abstract-only` flag; labeled claims |
| Over-weighting highly-cited or old work | Citation count ≠ inclusion criterion; recency terms in synonym blocks |
| Gray literature as an afterthought | Source plan names repositories in the protocol; AACODS appraisal |
| Irreproducible search | Execution-time logging; PRISMA-S appendix |
| Confident synthesis over thin evidence | Certainty grading; explicit gaps section; heterogeneity reported |
