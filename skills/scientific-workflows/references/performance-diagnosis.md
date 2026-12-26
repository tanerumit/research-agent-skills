# Performance diagnosis and cost rulings

Load before acting on a timing read from a pipeline log, comparing the speed of two arms, or ruling on a design trade-off from a fixture-scale measurement. The incident behind each rule is in `incident-evidence.md` under the matching heading.

## Spend one probe before building process around an asymmetry

Spend one diagnostic probe on an unexplained performance asymmetry before building process around it. When one class of job runs many times slower than its siblings and the run strategy starts adapting (bounded calls, background jobs, skipped rungs), the accumulated workarounds outcost the single measurement that would have explained the cause.

## Order and compare A/B timings carefully

For an initial A/B diagnostic, running the expected-faster arm first can challenge a warming-based explanation when later runs benefit from shared warm state. This ordering alone does not establish repeatability or exclude other changing conditions.

For consequential or noisy performance claims, compare repeated matched trials, varying order or controlling warm and cold state as appropriate. Report workload, environment, ordering, cache conditions, timing boundaries, and observed variability.

Compare like quantities. A completed timing versus a killed run supports at most a bound, and only when their timing boundaries match. Total elapsed time and an instrumented phase are different quantities.

## Decompose one step before optimizing a per-step cost

In an engine that spawns a fresh interpreter per step, a step's wall-clock is interpreter start + imports + IO + compute. On small inputs the import fraction is both constant and frequently dominant, so a number that reads as "this stage is slow" can be an environment problem, not a pipeline problem.

Split those four before proposing a design change. When imports dominate, the fix is environment configuration (a scanner exclusion, a leaner import graph, a warm worker), which is typically an order of magnitude cheaper than the refactor the raw number motivates.

Treat a gap between a step's banner and its first library message in a *concurrent* run log as an upper bound on that step, never as a phase timing.

## Scale the workload before ruling on a design trade-off

Scale before ruling on a trade-off, not just before trusting a timing. A fixture is sized for speed, so its cost proportions are deliberately unrepresentative: fixed costs (interpreter start, imports, setup, one-off IO) are inflated, and costs that scale with data volume or run length are suppressed. That is fine for correctness and fatal for a cost/benefit ruling.

Ask separately how the change's **benefit** and its **cost** each scale. When one is fixed and the other grows, the fixture can give the right number and the wrong sign.
