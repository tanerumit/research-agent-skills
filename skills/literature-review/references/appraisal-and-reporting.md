# Critical Appraisal and Reporting Standards

Which appraisal and reporting standards to use, and why the defaults that ship
with generic literature-review tooling are usually the wrong choice for
environmental, water, and climate work.

## Match the appraisal tool to the evidence

Environmental evidence is dominated by field experiments, modelling studies,
monitoring records, and gray literature. Generic review tooling defaults to
appraisal instruments built for a different evidence base — controlled trials and
standardized observational studies — and those map poorly onto environmental
work. Reach instead for the environmental-evidence standards below, which are
built for exactly this material.

## Reporting standards

- **PRISMA 2020** — the general reporting guideline for systematic reviews: a
  27-item checklist and flow diagram covering identification, screening,
  eligibility, and inclusion [@page-2021](bibliography.md#^page-2021). Use it for
  conventional systematic and rapid reviews, and as the baseline structure when
  no field-specific standard fits.
- **ROSES** (RepOrting standards for Systematic Evidence Syntheses) — the
  field-native standard for environmental systematic reviews *and systematic
  maps*, developed because PRISMA underserves conservation and environmental
  management (overemphasis on meta-analysis, no provision for mapping)
  [@haddaway-2018](bibliography.md#^haddaway-2018). Prefer ROSES for environmental
  reviews and maps; it provides a pro forma, flow diagram, and metadata summary.
- **PRISMA-ScR** — the PRISMA extension for scoping reviews. Use it when the
  review is a scoping review rather than an effect-estimating systematic review
  (see <https://www.prisma-statement.org/>).
- **PRISMA-S** — the PRISMA extension for reporting the *search* itself: per
  source, the date searched, exact string, and result count
  [@rethlefsen-2021](bibliography.md#^rethlefsen-2021). Use its fields as the
  search-log standard for every review type, lighter-weight for narrative work.

## Critical appraisal and reliability

- **CEE methods** — the *Guidelines and Standards for Evidence Synthesis in
  Environmental Management* are the methodological authority for environmental
  systematic reviews and maps, covering protocol, search, screening, appraisal,
  and synthesis [@cee-guidelines](bibliography.md#^cee-guidelines). Treat them as
  the canonical methodological handbook for environmental synthesis.
- **CEESAT** (CEE Synthesis Assessment Tool) — appraises the *reliability of a
  review* itself across reporting and methodological criteria, rated red / amber /
  green / gold. It derives from a published methodology for evaluating and
  improving reliability in conservation and environmental syntheses
  [@woodcock-2014](bibliography.md#^woodcock-2014). Use it to self-assess a review,
  or to appraise reviews included as evidence.
- **Primary-study validity** — for appraising individual included studies,
  assess internal and external validity against the study design (sampling,
  confounding, measurement, applicability) following the CEE guidance rather than
  an appraisal checklist built for another evidence base.
- **Gray literature — AACODS** — appraise agency reports, working papers, and
  NGO publications with the AACODS checklist: Authority, Accuracy, Coverage,
  Objectivity, Date, Significance [@tyndall-2010](bibliography.md#^tyndall-2010).
  Record the assessment per item; weight advocacy-organization outputs
  accordingly on the Objectivity axis.
- **Modeling studies** — no universal risk-of-bias standard exists for the
  simulation and systems-analysis studies that dominate water and climate-risk
  work. Appraise on: stated assumptions, calibration/validation reported,
  uncertainty treatment, data provenance, and reproducibility (code/data
  availability) — and say explicitly that a formal RoB tool does not apply.

## Grading certainty of evidence

- **GRADE** — grades the certainty of a body of evidence (high / moderate / low /
  very low) by considering risk of bias, inconsistency, indirectness, imprecision,
  and publication bias [@guyatt-2008](bibliography.md#^guyatt-2008). Apply it, or
  the certainty approach in the CEE guidelines, when the synthesis supports a
  conclusion strong enough to warrant a certainty statement. Distinguish certainty
  of evidence from strength of any recommendation.

## Evidence records and the claim promotion gate

GRADE rates a *body* of evidence; synthesis also needs per-claim traceability.
During extraction, record each reusable claim from an included source as a
compact **evidence record** alongside its extraction row:

```text
Evidence ID:    <cite-key>-E1, -E2, …
Source:         <cite key>
Source type:    full text | preprint | report | dataset | gray-web | abstract-only
Supports:       <the claim this record backs>
Contradicts:    <claim or finding it cuts against, if any>
Method / data:  <design, dataset, or metric behind the claim>
Limitation:     <the caveat that travels with the claim>
Claim strength: speculative | observed | supported | strong
```

Strength vocabulary: `speculative` — the source proposes or hypothesizes it;
`observed` — shown in one study or setting; `supported` — consistent across
several independent sources; `strong` — convergent evidence across methods
with no credible contradiction in the pool.

Admit claims into the synthesis — and any downstream document — only through
the **claim promotion gate**:

- Every synthesized claim points back to at least one evidence record ID.
  Synthesis that cannot be traced to records is reported as a gap, not written
  as a finding.
- The source type must be strong enough for the claim: `abstract-only` and
  web-placeholder records never support durable conclusions — they may appear
  in coverage accounting and as leads, nothing more. (This is what "treat
  their claims accordingly" in the full-text acquisition step means.)
- Claim strength is preserved downstream: `speculative` and `observed` records
  yield hypotheses, motivations, or open gaps — never conclusions — and later
  documents must not upgrade wording beyond the recorded strength.

## Bibliometrics are not critical appraisal

Citation count, citation velocity, venue tier, and h-index are *triage and
prioritization* signals for discovery and recommendation ordering
(`search-strategy.md`) — not measures of study validity or evidence certainty.
Never substitute a metric for the matched appraisal tool: a highly-cited study
can be methodologically weak, and a landmark-but-old finding can be superseded.
Appraise quality with the tools above; use metrics only to order what you read
and to break ties, and follow responsible-metrics practice — report the source
of any count and avoid comparing raw counts across fields or publication ages
[@hicks-2015](bibliography.md#^hicks-2015).

## Choosing for a given review

| Review | Reporting | Appraisal | Certainty |
|---|---|---|---|
| Environmental systematic review | ROSES (or PRISMA 2020) | CEE primary-study validity; CEESAT for included reviews | GRADE or CEE |
| Systematic map | ROSES (map variant) | Reliability coding, not effect risk-of-bias | Not applicable |
| Scoping review | PRISMA-ScR | Not required | Not applicable |
| Rapid review | PRISMA 2020 with declared shortcuts | Light, caveated | Optional, caveated |
| Narrative review | State method and limits | Optional, qualitative | Not applicable |

Gray-literature items are appraised with AACODS whatever the review type;
modeling studies use the stated-assumptions rubric above.

Full references with portable URLs: `bibliography.md`.
