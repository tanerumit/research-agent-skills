# Search

Load when designing or running searches. Where to search is in `sources.md`. Citation keys resolve in `bibliography.md`.

## Order of work

1. **Library first.** Search the owner's Zotero library for what is already collected, using `zotero-research` (its `references/tools.md` gives the helper command). Library hits are seeds and anchors. A bounded library search does not show that the library lacks a paper.
2. **Pilot.** Run candidate queries in OpenAlex, read the first fifty hits, and check that the anchors are retrieved. Harvest missed terms from the titles and abstracts of relevant hits. In narrative and rapid modes, build the core set next (§ Core set).
3. **Translate.** Write the settled query for each planned source in that source's syntax.
4. **Run and save.** Execute, save the retrieved records unchanged, and write the log entry.
5. **Chase citations** from the anchors and the includes.
6. **Gray literature** in the repositories the protocol names.

## Domain vocabulary

This domain names the same thing many ways, and method names are often acronyms. Start from these groups and extend them from the pilot.

| Concept | Variants to OR together |
|---|---|
| Streamflow | streamflow, discharge, runoff, river flow, flow regime, inflow |
| Low flow and drought | drought, low flow, water scarcity, water shortage, deficit, hydrological drought |
| Flood | flood, high flow, peak flow, inundation, flood risk, flood frequency |
| Climate change | climate change, global warming, climate variability, non-stationarity, changing climate |
| Climate scenarios | projection, scenario, CMIP, GCM, RCM, downscaling, bias correction, SSP, RCP |
| Hydrological modelling | hydrological model, rainfall-runoff, catchment model, land surface model, water balance model |
| Water system | reservoir, water supply, water resources system, river basin, irrigation, hydropower |
| Adaptation | adaptation, adaptive management, resilience, climate risk management, adaptation pathway |
| Deep uncertainty | deep uncertainty, decision making under uncertainty, robust decision making, robustness, exploratory modelling |
| Bottom-up assessment | bottom-up, decision scaling, scenario-neutral, stress test, vulnerability analysis, climate response function |
| Named methods | RDM, DAPP, dynamic adaptive policy pathways, MORDM, info-gap, scenario discovery, real options |
| Environmental flow | environmental flow, e-flow, ecological flow, flow alteration, hydrologic alteration |

- Include British and American spellings (modelling, modeling) and both hyphenated and open forms.
- Search an acronym together with its expansion. Alone, `RDM` and `DAPP` return other fields.
- Adaptation studies label themselves inconsistently, and many do not use the word adaptation at all [@berrang-ford-2015](bibliography.md#^berrang-ford-2015). Add the action being studied, such as reservoir reoperation or managed retreat, as its own concept.

## Build the query

1. Take two to four concepts from the question frame.
2. `OR` the variants within a concept; `AND` the concepts. Avoid `NOT`: it silently drops relevant records.
3. Truncate stems (`hydrolog*`) and quote phrases (`"decision scaling"`). In OpenAlex, `title_and_abstract.search` already stems words, even inside quotes, and rejects a wildcard. Use `title_and_abstract.search.exact` for truncation or a fixed method name.
4. Pilot and refine, then fix the query. A sample of hits can show relevance; only the anchors can show a miss.
5. Before running the fixed query, check it once against the PRESS dimensions: translation of the question, Boolean logic, spelling, field tags, limits [@mcgowan-2016](bibliography.md#^mcgowan-2016).

## Source syntax

| Source | Form | Example |
|---|---|---|
| Scopus | `TITLE-ABS-KEY( … )` | `TITLE-ABS-KEY(("decision scaling" OR "stress test*") AND ("water resources" OR reservoir))` |
| Web of Science | `TS=( … )` | `TS=(("decision scaling" OR "stress test*") AND ("water resources" OR reservoir))` |
| OpenAlex | `filter=title_and_abstract.search:` with Boolean terms | `title_and_abstract.search:("decision scaling" OR "stress test") AND (reservoir OR "water resources")` |
| Google Scholar | Phrases, `OR`, `intitle:`, `-term` | `"bottom-up" "climate risk" water -finance` |

A string does not run unchanged across sources. Save the exact string used in each.

## Commands

Resolve the infrastructure root from `BRAIN_INFRA_ROOT` and run helpers through its Pixi environment, as `zotero-research` `references/tools.md` shows.

**Pilot queries and quick candidate lookup** use the `scholar-search` helper. It searches the same title and abstract field as the full retrieval below and prints the filter to reuse there. With `--exact` it uses the `.exact` field. It returns at most 100 records and saves no raw records, so it does not replace the full retrieval:

```text
pixi run python skills/scholar-search/scripts/search_openalex.py "<query>" --year 2010- --limit 50
```

**Full retrieval** calls the OpenAlex API directly and pages with a cursor. Save every page:

```text
https://api.openalex.org/works?filter=title_and_abstract.search:<query>,from_publication_date:2010-01-01,type:article|review&per-page=200&cursor=*
```

- Query titles and abstracts with `title_and_abstract.search`. The plain `search=` parameter also matches full text and returns many records that only mention a term.
- Send the key as an `Authorization: Bearer` header, not as a URL parameter, so it cannot end up in a logged URL.

- Repeat with `cursor=<meta.next_cursor>` until it returns null. `meta.count` is the reported total.
- Paging past the first page needs a free API key. The `mailto` parameter no longer grants anything. Calls without a key share a small daily budget per network address. The owner creates the key; never request one on their behalf or send their email address to the service.
- Read the key from the `OPENALEX_API_KEY` environment variable, and keep it out of the search log and saved records. When the process does not have it, read the persistent user value (`[Environment]::GetEnvironmentVariable('OPENALEX_API_KEY','User')` in PowerShell): a terminal started before the variable was set does not inherit it.
- Each response reports its cost in `meta.cost_usd`; a free key has a daily budget, so check the reported total before paging a large result set.

**Scopus and Web of Science** run through the owner's institutional access. Hand the owner the exact string per source, and ask for the export (RIS or CSV, with abstracts) and the reported hit count. Save the export in `records/` and log it like any other search.

**Metadata verification** uses `citation-management` (`extract_metadata.py`, `validate_refs.py`).

## Log every search

Write one entry per executed search in `search-log.md`, at the time it runs [@rethlefsen-2021](bibliography.md#^rethlefsen-2021):

```markdown
### OpenAlex — 2026-11-17
- Query: title_and_abstract.search:("decision scaling" OR "stress test") AND (reservoir OR "water resources")
- Filters: from_publication_date:2010-01-01, type:article|review; sort: default
- Reported: 412   Retrieved: 412   Saved: records/openalex-2026-11-17-q1.jsonl
- Limits: none
```

Record truncation, failed pages, and access limits under Limits. A reported total is not proof that every record was retrieved.

## Citation chasing

Chase in both directions from a deliberate set of anchors: the papers that founded the method or question, and the current state of the art. In this domain a method is often easier to find through the paper that introduced it than through keywords [@wohlin-2014](bibliography.md#^wohlin-2014).

```text
https://api.openalex.org/works/doi:<doi>?select=id,referenced_works        backward
https://api.openalex.org/works?filter=cites:<openalex-id>&per-page=200&cursor=*   forward
https://api.semanticscholar.org/graph/v1/paper/DOI:<doi>/citations?fields=title,year,externalIds
```

- Save each citing set in `records/` and log it as a search, with the anchor and the round number.
- Every surfaced record passes the same criteria as a database hit.
- Stop by the rule in the protocol. Saturation of chasing does not complete an unsearched source.
- Citation counts find influential papers and rank a core set. They are not a measure of quality, and outside a declared core set they are not an inclusion criterion. Do not compare raw counts across fields or publication years [@hicks-2015](bibliography.md#^hicks-2015).

## Gray literature

Applied adaptation and water-management evidence sits largely in agency and development-bank reports. Search the repositories named in the protocol with their own search, and log each query.

- Scoped web queries help: `site:<repository domain> filetype:pdf <concept terms>`.
- Use Google Scholar as a supplement, reading the first 200 to 300 results, which is where its gray literature concentrates [@haddaway-2015-gs](bibliography.md#^haddaway-2015-gs). It has no reproducible export and is unsuitable as a principal source [@gusenbauer-2020](bibliography.md#^gusenbauer-2020).
- Reference lists of IPCC chapters and flagship reports are productive chasing seeds.

## Core set

Narrative and rapid reviews are selective by design. Build a core set in four tiers and read in that order. For a manuscript background, default to 20 to 40 sources; record the size in the protocol.

Query titles and abstracts, as above. Ranking a full-text match by citations surfaces famous papers that only mention the term.

```text
BASE = https://api.openalex.org/works?filter=title_and_abstract.search:<query>

Foundations         BASE&sort=cited_by_count:desc
Acknowledged core   BASE&group_by=referenced_works
State of the art    BASE,from_publication_date:<five years back>&sort=fwci:desc
Builds on an anchor filter=cites:<anchor-id>,from_publication_date:<three years back>&sort=fwci:desc
Reviews             BASE,type:review&sort=publication_date:desc
```

| Tier | Share | Take |
|---|---|---|
| Foundations | About a quarter | The most cited relevant works, plus the works most cited by the candidate set. The second list catches foundational papers whose wording the query misses |
| State of the art | About half | Relevant work from the last five years, ranked by field-weighted citation impact (`fwci`), which corrects for young papers having few raw citations |
| Reviews | Two to four | The most recent relevant reviews, for framing and anchors; cite the primary source for a specific claim |
| Counter-check | At least three sources | Relevant sources an impact ranking hides: regional or non-English studies, gray literature, and findings that contradict the highly cited ones. Search for them deliberately |

- **Relevance first.** Screen titles and abstracts against the question, then take by rank among the relevant records. A highly ranked paper that is off the question stays out.
- **Newest work.** Impact scores are unstable in the first year or two after publication. For those papers rely on relevance, the venue (`sources.md`), and whether the paper builds on an anchor.
- **Impact selects and orders; it never weighs.** A core-set source is still read in full and appraised as the mode requires, and the strength of a claim comes from its evidence record.
- **Keep the trace.** Note beside each source the tier and signal that brought it in, and the date the counts were read.
- **Scoping and systematic modes** do not use tiers for inclusion. Use them to pick chasing anchors and to order reading only.
- **Declare it.** The methods sentence states that highly cited and recent work was prioritized.

## Reading order in scoping and systematic modes

When the screening pool exceeds the budget, order reading by relevance to the question, then by the core-set tiers, keeping coverage of regions and evidence types and findings that contradict the emerging picture. Reading order is not eligibility: report how records were prioritized and which remain unscreened.

## Currency

Before delivering a synthesis, compare the last search date with the pace of the field. Rerun the searches when the gap could change a conclusion, screen the new records under the same criteria, and log the new cutoff. Otherwise report the cutoff and that no update was run.
