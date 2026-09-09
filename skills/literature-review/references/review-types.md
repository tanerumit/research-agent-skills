# Review Types and Adaptive Rigor

Choose the review type before searching. The type sets how exhaustive the
search must be, whether screening is staged and double-checked, whether formal
critical appraisal applies, and which reporting standard governs. Forcing every
review through full systematic-review machinery wastes effort; skipping it where
it belongs makes the review unreproducible.

## Selection matrix

| Type | Question | Search | Screening | Appraisal | Reporting | Solo effort |
|---|---|---|---|---|---|---|
| **Narrative** | Broad orientation; "what is known about X" | Purposive, non-exhaustive | Informal, by relevance | Optional, qualitative | None standard; state method and limits | Low–moderate |
| **Scoping** | Map breadth, concepts, and gaps; "what kinds of evidence exist" | Broad and documented, not necessarily exhaustive | Staged (title→abstract→full text); criteria pre-set | Not required (mapping, not grading) | PRISMA-ScR (scoping extension) | Moderate |
| **Rapid** | Decision-driven answer under time pressure | Targeted; restrictions declared (e.g. fewer databases, recent years) | Staged but streamlined; limitations stated | Light, with caveats | PRISMA 2020 with documented shortcuts | Moderate |
| **Systematic** | Specific, answerable question on effect or association | Exhaustive, reproducible, pre-registered | Staged, ideally dual; exclusion reasons logged at full text | Required, per study | PRISMA 2020 / ROSES | High |
| **Systematic map** | Catalogue the evidence base without synthesizing effect | Exhaustive, reproducible | Staged; coding scheme instead of effect extraction | Reliability-focused, not effect risk-of-bias | ROSES (map variant) | High |

For environmental and conservation work, ROSES is the field-native reporting
standard and explicitly covers systematic *maps*, which PRISMA does not. See
`appraisal-and-reporting.md`.

### Citation chasing and metric triage by type

Anchor-driven citation chasing and metric-weighted triage (`search-strategy.md`)
are prioritization aids, so their weight shifts with the review type:

- **Narrative, scoping, rapid** — highest payoff. Effort is bounded and reading
  order matters, so chase from anchors and let metrics rank what to read and
  recommend first.
- **Systematic, systematic map** — use citation chasing as a recall *supplement*
  (every surfaced candidate still passes the frozen criteria) and treat metrics
  only as reading-order triage. A citation threshold must never filter the
  screened pool.

## Effort calibration defaults

Solo-agent starting points for turning the intake effort answer ("a day",
"representative coverage") into concrete search parameters. Confirm them at
the intake gate as part of the protocol; adjust to the stated budget — they
are defaults, not rules.

| Type | Sources searched | Screening pool (post-dedup) | Snowball rounds | Pilot rounds |
|---|---|---|---|---|
| Narrative | 2–3 | ~50–150 records | 1 | 1 |
| Scoping | 3–4 plus gray repositories | ~150–400 | 1–2 | ≤2 |
| Rapid | 2–3, restrictions declared | ~100–300 | 1 | 1 |
| Systematic | 4+ (≥2 indexes, APIs, gray) | ~300–1,000 | to saturation | ≤2 |
| Systematic map | 4+ (≥2 indexes, APIs, gray) | ~300–1,000+ | to saturation | ≤2 |

When the user's effort budget and the type's defaults disagree, surface the
tension at the gate — shrink the question, switch review type, or accept the
cost — rather than silently under-searching the chosen type.

## Question framing by type

- **PICO / PECO** — Population, Intervention *or* Exposure, Comparator, Outcome.
  Use for intervention-effect or impact questions (e.g. "does riparian
  restoration (I) reduce stream nutrient load (O) relative to no action (C) in
  agricultural catchments (P)").
- **PCC** — Population, Concept, Context. Use for scoping reviews where the aim is
  to map a concept rather than estimate an effect.
- **SPIDER** — Sample, Phenomenon of Interest, Design, Evaluation, Research type.
  Use for qualitative or mixed-method questions (e.g. stakeholder perceptions of
  adaptation measures).
- **Concept decomposition** — for narrative reviews, break the topic into 2–4
  core concepts and their synonyms without forcing a PICO frame.

## Solo-author reality

Most reviews here are single-author. Do not claim a process you did not run:

- State "single reviewer" as a limitation wherever dual screening, dual
  extraction, or dual appraisal is the standard.
- Double-screen a random 10–20% sample to estimate the screening error rate, and
  report it. This is a defensible substitute for full dual screening.
- A narrative or scoping review is a legitimate, honest choice when an exhaustive
  systematic review is out of scope — pick the type you can actually execute well
  rather than an aspirational one you cannot.
