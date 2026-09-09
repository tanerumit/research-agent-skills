# Dataset families

Per-family reference notes. Load when the current task touches a specific dataset family — frequency, units, calendar, scenario taxonomy, bias-correction status, access path, and known gotchas.

## Compare-at-a-glance

| Family | Native frequency | Native calendar(s) | Scenario taxonomy | Bias-corrected at source? | Primary access |
|---|---|---|---|---|---|
| CMIP5 | mon / day / 6hr / 3hr | `noleap`, `360_day`, `gregorian` | RCP2.6 / 4.5 / 6.0 / 8.5 | No | ESGF nodes; C3S CDS (partial) |
| CMIP6 | mon / day / 6hr / 3hr / 1hr | `noleap`, `360_day`, `gregorian`, `proleptic_gregorian` | SSP1-2.6 / 2-4.5 / 3-7.0 / 5-8.5 (also 1-1.9, 4-3.4) | No | ESGF; **C3S CDS** (quality-controlled subset) |
| CORDEX (CMIP5-driven) | mon / day / 3hr | inherits driving GCM | RCP2.6 / 4.5 / 8.5 (regional subsets) | No | ESGF; C3S CDS (per-domain) |
| CORDEX-CMIP6 (in build) | mon / day / sub-daily | inherits driving GCM | SSP-RCP combinations | No | ESGF (incoming); CDS (incoming) |
| ISIMIP2b | day | `proleptic_gregorian` (post-adjust) | RCP2.6 / 6.0 / 8.5 (selected 1.5/2 °C runs) | **Yes** — EWEMBI reference | ISIMIP data portal |
| ISIMIP3a | day | `proleptic_gregorian` | Observed-climate counterfactuals (no future) | **Yes** — GSWP3-W5E5 reference | ISIMIP data portal |
| ISIMIP3b | day | `proleptic_gregorian` | SSP1-2.6 / 3-7.0 / 5-8.5 (subset of CMIP6) | **Yes** — W5E5 v2 reference | ISIMIP data portal |

## CMIP5

- Anchors the IPCC AR5 assessment cycle. RCP2.6 / 4.5 / 6.0 / 8.5 spans the prescribed-concentration range from peak-and-decline to high-end forcing [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).
- Monthly variables include `tas`, `pr`, `tasmin`, `tasmax`, `psl`, `ps`; daily adds `huss`, `rsds`, `sfcWind`, `tasmax`, `tasmin`. Units follow CF conventions — `tas` in K, `pr` in `kg m-2 s-1` (not mm/day).
- Calendar split across `noleap` (most NCAR / NOAA models), `360_day` (HadGEM family), and standard `gregorian`. Convert calendars *before* monthly grouping or the baseline period drifts silently.
- No bias adjustment at source. Treat raw CMIP5 as the GCM output, not an impact-ready forcing.

## CMIP6

- Anchors AR6. Replaces RCP-only taxonomy with SSP-RCP combinations that pair socio-economic narratives with forcing levels ([@c3s-cds-cmip6](bibliography.md#^c3s-cds-cmip6); [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021)). SSP1-2.6, SSP2-4.5, SSP3-7.0, SSP5-8.5 are the four "Tier 1" combinations available from most models.
- CDS-hosted subset is quality-controlled (ESGF replica with metadata checks) and is the recommended single access surface for Europe-anchored workflows [@c3s-cds-cmip6](bibliography.md#^c3s-cds-cmip6).
- Adds `proleptic_gregorian` to the calendar mix. Otherwise inherits CMIP5 unit and frequency conventions.
- ScenarioMIP runs span 2015–2100 (Tier 1) or 2300 (a few extensions). The historical experiment ends at 2014, not 2005 — a common silent mismatch when porting CMIP5 baselines forward.
- No bias adjustment at source.

## CORDEX

- WCRP-coordinated dynamical downscaling on 14 regional domains, each defined by a fixed rotated-pole grid and lateral-boundary protocol ([@gutowski-2016-cordex](bibliography.md#^gutowski-2016-cordex); [@c3s-cds-cordex](bibliography.md#^c3s-cds-cordex)). Same domain name (e.g., `EUR-11`) means same grid across providing centres.
- Inherits driving GCM's calendar — a `HadGEM2-ES`-driven run still uses `360_day`. The RCM does not re-impose its own calendar.
- CMIP5-driven CORDEX covers RCP2.6 / 4.5 / 8.5 across most domains; CMIP6-driven CORDEX is in active build (CMIP6 boundary conditions, SSP-RCP scenarios) and is not yet a stable production surface [@c3s-cds-cordex](bibliography.md#^c3s-cds-cordex).
- Frequency typically monthly + daily; some domains add 3-hourly for select variables. Variable availability is sparser than CMIP — confirm per (domain, model, scenario) tuple before scripting.
- No bias adjustment at source. RCM output still carries systematic biases relative to observations; a downstream BC step is the norm ([@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction); [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021)).

## ISIMIP2b

- Selected subset of CMIP5 models (`GFDL-ESM2M`, `HadGEM2-ES`, `IPSL-CM5A-LR`, `MIROC5`) bias-adjusted to the EWEMBI observational reference at 0.5° daily resolution [@frieler-2017-isimip2b](bibliography.md#^frieler-2017-isimip2b).
- Scenarios: historical + RCP2.6 + RCP6.0 + RCP8.5; plus dedicated 1.5 °C and 2 °C stabilisation runs.
- Calendar normalised to `proleptic_gregorian` post-adjustment regardless of the driving GCM's native calendar.
- Bias adjustment uses ISIMIP2b's trend-preserving method. Output is **impact-ready** — applying a second BC step over the top reapplies a correction the data already carries and breaks the trend-preservation property [@lange-2019-isimip3basd](bibliography.md#^lange-2019-isimip3basd).

## ISIMIP3a

- Observed-climate counterfactual: GSWP3-W5E5 driven runs of impact models intended to *separate* climate-change signal from internal variability and from human-induced direct drivers (water management, land use). Not a future-projection product [@frieler-2017-isimip2b](bibliography.md#^frieler-2017-isimip2b). Use ISIMIP3a for attribution studies and impact-model calibration, not for change factors.

## ISIMIP3b

- Five-model GCM ensemble (`GFDL-ESM4`, `IPSL-CM6A-LR`, `MPI-ESM1-2-HR`, `MRI-ESM2-0`, `UKESM1-0-LL`) bias-adjusted to W5E5 v2 using ISIMIP3BASD [@lange-2019-isimip3basd](bibliography.md#^lange-2019-isimip3basd). ISIMIP3BASD is a trend-preserving parametric quantile-mapping family designed to bias-correct quantiles *while* preserving the model-projected change in those quantiles.
- Scenarios: historical + SSP1-2.6 + SSP3-7.0 + SSP5-8.5 (the CMIP6 Tier 1 subset).
- Same calendar and impact-ready property as ISIMIP2b: do not bias-adjust a second time.

## Common gotchas (cross-family)

- **CMIP6 historical ends 2014, not 2005.** Porting a CMIP5 baseline window (e.g., 1981–2005) into a CMIP6 workflow silently truncates the comparison; the matching window is 1985–2014 or 1991–2014.
- **Precipitation units.** CMIP / CORDEX raw `pr` is `kg m-2 s-1`; multiply by 86400 for mm/day. ISIMIP-distributed forcings often ship as `kg m-2 s-1` *or* `mm/day` depending on variable — confirm via the file's `units` attribute, not by family default.
- **Longitude conventions.** Most CMIP6 output is 0–360°; many regional analyses and observed climatologies are −180–180°. Roll longitude before clipping or spatial join.
- **Calendar of HadGEM-family CMIP5 runs.** `360_day` makes every month 30 days. Monthly statistics computed on naive datetime grouping produce wrong day-counts. Use `xarray`'s calendar-aware grouping or convert to a common calendar before grouping.
- **CORDEX EUR-11 vs EUR-44 vs EUR-22.** Different domains, different grids; not interchangeable.
- **ISIMIP variable shortlist.** ISIMIP bias-adjusts a small set of variables (`tas`, `tasmin`, `tasmax`, `pr`, `rsds`, `rlds`, `huss`, `hurs`, `sfcwind`, `ps`). If a downstream model needs a variable outside this set (e.g., wind components, soil moisture), ISIMIP is not the right family.

## References

Resolve citation keys in `bibliography.md`.
