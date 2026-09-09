# Palette decision tree

Load when picking, replacing, or assessing a palette. Used by `SKILL.md` rules 4, 5, 7. The accessibility consequences of palette choice live in `accessibility-checklist.md`; this file owns the palette-class selection and the three perceptual tests.

## Pick the palette class first

Three palette classes serve three jobs ([@wilke-2019](bibliography.md#^wilke-2019); [@brewer-harrower-colorbrewer-2.0](bibliography.md#^brewer-harrower-colorbrewer-2-0); [@crameri-2020](bibliography.md#^crameri-2020)):

| Data structure                                                                | Palette class                  | Examples                                                                                       |
|-------------------------------------------------------------------------------|--------------------------------|------------------------------------------------------------------------------------------------|
| Ordered or quantitative, varying low to high, no meaningful midpoint          | Sequential                     | Viridis family (viridis, magma, inferno, plasma, cividis); Crameri batlow, lajolla; ColorBrewer Blues / YlGnBu |
| Ordered or quantitative, varying around a meaningful midpoint                  | Diverging                      | Crameri vik, roma, broc; ColorBrewer RdBu, PiYG, BrBG                                          |
| Unordered categorical                                                          | Qualitative                    | Okabe–Ito 8-colour; ColorBrewer Dark2, Set1, Set2; Tableau 10                                  |

Reject any mismatch. A rainbow palette on quantitative data is the canonical case; a sequential palette on unordered categorical data is its mirror image (it imposes a false order on the categories).

## Three perceptual tests (apply before shipping)

Any quantitative palette ships only when it passes all three [@crameri-2020](bibliography.md#^crameri-2020).

### 1. Perceptual uniformity

Equal steps in the data correspond to equal *perceived* steps in colour. Quantified via CIEDE2000 lightness-difference measurements in CIELAB or CIECAM02-UCS space [@crameri-2020](bibliography.md#^crameri-2020). Failures of uniformity introduce up to 7 % visual distortion of the displayed data variation, which is on the same order as the effect sizes scientific figures often need to communicate.

Test: read off the colour bar at three equal-data-distance points. Do the perceived gaps look equal? If the middle gap looks bigger or smaller than the outer two, the palette fails.

### 2. Perceptual order

An observer can sequentially rank the colours from the colour bar alone, without reading the numbers. Bertin's argument that hue is not an ordered variable [@bertin-1983](bibliography.md#^bertin-1983) is precisely why hue-rotation palettes (rainbow, jet) fail this test — the colour wheel has no natural starting point or end.

Test: cover the colour-bar labels and ask "which of these two colours represents a larger value?" If the answer requires the labels, the palette fails.

### 3. Greyscale-degradability

Convert the palette to greyscale and verify the order survives. A palette that passes greyscale-degradability has a monotonic lightness gradient, which means it also survives total colour blindness (achromatopsia, ≈ 0.003 % prevalence but still a meaningful constraint) and B&W photocopying ([@crameri-2020](bibliography.md#^crameri-2020); [@wilke-2019](bibliography.md#^wilke-2019)).

Test: desaturate a screenshot of the figure or use a colour-space tool (`colorspace::desaturate()` in R; `cv2.cvtColor(..., cv2.COLOR_RGB2GRAY)` in Python). If the data still reads, the palette passes.

## Why rainbow / jet fail empirically, not aesthetically

The objection is not "rainbow looks ugly"; it is "rainbow misrepresents the data" ([@crameri-2020](bibliography.md#^crameri-2020); [@wilke-2019](bibliography.md#^wilke-2019); [@rougier-2014](bibliography.md#^rougier-2014)):

- Non-monotonic lightness — the yellow band is brightest in the middle, not at an end — fails greyscale-degradability and creates a false "high signal" in the middle of the data range.
- Hue rotation imposes artificial boundaries (sharp blue–green, green–yellow transitions) where the data is smooth.
- Red–green CVD collapses the red and green ends of rainbow palettes into the same perceived hue.
- "Perceptually improved" rainbow palettes (Google Turbo, IDL rainbow) meet perceptual order but still fail perceptual uniformity [@crameri-2020](bibliography.md#^crameri-2020).

## Named palettes (defaults worth memorising)

### Quantitative defaults

- **Viridis family.** `viridis`, `magma`, `inferno`, `plasma`, `cividis`. Perceptually uniform, perceptual order, greyscale-degradable. `cividis` is specifically tuned for deuteranopia and tritanopia [@wilke-2019](bibliography.md#^wilke-2019).
- **Scientific Colour Maps.** Crameri's `batlow`, `lajolla`, `roma`, `vik`, `broc`, `oslo`. Constructed with explicit perceptual-uniformity guarantees; published with CC BY licensing for scientific reuse [@crameri-2020](bibliography.md#^crameri-2020).
- **ColorBrewer sequential.** `Blues`, `Greens`, `YlGnBu`, `YlOrRd`. Originally designed for cartography; CVD-safety annotations on the picker [@brewer-harrower-colorbrewer-2.0](bibliography.md#^brewer-harrower-colorbrewer-2-0).

### Diverging defaults

- **ColorBrewer diverging.** `RdBu`, `PiYG`, `BrBG`, `PuOr`. Stitch two single-hue ramps at a light centre; CVD-safe annotations available [@brewer-harrower-colorbrewer-2.0](bibliography.md#^brewer-harrower-colorbrewer-2-0).
- **Crameri diverging.** `vik` (blue–red, CVD-tuned), `roma` (yellow–red–blue), `broc` (blue–white–red, climate convention) [@crameri-2020](bibliography.md#^crameri-2020).

### Qualitative defaults

- **Okabe–Ito 8-colour.** The canonical CVD-safe categorical palette: `#000000`, `#E69F00`, `#56B4E9`, `#009E73`, `#F0E442`, `#0072B2`, `#D55E00`, `#CC79A7` [@wong-2011](bibliography.md#^wong-2011). Verified under deuteranopia and protanopia; use it as the default for up to eight categories.
- **ColorBrewer qualitative.** `Dark2` (8 colours), `Set1` (9 colours), `Set2` (8 colours). `Dark2` and `Set2` are CVD-safer than `Set1`.

When more than eight categories must be distinguished, do not extend the palette. Switch to direct labelling and let colour aid rather than carry [@wilke-2019](bibliography.md#^wilke-2019).

## Common failure modes

- **Trusting software defaults.** Several major plotting packages historically defaulted to rainbow or jet. The better defaults are now available but not always selected; the toolkit's `palette = "default"` is not a verified design choice ([@rougier-2014](bibliography.md#^rougier-2014); [@wilke-2019](bibliography.md#^wilke-2019)).
- **Picking a "colour-blind safe" label without verifying.** The label is a starting point, not a proof. Verify with a CVD simulator and a greyscale conversion [@wilke-2019](bibliography.md#^wilke-2019).
- **Mismatching class to data.** Sequential on categorical (imposes false order); qualitative on ordered data (loses the ordering); diverging without a meaningful midpoint (invents a midpoint where none exists).
- **Element-size interaction.** CVD-safe palettes lose distinguishability on thin lines and small markers. Pair with redundant coding (rule 6) or enlarge the elements [@wilke-2019](bibliography.md#^wilke-2019).

## See also

- `accessibility-checklist.md` for CVD prevalence, redundant-coding patterns, and WCAG mapping.
- `chart-form-decision-tree.md` for the channel-effectiveness ranking that explains why hue is the least accurate quantitative channel.
- `bibliography.md` for full citations.
