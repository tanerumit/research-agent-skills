# Terrain Representation

Hypsometric tinting, hillshading, and the honesty limits of both. Load when
shading, tinting, or classifying a continuous surface such as elevation.

## Hypsometric tinting

Elevation is ordered quantitative data, so it takes a **sequential** palette.
Two properties matter more than the hue:

- **Monotonic lightness.** Lightness must fall (or rise) without reversal across
  the ramp, so the surface survives greyscale print and every dichromacy. Verify
  it rather than assuming: convert the ramp to CIE L\*, check the sign of the
  differences, and check that adjacent *class* colours differ by enough L\* to
  separate — about 10 is a practical floor.
- **Not a land-cover metaphor.** Green-to-brown ramps (Matplotlib's `terrain`,
  many GIS defaults) read as vegetation and desert, which elevation is not. A
  low green means "low", not "forested" — but readers import the metaphor.

Prefer a perceptually uniform scientific ramp — Crameri's `batlow` or `bamako`,
Cividis, or a Viridis-family map — over an ad-hoc gradient
([@crameri-2020](bibliography.md#^crameri-2020)). Where the environment cannot
supply one, a hand-built ramp is acceptable **if** its monotonic lightness is
tested, not asserted.

Classify rather than leaving the ramp continuous when the reader must recover
approximate values: a reader cannot resolve a shade back to a number off a
smooth ramp but can off a class, and stepped classes survive greyscale print
that a continuous ramp turns to mush. Continuous is right when the message is
the shape of the surface rather than its values.

For **which** class breaks, use `data-visualization`'s class-break rule. The
short form: equal interval on a skewed surface concentrates most of the area in
one class, and elevation is routinely skewed — a lowland basin with a single
ridge, an alpine catchment with a valley floor.

## Weighting classes by area, not by cell

On a geographic (lat–lon) grid, a cell's ground area is proportional to
`cos(latitude)`. Quantile or "equal-area" class breaks computed from cell
*counts* are therefore not equal-area, and neither is any test of how much of
the surface falls in each class. Weight by `cos(latitude)`, or compute breaks on
an equal-area projection.

Negligible over a fraction of a degree; a factor of two between 20° and 60°.
Weight by default rather than deciding per map.

## Hillshading

Illuminate from the **north-west at about 45° altitude**. This is a convention,
not physics — the sun never sits in the north over most inhabited latitudes —
but readers' relief perception is calibrated to it, and reversing it makes
ridges read as valleys ([@imhof-2007](bibliography.md#^imhof-2007)).

**Convert cell size to metres before computing gradients.** On a geographic
grid, a cell's `dx` is an angle; feeding degrees to a gradient that expects
metres exaggerates relief by roughly 10⁵ and produces a uniformly blown-out
surface.

**Derive vertical exaggeration from the surface, not from a constant.** A factor
tuned on an alpine catchment renders a lowland delta featureless, and one tuned
on the delta blows out the alps. Scale the surface's own slope distribution — a
high percentile of it — onto a target slope, and measure that percentile inside
the study boundary: measuring over the whole bounding box lets nodata fill drag
the percentile down and the exaggeration up, so the same area shades differently
depending on how rectangular it happens to be.

State the exaggeration in the caption when relief is part of the message.

## Resolution honesty

A hillshade computed from a coarse grid cannot show relief the grid does not
contain. A model grid of a few hundred cells has no meaningful shading, and
adding one implies detail that was never measured.

Interpolating a coarse raster (`bilinear`, `bicubic`) makes it read as terrain
by inventing everything between cell centres. This is a defensible presentation
choice for a *background* layer whose values the reader reads off a legend
rather than off the pixels — and it is not defensible when the figure's job is
to show the model's actual resolution. Either way, state which was used.

When the raster is masked to a boundary through its alpha channel, interpolation
resamples the alpha too and the layer fades *across* the boundary. Clip to the
bounding polygon so the edge stays where the geometry puts it.

## Clipping the ramp

Clipping the top of the distribution (a high percentile rather than the maximum)
stops one extreme cell flattening the rest of the surface to a single colour.
When the ramp is clipped, the bar's end label is a **threshold, not the
maximum** — say so with an extension arrow on the colourbar. Cells beyond the
clip still render, in the end class; silently letting a reader believe the top
label is the peak is the failure to avoid.
