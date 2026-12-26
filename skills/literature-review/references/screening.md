# Screening

Load when handling retrieved records: building the ledger, deduplicating, screening, fetching full texts, and counting the flow. Citation keys resolve in `bibliography.md`.

## Ledger

Keep one row per record in `ledger.csv`. It is both the screening corpus and the source of the flow counts. Narrative mode may keep a plain list of the sources used instead.

```text
record_id,doi,title,authors,year,venue,source_query,retrieved_on,dup_of,study_id,
title_abstract,full_text,exclusion_reason,access,notes
```

| Column | Content |
|---|---|
| `record_id` | Stable ID assigned on import |
| `source_query` | The search-log entry or chasing round that surfaced the record |
| `dup_of` | The `record_id` this one duplicates, if any |
| `study_id` | Shared by reports of one study: a preprint and its article, a report and its paper |
| `title_abstract` | `include`, `exclude`, or `unsure` |
| `full_text` | `include`, `exclude`, or `not retrieved` |
| `exclusion_reason` | One category from the protocol's list, required at full text |
| `access` | `full text`, `part`, `abstract`, or `metadata`: what was actually read. For `part`, name the sections read in `notes` |

Take title, authors, year, and venue from the API or export record, never from memory.

## Deduplicate

1. Match on DOI.
2. Then on normalized title, year, and first author: case-folded, punctuation stripped.
3. Give a preprint and its published version, or a report and the paper drawn from it, one `study_id`. Extract from the most complete version and note material differences.
4. Record the counts before and after.

Duplicates are repeated records of one report. Dependence is different and stays visible: studies that share a basin, a forcing dataset, a climate-model ensemble, or a hydrological model are not duplicates, but they are not independent evidence either. Note the shared element in `notes`; the synthesis needs it.

## Screen in stages

1. **Title and abstract.** Apply the written criteria. Mark `unsure` when the abstract cannot settle it; `unsure` goes to full text and never to exclusion.
2. **Full text.** Apply the criteria to the retrieved text and record one exclusion reason per rejected record [@page-2021](bibliography.md#^page-2021).

In systematic mode, rescreen a random sample of the title-and-abstract decisions without sight of the first verdicts. Report the sample size, the disagreements, and how they were resolved. This measures consistency, not accuracy.

Screen records surfaced by citation chasing the same way, and record the round in `source_query`.

## Fetch full texts

Resolve in this order:

1. The Zotero library, through `zotero-research`.
2. An open-access copy by DOI, with the fetch helper and command that `source-fetching` documents in its `references/tool-selection.md`; write the copies to `<review-folder>/fulltext`.

3. A preprint or repository version; note that it is not the version of record.
4. For gray literature, the issuing organization's own repository.
5. Otherwise list the paper for the owner to obtain through institutional access.

Fetching for a review is not archiving. Send a source to Brain through `source-fetching` and `source-promotion` only when the approved plan says so.

A paper that cannot be obtained stays `not retrieved`. That is a retrieval gap, not an exclusion and not a quality judgment. Its abstract may inform coverage accounting and nothing more.

## Count the flow

Compute every number from the ledger; never estimate one.

```text
Records identified, by source
Duplicates removed
Records screened on title and abstract        excluded
Reports sought for full text                  not retrieved
Reports assessed at full text                 excluded, by reason
Reports included                              studies included
```

Count reports and studies separately when several reports describe one study. Draw the diagram with Mermaid from these counts.

## Failure guards

| Failure | Guard |
|---|---|
| A citation from memory, or the right paper with the wrong year or venue | Verify each identity against the Crossref or OpenAlex record |
| A broad-looking search that misses the core of the field | Anchor recall check at the pilot and at the end |
| Criteria drifting during screening | Fixed criteria; amendments logged |
| An abstract-level claim written as a finding | `access` column; the evidence gate |
| Highly cited work crowding out regional, recent, or gray evidence | Reading order by question and coverage |
| One model ensemble counted as many independent studies | Dependence noted at deduplication |
