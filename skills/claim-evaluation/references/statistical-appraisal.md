# Statistical appraisal

Load this reference when judging whether quantitative analysis supports a
scientific conclusion. It guides evaluation; use domain statistical tools to
reproduce or reanalyze results.

## Start with the estimand

Identify:

- the population, system, period, or scenario of interest;
- the exposure, intervention, predictor, or comparison;
- the outcome and summary measure;
- the causal, descriptive, predictive, or associational quantity being
  estimated;
- the intended decision or interpretation.

An analysis can be technically correct while estimating the wrong quantity.

## Sample information and precision

- Check the true number of independent units and any clustering or repeated
  measures.
- Examine precision and interval width, not only significance.
- Compare planned and achieved sample size or ensemble coverage.
- Treat small-study significant effects as potentially unstable rather than
  automatically invalid.
- Distinguish absence of evidence from precise evidence of a negligible effect.

## Model and test fit

- Match the method to outcome type, design, dependence structure, and estimand.
- Check assumptions and diagnostics relevant to the chosen model.
- Examine functional form, interactions, nonlinearity, heteroscedasticity,
  spatial or temporal dependence, and influential observations where relevant.
- Verify that validation data are independent of model selection and tuning.
- Check extrapolation beyond sampled conditions and distribution shift in the
  intended application.

## Multiplicity and flexibility

Identify the effective number of outcomes, subgroups, models, transformations,
thresholds, time windows, and stopping opportunities considered. Check whether:

- primary analyses were designated in advance;
- corrections or hierarchical strategies fit the question;
- exploratory results are labeled;
- robustness across defensible specifications is shown;
- the reported result was selected from a larger hidden search.

## Effect magnitude and uncertainty

- Report or recover effect sizes in interpretable units.
- Separate statistical significance from scientific, practical, or clinical
  relevance.
- Check confidence or credible intervals and the assumptions behind them.
- Examine uncertainty in inputs, parameters, structure, scenarios, and
  measurement where each matters.
- Avoid interpreting threshold crossings as qualitative discontinuities.

## Missing data and exclusions

- Quantify missingness, attrition, censoring, and exclusions.
- Assess whether missingness mechanisms are plausible and whether methods align
  with them.
- Check sensitivity to alternative missing-data assumptions.
- Identify complete-case analyses that alter the target population.
- Verify that outlier rules were defined independently of desired results.

## Prediction and model evaluation

- Compare against appropriate baselines.
- Keep training, tuning, and testing separate.
- Use metrics aligned with deployment costs, class balance, calibration, and
  decision thresholds.
- Check cross-validation structure for leakage across subjects, sites, time, or
  space.
- Evaluate uncertainty, calibration, and performance heterogeneity—not only an
  average score.

## Meta-analysis and synthesis statistics

- Check study comparability, effect definitions, and dependence.
- Examine heterogeneity and the limits of pooled summaries.
- Assess small-study and publication processes without treating funnel-plot
  asymmetry as a definitive diagnosis.
- Distinguish fixed-effect and random-effects interpretations.
- Check sensitivity to influential studies and reasonable inclusion choices.

## Statistical checks

- The estimand matches the scientific claim.
- Independent information and dependence structures are correctly represented.
- Assumptions, multiplicity, missingness, and validation are addressed.
- Effect magnitude and uncertainty support the stated practical conclusion.
- The appraisal identifies what would require reanalysis rather than implying a
  result from checklist inspection alone.
