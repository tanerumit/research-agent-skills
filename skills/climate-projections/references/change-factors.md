# Change factors — decision tree

Load when computing change factors (delta-change construction) or reviewing a change-factor pipeline. This file covers which form to use, when to floor, and when not to use change factors at all. For overlaying factors on a stress-test surface, use `climate-stress-testing`.

## Step 1 — Should change factors be used at all?

Delta change applies a model change signal to observations. It conserves the observed sequence and its spatial, temporal and multivariate dependence, so it is sensible only when those can be assumed unchanged ([@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction); [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021)).

Use change factors when:

- the workflow needs an observed sequence modified by a model-derived signal, keeping its sequence rather than generating changed persistence or dependence;
- the decision rests on long-term mean shifts at monthly or coarser resolution (water resources, irrigation demand, catchment yield);
- descriptive historical-to-future deltas are needed from a product already adjusted at source (see `SKILL.md` § Dataset families).

Do not use them when:

- the construction must represent changing persistence, storm sequencing or compound dependence that simple factors cannot encode; use an adjusted projection series or a weather generator instead;
- the proposed operation adds a correction to an already adjusted series without an established need; first establish that need and its effect on the source method's preserved signal *(practice; not source-backed)*.

Within a group receiving one constant factor, an additive shift preserves variance, while multiplication by `c` scales variance by `c²`. Positive constant affine transformations preserve within-group ranks and correlation, but month-, location- or variable-specific factors can change full-record variance, cross-boundary persistence and spatial or multivariate dependence. These algebraic effects do not supply projected changes in variability or persistence.

## Step 2 — Additive or multiplicative, by variable

Additive changes suit temperature and relative changes suit positive variables such as precipitation [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction). ISIMIP3BASD applies changes additively for `tas`, `psl` and `rlds` and primarily multiplicatively for `pr`, `sfcWind` and the temperature range [@frieler-2026-isimip3b](bibliography.md#^frieler-2026-isimip3b). The remaining rows are practice *(practice; not source-backed)*.

| Variable | Default form | Caveats |
|---|---|---|
| Temperature (`tas`, `tasmin`, `tasmax`) | Additive: `T_fut − T_hist` | Ratios on Celsius are unit-dependent |
| Precipitation (`pr`) | Multiplicative: `P_fut / P_hist` | Dry-month handling required (Step 3) |
| Sea-level pressure (`psl`), downwelling longwave (`rlds`) | Additive | None at this scale |
| Wind speed (`sfcWind`) | Multiplicative | Non-negative |
| Solar radiation (`rsds`) | Multiplicative | Floor at the climatological minimum if night-time means are included |
| Specific humidity (`huss`) | Multiplicative | Combine with the temperature factor before deriving relative humidity |
| Relative humidity (`hurs`) | Additive (in %), or derive from `huss` and `tas` | Bounded, so ratios saturate near 100%; prefer derivation |
| Reference evapotranspiration | Recompute from factored inputs | Do not factor it directly |

## Step 3 — Dry-month handling for precipitation

*(practice; not source-backed)* Multiplicative factors blow up when the baseline approaches zero. Options, in order of preference:

1. **Skip the month.** If a calendar month has fewer than `N` wet days (e.g., fewer than 3 days with `P > 0.1 mm`) in the baseline, omit it and carry the seasonal or annual factor instead.
2. **Additive fallback.** Use `P_fut − P_hist` (mm/day) where `P_hist` is below a threshold; record the units, because additive precipitation deltas are unit-bearing.
3. **Clip the ratio.** Clip to `[1/R_max, R_max]` (e.g., `R_max = 3`) only when downstream consumers cannot accept variable-length factor series.

Record the chosen strategy in output metadata. For a descriptive change table, keep the absolute change when a dry or zero reference makes a ratio undefined; mark the relative result unavailable with its reason, and never turn an undefined ratio into zero.

## Window and calendar contract

Record both requested and effective reference and future windows. When a statistic needs complete seasons or water years, build the window from the declared calendar and reporting-year start, exclude incomplete edge periods and report their count. If the requested window lies outside the source, mark the result unavailable rather than shortening it silently. Choose the window length for the question and data support; there is usually no perfect baseline, so test sensitivity to it [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).

## Step 4 — Seasonal resolution

- Compute factors per calendar month (12 per model, scenario and horizon), not as an annual mean *(practice; not source-backed)*.
- For sub-monthly detail, prefer per-month quantile factors over daily factors, which are too noisy to support *(practice; not source-backed)*. Trend-preserving quantile mapping keeps the simulated change per quantile and is a bias adjustment, not a change factor, but its logic motivates per-quantile factors ([@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction); [@frieler-2026-isimip3b](bibliography.md#^frieler-2026-isimip3b)).
- Express precipitation change as a percentage except where absolute thresholds matter [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).

## Step 5 — Apply, then sanity-check

Apply factors to the observed series, then check before passing downstream *(practice; not source-backed)*:

- Temperature deltas far from the archive's own spread for the region usually mean a K/°C mix, a wrong baseline window or a single member presented as a multi-model mean.
- Precipitation factors far from the archive's spread call for a unit check (flux versus depth) or a dry-month review.
- Where a provider product covers the region, compare the deltas with it; flag a disagreement for calendar and member review as well as units and baseline.
- Deeper observed-versus-modelled validation belongs to `hydrologic-modeling`.
