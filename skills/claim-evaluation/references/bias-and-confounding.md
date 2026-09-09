# Bias and confounding

Load this reference when identifying systematic error, selection processes,
researcher degrees of freedom, or alternative pathways that could distort a
scientific conclusion.

## Trace the pathway

For each potential bias, state:

```markdown
Source or process:
What it changes:
Expected direction, if knowable:
Evidence it occurred:
Design or analysis that mitigates it:
Residual uncertainty:
Consequence for the main claim:
```

Avoid producing a flat catalog. Prioritize biases that can plausibly change the
direction, magnitude, precision, or applicability of the main result.

## Selection processes

Check:

- who or what enters the sample;
- conditioning on participation, survival, availability, or completeness;
- differential attrition or censoring;
- site, period, event, case, or dataset selection;
- exclusion after outcomes or model performance are known;
- benchmark or publication ecosystems that hide failures.

Selection can create associations even when exposure and outcome are unrelated
in the target population.

## Measurement and observation

Examine:

- instrument calibration and systematic error;
- observer expectations and outcome knowledge;
- recall, self-report, and social desirability;
- inconsistent definitions across groups or periods;
- differential measurement quality;
- preprocessing, labeling, and ground-truth construction;
- model-derived variables treated as direct observations.

Ask whether the error is random, systematic, or differential with respect to
the variables being compared.

## Confounding

A confounder influences both the exposure or intervention and the outcome.
Assess:

- whether the causal structure is explicit;
- which variables are common causes rather than mediators or colliders;
- how design—randomization, restriction, matching, stratification—or analysis
  addresses confounding;
- whether adjustment timing and functional form are appropriate;
- whether important unmeasured or time-varying confounding remains;
- whether residual confounding could explain the observed magnitude.

Do not select adjustment variables solely from statistical significance.

## Researcher and analysis flexibility

Check for:

- hypotheses or outcomes selected after results are known;
- unreported analytic alternatives;
- optional stopping or repeated peeking;
- flexible exclusions, transformations, covariates, subgroup definitions, or
  model specifications;
- selective emphasis on favorable metrics or scenarios;
- unexplained divergence from protocol or analysis plan.

Look for preregistration, multiverse or sensitivity analysis, specification
curves, robustness checks, and transparent labeling of exploratory work.

## Reporting and publication

- Compare registered and reported outcomes where possible.
- Check whether null, negative, or contradictory results are omitted.
- Examine sponsor, author, or institutional conflicts that may shape choices;
  do not infer misconduct from a conflict alone.
- Consider publication, citation, language, and time-lag biases when assessing a
  body of evidence.
- Distinguish incomplete reporting from evidence that the underlying method was
  not performed.

## Cognitive safeguards

Apply the same standards to preferred and disfavored conclusions. Deliberately
seek disconfirming evidence, alternative framings, and independent replication.
Record which judgment calls depend on domain expertise or incomplete reporting.

## Bias checks

- Each major bias has a plausible mechanism and consequence.
- Confounders, mediators, and colliders are not conflated.
- Mitigation evidence and residual risk are both stated.
- The appraisal does not infer direction when the bias could act either way.
- Reporting gaps are framed conditionally unless primary evidence establishes
  what occurred.
