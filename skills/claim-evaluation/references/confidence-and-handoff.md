# Confidence and handoff

Load when stating confidence, weighing several studies, or passing a finding to another role. Citation keys resolve in `bibliography.md`.

## The confidence scale

Use one scale across appraisal, reviews, and the wiki. Judge two things, then combine them, as the IPCC assessments do [@mastrandrea-2011](bibliography.md#^mastrandrea-2011):

| Dimension | Levels | Judged from |
|---|---|---|
| Evidence | limited, medium, robust | Amount, quality, directness, and independence of the lines of evidence |
| Agreement | low, medium, high | Consistency across independent lines, or disagreement that is explained |

| Confidence | Typical basis | Wording that fits |
|---|---|---|
| High | Robust evidence with high agreement | "is", "shows", "established within the stated scope" |
| Medium | Robust evidence with mixed agreement, or medium evidence that agrees | "is well supported", "likely", "the evidence indicates" |
| Low | Limited evidence, or evidence that conflicts without explanation | "suggests", "may", "tentatively" |

Two statuses sit outside the scale: **speculative**, a plausible idea with no discriminating evidence, and **unsupported**, where the offered evidence does not bear the inference. Call them that; do not grade them low.

- Give the reasons with the label: which evidence, which agreement, which limit.
- Assess each load-bearing conclusion within its stated conditions. If one label is required for a whole document, the weakest central claim sets it. Never average, and never let well-supported side facts cover a weak central inference.
- A label is neither a probability nor a promise that the finding is current. Reassess when the intended use, the source's status, or the evidence changes.
- Source type, citation count, repeated use, and the absence of reported disagreement are inputs, not grounds for high confidence. Personal experience supports the conditions in which it was gained.

For an effect question with comparable quantitative studies, GRADE may fit; for a synthesized qualitative finding, GRADE-CERQual [@cerqual-confidence](bibliography.md#^cerqual-confidence). Use a formal framework only when it fits the evidence and the review asks for one.

## Weighing several lines of evidence

No study design outranks the others in general. Judge each line by its fitness for this claim, its quality within its design, its directness to the target, its precision, and its independence.

Convergence is strong evidence when the lines have different weaknesses. Check first that apparent agreement does not come from shared data, shared models, shared assumptions, one research group, or what gets published. Where a table helps:

| Evidence line | Relevance | Validity | Precision | Independence | Direction | Main limitation |
|---|---|---|---|---|---|---|

## When findings conflict

1. Confirm the studies estimate comparable quantities.
2. Compare systems, settings, periods, and measurement.
3. Compare design quality and bias pathways.
4. Ask whether the difference is expected on theoretical grounds.
5. Keep unexplained inconsistency apart from evidence of no effect.
6. Do not prefer one study without stating the criterion.

## Transfer to the target

State the assumptions needed to apply the evidence to the case at hand: system state, scale and boundary conditions, geography and climate, institutions, time horizon, and how the outcome is defined. Do not fold indirectness into a confidence label; name it.

## Confidence in a claim is not confidence in a decision

A decision also depends on consequences, reversibility, costs, values, and the value of more information. Weak evidence does not imply no action; it means the uncertainty has to be carried into the choice.

## Handing a finding on

When a finding moves to another researcher, writer, or reviewer, these travel with it:

- **Source and access:** the source, its version, and the page, table, or figure; whether it was read in full, as an abstract, or as metadata.
- **Status:** any known correction, retraction, or supersession, with the date it was checked. Unchecked status is unknown.
- **Result and inference:** what the source reports, the claim type (descriptive, associational, predictive, causal, mechanistic, proposed), and what the reviewer infers beyond it.
- **Scope and dependence:** the system and conditions it applies to, and the data, models, or studies it shares with other evidence.
- **Confidence and limits:** the label, its reasons, the counterevidence, and what would change it.

A paragraph or a short table is enough for a bounded brief. A formal review uses `literature-review`'s evidence records, which carry the same fields; keep their IDs downstream. Evidence IDs, Zotero item IDs, and citation keys identify different things: link them, never substitute one for another. A recipient may shorten the presentation but keeps the limits that decide what the finding supports.
