# Selection guide

Load when choosing a robustness metric or reviewing a manuscript's or report's choice. There is no universally correct metric; the choice encodes a value judgment and should be made deliberately, ideally with stakeholders.

## The risk-aversion spectrum

Order the metrics by how much they guard against bad outcomes [@mcphail-2018](bibliography.md#^mcphail-2018):

```
least averse  ─────────────────────────────────────────────►  most averse
maximax → Laplace / mean-variance / percentile-skewness / percentile-peakedness → Hurwicz (dialable)
        → undesirable-deviations → maximin / minimax regret
```

A risk-averse decision-maker who must guard against worst cases leans toward maximin, minimax regret, or undesirable deviations; a risk-neutral one toward expected value or Laplace; Hurwicz lets the stance be set explicitly through α.

## Three selection considerations

**1. Risk attitude.** Match the metric to the decision-maker's tolerance for bad outcomes. Giuliani & Castelletti [-@giuliani-2016](bibliography.md#^giuliani-2016) warn that **misdefining** the metric — encoding the wrong attitude — biases the analysis and yields solutions dominated by those a correctly matched metric would find; treat the definition of robustness as itself an uncertain parameter of the problem.

**2. Scenario-set structure and study framing.**
- Satisficing metrics need a defensible performance threshold — and, done well, *multivariate* thresholds elicited from stakeholders (the only approach that matched real preferences in the Research Triangle case: [@herman-2015](bibliography.md#^herman-2015); [@herman-2014](bibliography.md#^herman-2014)).
- Regret metrics need a meaningful set of competing alternatives, since regret is measured against the best available option.
- Info-gap fits when the question is "how wrong can our best estimate be before we fail?" and a single reference future is natural, but not when a global exploratory sample is wanted ([@korteling-2013](bibliography.md#^korteling-2013); [@matrosov-2013](bibliography.md#^matrosov-2013)).
- Where the decision must weigh investment cost against protection, Borgomeo et al. [-@borgomeo-2018](bibliography.md#^borgomeo-2018) bridge probabilistic risk-based analysis and robustness on an explicit risk/robustness/cost frontier.

**3. Match sensitivity to the question and commission.** For comparative advice, examine meaningful T1/T2/T3 assumptions: performance versus regret, scenario subsets, thresholds, risk attitude, and reduction. McPhail's T3-related agreement is an empirical tendency in the studied cases, not proof that shared-T3 metrics are redundant [@mcphail-2018](bibliography.md#^mcphail-2018). A prescribed single-metric calculation stays within scope and labels its ranking conditional; report material unassessed sensitivity rather than silently requiring more metrics or a different T3.

## The ranking-instability caveat

The recurring, empirically robust finding is that **different robustness metrics reorder the same alternatives**, so the "most robust" choice can hinge on an under-examined methodological decision. The evidence stacks at three levels:

- **Fixed scenario set, varying the metric.** Herman et al. [-@herman-2015](bibliography.md#^herman-2015) found markedly different rankings; Giuliani & Castelletti [-@giuliani-2016](bibliography.md#^giuliani-2016) found maximin and minimax-regret preferences can conflict. McPhail et al. [-@mcphail-2018](bibliography.md#^mcphail-2018) observed T3-related agreement in their cases; it is not an identity law. The local `worked-example.md` selects D1, D3, and D4 with three identity-T3 metrics, demonstrating consequential T1/T2 differences.
- **Varying the scenario set, fixing the metric.** McPhail et al. [-@mcphail-2020](bibliography.md#^mcphail-2020) found large effects on absolute robustness values and comparatively small ranking effects in the Lake Problem. This case study does not establish ranking stability for other systems, alternatives, metrics, or scenario domains.
- **Interpreting both sources of sensitivity.** Explain the tested domain and sampling basis alongside aggregate scores, especially fractions of scenarios meeting thresholds. Treat rankings as conditional on both the metric and scenario set. Check scenario sensitivity where a consequential recommendation could depend on it; preserve a bounded calculation's scope and state unassessed limits.

## Framework-level selection

The metric sits inside a decision framework; the framework choice is related but distinct. The comparative literature is consistent that the leading frameworks are **complementary rather than competing**, though they can reach different first recommendations:

- **RDM vs. info-gap.** Hall et al. [-@hall-2012](bibliography.md#^hall-2012) found the two reach "similar but not identical" recommendations on a climate-threshold problem. Matrosov et al. [-@matrosov-2013](bibliography.md#^matrosov-2013), on the same London water-supply problem, found genuinely *different* first recommendations and concluded the two are complementary: RDM diagnoses *which* futures cause failure (scenario discovery), info-gap summarizes the robustness/opportuneness profile. This is a real, named disagreement between the two studies — Hall reads them as near-equivalent, Matrosov as materially divergent.
- **RDM vs. DAPP.** Kwakkel et al. [-@kwakkel-2016](bibliography.md#^kwakkel-2016) found RDM and Dynamic Adaptive Policy Pathways complementary: RDM's static regret/satisficing criterion suits deciding *now*, DAPP structures *adaptation over time*. They flag RDM's process as "path-dependent and open-ended" — a caution for robustness analysis generally.
- **Risk-based vs. robustness-based.** Borgomeo et al. [-@borgomeo-2018](bibliography.md#^borgomeo-2018) locate the boundary: cost-benefit / expected-annual-cost analysis suffices under well-characterized risk; robustness metrics are warranted when uncertainty is deep enough that no defensible probability distribution over futures exists.

## Manuscript-review checklist

- Check that the metric's encoded risk attitude is stated, not hidden in the aggregation choice.
- Check that satisficing thresholds are defensible and, for multi-objective requirements, multivariate.
- Check that regret is computed against a meaningful competing-alternative set.
- Check that comparative advice considers consequential T1/T2/T3 sensitivity; a prescribed single metric is acceptable with conditional claims and disclosed unassessed sensitivity.
- Check that absolute robustness values are not compared across studies with different scenario sets.
