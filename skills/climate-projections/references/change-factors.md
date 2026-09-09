# Change factors — decision tree

Load when computing change factors (delta-change construction) or reviewing a change-factor pipeline. This file covers *which* form to use, *when* to floor, and *when not* to use change factors at all.

## Step 1 — Should change factors be used at all?

Change factors are the right tool when:

- Workflow needs an observed weather sequence modified by a model-derived signal (preserves observed temporal, spatial, multivariate dependence structure) [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction).
- Decision is sensitive to long-term mean shifts at monthly-or-coarser resolution (water resources, irrigation demand, catchment yield).
- An ISIMIP-distributed forcing is *not* the input — for ISIMIP forcings, the bias-adjusted projection time series is itself impact-ready and a second change-factor layer reapplies a correction the data already carries ([@lange-2019-isimip3basd](bibliography.md#^lange-2019-isimip3basd); [@frieler-2017-isimip2b](bibliography.md#^frieler-2017-isimip2b)).

Change factors are the **wrong** tool when:

- Decision is sensitive to changes in dependence structure — storm-track shifts, monsoon onset, compound hot-dry events, sub-daily extremes. The delta-change assumption (observed dependence unchanged under future climate) breaks here ([@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021); [@ipcc-ar6-wg1-ch12-2021](bibliography.md#^ipcc-ar6-wg1-ch12-2021)).
- Decision needs day-to-day variability changes (variance, persistence). Delta-change holds variance constant by construction; use bias-adjusted projection series or a weather generator instead.
- Source already carries a bias adjustment with trend preservation (ISIMIP). Use the source directly.

## Step 2 — Additive or multiplicative, by variable

| Variable | Default form | Reason | Caveats |
|---|---|---|---|
| Temperature (`tas`, `tasmin`, `tasmax`) | Additive: `T_fut − T_hist` | Temperature is on an interval scale; absolute shifts compose naturally; multiplicative ratios on Celsius are unit-dependent and on Kelvin are tiny | None at this scale |
| Precipitation (`pr`) | Multiplicative: `P_fut / P_hist` | Precipitation is non-negative and scale-spanning; ratios preserve dimensionless change | Dry-month floor required (Step 3); breaks down where `P_hist → 0` |
| Solar radiation (`rsds`) | Multiplicative | Non-negative, scale-spanning | Floor at climatological minimum if night-time means included |
| Wind speed (`sfcWind`) | Multiplicative | Non-negative | Same as radiation |
| Specific humidity (`huss`) | Multiplicative | Non-negative | Combine with temperature factor before deriving relative humidity |
| Relative humidity (`hurs`) | Additive (in %) **or** derive from `huss`+`tas` | Bounded 0–100% so multiplicative ratios saturate near the bound | Prefer derive-from-state over a direct factor |
| Sea-level pressure (`psl`) | Additive | Bounded narrowly around 1013 hPa; additive shifts are unambiguous | None |
| Reference evapotranspiration (`ETref`) | Multiplicative | Non-negative; varies by an order of magnitude across climate zones | Compute from `tas`, `rsds`, `huss`, `sfcWind` *after* applying their respective factors rather than factoring ETref directly |

## Step 3 — Dry-month floor for precipitation

Multiplicative deltas blow up when the historical baseline approaches zero. Three options, in order of preference:

1. **Skip the month** — if a calendar month has fewer than `N` wet days (e.g., < 3 days with `P > 0.1 mm`) in the baseline period, omit it from the factor calculation and carry the annual or seasonal factor through instead. Preserves zero where the observed climatology is essentially zero.
2. **Additive fallback** — switch to `P_fut − P_hist` (in mm/day) for months where `P_hist < threshold`. Avoids divide-by-small but loses the dimensionless property; document the variable's units carefully because additive precipitation deltas are unit-bearing.
3. **Floor the ratio** — clip `P_fut / P_hist` to `[1/R_max, R_max]` for some plausibility envelope (e.g., `R_max = 3`). Crudest option; only use when downstream consumers cannot accept variable-length factor series.

Prefer option 1 when the workflow can tolerate omitted or inherited dry-month factors. Document the choice in the change-factor output's metadata so downstream consumers know how zeros propagate.

## Step 4 — Preserve the seasonal cycle

- Compute factors **per calendar month** (12 values per `(model, scenario, horizon)` tuple), not as an annual mean. Monthly resolution captures the seasonality of warming and precipitation shifts (winter vs summer differ by sign in many regions) [@ipcc-ar6-wg1-ch12-2021](bibliography.md#^ipcc-ar6-wg1-ch12-2021).
- If the workflow needs sub-monthly granularity, prefer a quantile-based factor (one per month × percentile) over a daily factor — daily change is too noisy at typical model resolution to support a per-day factor robustly.
- Quantile delta mapping (QDM) bias-corrects quantiles while preserving model-projected change in those quantiles [@cannon-2015-qdm](bibliography.md#^cannon-2015-qdm). QDM is *not* a change factor — it is a bias adjustment that delivers a corrected projection series — but the change-preservation logic motivates the per-quantile approach when a richer factor than mean-per-month is needed.

## Step 5 — Apply, then sanity-check

Apply factors to the observed series and sanity-check before passing downstream:

- Temperature deltas should fall within the plausible regional range for the chosen forcing — typically 0.5–5 °C for mid-century horizons under SSP-RCP scenarios; values far outside this range usually indicate a unit error (K vs °C mix), a calendar mismatch (wrong baseline window), or a single-member outlier presented as a multi-model mean [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021).
- Precipitation multiplicative deltas should not exceed published ensemble envelopes by an unreasonable factor — most regional summaries fall in `[0.7, 1.4]` at mid-century; factors above 2 or below 0.5 outside the tropics warrant a unit check (`kg m-2 s-1` vs `mm/day`) or a dry-month-floor review.
- Deeper observed-vs-modeled validation (gridded climatology comparison, station-network reanalysis) belongs to `hydro-model-validation`, not here.

## References

Resolve citation keys in `bibliography.md`.
