# Chart forms

Load when choosing a chart form, or when more than one form fits.

## Form by question

| The figure answers | Preferred forms |
|---|---|
| How large is each category? | Bar plot, dot plot |
| What is the ranking? | Ordered bar or dot plot, slope chart |
| What share of the whole? | Single stacked bar; a pie only for two or three large fractions |
| How do shares compare across groups? | Stacked bars for composition, grouped bars for the parts |
| How is one variable distributed? | Histogram, density plot, empirical cumulative distribution |
| How do distributions compare? | Box plot, violin plot, strip plot; show the points when there are few |
| How does it change over time? | Line plot for a continuous signal, columns for discrete totals |
| How are two variables related? | Scatter plot, with a fitted line only if a trend is claimed |
| How far from a reference? | Diverging bars, dumbbell plot |
| How do two categorical variables combine? | Heatmap |
| How does a result vary over two drivers? | Heatmap or contour surface |
| Where? | A map: `maps.md` |

## Which encoding reads most accurately

For a quantity, from most to least accurate: position on a common scale, position on separate aligned scales (small multiples), length, angle, area, colour lightness, colour hue. Put the quantity the message depends on at the top of that list. Use area, angle, and colour for magnitude only when an overview matters more than a precise reading, or the form forces it, as on a map.

For categories, separate panels distinguish best, then hue, then shape.

## Baselines

- **Bars, stacked bars, filled areas:** start at zero. A bar may start at a named reference when the difference itself is what is plotted.
- **Dot, line, and scatter plots:** no zero requirement. Restrict the axis to the data range when that makes the comparison readable.
- **Log scale:** use position (dots or lines), not bar length, for amounts. A bar on a log axis is honest only for a ratio to a named reference, starting at one. Never stack on a log axis.

A truncated bar axis turns a 5% difference into what looks like 50%. Restore zero, or change to a dot plot.

## Figures in hydrology, climate, and stress testing

General defaults; a project's own conventions take precedence.

| Figure | Default design | State on the figure or in the caption |
|---|---|---|
| Streamflow time series | Line. Log y-axis when low flows matter or flow spans orders of magnitude; linear when peaks or volumes are the message | Time step, units, gauge or outlet, period |
| Rainfall with flow | Two stacked panels on one shared time axis. An inverted rainfall axis above the hydrograph only when the timing between them is the message | Units of both; that the rainfall axis is inverted |
| Observed against simulated | Observed in black or dark grey, simulated in colour, on shared axes. Add a residual panel when bias matters, or a 1:1 scatter for a long record | Calibration and evaluation periods, marked on the time axis |
| Flow duration curve | Exceedance probability on x, flow on a log y-axis | Period, time step, and whether the probability axis is linear or a normal-probability scale |
| Seasonal regime | Monthly median or mean in the order of the hydrological year, with a band for the spread between years | Which month starts the year; what the band is |
| Extremes and return levels | Return period on a log or Gumbel-reduced x-axis; observations as points at their plotting positions; the fitted curve with a confidence band | Distribution, fitting method, plotting-position formula, record length |
| Climate-change signal | Change against a named baseline, on a diverging scale centred on zero | Baseline and future periods; absolute or percent |
| Scenario comparison | Small multiples by scenario with shared axes, ordered from low to high forcing; one colour per scenario throughout the document | Scenario names in full on first use |
| Stress-test response surface | Heatmap or filled contours of a performance metric over two stressors, such as changes in temperature and precipitation. Draw the acceptability threshold as a labelled contour, mark the no-change point, and overlay projections as points | The metric and its threshold, the stressor ranges, what the overlaid points are |
| Trade-offs across objectives | Parallel coordinates, with all axes oriented so that the same direction is better | The preferred direction; any axis that was reversed |

An adaptation pathways map is a diagram, not a data figure: `diagram-design`.

## A third variable

Use small multiples, colour, or direct labels. Do not use 3D bars, 3D pies, or perspective scatter plots: the projection destroys the position reading. Avoid two different y-axes on one panel; the apparent relationship between the two series depends entirely on how the axes were scaled.

## Time spacing

When the reader compares rates of change, position observations by elapsed time. The gap from 1990 to 2000 should occupy ten times the width of the gap from 2000 to 2001. Equally spaced categories are appropriate when the comparison is by survey wave or named season. Label those categories explicitly.

## Missing data

- Break a line at a gap. Do not join across it.
- Give masked or unavailable cells in a heatmap or map one neutral colour that is outside the palette, and put it in the legend.
- Say in the caption why data are missing, when that affects the reading.
