# Terrain

Load when tinting, shading, or classifying elevation or another continuous surface on a map.

## Elevation tint

Elevation is ordered data and takes a sequential palette.

- **Lightness changes in one direction** across the ramp, so the surface survives greyscale print and colour-vision deficiency. Test it: convert the ramp to CIE L\*, check the sign of the differences, and check that adjacent class colours differ by about 10 L\* or more.
- **Not a land-cover metaphor.** Green-to-brown ramps, such as Matplotlib's `terrain` and many GIS defaults, read as vegetation and desert. Elevation is neither.
- **Prefer a perceptually uniform ramp:** Crameri's batlow or bamako, cividis, or a viridis-family map. A hand-built ramp is acceptable only if its lightness order was tested.

Use classes when the reader must recover approximate values: a shade on a smooth ramp cannot be read back to a number, and stepped classes survive greyscale print. Use a continuous ramp when the message is the shape of the surface. `colour-and-classes.md` covers the choice of breaks, area weighting on a latitude–longitude grid, and clipping the ramp; elevation is routinely skewed, so equal interval is rarely right.

## Hillshade

- **Light from the north-west at about 45° altitude.** This is a convention that readers' relief perception is calibrated to. Reversing it makes ridges read as valleys.
- **Convert cell size to metres before computing gradients.** On a geographic grid the cell width is an angle; using degrees as metres exaggerates relief by about 10⁵ and blows out the surface.
- **Derive vertical exaggeration from the surface.** A constant tuned on an alpine catchment leaves a lowland delta featureless. Scale a high percentile of the surface's own slope distribution onto a target slope, and measure that percentile inside the study boundary: over the whole bounding box, nodata fill drags the percentile down and the exaggeration up.
- **State the exaggeration** in the caption when relief is part of the message.

## Resolution

A hillshade from a coarse grid cannot show relief that the grid does not contain. A model grid of a few hundred cells has no meaningful shading, and adding one implies detail that was never measured.

Interpolating a coarse raster makes it read as terrain by inventing everything between cell centres. That is defensible for a background layer whose values are read from a legend, and not when the figure's job is to show the model's actual resolution. State which was used.
