# Protocol

Load at intake. Read the request and any existing protocol first, and ask only for a missing choice that would change the result. Record decisions in the review's `protocol.md`; do not start a second one. Citation keys resolve in `bibliography.md`.

## Settle with the owner

Resolve these before searching. Skip any the request already answers.

| Decision | Why it matters |
|---|---|
| What the review feeds: manuscript background, review paper, proposal, method choice | Sets the mode and the reporting a venue expects |
| The question in one sentence | Everything downstream is judged against it |
| System and geography: basin type, region, sector, scale | The usual source of off-topic volume |
| Time window, and any watershed year that sets its start | A new method or dataset generation often gives a natural start |
| Evidence types: modelling, observational, case study, reviews, frameworks | Decides whether gray literature and preprints are in |
| Languages | Adaptation and regional water literature is often not in English |
| Two or three adjacent topics that are out of scope | Exclusions sharpen a search more than inclusions |
| Anchor papers, authors, groups, and Zotero collections already known | Seeds for the pilot, recall check, and citation chasing |
| Database access: Scopus, Web of Science | Changes the source plan and its stated limits |
| Effort budget and deadline | Decides whether the chosen mode is feasible |
| Output: annotated bibliography, comparison table, evidence map, narrative synthesis | Sets the extraction fields |

Check for an existing review of the question before designing a new one. A recent review can supply anchors and a start date, and may reduce the task to an update.

When the review feeds a review paper, settle its contribution before the search design, because the contribution decides the extraction fields and the synthesis form [@snyder-2024](bibliography.md#^snyder-2024):

- Name the contribution as one of: evidence on an effect or performance question, a map of the state of knowledge, a theory or framework built from the literature, or a research agenda. A research agenda alone rarely carries a paper; pair it with one of the others.
- State what the review adds to the existing reviews: a different question, evidence type, or synthesis, or a field that has moved since. An update that only extends the date range is not a contribution. When nothing can be named, put that to the owner before searching.

When proposing the mode, name the reporting standard it implies and say in one plain sentence what that standard will require of the paper. Do not assume the owner knows the acronyms; `synthesis-and-reporting.md` § Standards at a glance has the wording.

Proceed without further confirmation once the request or an agreed protocol settles these. Honor a protocol-approval gate when the owner sets one.

## Frame the question

| Question type | Frame | Example |
|---|---|---|
| Effect of an action or exposure | PICO / PECO: population, intervention or exposure, comparator, outcome | Does managed aquifer recharge raise dry-season baseflow relative to no recharge in semi-arid basins? |
| Performance of a method | Method, task, benchmark, metric, conditions | How do bottom-up stress tests compare with scenario-led assessments in identifying system failures? |
| Extent and nature of a field | PCC: population, concept, context | Which decision-making-under-uncertainty methods have been applied to reservoir operations, and where? |
| Experience, practice, or uptake | SPIDER: sample, phenomenon, design, evaluation, research type | How do basin planners perceive adaptive pathways in practice? |
| Background for a manuscript | Two to four core concepts and their synonyms | Non-stationarity in design-flood estimation |

Method-performance questions are common in this domain and fit PICO poorly; use the second row.

## Write the criteria

State each criterion so that two readers would make the same call on a borderline record.

- Date range, language, publication type.
- System and geography; spatial and temporal scale where it defines relevance.
- Evidence type: for modelling studies, whether uncalibrated or purely synthetic experiments count.
- Outcome or metric that must be reported for the record to be useful.
- Gray literature: which kinds are eligible (agency reports, theses, working papers).

Name the known anchor papers in the protocol. They are the recall check at the pilot and at the end. Use only papers verified to exist; never invent a test set.

## Calibrate effort

Run a bounded pilot in OpenAlex before committing to a mode. Record the hit count, the share of relevant records in the first fifty, and the overlap with the anchors. Use them to forecast the screening load. A forecast is not a cap on retrieval or screening.

When the load exceeds the budget, put the choice to the owner: narrow the question, state a restriction and its consequence for coverage, or extend the effort. Record an agreed cap as a coverage restriction, and report what it left unreached.

## Stopping rules

Write three separate rules, because finishing one does not finish the others:

- **Source plan:** the listed sources, each run or reported as outstanding.
- **Screening:** every retrieved record screened, or the unscreened set reported.
- **Citation chasing:** a round definition and a yield rule, such as two consecutive rounds with no new includes.

## Amendments

Distinguish pilot refinement, which happens before the criteria are fixed, from a change made afterwards. For a later change, log the date, the reason, the records affected, and the re-screening or re-extraction it required.

## Single reviewer

Reviews here are run by one agent with one accountable human. State that as a limitation wherever a reporting standard expects two independent reviewers. Do not describe a repeated pass as dual review, and do not claim compliance with a requirement that was not met [@haddaway-2020](bibliography.md#^haddaway-2020).
