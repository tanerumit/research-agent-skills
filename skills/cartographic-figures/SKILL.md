---
name: cartographic-figures
description: >
  Use when designing or revising a map figure for a paper, report, or slide:
  study-area maps, basin and catchment maps, station networks, choropleths,
  hillshade or hypsometric terrain. Trigger when north arrow, scale bar,
  locator inset, graticule, map projection choice, elevation tinting, or
  basemap appear. Invoke when a map's layer hierarchy, furniture, or legibility
  needs review. Not general chart design (`data-visualization`), Matplotlib
  mechanics (`python-plotting`), or CRS and raster data handling
  (`python-geospatial`).
theme: visualization
version: v0.1.0
---

# Cartographic Figures

## Scope

Design-layer rules for static map figures in scientific publications and
technical reports: which projection, which furniture, how to build a layer
hierarchy that survives print, and how to represent terrain honestly. Applies
during map design or revision, alongside whatever toolkit renders the output.

This skill exists because three adjacent skills each defer maps to it:
`data-visualization` defers geospatial maps, `python-plotting` defers map
projections and cartographic conventions, and `python-geospatial` covers data
handling rather than rendering.

## Non-Goals

- Use `data-visualization` for non-spatial chart form, palette class selection,
  class-break method, and the accessibility checklist. This skill inherits
  those rules rather than restating them.
- Use `python-plotting` for Matplotlib and Cartopy mechanics, figure sizing,
  multi-panel composition, and export.
- Use `python-geospatial` for CRS handling, reprojection, regridding, masking,
  nodata, and file formats. This skill assumes the data is already correct.
- Use `ggplot2` for R map rendering syntax.
- Use `scientific-slides` for how a map is placed and captioned in a deck.
- Do not specify a GIS application's interface; the rules are toolkit-agnostic.

## Operating Rules

1. **Choose the projection from what the map must preserve, not from how the
   data is stored.** Preserve area for anything a reader will compare by size
   (catchment areas, land-cover extent, choropleth density); preserve shape for
   navigation and coastline recognition; preserve distance from a point only for
   range-from-origin maps. `EPSG:4326` is a storage convention, not a
   projection choice — plotting it directly (plate carrée) stretches east–west
   by `1/cos(latitude)` and is defensible only for small extents or when the
   distortion is stated ([@snyder-1987](references/bibliography.md#^snyder-1987)).

2. **Include furniture that does work; leave out furniture that only decorates.**
   A scale bar earns its place on any map a reader may measure. A north arrow
   earns its place when north is not up, or when the audience expects one; on a
   north-up map carrying a labelled graticule it is redundant. A locator inset
   earns its place when the reader cannot be assumed to know where the area is
   ([@brewer-2016](references/bibliography.md#^brewer-2016)). Load
   `references/map-furniture.md` when placing or sizing any of these.

3. **Correct the scale bar for latitude, and round its length to a readable
   value.** A degree of longitude is `cos(latitude)` of a degree of latitude in
   ground distance, so a bar drawn as a fixed number of degrees is correct only
   at the equator. Compute the bar's ground length at the map's centre latitude,
   then round down to a 1/2/5 value so the number printed is one a reader can
   step off.

4. **Size a locator inset's window from the subject's extent, not from a fixed
   value.** Pick the window so the subject occupies a target share of the frame
   — roughly 3% reads as a shape while keeping regional context — then snap to
   a round width. A fixed window cannot serve two subjects of different sizes:
   the same span that frames a small catchment against its coastline makes a
   large one fill the inset and show no context at all.

5. **Show the subject's real geometry in the locator when it is large enough to
   read, and a mark when it is not.** A true outline carries footprint,
   elongation and orientation that a centroid dot cannot. Below roughly 2% of
   the inset's width it carries none of them and is harder to find than the mark
   it replaced — at that point either widen the subject's share (rule 4) or use
   a deliberate mark.

6. **Build an explicit layer hierarchy and encode it in more than one channel.**
   Rank layers by what the reader must trust: the study boundary is the map's
   key line and takes the heaviest weight; internal divides sit lighter *and*
   differently dashed; basemap context sits lightest and desaturated. Weight
   alone fails at print sizes where a 0.35 pt and a 0.6 pt line look alike, so
   pair it with dash pattern, colour, or both — the same redundant-coding
   principle `data-visualization` applies to categorical colour.

7. **Halo any thin line, label, or small symbol that must read over variable
   ground.** A map's background is not one colour, so contrast that works over
   pale terrain fails over dark. A contrasting stroke behind the artist fixes
   legibility without thickening it into competition with a heavier layer. This
   applies to graticule labels, scale-bar numbers, station labels, internal
   divides, and a locator's subject mark.

8. **Draw each shared boundary once.** Plotting a polygon layer's boundaries
   draws one closed ring per feature, so every edge shared by two features is
   drawn twice. Two dashed strokes at the same place with different phase
   interleave into an apparently solid line, and two semi-transparent strokes
   double their opacity — so a styling that reads correctly on the outer
   boundary reads differently on internal ones. Merge the linework before
   drawing (a union of the boundaries) when the style is dashed or transparent.

9. **Represent terrain with a monotonic-lightness ramp and a stated
   illumination.** Elevation is ordered data and takes a sequential palette
   whose lightness falls monotonically, so it survives greyscale print and
   colour-vision deficiency. Green-to-brown "terrain" ramps read as land cover,
   which elevation is not. Illuminate a hillshade from the north-west at about
   45°, the convention readers' relief perception is calibrated to — reversing
   it visually inverts ridges and valleys ([@imhof-2007](references/bibliography.md#^imhof-2007);
   [@crameri-2020](references/bibliography.md#^crameri-2020)). Load
   `references/terrain-representation.md` when shading or tinting terrain.

10. **Keep a raster's edge on the geometry that bounds it.** When a raster is
    masked to a boundary through its alpha channel, any resampling —
    bilinear, bicubic, or a viewer's own zoom — resamples the alpha too, so the
    layer fades across the boundary and visibly spills past the outline meant
    to contain it. Clip to the real polygon instead of relying on a resampled
    mask, and state whether interpolation is on: smoothing a coarse model grid
    into something that reads as terrain invents everything between cell
    centres.

11. **Vendor the basemap rather than fetching it at render time.** A figure that
    downloads tiles or coastlines when it runs carries a network dependency, an
    attribution and licence question, and a server that may re-render — so the
    figure cannot be reproduced. Commit the extract the figure needs, with its
    provenance, licence, and rebuild recipe.

## Workflow

1. State the map's single message and what the reader must be able to do with
   it — locate, compare areas, measure a distance, read a value.
2. Choose the projection from that (rule 1). Record the choice and its
   distortion in the caption or the code.
3. Rank the layers and assign the hierarchy (rule 6) before styling anything.
4. Pick the terrain or quantitative palette through `data-visualization`
   (palette class, then the three palette tests), and the class-break method
   through its class-breaks rule.
5. Place furniture (rules 2–5) using `references/map-furniture.md`.
6. Apply legibility passes: halos (rule 7), single-draw linework (rule 8),
   raster edges (rule 10).
7. Render at final physical size and inspect the output file, not a preview.
   Hand rendering mechanics to `python-plotting` or `ggplot2`.
8. Run the `data-visualization` accessibility checks (CVD simulation, greyscale)
   on the finished map.

## Verification

- Confirm the projection preserves the property the map's message depends on,
  and that any plate-carrée use is a stated choice rather than a default.
- Confirm the scale bar's ground length is computed at the map's centre
  latitude and rounded to a readable value.
- Confirm every furniture item present does work; remove any that does not.
- Confirm the locator's subject is legible at its rendered size, or that a mark
  was chosen deliberately.
- Confirm the layer hierarchy is encoded in at least two channels and survives
  greyscale conversion.
- Confirm shared boundaries are drawn once wherever the style is dashed or
  semi-transparent.
- Confirm the raster's edge coincides with its bounding geometry at full zoom.
- Confirm no layer is fetched from the network at render time.
- Inspect the exported file at final physical size; a map's furniture failures
  appear at print scale and disappear in an enlarged preview.
- Hand off to `skill-maintenance` for scoring or benchmark review of this skill.

## References

- `references/map-furniture.md` — load when placing or sizing a scale bar,
  north arrow, graticule, or locator inset, or resolving furniture collisions.
- `references/terrain-representation.md` — load when shading, tinting, or
  classifying elevation and other continuous surfaces.
- `references/bibliography.md` — load when resolving a `[@key]` citation to
  bundled metadata and a portable URL.
- `data-visualization` — palette class, the three palette tests, class-break
  method, and the accessibility checklist. Consult before styling any
  quantitative layer.
- `python-plotting` — Matplotlib and Cartopy mechanics, physical sizing, export.
- `python-geospatial` — CRS, reprojection, nodata, and raster/vector data rules.
