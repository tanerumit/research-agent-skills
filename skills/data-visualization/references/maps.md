# Maps

Load when the figure is a map: a study-area or basin map, a station network, a choropleth, or a gridded field. The rules do not depend on the toolkit. `python-plotting` renders with Matplotlib and Cartopy, `ggplot2` supplies scales and themes around `geom_sf()`, and `qgis` executes a layout. `python-geospatial` owns reprojection, masking, and nodata; this reference assumes the data are already correct. For elevation and other shaded surfaces, also load `terrain.md`.

## Procedure

1. State whether the reader needs to locate a feature, compare areas, measure a distance or read a value. For comparisons across areas, choose the quantity the decision requires. To plan evacuation capacity, map the number of residents exposed. To compare the share exposed, divide by each area's resident population and label the legend “Residents exposed (%)”.
2. Choose the projection from that, and record it and its distortion in the caption or the code.
3. Rank the layers before styling anything.
4. Choose colour and class breaks with `colour-and-classes.md`.
5. Add only the furniture that does work.
6. Apply the legibility rules.
7. Inspect the exported file at its final physical size. Furniture failures appear at print scale and vanish in an enlarged preview.

## Projection

Choose from what the map must preserve, not from how the data are stored.

| The reader will | Preserve | Typical choice |
|---|---|---|
| Compare sizes: catchment areas, land cover, choropleth density | Area | An equal-area projection |
| Recognise shapes and coastlines, or navigate | Shape | A conformal projection |
| Read distance from one point | Distance from that point | An azimuthal equidistant projection |

`EPSG:4326` is a storage convention, not a projection choice. Plotting it directly stretches the map east–west by `1/cos(latitude)`. That is acceptable only for a small extent, or when the distortion is stated.

## Layer hierarchy

Rank layers by what the reader must trust, and encode the rank in more than one channel.

- The study boundary is the key line and takes the heaviest weight.
- Internal divides are lighter and differently dashed.
- Basemap context is lightest and desaturated.

Weight alone fails at print size, where a 0.35 pt and a 0.6 pt line look alike. Pair it with a dash pattern, a colour, or both.

## Legibility

- **Halo anything thin that sits over variable ground.** A map's background is not one colour, so contrast that works over pale terrain fails over dark. Put a contrasting stroke behind graticule labels, scale-bar numbers, station labels, internal divides, and the locator's subject mark.
- **Draw each shared boundary once.** A polygon layer draws one closed ring per feature, so every edge shared by two features is drawn twice. Two dashed strokes out of phase read as a solid line, and two semi-transparent strokes double their opacity. Merge the linework into one set of boundaries before drawing a dashed or transparent style.
- **Keep a raster's edge on its bounding geometry.** When a raster is masked through its alpha channel, any resampling resamples the alpha too, so the layer fades across the boundary and spills past the outline. Clip to the polygon itself.
- **State whether interpolation is on.** Smoothing a coarse grid invents everything between cell centres.

## Furniture

| Item | Answers | Include when |
|---|---|---|
| Scale bar | How big is this? | The reader may measure or compare distances |
| North arrow | Which way is up? | North is not up, or the audience expects one |
| Graticule | Where exactly? | Coordinates matter, or the map must be relocated |
| Locator inset | Where in the world? | The area is not recognisable alone |
| Legend | What am I looking at? | A layer's meaning is not self-evident |

A north arrow on a north-up map with labelled latitude and longitude ticks is redundant.

### Scale bar

- Compute ground distance at the bar's own location, in the map's coordinate system.
  - In projected coordinates, keep their units and account for local projection scale: coordinate distance is not always ground distance. Never apply a degrees-to-metres formula to projected metres.
  - A general method: transform trial endpoints to geographic coordinates and measure the geodesic distance on the system's ellipsoid, for example with `pyproj.Geod.inv`.
  - For a small map in degrees, `metres per degree of longitude ≈ (π R / 180) · cos(latitude)` at the bar is adequate. State the reference latitude.
- Take about a quarter of the map width and round **down** to a 1, 2, or 5 × 10ⁿ value. Rounding up can push the bar past the map edge.
- Use an even number of alternating segments, and label only the ends and the midpoint.
- Where scale varies across the map, say which location the bar describes.

### Graticule

- Choose ticks with a general "nice number" locator, not a degrees-minutes-seconds subdivider. On a sub-degree extent the latter gives 0.33, 0.36, 0.39 where the former gives 0.35, 0.40, 0.45.
- Drive the grid lines and the axis labels from one tick list, so they cannot drift apart.
- Check that the layout engine can see the toolkit's map-gridline labels. Labels drawn outside the layout system get no space reserved and are clipped silently.
- Clamp latitude to ±90. Leave longitude unclamped: a value past ±180 is a valid way to express an extent that crosses the antimeridian.
- Keep grid lines behind a map light and thin, or leave them out. A default chart grid makes the map read as a plot of coordinates.

### Locator inset

- **Window.** Size it from the subject, not from a fixed value. A fixed window that frames a small catchment against its coastline is filled entirely by a large one.

  ```python
  half_width = subject_span / (2 * target_fraction)   # target_fraction ≈ 0.03
  half_width = max(half_width, subject_span * 0.75)   # the subject must fit
  half_width = next(rung for rung in LADDER if rung >= half_width)   # snap up to a round width
  ```

  Snapping up errs toward more context; a narrower window can crop the coastline or border the reader orients against.
- **Subject.** Draw the real outline, which shows footprint, elongation, and orientation. Below about 2% of the inset's width an outline shows none of these and is harder to find than a mark: widen the subject's share, or use a deliberate mark. In between, a filled outline with a halo reads at sizes where an unfilled one does not.
- **Placement.** The inset is opaque and hides what it covers.
  - In a map corner, it reads at once as a window onto the map. Choose the corner from the subject's footprint.
  - In the side panel, it covers nothing and stacks with the legend and colour bar.
- **Content.** Land, sea, and borders set the frame. Filter cities by prominence, then cap their number. Expect the nearest city label to collide with the subject, and solve that with a halo on the subject, not a smaller font.

### Collisions

- Assign positions in one place, in a fixed order: north arrow first (smallest and most constrained), then the locator inset (opaque), then the scale bar (see-through).
- Pin furniture to fixed corners for a series of maps, so they can be compared. Auto-place against the subject's footprint for a single map of an unknown area.
- Items along one edge share one inset distance, derived once.

## Basemap source

Use a source that can be recovered: a recorded dataset version or an extract in the project's catalog or cache. Keep provenance, attribution, licence, and rebuild instructions in the project record. Report any live network dependency or changing source that limits reproducibility.

## Checks

- The projection preserves what the message depends on, and any direct plot of geographic coordinates is a stated choice.
- The scale bar's ground length was computed at its location, with units and distortion checked before rounding.
- Every furniture item does work.
- The locator's subject is legible at its rendered size, or a mark was chosen deliberately.
- The layer hierarchy uses at least two channels and survives greyscale.
- Shared boundaries are drawn once wherever the style is dashed or semi-transparent.
- The raster's edge coincides with its bounding geometry at full zoom.
- The basemap's source and version can be recovered.
