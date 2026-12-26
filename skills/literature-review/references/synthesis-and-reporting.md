# Synthesis and reporting

Load when a synthesis or its reporting is commissioned. The reviewer makes the scientific choices; an R or Python specialist may implement an agreed analysis. Citation keys resolve in `bibliography.md`.

## Decide what can be compared

Group the evidence by question, outcome, and context before looking at what the groups say.

- Keep observed effects, simulated responses, predictive skill, and decision outcomes apart. They answer different questions even under one metric name.
- Harmonize before comparing change signals: baseline period, future horizon, units, and scenario. Where harmonization is not defensible, keep the groups separate and say why.
- Mark dependent studies from the ledger and the evidence records, and treat them as one line of evidence within a group.

## Synthesis forms used in this domain

| Form | Use when | Product |
|---|---|---|
| Structured narrative with a comparison table | Studies differ in metric, scale, or design, which is the usual case | Table of result direction, magnitude, uncertainty, context, method, limitation; prose by theme |
| Method taxonomy | The question is which approaches exist and how they differ | Classification with defining features, typical applications, and stated limits |
| Evidence and gap map | Scoping: where the field has and has not worked | Matrix such as region by method by outcome, with counts and example sources |
| Concept matrix | Background section: who argues what | Sources by concept, marking support, contradiction, and silence |
| Meta-analysis | Several independent studies report the same effect with uncertainty | Pooled estimate with heterogeneity |

Most reviews in hydrology and water management cannot pool effects, because metrics, baselines, and model chains differ. Choose the form the evidence supports, and state the choice.

Counts of publications by year, venue, or author describe the sample, not the evidence. Report them as context. They are findings only when the question is about the field's activity itself [@snyder-2024](bibliography.md#^snyder-2024).

## Structured narrative

- State how studies are grouped, and how appraisal and relevance weigh on the interpretation.
- Within each group, explain convergence, conflict, and the likely causes of conflict: region, scale, method, scenario, baseline.
- Do not count significant results as votes. Do not read an unreported result as no effect. Separate absence of evidence from evidence of little or no effect.
- Keep the source's result distinct from the reviewer's inference across sources.
- Name the gaps: questions, regions, or methods the included evidence does not cover.

## Quantitative pooling

Pool only when the effect measure, direction, units, and uncertainty are defined for every study in the group. Specify the model and its assumptions, handle dependent estimates explicitly, and keep source values beside derived ones. Do not invent a sampling variance. Report study counts, estimates with uncertainty, and heterogeneity, and plan sensitivity analyses around influential studies and harmonization choices [@cochrane-meta-analysis](bibliography.md#^cochrane-meta-analysis). For quantitative findings that cannot be pooled, see [@cochrane-other-synthesis](bibliography.md#^cochrane-other-synthesis).

When implementation is handed off, give the evidence table with IDs, the analysis specification, the dependence structure, and the checks to return. Require the code, software versions, derived data, and diagnostics. Verify signs, units, and study counts, and one discriminating calculation by an independent route, before adopting a result.

## Deliver findings

Return each conclusion with its scope, its confidence statement and the reasons for it, the evidence IDs behind it, and its limitations. Pass settled findings and their wording bounds to `scientific-writing`. Leave an unresolved synthesis choice with the reviewer; prose editing must not settle it.

A research agenda is a finding like any other: each item cites the gap, conflict, or limitation in the evidence records that motivates it. Leave out directions that rest only on the reviewer's interest [@snyder-2024](bibliography.md#^snyder-2024).

## Report by mode

| Mode | Methods text | Flow | Standard |
|---|---|---|---|
| Narrative | Sources searched, period, main terms, how sources were selected and prioritized, limits | None | None; transparency about the method is still expected [@haddaway-2020](bibliography.md#^haddaway-2020) |
| Rapid | As narrative, plus each shortcut taken and its consequence | Counts in text | PRISMA 2020 items that apply |
| Scoping | Full search and selection description | Diagram | PRISMA-ScR [@tricco-2018](bibliography.md#^tricco-2018) |
| Systematic | Full description; search strings in a supplement | Diagram | PRISMA 2020 [@page-2021](bibliography.md#^page-2021), or ROSES for an environmental-management journal or a systematic map [@haddaway-2018](bibliography.md#^haddaway-2018) |

Hydrology and water-resources journals generally expect PRISMA 2020. Check the target venue's instructions before fixing the standard.

### Standards at a glance

The names cover three different things. Use this table to explain a choice to the owner.

| Kind | Name | What it is | Use when |
|---|---|---|---|
| Reporting standard | PRISMA 2020 | Checklist and flow diagram of records found, screened, excluded, included | Systematic review, for almost any journal |
| | PRISMA-ScR | The PRISMA variant for scoping reviews; requires no quality appraisal | Scoping or mapping review paper |
| | ROSES | Environmental-science equivalent of PRISMA; also covers systematic maps | The venue is *Environmental Evidence* or asks for it |
| | PRISMA-S | Checklist for reporting the search itself | Never chosen separately; the search log follows it |
| Appraisal tool | AACODS | Six questions for a gray-literature source | Agency or bank reports carry weight in a conclusion |
| Certainty framework | GRADE | Rates a body of evidence from high to very low; built for health interventions | Pooling comparable effect estimates; rare in this domain |
| | Evidence and agreement | The IPCC wording for the amount of evidence and its consistency | The default for a synthesized finding |

Manuscript background and project method choices need none of the reporting standards: a methods sentence, the search log, and the stated limits are enough.

Always report: the search date and cutoff; sources not accessible; the languages covered; that screening had a single reviewer; any cap and what it left unreached; and amendments to the criteria.

## Disclose AI use

State which stages an AI agent performed (searching, screening, extraction, drafting) and how the owner checked them. The human author remains accountable for the review, and AI use is acceptable where it is reported and shown not to compromise the method [@flemyng-2025](bibliography.md#^flemyng-2025). Check the target journal's AI policy, and draft the disclosure for the owner to approve.
