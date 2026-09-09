---
name: robustness-metrics
description: >
  Use when selecting, computing, or interpreting a robustness metric under deep
  uncertainty. Trigger when regret, satisficing, maximin, or minimax regret
  appear. Invoke when scoring an option×scenario matrix or asked "which
  robustness metric"; climate-stress-testing owns the full test.
theme: climate-risk
version: v0.1.0
---

# Robustness Metrics

## Scope

Method rules for the robustness-scoring layer of decision-making under deep uncertainty: given an option×scenario performance matrix, select a defensible robustness metric (or set) for the study framing and risk attitude, compute it correctly, and interpret and compare the results — including the caveat that different metrics reorder the same alternatives. The catalog is organized on the Herman et al. (2015) four-dimension taxonomy and the McPhail et al. (2018) T1/T2/T3 calculation framework. This skill owns only the metric layer; it does not generate the performance matrix.

This skill supplies metric-layer method rules; the `cst-architect` role owns stress-test design decisions and basin-run deliverables (the role/skill split — see `role-design`).

## Non-Goals

- Use `climate-stress-testing` for the full bottom-up assessment (framing → perturbation → mapping → overlay → robustness ordering); it consumes this skill at its scoring stage and owns everything upstream of the matrix.
- Use a scenario-discovery capability for PRIM, CART, and vulnerability-domain mapping mechanics; treat factor mapping as out of scope here.
- Use a many-objective-optimization capability for MORDM optimizer mechanics; robustness metrics enter as objectives, the solvers do not.
- Avoid software-implementation and API guidance (EMA Workbench, Rhodium) beyond naming where an implementation exists.
- Treat info-gap solver internals as out of scope; the robustness function ĥ enters at definition level only.

## Operating Rules

- Set the study framing before choosing a metric. Identify the decision alternatives, the scenario set, and the risk attitude first — the metric encodes a value judgment and cannot be picked in the abstract ([@herman-2015](references/bibliography.md#^herman-2015)).
- Evaluate the risk attitude, then use a matching metric: risk-averse → maximin, minimax regret, or undesirable deviations; risk-neutral → expected value or Laplace; dialable → Hurwicz with an explicit α. Misdefining the metric biases the analysis toward solutions a correctly matched metric would dominate ([@giuliani-2016](references/bibliography.md#^giuliani-2016)).
- Compute every metric as McPhail's three-step transformation of the performance vector — T1 performance-value transformation, T2 scenario-subset selection, T3 reduction to one number. Load `references/metric-catalog.md` for each family's definition, formula, and T1/T2/T3 signature.
- Treat T3 as the dominant determinant of whether two metrics agree: metrics sharing a T3 move together, different-T3 metrics fight ([@mcphail-2018](references/bibliography.md#^mcphail-2018)).
- Report a defensible set spanning the risk spectrum, not a single number. Prefer metrics with different T3 transformations, since same-T3 metrics add little independent information ([@mcphail-2018](references/bibliography.md#^mcphail-2018)).
- Treat divergent rankings across metrics as expected, not as error. The most-robust alternative is a joint property of the data and the metric; surface where metrics agree and disagree. Load `references/selection-guide.md` when choosing or reviewing a metric.
- Use a metric matching the scenario-set structure: satisficing needs a defensible performance threshold, regret needs a meaningful set of competing alternatives, and info-gap fits a single reference future rather than a global exploratory sample ([@herman-2015](references/bibliography.md#^herman-2015); [@korteling-2013](references/bibliography.md#^korteling-2013)).
- Prefer multivariate satisficing over univariate when requirements are multi-objective. Only a multivariate satisficing measure matched stakeholders' true preferences in the Research Triangle case ([@herman-2015](references/bibliography.md#^herman-2015); [@herman-2014](references/bibliography.md#^herman-2014)).
- Treat absolute robustness values as scenario-set-dependent and rankings as more transferable — scenario selection strongly affects absolute values but weakly affects rankings, so the metric is the first-order lever on rankings ([@mcphail-2020](references/bibliography.md#^mcphail-2020)).
- Use expected value or Laplace only as a deep-uncertainty reference point, not the objective: equal weighting under deep uncertainty is a deliberate refusal to assert a distribution, not an estimate of one.
- Cite a load-bearing metric definition or selection claim through `references/bibliography.md`; resolve every `[@key]` there.

## Workflow

1. Frame the problem. Fix the decision alternatives, the scenario set (global or local), the performance direction (maximize or minimize), and the risk attitude.
2. Select candidate metrics. Pick a set spanning the risk spectrum with distinct T3 transformations; load `references/selection-guide.md` for the spectrum and the three selection considerations.
3. Compute each metric via T1/T2/T3 from the performance matrix; load `references/metric-catalog.md` for the family signatures and `references/worked-example.md` for a full computation.
4. Compare rankings across metrics. Note where they agree and where they diverge; do not collapse to one number.
5. Interpret and report. State the risk attitude each metric encodes, the agreements and divergences, and the ranking-instability caveat.

## Verification

- Confirm the performance direction (max vs. min) is fixed and the min/max operators are applied consistently across all metrics.
- Confirm each computed metric names its T1/T2/T3 signature and its risk attitude.
- Confirm at least two metrics with different T3 transformations were computed before any ranking is reported.
- Confirm every `[@key]` resolves in `references/bibliography.md`.
- Escalate questions about the performance matrix itself — scenario-set construction, perturbation, response-surface mapping — to `climate-stress-testing`; this skill scores the matrix, it does not build it.

## Output

- Report the metric set computed, each metric's value per alternative, and the resulting ranking.
- State each metric's T1/T2/T3 signature and encoded risk attitude.
- State where the rankings agree and diverge, and flag the residual risk that the most-robust choice is metric-dependent (the ranking-instability caveat).

## References

- `references/metric-catalog.md` — load when defining or computing a named metric; the Herman taxonomy, the McPhail T1/T2/T3 framework, and every metric family with formula and signature.
- `references/selection-guide.md` — load when choosing a metric or reviewing a manuscript's choice; risk spectrum, the three selection considerations, the ranking-instability caveat, and framework-level selection.
- `references/worked-example.md` — load when computing metrics from a matrix; a full four-design worked computation with executable verification.
- `references/bibliography.md` — load when resolving a `[@key]` to a full APA reference and portable URL.
