# Dataset families

Load when a task touches a specific projection dataset family: its generation, resolution, scenarios and periods, adjustment status, access route or licence. Facts from provider pages were read on 2026-11-18 and age quickly; recheck the provider page before relying on a status, licence or access detail. "Not documented" means the pages and papers read did not state it, not that the property is absent.

## Compare at a glance

Sources for each cell are cited in the family notes below.

| Family | Status (as of 2026-11-18) | Resolution | Scenarios and periods | Adjusted at source? | Licence |
|---|---|---|---|---|---|
| CMIP5 | Fifth phase, for AR5 | Not documented | RCP2.6, 4.5, 6.0, 8.5 | No | Unrestricted, with acknowledgement |
| CMIP6 | Sixth phase, for AR6; complete | Native, by model | Historical 1850–2014; SSPs 2015–2100, a few to 2300 | No | CC BY 4.0 |
| CMIP7 | Continuous design; archive filling | Not documented | Historical to 2021; H, HL, M, ML, L, VL, LN | No | Not documented |
| CORDEX (CMIP5-driven) | 14 domains | 0.44°, 0.22°; 0.11° for Europe | Evaluation, historical, RCP2.6, 4.5, 8.5 | No (adjusted stream exists separately) | CDS: commercial use allowed with two exceptions |
| CORDEX-CMIP6 (EURO-CORDEX) | Archives filling | EUR-11 (0.11°) | ERA5 evaluation 1979–2021; historical 1950–2014; SSPs to 2100 | No | Not documented |
| HighResMIP | CMIP6-endorsed; PRIMAVERA runs complete | Standard and enhanced (values not documented) | 1950–2050, extendable to 2100 | No | CMIP6 terms |
| ISIMIP3b | Superseded as current round by ISIMIP4 | 0.5° daily | Historical 1850–2014; SSP1-2.6, 3-7.0, 5-8.5 | Yes, W5E5 v2.0 | Not documented |
| ISIMIP3a | Observation-driven historical round | 0.5° daily | 1901–2025, no future | Observational forcing | Not documented |
| ISIMIP4b | Current round (launched August 2026) | 0.5° | Historical 1850–2021; future 2022–2100 | Yes, ERA5 | Not documented |
| NEX-GDDP-CMIP6 | Released 2021 | 0.25° daily | Historical 1950–2014; SSP1-2.6, 2-4.5, 3-7.0, 5-8.5 to 2100 | Yes, GMFD | CC BY-SA 4.0 |
| CHELSA | Kilometre-scale climatologies | Not documented for CMIP6 products | Not documented | Not documented | Not documented |
| MMLEA (large ensembles) | v1 and v2 archives | v2 on a common 2.5° grid | Not documented | No | Not documented |
| KNMI'23 | National, 2023 | About 10 km | Ld, Ln, Hd, Hn; 30-year periods to 2150 | Provider-processed | Not documented |
| UKCP18 | National; recommended while UKCI is developed | 60 km, 12 km, 2.2 km | Not documented | Not documented | Not documented |
| CH2018 / Climate CH2025 | CH2018 succeeded by CH2025 | Not documented | By warming level; reference 1991–2020 | Not documented | Free for all applications |

## Global model archives

- **CMIP5.** Fifth phase, for AR5; RCP2.6, 4.5, 6.0 and 8.5 ([@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021); [@pcmdi-cmip5-overview](bibliography.md#^pcmdi-cmip5-overview)). Use has been unrestricted since the May 2020 terms update, conditional on acknowledging providers (read 2026-11-18) [@pcmdi-cmip5-terms](bibliography.md#^pcmdi-cmip5-terms).
- **CMIP6.** DECK plus a 1850–2014 historical run all models perform; ScenarioMIP Tier 1 is SSP1-2.6, 2-4.5, 3-7.0 and 5-8.5 with one simulation each, and AR6 adds SSP1-1.9 as a core scenario ([@eyring-2016-cmip6](bibliography.md#^eyring-2016-cmip6); [@oneill-2016-scenariomip](bibliography.md#^oneill-2016-scenariomip); [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021)). One historical member was required and three encouraged, so member counts differ by model [@eyring-2016-cmip6](bibliography.md#^eyring-2016-cmip6). Files are CF-compliant netCDF, one variable per file, with DRS file names; `variant_info` can be wrong, and ES-DOC is the reference for member differences [@pcmdi-cmip6-data-users](bibliography.md#^pcmdi-cmip6-data-users). Licence CC BY 4.0 for all groups since October 2022, and the per-model licence page supersedes a file's `license` attribute (read 2026-11-18) [@pcmdi-cmip6-terms](bibliography.md#^pcmdi-cmip6-terms).
- **CMIP7.** Continuous structure with an Assessment Fast Track; historical forcing to 2021; most scenario runs CO2-emissions-driven (`esm-scen7-*`), with concentration-driven `scen7-*` variants ([@dunne-2025-cmip7](bibliography.md#^dunne-2025-cmip7); [@van-vuuren-2026-scenariomip-cmip7](bibliography.md#^van-vuuren-2026-scenariomip-cmip7)). Emissions-driven runs add carbon-cycle uncertainty and simulated CO2 can drift from observations [@van-vuuren-2026-scenariomip-cmip7](bibliography.md#^van-vuuren-2026-scenariomip-cmip7). Distribution through ESGF is planned [@dunne-2025-cmip7](bibliography.md#^dunne-2025-cmip7).
- **HighResMIP.** CMIP6-endorsed high-resolution MIP; PRIMAVERA runs complete and mostly published; 1950–2050, extendable to 2100, in atmosphere-only and coupled tiers; served through ESGF under CMIP6 terms (read 2026-11-18) ([@ceda-highresmip](bibliography.md#^ceda-highresmip); [@pcmdi-cmip6-terms](bibliography.md#^pcmdi-cmip6-terms)).
- **Large ensembles (MMLEA).** v1 holds up to seven CMIP5-class SMILEs, v2 holds 18 models remapped to a common 2.5° grid; served from the NSF NCAR Geoscience Data Exchange (read 2026-11-18) [@ncar-mmlea](bibliography.md#^ncar-mmlea). The CMIP5-era SMILEs represent CMIP5 diversity reasonably for the targets tested; check representativeness before generalizing [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition).

## Regional model archives

- **CORDEX (CMIP5-driven).** Regional downscaling over 14 domains; CORDEX-CORE downscales a common GCM set at 12–25 km [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021). On the CDS: 0.44° and 0.22° on most domains and 0.11° for Europe and the Mediterranean; evaluation (ERA-Interim), historical and RCP2.6, 4.5, 8.5 runs; raw RCM output, with bias-adjusted submissions as a separate stream; commercial use allowed except BOUN-RegCM4-3 (Central Asia, MENA) and RU-CORE-RegCM4-3 (South-East Asia) (read 2026-11-18) ([@c3s-cds-cordex](bibliography.md#^c3s-cds-cordex); [@cordex-cmip5-data](bibliography.md#^cordex-cmip5-data)). The CNRM-CM5 member used was renamed from r8i1p1 to r1i1p1 before distribution, and member selection was rarely documented [@sobolowski-2025-gcm-selection](bibliography.md#^sobolowski-2025-gcm-selection).
- **CORDEX-CMIP6 (EURO-CORDEX).** Evaluation runs driven by ERA5 (1979–2021), historical 1950–2014, SSP scenarios 2015–2100; EUR-11 mandatory, 0.22° optional and outside the balanced design; nine GCMs and seven RCMs suggested for a balanced matrix; SSP1-2.6 and SSP3-7.0 first, then SSP2-4.5 and SSP5-8.5, with priorities stated not to be likelihoods [@katragkou-2024-euro-cordex-cmip6](bibliography.md#^katragkou-2024-euro-cordex-cmip6). New runs carry time-varying aerosols that most earlier EURO-CORDEX runs lacked, which matters when comparing GCM and RCM trends [@katragkou-2024-euro-cordex-cmip6](bibliography.md#^katragkou-2024-euro-cordex-cmip6).

## Adjusted and downscaled products

- **ISIMIP3b.** Five GCMs (GFDL-ESM4, IPSL-CM6A-LR, MPI-ESM1-2-HR, MRI-ESM2-0, UKESM1-0-LL); piControl, historical 1850–2014, SSP1-2.6, 3-7.0, 5-8.5, and pre-industrial 1601–1849 for group I; bias-adjusted with ISIMIP3BASD v2.5 against W5E5 v2.0 over 1979–2014 and statistically downscaled to 0.5°, preserving trends per quantile [@frieler-2026-isimip3b](bibliography.md#^frieler-2026-isimip3b). Two of the five have ECS above the AR6 likely range (IPSL-CM6A-LR, UKESM1-0-LL); express impacts against global warming to harmonize [@frieler-2026-isimip3b](bibliography.md#^frieler-2026-isimip3b). ISIMIP4 replaced it as the current round in August 2026 (read 2026-11-18) [@isimip-protocols](bibliography.md#^isimip-protocols).
- **ISIMIP3a.** Observation-driven historical round (GSWP3-W5E5, 1901–2025, obsclim and counterclim); no future projections (read 2026-11-18) [@isimip-input-data](bibliography.md#^isimip-input-data).
- **ISIMIP4b.** Current round since August 2026: historical 1850–2021 and future 2022–2100 from UKESM1-3-LL CMIP7 experiments, adjusted with ISIMIP3BASD v4.0.0 against ERA5; more CMIP7 models and an overshoot scenario to follow (read 2026-11-18) ([@isimip-protocols](bibliography.md#^isimip-protocols); [@isimip-input-data](bibliography.md#^isimip-input-data)). ISIMIP data licence not documented; the terms page restricts sharing of workspace data (read 2026-11-18) [@isimip-terms](bibliography.md#^isimip-terms).
- **NEX-GDDP-CMIP6.** 35 CMIP6 models, one variant each and not always r1i1p1f1 (e.g., CESM2 r4i1p1f1); nine variables with gaps per model; daily BCSD against GMFD 1960–2014; assumes fixed relative spatial patterns, adds no information beyond resolution and bias correction, preserves temperature trends through a running mean and may underestimate local extremes [@thrasher-2022-nex-gddp-cmip6](bibliography.md#^thrasher-2022-nex-gddp-cmip6). Served by NASA NCCS (THREDDS, OPeNDAP) and the AWS S3 Open Data registry (read 2026-11-18) [@nccs-nex-gddp-cmip6](bibliography.md#^nccs-nex-gddp-cmip6).
- **CHELSA.** Kilometre-scale climatologies and derived products (bioclimatic variables, drought indices, palaeo); its CMIP6 page returned 404, so future-product properties are not documented here (read 2026-11-18) [@chelsa-home](bibliography.md#^chelsa-home).

## National products

- **KNMI'23 (Netherlands).** Four scenarios crossing SSP1-2.6- and SSP5-8.5-based warming with a dry-summer or wet-winter variant; 30-year periods around 2050, 2100 (2086–2115) and 2150 against 1991–2020; RACMO2 driven by EC-Earth3 at about 10 km; methods in the provider's scientific report [@knmi23-user-report-2023](bibliography.md#^knmi23-user-report-2023).
- **UKCP18 (UK).** Recommended dataset while UK Climate Information is developed; probabilistic projections over land, global 60 km, UK 12 km and 2.2 km convection-permitting (read 2026-11-18) [@metoffice-ukcp](bibliography.md#^metoffice-ukcp).
- **CH2018 / Climate CH2025 (Switzerland).** CH2025 succeeds CH2018, is organized by global warming levels with reference period 1991–2020, and is freely available for all applications (read 2026-11-18) [@meteoswiss-ch-scenarios](bibliography.md#^meteoswiss-ch-scenarios).

## Access routes

ESGF serves CMIP and CORDEX (Metagrid web application in beta; data nodes moved to esgf-docker after the November 2023 deprecation); the Copernicus CDS serves CMIP6 and CORDEX subsets with server-side subsetting; Pangeo and the ESGF Cloud Data Working Group maintain cloud catalogues (read 2026-11-18) ([@esgf-home](bibliography.md#^esgf-home); [@c3s-cds-cmip6](bibliography.md#^c3s-cds-cmip6); [@pangeo-cmip6-cloud](bibliography.md#^pangeo-cmip6-cloud)). Errata for CMIP6 are logged in the ES-DOC Errata Service [@pcmdi-cmip6-data-users](bibliography.md#^pcmdi-cmip6-data-users).

## Cross-family checks

Report the regridding method; use conservative remapping for fluxes such as precipitation and runoff and bilinear for smooth fields, and align calendars when regridding [@katzenberger-2026-mme-guidelines](bibliography.md#^katzenberger-2026-mme-guidelines).

The checks below are practice; no cited source states them.

- **Calendars.** Model calendars include `noleap` and `360_day`, and an RCM run follows its driver's calendar. Group with the native calendar, integrate rates over interval durations and aggregate accumulations without treating them as rates. Convert only when a consumer requires it, documenting date alignment and missing dates and verifying totals; follow `python-geospatial`'s calendar procedure.
- **Units.** Raw CMIP and CORDEX `pr` is a flux; adjusted products may ship flux or depth per variable. Confirm from the `units` attribute, not the family.
- **Longitude.** Global output is often 0–360° while regional data are −180–180°; roll before clipping or joining.
- **CORDEX domains.** EUR-11, EUR-22 and EUR-44 are different grids and not interchangeable.
- **Variable coverage.** Adjusted products cover a short variable list; confirm that every variable a downstream model needs is present before choosing the family.
