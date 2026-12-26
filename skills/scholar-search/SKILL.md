---
name: scholar-search
description: >
  Use when finding academic papers on any topic, in any discipline: recent, most
  cited or open-access work, or papers limited by year, citation count, journal,
  conference, repository, author, institution, subject area, work type or UN
  Sustainable Development Goal. Trigger on "find papers on", "what has been
  published about", "top-cited articles in". Runs OpenAlex queries and returns a
  linked table, with abstracts or a quick BibTeX or RIS export on request. Not
  for a logged review search with screening (`literature-review`), producing or
  checking a bibliography (`citation-management`), or papers already in the
  Zotero library (`zotero-research`).
theme: research
version: v0.1.0
---

# Scholar Search

## Scope

Answer a request for papers with one or a few OpenAlex queries, run through `scripts/search_openalex.py`. The script builds the query, resolves names to OpenAlex IDs, and prints the filters it used. Do not write OpenAlex URLs by hand or add papers from memory to the results.

## Non-Goals

- Exhaustive or reproducible searches, paging past 100 records, citation chasing, and screening: `literature-review`.
- Bibliography entries for a document, or checks on an existing one: `citation-management`. The export here copies OpenAlex metadata without checking it.
- Papers the owner already collected: `zotero-research`.
- Adding found papers to the Zotero library: `zotero-library`, which imports from their DOIs. A search request does not authorize it.

## Run a search

```text
python scripts/search_openalex.py "<query>" [options]
```

Run it from this skill's directory or give the script's full path. It needs Python 3.9 or later and no packages. `--help` lists every option.

| Request | Options |
|---|---|
| Topic words | `"reservoir operation"`: all words required. Add `OR`, `NOT` (in capitals), parentheses, and double quotes for a phrase |
| Fixed term, such as a method name | `'"decision scaling"' --exact`: words as written, without stemming |
| Word beginning | `'hydrolog*' --exact`: OpenAlex rejects a wildcard without `--exact` |
| Papers whose DOIs you have | `--doi 10.1002/wat2.1747`, or `--doi dois.txt` with one DOI per line, up to 100 |
| Subject area | `--subject "Environmental Science"`, or an ID such as `fields/23`; `--subject-match any` also accepts secondary topics |
| Year | `--year 2024`, `2020-2026`, `2020-`, `">2021"` |
| Citations | `--citations 50` (minimum), `50-200`, `">50"` |
| Journal, conference, repository | `--venue "Water Resources Research"`, or an ISSN or ID |
| Author, institution | `--author`, `--institution`: name, ID, ORCID or ROR |
| Open access, type, SDG | `--oa`, `--type review`, `--sdg 6` |
| Order and number | `--sort relevance`, `cited` or `newest`; `--limit` up to 100 |
| Abstracts, export | `--abstracts`; `--export bibtex` or `ris`, with `--output FILE` for a new file |
| Check the query only | `--dry-run` |

Repeating an option accepts any of its values. Different options must all match. Quote values that contain `>` or `<`, which the shell otherwise treats as redirection.

## Build the query

1. **Separate the topic from the limits.** Put the concept in the query and everything else in options. A venue, author or year typed into the query matches words in abstracts instead.
2. **Start with title and abstract, the default.** `--fulltext` also matches body text and returns far more loosely related work; use it when the default finds too little.
3. **Quote a multi-word concept** and join its synonyms with `OR`.
4. **Add `--exact` for a method name or other fixed term.** Matching is otherwise stemmed, even inside quotes: "decision scaling" also finds the "decision scale" questionnaires of nursing and psychology. Exact matching misses variants, so join the ones that matter with `OR`.
5. **Add `--subject` when a term has meanings in several fields.** Do not add it by default: it keeps only works whose main topic OpenAlex assigned there.
6. **Use `--sdg` only when the request is about a goal.** OpenAlex assigns goals with a classifier, so it misses relevant papers.

## When a name does not resolve

The script accepts only an exact name match. Otherwise it exits with status 3 and lists candidates with their IDs.

- **Abbreviation:** rerun with the full name. `WRR` finds only an unrelated "WRR eBooks", and `NeurIPS` finds nothing.
- **One candidate is clearly meant:** rerun with its ID and say which one you chose.
- **Subject:** specialist areas are often several topics. Pick the fitting IDs and repeat `--subject`; all must be from the same level.
- **Author:** one person can have several profiles, and one name can be several people. Compare the affiliations and work counts, and repeat `--author` for profiles of the same person. Ask the user when the candidates do not settle it.

## Judge the results

Read the titles before replying. If many are off topic, tighten the query and rerun; if few match, drop the narrowest limit first. Say what you changed.

- `--sort cited` favours older papers, and `--sort newest` ignores relevance. Use a tight query with either.
- A preprint and its published version can appear as separate rows. With a repository such as arXiv as the venue, the script matches any copy held there, so the venue column can show the journal instead.
- An `OA page` link leads to a landing page because OpenAlex has no direct PDF. A dash means it knows of no open copy.
- Describe a paper's findings only from its abstract or text, so add `--abstracts` when the user wants a summary. After screening a long list, run the chosen papers again with `--doi` and `--abstracts`.
- OpenAlex lacks many abstracts, especially Elsevier's. `--abstracts` then tries Crossref and Semantic Scholar and names the source. Where none has one, say so; never write one.

## Errors

`OPENALEX_API_KEY` is optional; without it, calls share a small daily budget per network. A terminal opened before the key was set does not have it; on Windows, read the persistent user value into the process without printing it. On HTTP 429, report the limit and stop rather than retrying in a loop.

## Output

Give the filters the script printed, the match count, and the table with its columns and links unchanged. Add a sentence on any name you chose from candidates and any limit you loosened. For an export, say that the metadata is unchecked and that OpenAlex lists at most 100 authors per work.
