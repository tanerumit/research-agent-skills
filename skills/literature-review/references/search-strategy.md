# Search Strategy

How to build a reproducible search for environmental, water-resources, and
climate-adaptation reviews. Execution belongs to a search-execution tool; this
file is the design and documentation reference.

## Source selection

Pick a complementary set, not a single source. A defensible review covers at
least two indexing databases plus gray literature; a systematic review
documents exhaustive coverage. The catalog — machine-first APIs, subscription
and field-specific indexes, preprint servers, and gray-literature
repositories — is in `resources.md`. Stay within the environmental,
geoscience, and water indexes by default; add a specialist index from another
field only when the question genuinely spans it.

## Building the search string

1. **Decompose into concepts.** Identify 2–4 core concepts from the question
   (from the PICO/PECO/PCC frame).
2. **List synonyms and variants per concept.** Include British/American spelling,
   abbreviations, and domain terms (e.g. "streamflow" / "discharge" / "runoff";
   "climate change" / "global warming" / "non-stationarity").
3. **Combine with Boolean logic.** `OR` within a concept (broaden), `AND` between
   concepts (narrow), `NOT` only with care (it silently drops relevant records).
4. **Use truncation and phrases.** `*` for stem truncation (`hydrolog*` →
   hydrology, hydrological); quotation marks for exact phrases (`"decision
   scaling"`).
5. **Pilot, then refine.** Run a pilot search, scan the first ~50 hits for
   precision and recall, check that the gold set (the protocol's 3–10
   known-relevant papers) is retrieved, harvest missed keywords, and adjust.
   Two pilot rounds maximum, then freeze the strategy.
6. **Self-review the frozen strategy** against the PRESS checklist dimensions —
   translation of the question, Boolean logic, spelling, field tags, limits
   [@mcgowan-2016](bibliography.md#^mcgowan-2016).

### Per-database syntax

| Database | Field tags / operators | Example |
|---|---|---|
| Web of Science | `TS=` (topic), `TI=` (title), `AND/OR/NOT`, `*` | `TS=(("climate change") AND (drought*) AND (adaptation OR resilience))` |
| Scopus | `TITLE-ABS-KEY()`, `AND/OR` | `TITLE-ABS-KEY(("water resources") AND ("stress test*"))` |
| Google Scholar | phrases, `OR`, `intitle:`, `-` to exclude | `"bottom-up" "climate risk" water -finance` |

Adjust field tags to each database — a string that works in Web of Science will
not run unchanged in Scopus. Save the exact string used in each.

## Gray literature

**Gray literature** is essential for applied adaptation evidence (agency
reports, theses, working papers). Search agency sites and repositories
directly; document each source and date. Flag non-peer-reviewed status.

## Citation chasing

Chase citations in both directions as a **first-class discovery move**, not a
mop-up after keyword search. Iteration rounds and stopping rules live in
`execution-and-screening.md`.

- **Anchor papers.** Deliberately designate a small set of anchors — the field's
  *seminal* papers plus the *current state-of-the-art* — as chase seeds,
  alongside the protocol gold set. Anchors are where forward chasing pays the
  most: recent work building on a landmark, or on a leading-edge paper, is
  exactly the high-signal material a keyword string misses.
- **Backward** — scan the reference lists of anchors and key includes for
  foundational work missed by keyword search
  [@wohlin-2014](bibliography.md#^wohlin-2014).
- **Forward ("cited by")** — pull the citing set of each anchor and key include,
  screen for relevance, iterate. Run this **machine-first for reproducibility**:
  OpenAlex and Semantic Scholar expose the citing set as structured, queryable
  data (with `cited_by_count`). **Google Scholar supplements** — its "Cited by"
  has broader recall and catches gray literature and non-indexed citations the
  APIs miss — but it has no reproducible query export, so use it to widen
  coverage, never as the sole documented source. Add Web of Science / Scopus
  cited-reference search where access exists.

## Metric-weighted triage

When the deduplicated candidate pool is larger than you can read, bibliometric
signals help **prioritize reading order and rank what to recommend** — as
tie-breakers layered on the review-type protocol, never as an inclusion filter
or a substitute for quality appraisal (`appraisal-and-reporting.md`). Weigh,
roughly in this order:

- **Citation velocity (citations per year since publication)** ahead of raw
  count — raw count structurally favors old papers and buries strong recent
  work. A 2-year-old paper at 40 cites/yr outranks a 20-year-old at 30 cites/yr
  for "what is current."
- **Venue quality** — journal or proceedings standing *in the field*
  (peer-reviewed over preprint over unrefereed report for reliability; a leading
  water/climate venue over a marginal one).
- **Recency** — weighted up for state-of-the-art questions, down when
  foundational grounding is the aim.
- **Secondary tie-breakers** — author track record (h-index), open-access
  availability (readability plus a reproducibility signal), and data/code
  availability for modeling studies.

**Honest caveats — state these wherever metrics inform a recommendation:**

- Citation count tracks attention, not quality, and raw counts are not
  comparable across fields or publication ages without normalization
  [@hicks-2015](bibliography.md#^hicks-2015).
- Coverage is uneven and partly irreproducible: Google Scholar inflates counts
  and has no stable API; OpenAlex and Semantic Scholar under-count non-indexed
  and very recent citations. Report which source each count came from.
- Metrics never *exclude* evidence and never substitute for appraisal — the
  boundary rule is in `appraisal-and-reporting.md` (§ Bibliometrics are not
  critical appraisal).

## Search documentation

Reproducibility requires a complete log. Record per database, using the search
log in `../assets/review-protocol-template.md`:

```markdown
### Database: Web of Science (Core Collection)
- Date searched: 2026-06-30
- Date range: 2000–2026
- Search string:
  TS=(("climate change" OR "global warming")
      AND (drought* OR "water scarcity")
      AND (adaptation OR resilience OR "stress test*"))
- Results: 412
```

Repeat for every source, including gray-literature queries. Total, deduplicate,
then carry the counts into the PRISMA/ROSES flow.
