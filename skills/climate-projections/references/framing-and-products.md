# Framing axes and provider-curated products

Load when deciding whether an analysis is framed by forcing scenario or by global warming level, or when weighing a national/provider scenario product against a self-run ensemble. This file does **not** carry the RCP and SSP-RCP taxonomy or the CMIP6 Tier-1 sets — those live in `datasets.md`; consult it for which scenarios exist in which family.

## Two framing axes

An impact question can be anchored on either axis, and the choice governs how the ensemble is subset and how results are reported.

- **Scenario × time horizon** — the CMIP-native framing: pick a forcing pathway and a future window (e.g. 2041–2070), and read the ensemble response. This is what the dataset families in `datasets.md` are organised around.
- **Global warming level (GWL)** — anchor on a level of global warming rather than a calendar period, so results are comparable across scenarios and models that reach that level at different times. KNMI'23 uses AR6 global warming levels this way, crossing a high/low warming level with a wet/dry circulation regime [@knmi23-user-report-2023](bibliography.md#^knmi23-user-report-2023).

Establish which axis the question uses before selecting data. A GWL-framed question and a horizon-framed question select different members from the same archive, and mixing the two produces summaries that cannot be interpreted on either axis. Executing a GWL-based subset — the time-shift segment selection, the per-model 1850–1900 reference, the ensemble-membership accounting, and the cases where a warming level is the wrong axis — is covered under *Warming-level framing* in this skill's `background` article.

## Provider-curated scenario products

National meteorological services increasingly publish tailored scenario products on top of the CMIP/CORDEX chain, so users need not repeat the downscaling and bias-adjustment steps themselves.

KNMI'23 is the representative example: four corner-point scenarios (Hd, Hn, Ld, Ln) combining a high or low global warming level with a wet or dry circulation regime, anchored to AR6 global warming levels and derived by downscaling and bias-adjusting selected CMIP6 runs to the Netherlands' station and gridded observation base. Per-scenario tables carry curated values for temperature, precipitation, evaporation, humidity, wind, and drought indices [@knmi23-user-report-2023](bibliography.md#^knmi23-user-report-2023).

- Read a corner-point set as a *designed sample*, not an ensemble. It is intended to span the relevant decision space, not to estimate probabilities across it, so member counts and spreads carry no sampling interpretation [@knmi23-user-report-2023](bibliography.md#^knmi23-user-report-2023).
- Record that adopting a provider product transfers the upstream choices rather than removing them. Model selection, downscaling method, and bias-adjustment reference become provider responsibilities and stop being visible to the user; cite the provider's own documentation for them rather than inferring [@knmi23-user-report-2023](bibliography.md#^knmi23-user-report-2023).
- Treat provider products and raw CMIP/CORDEX/ISIMIP output as complements. A workflow may use a national product as a sanity benchmark while running its own change-factor pipeline on a wider ensemble.

## Distillation

AR6 WG1 Ch 10 frames curated regional products as part of the **distillation** of regional climate information: synthesising multiple lines of evidence — models, downscaling, observations — with explicit user-context co-production, rather than reading a single ensemble at face value [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).

Two operational consequences:

- Present a single ensemble summary as one line of evidence, not as the regional climate answer. Where a distilled product, an observational record, and a self-run ensemble disagree, report the disagreement rather than selecting the convenient line.
- State the user context the numbers were distilled for. A product tuned to national policy horizons may not transfer to a catchment-scale or sub-daily decision without re-deriving from the underlying ensemble.

## Emerging: AI emulators

Machine-learning emulators of the GCM itself are an active strand. ACE (AI2 Climate Emulator) is a 200M-parameter autoregressive emulator trained on a 100-km global atmospheric model; the authors report stable 100-year simulations, near-conservation of column moisture without explicit constraints, and roughly 100× wall-clock and energy speedup over the reference physics model [@watt-meyer-2023-ace](bibliography.md#^watt-meyer-2023-ace).

Treat emulators as emerging tooling rather than a production input. The relevance is ensemble size: if stability and physical consistency keep improving, emulators could enlarge ensembles well past what physics-based GCMs afford, which bears directly on the SMILE scarcity discussed in `ensembles-uncertainty.md` [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition). Processing rules in this skill still target physics-based CMIP/CORDEX/ISIMIP output.

## References

Resolve citation keys in `bibliography.md`.
