# Maps and gridded data

Load when drawing a map or a gridded field with Cartopy, xarray, or GeoPandas. The design choices (projection, layer hierarchy, furniture, palette, class breaks) come from `data-visualization`; the data must already be correct (`python-geospatial`). These are API patterns, checked against the Cartopy, xarray, and GeoPandas documentation in November 2026. Check the installed versions before relying on a newer argument.

## Map axes

Create a map axes by passing a Cartopy projection when the axes are created:

```python
import cartopy.crs as ccrs
import matplotlib.pyplot as plt

projection = ccrs.LambertAzimuthalEqualArea(central_longitude=10, central_latitude=50)
fig, ax = plt.subplots(
    figsize=(width_mm / 25.4, height_mm / 25.4),
    subplot_kw={"projection": projection},
    layout="compressed",
)
```

- Map panels have a fixed aspect ratio, so `layout="constrained"` can leave wide gaps between them. `layout="compressed"` closes those gaps. Inspect the saved file either way.
- In a mixed figure, give the projection per axes with `fig.add_subplot(spec, projection=...)` or `subplot_mosaic(..., per_subplot_kw={...})`, so that ordinary panels stay ordinary.

## `projection` and `transform`

`projection` is how the map is drawn. `transform` says which coordinate system the data are in. They are independent.

- **Always pass `transform`** to plotting calls on a map axes: `plot`, `scatter`, `pcolormesh`, `contourf`, `imshow`, `annotate`, and the others. Without it, Cartopy assumes the data are already in the axes' projection and draws them in the wrong place without an error.
- For data on a regular longitude–latitude grid, use `transform=ccrs.PlateCarree()`.
- For data in a projected system, build that system's Cartopy CRS, for example `ccrs.epsg(3035)`, and pass it.

```python
mesh = ax.pcolormesh(lon, lat, values, transform=ccrs.PlateCarree(),
                     cmap=cmap, norm=norm, shading="auto")
```

## Extent

```python
ax.set_extent((west, east, south, north), crs=ccrs.PlateCarree())
```

Pass `crs` explicitly. When it is left out, the numbers are read in the geodetic version of the axes' own projection, which is rarely what the caller means.

## Gridlines and labels

```python
gl = ax.gridlines(
    crs=ccrs.PlateCarree(),
    draw_labels={"bottom": "x", "left": "y"},
    xlocs=lon_ticks, ylocs=lat_ticks,
    linewidth=0.3, color="0.6",
)
```

- `draw_labels` takes `True`, `"x"` or `"y"`, a list of sides, or a mapping from side to coordinate. Naming the sides avoids labels on all four edges.
- Pass explicit `xlocs` and `ylocs` from one tick list, so that lines and labels agree. `dms=True` has no effect once the locations are given.
- Set `x_inline=False, y_inline=False` when labels should stay outside the map frame; some projections put them inline by default.
- Gridline labels are drawn by Cartopy, not by Matplotlib's axis machinery. Check in the saved file that they are not clipped at the figure edge, and reserve room if they are.

## Vector layers

For a basin layer with a known source CRS (`basins.crs`), choose either drawing path below. If the CRS is missing, establish it from the source metadata before transforming the coordinates.

```python
# 1. Reproject first, then let GeoPandas draw.
frame = basins.to_crs(projection.proj4_init)
frame.plot(ax=ax, facecolor="none", edgecolor="0.2", linewidth=0.6)

# 2. Convert to WGS84 longitude/latitude, then let Cartopy project those coordinates.
basins_lonlat = basins.to_crs("EPSG:4326")
ax.add_geometries(basins_lonlat.geometry, crs=ccrs.PlateCarree(),
                  facecolor="none", edgecolor="0.2", linewidth=0.6)
```

- `add_geometries` does not change the axes limits unless `autolim=True`. Set the extent yourself.
- For a dashed or semi-transparent boundary between adjacent polygons, draw the merged boundary lines once, for example `basins.boundary.union_all()` (`unary_union` in older GeoPandas), not one ring per polygon. `data-visualization` explains why.
- For a choropleth, `frame.plot(column=..., ax=ax, cmap=cmap, norm=norm, legend=False)` and then add the colour bar yourself, so that it can be shared and labelled.

## xarray

```python
mesh = field.plot.pcolormesh(
    ax=ax, x="lon", y="lat", transform=ccrs.PlateCarree(),
    cmap=cmap, norm=norm, add_colorbar=False, add_labels=False,
)
```

- Every xarray plot method accepts `ax=`. `figsize` and `size` create a new figure and cannot be combined with `ax`.
- Turn off the automatic colour bar and labels with `add_colorbar=False` and `add_labels=False` when the figure manages them.
- `robust=True` sets colour limits from the 2nd and 98th percentiles. That clips the ends: add colour bar extensions and say so. Do not use it when panels must share a scale; pass one `norm`.
- A bare `.plot()` picks the method from the number of dimensions: a line for one, `pcolormesh` for two, a histogram otherwise. Name the method when the result matters.
- For a curvilinear grid, name the two-dimensional coordinates: `x="lon", y="lat"`.
- Faceting with `col=`, `row=`, and `col_wrap=` returns a `FacetGrid` that owns its figure. Give it the projection through `subplot_kws={"projection": projection}`, and reach the figure through `grid.fig` for sizing and export.

## A shared colour bar across map panels

```python
norm = Normalize(vmin=shared_min, vmax=shared_max)
for ax, field in zip(axes.flat, fields):
    mesh = field.plot.pcolormesh(ax=ax, transform=ccrs.PlateCarree(), cmap=cmap, norm=norm,
                                 add_colorbar=False, add_labels=False)
fig.colorbar(mesh, ax=axes, label="Change in annual precipitation (%)", shrink=0.8, extend="both")
```

Share the bar only when every panel uses the same quantity, units, `norm`, and colormap. Use `TwoSlopeNorm` or a symmetric `Normalize` for change around zero, and `BoundaryNorm` for classes. Set `extend` to match any clipping.

## Rasters on a map

- `imshow` needs `transform` and an `extent` in that transform's coordinates, and `origin` set to match the array's row order.
- Use `interpolation="nearest"` to show a model grid as it is. State any smoothing.
- To keep a raster inside a boundary, clip it to the polygon: `mesh.set_clip_path(...)` with the boundary transformed to data coordinates, or mask the array before drawing. A resampled alpha mask fades across the boundary.
- Rasterize a dense mesh in vector output with `mesh.set_rasterized(True)`; text and lines stay vector.

## Checks specific to maps

- Each geographic layer declares the CRS of the coordinates actually passed, through `transform=` on Cartopy plotting methods or `crs=` on `add_geometries`. For layers drawn directly with GeoPandas, check that the geometry was projected to the map axes' CRS.
- The extent was set with an explicit `crs`.
- Gridline labels, the scale bar, and the inset are inside the saved canvas.
- Coastlines and borders come from a recorded source and resolution. Natural Earth layers that Cartopy downloads on first use are a network dependency: say so, or point to a local copy.
