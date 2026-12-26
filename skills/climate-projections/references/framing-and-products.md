# Framing, scenarios and provider products

Load when naming or choosing scenarios, deciding between scenario and warming-level framing, computing a warming level, handling the high-end scenario debate, or weighing a national scenario product against a self-run ensemble. Per-family scenario coverage is in `datasets.md`.

## Scenario naming

- An SSPx-y name pairs Shared Socio-economic Pathway x with a 2100 forcing level of y W m-2 [@oneill-2016-scenariomip](bibliography.md#^oneill-2016-scenariomip). SSP forcing is generally higher than in the equivalently named RCP, so RCP and SSP pairs are not interchangeable [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).
- AR6 uses five core scenarios: the four ScenarioMIP Tier-1 scenarios (SSP1-2.6, SSP2-4.5, SSP3-7.0, SSP5-8.5) plus SSP1-1.9 [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).
- CMIP7 replaces the names with High, High-to-Low, Medium (current policies frozen as of 2025), Medium-to-Low, Low, Very Low and Low-to-Negative; its High scenario assumes policy rollback and is expected to give forcing below SSP5-8.5 [@van-vuuren-2026-scenariomip-cmip7](bibliography.md#^van-vuuren-2026-scenariomip-cmip7).
- Do not map a CMIP7 scenario onto an SSP by name; compare forcing or warming instead [@van-vuuren-2026-scenariomip-cmip7](bibliography.md#^van-vuuren-2026-scenariomip-cmip7).

## Likelihood and the high-end debate

No likelihood is attached to scenarios: AR6 treats scenario uncertainty as different in kind from geophysical uncertainty, scenarios are what-if pathways, and ScenarioMIP-CMIP7 calls plausibility a subjective judgement and attaches no probabilities ([@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021); [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition); [@schwalm-2020-rcp85](bibliography.md#^schwalm-2020-rcp85); [@van-vuuren-2026-scenariomip-cmip7](bibliography.md#^van-vuuren-2026-scenariomip-cmip7)). SSP3-7.0 and SSP5-8.5 are no-policy baselines, not "business as usual" [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).

The plausibility of the high end is **contested**:

- AR6 calls the likelihood of RCP8.5/SSP5-8.5 emissions "considered low", and ScenarioMIP-CMIP7 judges SSP5-8.5 implausible; both rest on the same commentary ([@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021); [@van-vuuren-2026-scenariomip-cmip7](bibliography.md#^van-vuuren-2026-scenariomip-cmip7)). RCP8.5-like concentrations could still be reached at lower emissions if carbon-cycle feedbacks are strong [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).
- Schwalm et al. counter that RCP8.5 matched 2005–2020 cumulative CO2 emissions within 1%, while their own figures place current-policy trajectories between RCP8.5 and RCP4.5 [@schwalm-2020-rcp85](bibliography.md#^schwalm-2020-rcp85).
- Regional programmes keep SSP5-8.5 for worst-case and risk work ([@sobolowski-2025-gcm-selection](bibliography.md#^sobolowski-2025-gcm-selection); [@katragkou-2024-euro-cordex-cmip6](bibliography.md#^katragkou-2024-euro-cordex-cmip6)).

Rule: attach no likelihood, do not call it business as usual, label its use as a high-end or stress case, and disclose why it was chosen. Do not settle the debate in a deliverable.

## Two framing axes

- **Scenario × time horizon** is the CMIP-native framing: pick a pathway and a future window and read the ensemble response. AR6 uses a 1995–2014 baseline, because 2014 ends the CMIP6 historical runs, and 20-year future periods (2021–2040, 2041–2060, 2081–2100) [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).
- **Global warming level** anchors on GSAT change relative to 1850–1900 (AR6 uses 1.5, 2, 3 and 4 °C), so results compare across scenarios and models that reach the level at different times [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).

Establish the axis before selecting data; the two select different members from the same archive, and a summary mixing them cannot be read on either axis *(practice; not source-backed)*.

## Computing a warming level

- AR6 ch4 defines crossing as the midpoint of the first 20-year period whose mean GSAT exceeds the level, and builds a 20-year climatology centred on that year; other sections of the same chapter use 21-year running means. State the window length and crossing rule, and do not combine results computed with different rules [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021).
- Fewer simulations reach higher levels, so the sample shrinks with the level; report the count per level [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021).
- Time-shift (epoch), scaling and stabilized-run approaches give qualitatively consistent patterns at a given level; pattern scaling works better for temperature than precipitation and less well at high forcing, and transient and stabilized states can differ ([@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021); [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021)).
- Separate the forced response from internal variability when comparing levels [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021).
- A warming level does not fix regional climate; aerosol forcing, transient versus stabilized warming and overshoot change regional precipitation, and impacts need supplementary information such as CO2 concentration [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).
- Models report GSAT while observations report GMST; long-term changes differ by at most 10% [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).

## Provider-curated scenario products

National services publish tailored products on top of the CMIP and CORDEX chain. KNMI'23 crosses low (SSP1-2.6-based) and high (SSP5-8.5-based) warming with a dry-summer or wet-winter regional variant (Ld, Ln, Hd, Hn), selected with stakeholders to span a wide range of outcomes; the high warming could also occur under SSP3-7.0 with high climate sensitivity [@knmi23-user-report-2023](bibliography.md#^knmi23-user-report-2023).

- Read such a set as a designed sample spanning a decision space, not as an ensemble with a sampling interpretation [@knmi23-user-report-2023](bibliography.md#^knmi23-user-report-2023).
- Record that the provider holds the model, downscaling and adjustment choices; cite its documentation for them rather than inferring [@knmi23-user-report-2023](bibliography.md#^knmi23-user-report-2023).
- Translate baselines when comparing with AR6 warming levels: KNMI'23's 1991–2020 reference was 0.9 °C above 1850–1900, so 1.5–2 °C above pre-industrial is 0.6–1.1 °C above 1991–2020 [@knmi23-user-report-2023](bibliography.md#^knmi23-user-report-2023).
- Expect 30-year means to vary through internal variability (about 10% for Dutch winter precipitation), and do not take a model's reproduction of an observed trend as proof of reliability [@knmi23-user-report-2023](bibliography.md#^knmi23-user-report-2023).
- Circulation-conditioned products like this apply the storyline approach to regional uncertainty [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).

## Distillation

Distil regional information from several lines of evidence (models, downscaling, observations) in the user's context, rather than reading one ensemble at face value [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).

- Present a single ensemble summary as one line of evidence; where a provider product, observations and a self-run ensemble disagree, report the disagreement rather than choosing the convenient line *(practice; not source-backed)*.
- State the context the numbers were distilled for; a product tuned to national policy horizons may not transfer to a catchment-scale or sub-daily decision *(practice; not source-backed)*.
- Several climatic impact-drivers depend on non-climatic factors such as river regulation, which a climate product does not carry [@ipcc-ar6-wg1-ch12-2021](bibliography.md#^ipcc-ar6-wg1-ch12-2021).
