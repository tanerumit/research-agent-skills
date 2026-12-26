# Evidence and appraisal

Load when extracting from included sources or appraising them. `claim-evaluation` owns the reasoning about bias, validity, and inference for a single study; this reference owns what a review records and which appraisal applies. Citation keys resolve in `bibliography.md`.

## Extraction fields

Fix the fields before extracting, from what the synthesis will compare. For studies in this domain these usually decide comparability:

| Field | Record |
|---|---|
| System | Basin or region, area, climate regime, regulated or natural |
| Period | Observation or simulation period; baseline period for any change signal |
| Method class | Observational analysis, process-based model, conceptual model, statistical or machine-learning model, decision analysis, qualitative |
| Model and forcing | Model name and structure; forcing product; calibration and evaluation periods |
| Scenarios | Climate-model ensemble and generation (CMIP phase), emission or socioeconomic scenario, downscaling and bias correction; or the perturbation ranges of a stress test |
| Decision context | The decision, the options, the performance metrics, the robustness measure |
| Outcome | Variable, metric, units, and aggregation |
| Result | Value with units, direction, uncertainty, and the page, table, or figure it came from |

Leave a field empty when the source does not report it; a missing baseline period is itself a finding about the study.

## Evidence records

Record each reusable claim as one evidence record in `evidence.md`, next to its extraction row:

```text
Evidence ID:   <stable ID; survives a change of cite key>
Source:        <cite key, study_id, version, page/table/figure>
Source type:   journal article | preprint | report | thesis | dataset | other
Read as:       full text | part: <sections, pages, tables read> | abstract | metadata
Claim:         <the claim, in the source's scope>
Claim type:    descriptive | associational | predictive | causal | mechanistic | proposed
Basis:         <design, data, model, metric behind it>
Reported or inferred: <source's own result, or the reviewer's inference>
Applies to:    <system, conditions, scale, period>
Depends on:    <shared basin, forcing, ensemble, model, or study; unknown if unresolved>
Limitation:    <the caveat that must travel with the claim>
Confidence:    <assessment and its main drivers>
Contradicts:   <evidence ID or claim it cuts against, if any>
```

Source type, how it was read, claim type, and confidence are four separate facts: a preprint read in full is both. Check a consequential number against its source location, including units, baseline, and any transformation.

## The claim gate

A claim enters the synthesis, and any later document, only when:

- it points to at least one evidence record; a synthesis statement with no record is reported as a gap;
- the record's `Read as` is `full text`, or `part` with the claim, its method and its limitations inside the parts read. A statement about what a paper omits needs the full text; abstract-only and metadata-only records support coverage counts and leads, never conclusions;
- its claim type, scope, and limitation are carried forward unchanged. A proposed explanation stays a hypothesis. One basin's result stays that basin's result.

Several sources do not by themselves justify stronger wording. Check quality, dependence, consistency, and applicability first.

## Appraise by evidence type

Appraise in systematic mode, and in other modes only where the protocol asks. Record the appraisal per source, in words; do not force a score.

| Evidence | Appraise on |
|---|---|
| Hydrological or systems modelling study | Fitness of the structure for the question; calibration with an independent evaluation period; forcing and scenario provenance; which uncertainty sources were explored; baseline definition; code and data availability |
| Climate-impact projection | Ensemble size and selection; downscaling and bias-correction method; whether the hydrological model was tested under conditions unlike its calibration period |
| Stress test or robustness analysis | Justification of perturbation ranges; whether the response was checked for plausibility; sensitivity of the conclusion to the robustness metric |
| Observational or statistical study | Record length and quality; treatment of non-stationarity and confounding drivers such as land use and regulation; how significance was tested |
| Case study or implementation report | Whether outcomes were measured or asserted; who evaluated; transferability beyond the case |
| Gray literature | AACODS: authority, accuracy, coverage, objectivity, date, significance [@tyndall-2010](bibliography.md#^tyndall-2010) |
| Qualitative or participatory study | Sampling of participants, analytic method, reflexivity; use `claim-evaluation`'s appraisal reference |
| An included review | Whether its search, criteria, and appraisal were reported |

For the modelling rows, `hydrologic-modeling` gives the criteria for structure, calibration, and transfer to changed conditions; `claim-evaluation`'s water-and-climate reference covers trend, attribution, projection, and robustness claims. For a systematic review in environmental management, the Collaboration for Environmental Evidence guidance is the methodological authority [@cee-guidelines](bibliography.md#^cee-guidelines).

Citation counts, journal standing, and author reputation are not appraisal.

## State confidence

State confidence in a synthesized finding in the terms the field already reads.

- **Default: evidence and agreement.** Describe the evidence as limited, medium, or robust, from its amount, quality, and independence, and the agreement as low, medium, or high. Derive high, medium, or low confidence from the pair, as the IPCC assessments do [@mastrandrea-2011](bibliography.md#^mastrandrea-2011). `claim-evaluation`'s confidence reference owns the scale and its wording. Give the reasons, not only the label.
- **Effect questions with comparable quantitative studies:** grade certainty with GRADE or the CEE approach [@guyatt-2008](bibliography.md#^guyatt-2008).
- **Scoping and narrative modes:** a confidence label is optional; say what the evidence base consists of and where it is thin.

Count dependent studies once when judging the amount of evidence. Ten impact studies driven by the same climate-model ensemble are closer to one line of evidence than to ten.
