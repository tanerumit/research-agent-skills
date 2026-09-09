# Scientific Checks

Load when the numerical axis is `affected`. Choose the **smallest set of checks that could fail on a plausible wrong answer** — usually one or two, not the whole catalogue.

## Choosing a check

Work down this list and stop at the first entry that applies to the changed calculation. Earlier entries are stronger evidence.

1. **Analytical case.** The calculation has a closed form for some input. A linear reservoir with constant inflow, a constant-rate recession, a degenerate distribution. Strongest evidence available — but only for the regime that input exercises, so choose an analytical case that passes through the changed code path. A constant-inflow case says nothing about a bug in the time-varying branch.
2. **Independent derivation.** Compute the same quantity a different way — a different library, a hand calculation, a brute-force loop replacing a vectorized form. Compare.
3. **Conservation.** Mass, water, volume, or energy balance closes to a stated tolerance. `inflow - outflow - ΔS ≈ 0`. The default check for any routing, allocation, or storage change.
4. **Invariant or bound.** Physical bounds (storage within `[dead, capacity]`, non-negative flow, fractions in `[0, 1]`), monotonicity (an exceedance curve is non-increasing), ordering (`Q10 ≥ Q50 ≥ Q90`), or dimensional and unit consistency.
5. **Asymptotic behavior.** Behavior at the limits: zero inflow, infinite storage, zero demand, a single time step. Cheap to write and it catches sign and off-by-one errors that a mid-range case hides.
6. **Benchmark case.** A trusted published or archived result for the same input. Weaker than it looks — it can only detect drift from that one point, and it fails silently when the benchmark itself was produced by the code under test.

## Edge cases worth one parameterized test

For hydrological and climate code specifically, the recurring failure surfaces are:

- missing data (`NaN`, `NA`) — propagated, dropped, or silently zero-filled?
- zero-flow and low-flow periods — division by discharge, log of zero, an undefined percentile
- extreme events — overflow, saturated storage, truncated tails
- calendar handling — leap years, 360-day model calendars, partial water years
- unit boundaries — mm/day versus m³/s, cumecs versus daily volume

## Tolerances

- **Derive the tolerance from the quantity, not from the failure.** State what physical or numerical magnitude justifies it: "balance closes to 1e-9 of mean annual volume", not "1e-3 because 1e-9 failed".
- Prefer relative tolerance for quantities spanning orders of magnitude (`np.isclose`, `rtol`); absolute for quantities near zero, where relative comparison is meaningless.
- Exact equality is correct and achievable for deterministic integer, index, mask, and shape assertions. Use it there.
- Stochastic components need a fixed seed, not a wide tolerance. If a result is only reproducible within a loose band, that band is a finding to report, not a test parameter to tune.
- **Never widen a tolerance to turn a red check green.** A failing tolerance is evidence about the code, the method, or the tolerance's derivation — decide which, and say so.

Baseline manifests, fingerprinting whole outputs, and justifying an accepted drift are owned by `scientific-workflows` (numerical baselines), not here. This file covers assertions written against a single calculation.

## Prove the check discriminates

A check that has never been observed failing is unverified. Before trusting it:

```python
# Perturb an input the check should catch, and confirm red.
storage_out = route(inflow, capacity=capacity * 0.5)
assert not balance_closes(storage_out)   # expect the check to fire
```

Equivalent moves: run the assertion against the pre-change implementation (`git stash`, then rerun), or against a deliberately broken constant. One perturbation is enough. Record in the report that it was done.

This matters most for balance and invariant checks, which are easy to write in a form that is trivially true — summing a quantity and comparing it to itself, or asserting a bound that the data type already guarantees.

## Classifying a numerical difference

When outputs change, name which of these it is before deciding anything:

| Class | Signature | Action |
|---|---|---|
| Floating-point noise | Small relative to magnitude and attributable to operation reordering or a changed precision path; no change in sign, rank, or decision | Accept; note the magnitude |
| Intended method change | Difference tracks the changed logic and reproduces in a hand calculation | Accept; document the method change and its size |
| Software regression | Difference is not explained by the intended change, or an invariant now fails | Fix before proceeding |
| Materially different science | Explained by the change, but shifts a conclusion, a ranking, a threshold crossing, or a reported figure | Escalate to `release`; tell the user before it propagates |

The fourth row is the reason this axis exists. A change can be correct, intended, and still require the user to know that a published number moved.

**Stochastic and ensemble outputs sit outside this table.** Weather-generator realizations, Monte Carlo ensembles, and any sampled simulation differ run to run for reasons unrelated to the change, so a direct value comparison classifies nothing. Compare one of two ways instead:

- **Seed-pinned.** Fix the seed and compare exactly. This is the default and it turns the output back into a deterministic case the table covers.
- **Distributional.** When the change alters the sampler itself and seed-pinning is meaningless, compare ensemble statistics — mean, variance, the relevant quantiles — against a stated acceptance band derived from ensemble size, not from what the run happened to produce.

A result reproducible only within a loose band is a finding to report, not a tolerance to set. `scientific-workflows` excludes intrinsically stochastic outputs from fingerprint manifests for the same reason.

## Materiality test

A numerical difference is material when it changes something downstream that someone acts on: a robustness ranking flips, a threshold exceedance count changes, a reported statistic moves beyond its stated precision, or a figure would be visibly different at publication size. Compare against the precision actually reported — a 0.4% shift in a value published to two significant figures may be immaterial; the same shift in a threshold-crossing year is not.
