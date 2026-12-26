# Appraisal

Load when appraising the load-bearing steps of a claim. Use the sections the claim depends on; this is a set of prompts for judgment, not a checklist to complete. Citation keys resolve in `bibliography.md`.

## Claim map

| Layer | Question |
|---|---|
| Observation | What was directly measured or recorded? |
| Derived result | What transformation, model, or comparison produced it? |
| Interpretation | What does the author say it means? |
| Causal claim | What process is said to produce what outcome? |
| Generalization | To which systems, populations, periods, or settings is it extended? |
| Recommendation | What action is proposed, under which values or constraints? |

For each conclusion, list the premises it depends on, make the hidden assumptions explicit, find the missing link or the unsupported extrapolation, and state the narrower conclusion that still holds. A flawed argument does not make its conclusion false; it shows this argument does not support it.

## Does the design fit the question?

Judge a design against the claim it must carry, not against a ranking of methods.

| Claim type | The design must provide |
|---|---|
| Descriptive | Observation that represents the target, with valid measurement |
| Associational | A credible comparison and an account of confounding |
| Causal | An intervention, or identification assumptions that can be defended |
| Predictive | Validation on data not used for fitting, under the conditions of intended use |
| Mechanistic | Observations or interventions that discriminate between competing mechanisms |
| Decision-support | Consequences, uncertainty, alternatives, and the values applied |

- Identify the true unit of replication. Repeated measures, clustered sites, and ensemble members that share a model are not independent units.
- Check that each measure represents the construct it stands for, and name the assumptions that connect a proxy to its target.
- Where randomization or blinding is impossible, look for the explicit strategy that addresses the threat they would have removed.

## Causal claims

A causal claim needs more than sequence and association. Check that the design deals with common causes, with selection into the sample, and with reverse causation, and that the comparison group fits the causal story. Feedback, spillover between units, and confounders that change over time matter in environmental systems; a causal diagram helps when the structure is disputed.

Common alternatives to test: a common cause; reverse causation; selection or attrition; measurement error; a misspecified model; regression to the mean or a background trend; a data-processing choice; chance among many comparisons; a mechanism specific to the studied setting.

## Bias pathways

For each bias that could change the main result, trace the pathway. Do not list biases that have no plausible route to the conclusion.

```text
Source or process:
What it changes:
Expected direction, if knowable:
Evidence that it occurred:
Design or analysis that mitigates it:
Residual uncertainty:
Consequence for the main claim:
```

- **Selection.** Who or what enters the sample; conditioning on availability, survival, or data completeness; sites, events, or periods chosen after the outcome was known. Selection can create an association that does not exist in the target.
- **Measurement.** Systematic instrument error; definitions that differ between groups or periods; model-derived variables treated as observations.
- **Confounding.** Separate common causes from mediators and colliders; adjusting for the wrong one introduces bias. Adjustment variables chosen by statistical significance are a warning.
- **Analytic flexibility.** Outcomes, exclusions, transformations, subgroups, thresholds, or model specifications chosen after seeing results. Look for a stated plan, or for robustness across the defensible alternatives.
- **Reporting.** Omitted null or contrary results; conflicts of interest, which warrant scrutiny of the choices made and do not by themselves show misconduct.

Do not assert the direction of a bias that could act either way. Apply the same standard to a conclusion you favour and one you doubt.

## Statistical inference

- **Estimand first.** Identify the quantity estimated and whether it is the quantity the claim needs. An analysis can be correct and answer the wrong question.
- **Independent information.** Count independent units, not rows. Serial, spatial, and within-cluster dependence all shrink the effective sample.
- **Precision before significance.** Read the interval and the effect size in meaningful units. A non-significant result is not evidence of no effect unless the interval excludes effects that matter.
- **Multiplicity.** Count the outcomes, subgroups, sites, thresholds, and time windows examined, including those not reported.
- **Validation.** Test data must be independent of model selection and tuning. Check for leakage across time, space, or subject, and for use outside the sampled conditions.
- **Missing data and exclusions.** Ask whether the remaining data still represent the target, and whether outlier rules were set before the results were seen.
- **Pooled estimates.** Check that the studies estimate comparable quantities and are independent before reading a pooled summary. `literature-review` owns synthesis methods.

State what would need reanalysis. Inspection alone does not establish a different result.

## Qualitative and participatory evidence

Select checks from the study's own tradition. Statistical representativeness is not a requirement for purposive sampling.

- Why were these participants and sites chosen, whose view is absent, and does the material support the breadth claimed?
- How might the researcher's position, the facilitation, power differences, or institutional interests have shaped what was said?
- Can each interpretation be traced to data, and how were dissenting cases treated? The frequency of a quoted view does not give its prevalence.
- Keep participant accounts, researcher interpretation, and stakeholder value judgments separate. Agreement in a workshop establishes neither wider agreement nor empirical validity.

For a formal appraisal, the CASP qualitative checklist may fit [@casp-qualitative](bibliography.md#^casp-qualitative). Do not impose inter-coder agreement, member checking, or saturation as universal requirements.
