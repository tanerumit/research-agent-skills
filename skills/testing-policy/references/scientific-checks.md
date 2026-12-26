# Scientific checks

Load when a calculation, aggregation, simulation, or numerical dependency can change a meaningful value. Choose evidence for the claim and plausible error, rather than following a universal ranking of test types.

## Select evidence

An analytical case, independent calculation, conservation law, invariant, limiting case, and trusted benchmark answer different questions. Prefer a check that reaches the changed path and could fail for a plausible mistake. A constant-inflow analytical case cannot protect a time-varying branch. A saved benchmark may detect drift but is not independent if it came from the same implementation. Reuse existing validated evidence when its inputs, claim, and candidate remain relevant.

For water and climate calculations, consider missing and zero values, extreme events, calendar boundaries, units, and physical bounds when the change touches them. State the expected result independently of the code under test. An assertion comparing a value with itself proves nothing.

For a bug fix, show the reproducer failing on the defective behavior and passing after the fix when feasible. For a new consequential numerical assertion whose discrimination is uncertain, feed a deliberately corrupted output or a known incorrect implementation to it. Do not merely change a valid input. For example, a routing method with half the original capacity may still conserve mass; an output with storage perturbed while inflow and outflow stay fixed should violate the balance check.

## Tolerance and stochastic results

Derive numerical tolerance from physical scale, method error, or stated output precision before examining a failure. Use relative comparisons across scales and absolute comparisons near zero; exact equality remains apt for deterministic indices, masks, and integer counts. A failure calls for diagnosis, not a wider tolerance chosen to make it pass.

A fixed seed supports reproducible diagnosis but does not remove sampling uncertainty or guarantee bitwise equality across changed algorithms and runtimes. For stochastic output, state whether the claim concerns a paired seeded realization or a distribution. Compare ensemble statistics with a justified uncertainty band when distributional behavior matters. Do not tune a band to the observed run. Report unexplained or materially wide variability.

## Classify changed results

Separate explainable floating-point noise, intended method change, unexplained regression, and scientifically material difference. Explain observed differences even when small or unexpected; group related changes and use justified tolerances rather than narrating every array element. Materiality depends on downstream use: a changed threshold crossing, ranking, reported precision, or visible figure may matter even when the calculation is correct. Tell the user what moved and why before affected results are used. Select the relevant software and scientific checks; material difference alone does not mandate every tool or full suite.

Whole-output baselines and fingerprints belong to `scientific-workflows`. This reference guides checks on a calculation and the interpretation of a changed value.
