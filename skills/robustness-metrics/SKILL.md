---
name: robustness-metrics
description: >
  Use when selecting, computing, or interpreting a robustness metric under deep
  uncertainty. Trigger when regret, satisficing, maximin, or minimax regret
  appear. Invoke when scoring an option×scenario matrix or asked "which
  robustness metric"; climate-stress-testing owns the full test.
theme: climate-risk
version: v0.1.1
---

# Robustness Metrics

## Scope

Method rules for the robustness-scoring layer of decision-making under deep uncertainty: given an option×scenario performance matrix, select a defensible robustness metric (or set) for the study framing and risk attitude, compute it correctly, and interpret and compare the results — including the caveat that different metrics reorder the same alternatives. The catalog is organized on the Herman et al. (2015) four-dimension taxonomy and the McPhail et al. (2018) T1/T2/T3 calculation framework. This skill owns only the metric layer; it does not generate the performance matrix.

This skill supplies metric-layer method rules: `cst-analyst` agrees case criteria and computes and interprets the prescribed metrics; `cst-architect` develops reusable metric interfaces and their development tests, without overseeing regular applications.

## Non-Goals

- Use `testing-policy` for implementation verification scope; this skill owns metric choice and interpretation.
- Use `climate-stress-testing` for the full bottom-up assessment (framing → perturbation → mapping → overlay → robustness ordering); it consumes this skill at its scoring stage and owns everything upstream of the matrix.
- Treat scenario discovery (PRIM, CART, factor mapping) and many-objective optimization (MORDM solvers) as out of scope; the portfolio has no owned capability for either. Vulnerability-domain mapping in a stress test follows `climate-stress-testing`. When a task needs scenario discovery or an optimizer, report the gap with the method and decision it would serve; robustness metrics still enter MORDM as objectives.
- Avoid software-implementation and API guidance (EMA Workbench, Rhodium) beyond naming where an implementation exists.
- Treat info-gap solver internals as out of scope; the robustness function ĥ enters at definition level only.

## Operating Rules

- Set the study framing before choosing a metric. Identify the decision alternatives, the scenario set, and the risk attitude first — the metric encodes a value judgment and cannot be picked in the abstract ([@herman-2015](references/bibliography.md#^herman-2015)).
- Evaluate the risk attitude, then use a matching metric: risk-averse → maximin, minimax regret, or undesirable deviations; risk-neutral → expected value or Laplace; dialable → Hurwicz with an explicit α. Misdefining the metric biases the analysis toward solutions a correctly matched metric would dominate ([@giuliani-2016](references/bibliography.md#^giuliani-2016)).
- Compute every metric as McPhail's three-step transformation of the performance vector — T1 performance-value transformation, T2 scenario-subset selection, T3 reduction to one number. Load `references/metric-catalog.md` for each family's definition, formula, and T1/T2/T3 signature.
- Treat McPhail's observed T3-related ranking agreement as a tendency in the studied cases, not a universal redundancy rule. Changes in T1, T2, thresholds, or competing alternatives can change the preferred option even when T3 is shared ([@mcphail-2018](references/bibliography.md#^mcphail-2018)).
- For comparative decision advice, choose sensitivity checks around consequential T1/T2/T3 assumptions and the decision question; a different T3 is not a required acceptance gate. For a bounded prescribed calculation, compute the requested metric and label any ranking as conditional on that metric and scenario set. Do not silently expand the commission or claim a metric-independent best option.
- Treat divergent rankings across metrics as expected, not as error. The most-robust alternative is a joint property of the data and the metric; surface where metrics agree and disagree. Load `references/selection-guide.md` when choosing or reviewing a metric.
- Use a metric matching the scenario-set structure: satisficing needs a defensible performance threshold, regret needs a meaningful set of competing alternatives, and info-gap fits a single reference future rather than a global exploratory sample ([@herman-2015](references/bibliography.md#^herman-2015); [@korteling-2013](references/bibliography.md#^korteling-2013)).
- Prefer multivariate satisficing over univariate when requirements are multi-objective. Only a multivariate satisficing measure matched stakeholders' true preferences in the Research Triangle case ([@herman-2015](references/bibliography.md#^herman-2015); [@herman-2014](references/bibliography.md#^herman-2014)).
- Treat robustness values and rankings as conditional on the metric and scenario set. Small ranking effects in the Lake Problem are case-specific evidence, not a guarantee of transferability ([@mcphail-2020](references/bibliography.md#^mcphail-2020)). Explain the tested domain and sampling basis when interpreting aggregate scores. Check scenario-set sensitivity when a consequential recommendation could depend on it; a bounded calculation does not require an additional sensitivity suite.
- Use expected value or Laplace only as a deep-uncertainty reference point, not the objective: equal weighting under deep uncertainty is a deliberate refusal to assert a distribution, not an estimate of one.
- Cite a load-bearing metric definition or selection claim through `references/bibliography.md`; resolve every `[@key]` there.

## Workflow

1. Frame the problem. Fix the decision alternatives, the scenario set (global or local), the performance direction (maximize or minimize), and the risk attitude.
2. Confirm whether the task is a prescribed calculation or comparative decision advice. For advice, agree a primary metric and sensitivity set using `references/selection-guide.md`; return a scope gap to the commissioning owner if the requested evidence cannot support the intended claim.
3. Compute each metric via T1/T2/T3 from the performance matrix; load `references/metric-catalog.md` for the family signatures and `references/worked-example.md` for a full computation.
4. For multiple metrics, compare ranking agreement and divergence; retain the primary and sensitivity results separately. For one metric, state that cross-metric sensitivity was not assessed.
5. Interpret and report. State the risk attitude each metric encodes, the agreements and divergences, and the ranking-instability caveat.

## Verification

- Confirm the performance direction (max vs. min) is fixed and the min/max operators are applied consistently across all metrics.
- Confirm each computed metric names its T1/T2/T3 signature and its risk attitude.
- Confirm sensitivity checks address consequential metric assumptions and the decision question; inspect T1 and T2 as well as T3, without requiring a different-T3 pair. State material unassessed sensitivity. A prescribed single-metric ranking is allowed when clearly labeled as conditional.
- Confirm every `[@key]` resolves in `references/bibliography.md`.
- Escalate questions about the performance matrix itself — scenario-set construction, perturbation, response-surface mapping — to `climate-stress-testing`; this skill scores the matrix, it does not build it.

## Output

- Report the metric set computed, each metric's value per alternative, and the resulting ranking.
- State each metric's T1/T2/T3 signature and encoded risk attitude.
- State where rankings agree and diverge, and qualify the most-robust choice by its metric and scenario set, including material unassessed sensitivity.

## References

- Defining or computing a named metric: `references/metric-catalog.md`
- Choosing a metric, or reviewing a manuscript's choice: `references/selection-guide.md`
- Computing metrics from a performance matrix: `references/worked-example.md`
- Resolving a `[@key]` to a full APA reference and portable URL: `references/bibliography.md`
