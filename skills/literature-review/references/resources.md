# Resource Catalog

Sources for search execution: machine-first bibliographic APIs, subscription
indexes, preprint servers, and gray-literature repositories. Query craft:
`search-strategy.md`; rules of engagement: `execution-and-screening.md`.

## Bibliographic databases and APIs (machine-first)

| Resource | Access | Role in workflow |
|---|---|---|
| **OpenAlex** (api.openalex.org) | Free API, no key (polite pool via `mailto`) | Primary workhorse: keyword search, metadata, citations both directions, OA locations, dedup backbone |
| **Semantic Scholar** (api.semanticscholar.org) | Free API (key raises limits) | Complement to OpenAlex; strong citation graph, TLDRs, recommendations from seed papers |
| **Crossref** (api.crossref.org) | Free API | Metadata-verification ground truth for DOIs; funder/license metadata |
| **Scopus** | Subscription (API needs institutional token) | Broad engineering/environmental coverage; use when access exists, else state its absence as a limitation |
| **Web of Science** | Subscription | Curated coverage, cited-reference search; same access caveat |
| **AGU / AMS journal platforms** | Publisher | Field-specific depth: hydrology, water resources, atmospheric science |
| **GeoRef** | Subscription | Specialist geosciences/hydrogeology index; same access caveat |
| **Google Scholar** | Free, **no API** | Recall spot-checks, gray-literature discovery, "Cited by" snowballing; never the sole documented source (irreproducible) |
| **Lens.org** | Free tier | Scholarly + patent crossover; alternative aggregate view |
| **BASE** (base-search.net) | Free API | Repository-focused: theses, institutional deposits |
| **CORE** (core.ac.uk) | Free API | Open-access full-text aggregator |
| **Unpaywall** (unpaywall.org) | Free API | Legal open-access full-text resolution by DOI |
| **OATD / DART-Europe / ProQuest** | Free / subscription | Theses and dissertations |

## Preprint servers

EarthArXiv, ESS Open Archive (AGU), arXiv (`physics.ao-ph`, `eess`), SSRN
(economics/policy angles), Research Square. Flag non-peer-reviewed status in
extraction and prose.

## Gray literature — international organizations

| Organization | Repository / entry point |
|---|---|
| World Bank | Open Knowledge Repository (openknowledge.worldbank.org) — API available; also Policy Research Working Papers |
| Asian Development Bank | adb.org/publications |
| Inter-American / African Development Banks | publications.iadb.org; afdb.org documents |
| IWMI / CGIAR | CGSpace (cgspace.cgiar.org); IWMI Research Reports |
| WWF | wwf.panda.org publications (advocacy — weight Objectivity in AACODS) |
| OECD | OECD iLibrary (subscription; many free PDFs) |
| UN system | UNEP, FAO (AGRIS index), UNESCO-IHP/WWAP (World Water Development Reports), UNDRR (PreventionWeb) |
| IPCC | ipcc.ch — reports; chapter reference lists are premium snowball seeds |
| Global Water Partnership | gwp.org/en/learn/KNOWLEDGE_RESOURCES |
| World Resources Institute | wri.org/research (incl. Aqueduct documentation) |
| ODI, IIED | odi.org/publications; iied.org/publications (policy/adaptation) |
| Green Climate Fund / GEF | project documents and evaluations — applied adaptation evidence |
| National agencies, basin authorities, research institutes (e.g. Deltares) | direct site search + scoped web queries |

## Gray-literature discovery tactics

- Scoped web search: `site:<repository domain>` combined with `filetype:pdf`
  and the concept keywords.
- Repository-native search on the organization sites above; log queries like
  any database search.
- Reference lists of flagship reports (IPCC assessments, World Water
  Development Reports) as snowball seeds.
- OpenGrey is discontinued — do not plan on it.

## Host-environment tooling

Prefer the host environment's existing capabilities over improvising: a
search-execution tool for API queries, citation
tooling for metadata verification and BibTeX, a reference-manager integration
(e.g. Zotero) when the user's library is a seed, and the environment's
fetch/convert tools for PDF and HTML retrieval. Name what was used in the
search log.
