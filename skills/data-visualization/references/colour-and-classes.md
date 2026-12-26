# Colour and class breaks

Load when choosing or replacing a palette, or when a quantity is shown in colour classes.

## Palette class

| The data are | Class | Defaults |
|---|---|---|
| Ordered or quantitative, low to high, no midpoint | Sequential | viridis, cividis, magma; Crameri batlow, lajolla; ColorBrewer Blues, YlGnBu |
| Quantitative around a meaningful midpoint | Diverging | Crameri vik, roma, broc; ColorBrewer RdBu, BrBG, PuOr |
| Unordered categories | Qualitative | Okabe–Ito; ColorBrewer Dark2, Set2 |

A mismatch misleads: a sequential palette on categories invents an order, a qualitative palette on ordered data hides one, and a diverging palette without a real midpoint invents a midpoint.

**Okabe–Ito**, the default for up to eight categories: `#000000`, `#E69F00`, `#56B4E9`, `#009E73`, `#F0E442`, `#0072B2`, `#D55E00`, `#CC79A7`. Beyond eight categories, do not extend the palette: label directly, group the categories, or use small multiples.

Never use rainbow or jet for quantitative data. Their lightness peaks in the middle, which creates false bands and a false maximum, and the ends collapse for readers with red–green colour deficiency.

## Conventions for climate and water variables

General defaults; a project's or a publisher's scheme takes precedence.

- **Temperature change:** diverging, blue for cooler and red for warmer, centred on zero.
- **Precipitation, runoff, and soil-moisture change:** diverging, brown for drier and green or blue for wetter, centred on zero.
- **Amounts** such as precipitation totals or flow: sequential, with darker meaning more.
- **Scenarios:** one fixed colour per scenario across every figure in a document. The IPCC AR6 visual style guide defines colours for the SSP scenarios; use them when the audience expects them. The high-forcing scenarios are close in hue, so add direct labels or line types.
- **Observations:** black or dark grey, so that they stay distinct from any model colour.

## Checks on a palette

- **Sequential:** lightness changes in one direction across the range.
- **Diverging:** each side orders by distance from the midpoint, and the midpoint is labelled. The two sides may share lightness, so the sign needs a second cue (labels or contours) to survive greyscale.
- **Qualitative:** the categories stay distinguishable under a colour-deficiency simulation and at the size of the marks. Thin lines and small points lose colour differences first.

A toolkit's default palette is not a verified choice, and a "colour-blind safe" label is a starting point. Check the rendered figure.

## Class breaks for binned colour

Before choosing a method:

1. Keep thresholds that carry outside meaning, such as a flood stage or a quality band, exact.
2. Use one break list across panels, scenarios, or states that are compared. Breaks recomputed per panel hide absolute differences.
3. Only then look at how many values, or how much area, fall in each class. A crowded or an empty class is not a failure under a shared scale. Change the method only when discretionary breaks hide variation the reader needs.

| Method | Each class holds | Use when | Cost |
|---|---|---|---|
| Equal interval | Equal range | Roughly uniform data; the reader does arithmetic between classes | On skewed data most values fall in one or two classes |
| Quantile | Equal count or area | Skewed data; relative rank is the message | Class widths vary, so the legend is not a linear scale |
| Geometric or logarithmic | Ratio-spaced range | Data spanning orders of magnitude | Needs a positive floor |
| Natural breaks (Jenks) | Minimum within-class variance | Clustered data with real gaps | Breaks are specific to the data, so figures are not comparable |
| Standard deviation | Distance from the mean | Roughly symmetric data and a deviation message | Meaningless on skewed data |
| Manual | Domain thresholds | A threshold has outside meaning | Must be justified, not invented |

Skew is normal for discharge, catchment area, concentration, population density, and anything bounded below by zero with a long upper tail. Equal interval is the wrong default for these.

**Readable breaks.** Discretionary breaks such as 6.63 and 20.81 suggest false precision. Snap each to a readable value on the ladder 1, 1.5, 2, 3, 4, 5, 6, 8 × 10ⁿ, and drop a break that collides with its neighbour. Never snap a threshold that has outside meaning.

**Class count.** Four to seven classes is a good starting range. A binary decision or a few domain bands can justify fewer. More than about seven makes matching colours to the legend hard.

**Area weighting.** On a latitude–longitude grid, a cell's area is proportional to the cosine of its latitude. Quantile breaks from cell counts are therefore not equal-area. Weight by the cosine, or compute on an equal-area projection; the difference is a factor of two between 20° and 60°. For polygons of unequal size, quantile breaks weight each polygon equally; say whether that is intended.

**Clipping.** Clipping the ramp at a high percentile stops one extreme value flattening the rest. The end label is then a threshold, not the maximum: mark it with an extension arrow on the colour bar.
