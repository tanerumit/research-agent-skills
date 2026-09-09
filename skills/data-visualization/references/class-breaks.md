# Class Breaks

Choosing how to cut a continuous variable into classes for a choropleth,
stepped colourbar, binned heatmap, or any other binned quantitative encoding.
Load when picking a classification method or defending one.

## Why the default fails

Equal interval divides the *range* into equal parts. It says nothing about how
the data fills that range, so on a skewed variable most observations land in one
or two classes and the rest of the palette is spent on values that barely occur.
The figure then renders as one flat colour and the reader learns nothing the
palette was meant to convey ([@mgimond-statistical-maps](bibliography.md#^mgimond-statistical-maps)).

Skew is the norm, not the exception, for: elevation, population density,
income, catchment area, discharge, concentration, and anything else bounded
below by zero with a long upper tail.

## The diagnostic

Compute the share of the data (or of the *area*, for a map — see below) in each
class, then check two numbers:

| Symptom | Threshold | Reading |
|---|---|---|
| Largest class share | > ~40% | The palette is doing little work |
| Classes holding ~nothing | any | Range is spent on values that do not occur |

Either one is the signal to abandon equal interval. Both are cheap to compute
and neither requires judgement about what the distribution "looks like".

## Methods

| Method | Each class holds | Use when | Cost |
|---|---|---|---|
| Equal interval | Equal *range* | Roughly uniform data; the reader must do arithmetic between classes | Collapses on skew |
| Quantile | Equal *count* (or area) | Skewed data; maximum visual differentiation | Class widths vary, so the legend is no longer a linear scale |
| Geometric / logarithmic | Ratio-spaced range | Data spanning orders of magnitude | Reads as a log scale; needs a positive floor |
| Natural breaks (Jenks) | Minimised within-class variance | Clustered data with real gaps | Breaks are data-specific, so two figures are not comparable |
| Standard deviation | Distance from the mean | Symmetric data, deviation message | Only meaningful if roughly normal |
| Manual | Domain thresholds | A threshold carries external meaning (flood stage, air-quality band) | Must be justified, not invented |

Esri's "geometric interval" is a documented compromise for continuous skewed
data, sitting between equal interval and quantile
([@gisgeography-classification](bibliography.md#^gisgeography-classification)).

## Keep the legend readable

Quantile breaks land on arbitrary values — 6.63, 20.81, 55.86 — which reads as
false precision and is hard to hold in memory. Snap each break to a readable
value on a multiplicative ladder (1, 1.5, 2, 3, 4, 5, 6, 8 × 10ⁿ), dropping any
break that collides with its neighbour after snapping. The classes stay
near-equal in count while the legend carries numbers a reader can use.

Where snapping collapses too many breaks to leave a usable number of classes,
fall back to equal interval: three classes of exactly equal count beat seven of
equal range on paper and lose on the page.

## Class count

Four to seven classes is the practical range for a stepped encoding. Fewer than
four discards structure the palette could have shown; more than about seven
exceeds what a reader can match back to a legend swatch.

Class count and break method interact: cutting to fewer classes makes a skewed
distribution *worse* under equal interval, because the widest class absorbs more
of the data. If a brief caps the class count, that is precisely when the
break-method question becomes unavoidable.

## Spatial data: weight by area, not by cell

For a raster on a geographic (lat–lon) grid, a cell's ground area is
proportional to `cos(latitude)`. Quantile breaks computed from cell *counts* are
therefore not equal-area, and neither is the largest-class diagnostic above.
Weight by `cos(latitude)`, or compute on an equal-area projection. Negligible
over a fraction of a degree; a factor of two between 20° and 60°.

For a choropleth over polygons of unequal size, the same caution applies in
reverse: quantile breaks give each *polygon* equal weight regardless of its
area or population, which may or may not be what the message needs. Say which.

## Clipping the tail

Clipping the ramp at a high percentile rather than the maximum stops one extreme
value flattening everything else. When you clip, the end label is a **threshold,
not the extreme** — mark it with an extension arrow on the colourbar so a reader
does not read the top class boundary as the maximum.
