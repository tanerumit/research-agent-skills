# Ensembles and uncertainty

Load when constructing a projection ensemble, summarising one, or judging whether a reported spread represents uncertainty honestly. For which dataset families supply which members, see `datasets.md`; for the framing axis the ensemble is subset on, see `framing-and-products.md`.

## The three-way partition

Projection uncertainty decomposes into three sources, and their relative size depends on lead time and spatial scale [@hawkins-sutton-2009](bibliography.md#^hawkins-sutton-2009):

| Source | What it is | When it dominates |
|---|---|---|
| Internal variability | Natural chaotic fluctuation of the climate system | Short lead times; small spatial scales |
| Model (response) uncertainty | Different models' responses to the same forcing | Next few decades, at regional scales |
| Scenario (forcing) uncertainty | Different emission pathways | Multi-decadal lead times |

AR6 WG1 Ch 4 uses the same decomposition and confirms that internal variability dominates any individual realization in the near term, remains substantial in the mid-term, and is still recognizable in the long term for many quantities ([@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021); [@hawkins-sutton-2009](bibliography.md#^hawkins-sutton-2009)).

Use the partition to decide what an ensemble needs to contain. A question dominated by scenario uncertainty needs multiple pathways; one dominated by internal variability needs multiple realizations of the same model, not more models.

## What SMILEs changed

A **SMILE** (single-model initial-condition large ensemble) is many runs of *one* model differing only in initial conditions, which lets internal variability be measured directly rather than inferred from a polynomial fit across a multi-model ensemble [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition).

- The Hawkins–Sutton framework holds well at global scales (method bias under 20%) but biases by up to 50% at local-to-regional scales — British Isles temperature, Sahel precipitation — where the polynomial-fit approach conflates internal variability with the forced response [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition).
- The *magnitude* of internal variability differs meaningfully between models, which can change which uncertainty source dominates a near-term projection [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition).
- Expect SMILEs to be scarce relative to multi-model archives. Where none is available for the region, state that internal variability is inferred rather than measured.

## Spread is not the full uncertainty

- Report multi-model ensemble spread as one component, not as the regional uncertainty. AR6 WG1 Ch 10 is explicit that spread alone is not a full measure, and that SMILE-augmented ensembles plus **storylines** — physically self-consistent narratives of plausible regional change — are needed to characterise low-likelihood, high-impact outcomes ([@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021); [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition)).
- Add a storyline when a decision is sensitive to a tail the ensemble range does not populate. A storyline complements the range; it does not replace it and carries no likelihood [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).

## Construction and traceability rules

- Key every member by `(model, scenario, horizon, variable)` recoverable from the record itself, so any summary statistic can be traced back to the members that produced it ([@hawkins-sutton-2009](bibliography.md#^hawkins-sutton-2009); [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition)).
- Report the member count and the identity of any dropped member alongside every aggregate. A mean that silently drops members which failed at a particular horizon overstates ensemble agreement, and the model-versus-scenario partition depends on knowing which members are present ([@hawkins-sutton-2009](bibliography.md#^hawkins-sutton-2009); [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition)).
- Diagnose a hidden-failure symptom by comparing the member count behind each summary cell against the configured member list. A cell whose count is lower than its neighbours' marks a member that failed for that horizon or variable and was absorbed into the mean.
- Avoid aggregating across forcing scenarios. A multi-model mean over mixed scenarios collapses scenario uncertainty into model uncertainty and destroys the partition.
- Apply ensemble weighting only when the weighting protocol is documented in the output metadata. Equal weighting is the safer default for impact and stress-test workflows, because an undocumented weighting is indistinguishable from a sampling artefact downstream.

## Rendering summaries

- Render **envelopes** — per-quantile bands across members — when the audience needs uncertainty bounds.
- Render **spaghetti** — per-member lines — when the audience needs member identity, model behaviour, or scenario separation.
- Avoid summary statistics that hide which members are present. A single central line without a member list cannot be audited or reproduced.

## References

Resolve citation keys in `bibliography.md`.
