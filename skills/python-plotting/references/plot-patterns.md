# Plot patterns

Use native Matplotlib calls or the host project's existing helpers. The fragments below assume a supplied `ax`, plot-ready data, and an encoding chosen through `data-visualization`; they are API patterns, not complete generation scripts.

## Grouped bars

Validate one value per category per series. Align by category identity before converting labelled data to arrays. Represent missing values explicitly rather than treating them as zero. Retain every `BarContainer` when annotating groups.

```python
import numpy as np

values = np.asarray(values, dtype=float)  # rows: series; columns: categories
if values.shape != (len(series_labels), len(categories)):
    raise ValueError("Series and category labels must match the value matrix")
if not np.isfinite(values).all():
    raise ValueError("Resolve missing and nonfinite bar values before drawing")
x = np.arange(len(categories))
width = 0.8 / len(series_labels)
containers = []
for i, label in enumerate(series_labels):
    offset = (i - (len(series_labels) - 1) / 2) * width
    bars = ax.bar(x + offset, values[i], width, label=label,
                  color=colors[label], edgecolor="black", linewidth=0.5)
    containers.append(bars)
ax.set_xticks(x, categories)
ax.axhline(0, color="0.4", linewidth=0.5)
if np.all(values >= 0):
    ax.set_ylim(bottom=0)
```

Require at least one category and series before this fragment. For signed values, retain the zero reference and all positive and negative extents. Add uncertainty with explicit `yerr`; asymmetric errors have shape `(2, number_of_bars)` and contain nonnegative distances from the estimate. Use `ax.bar_label(container, padding=3)` when labels add value, then check annotation headroom after rendering. For narrowly separated scores, consider a dot-and-interval plot rather than truncating bar lengths. Hatching can supplement color; tune its density at final size. Do not assign larger edges or fonts simply because a chart uses bars.

## Lines with supplied uncertainty

When drawing individual ensemble members, Seaborn's default `lineplot` averages observations at each repeated x value and estimates a confidence interval. For complete trajectories, group by member and disable estimation:

```python
import seaborn as sns

sns.lineplot(data=flows, x="date", y="flow", units="member",
             estimator=None, errorbar=None, ax=ax)
```

If a member has missing periods, use `ax.plot()` on its full time index with NaNs at the gaps so the line breaks there. For a supplied median and quantiles, draw the median and bounds directly as below.

Validate equal-length x, estimate, lower, and upper arrays. Sort all arrays using the same x order when the scientific domain requires ordered x. Confirm lower bounds are no greater than estimates and estimates no greater than upper bounds where values are valid. Reject infinities; retain NaN gaps intentionally.

```python
line, = ax.plot(x, estimate, label=label, color=color, linestyle=linestyle)
valid = np.isfinite(estimate) & np.isfinite(lower) & np.isfinite(upper)
ax.fill_between(x, lower, upper, where=valid,
                color=line.get_color(), alpha=0.2, linewidth=0)
```

State whether the band is a confidence interval, prediction interval, ensemble range, or quantiles, including coverage and aggregation. Supply actual bounds; a `show_shadow` switch does not define uncertainty. A missing interval should produce a line without a band. Keep temporal gaps rather than dropping missing rows and drawing a continuous segment through an unobserved period.

## Time axes

Matplotlib converts `datetime`, `numpy.datetime64`, and pandas timestamps directly; pass them as they are, not as strings. A string axis is categorical and spaces every value equally.

```python
import matplotlib.dates as mdates

locator = mdates.AutoDateLocator(minticks=4, maxticks=8)
ax.xaxis.set_major_locator(locator)
ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
```

- `ConciseDateFormatter` writes short tick labels and puts the shared part, such as the year, in an offset label at the end of the axis. Check that the offset is not clipped in the saved file. Setting the rcParam `date.converter` to `"concise"` applies it to every date axis.
- For fixed ticks, use `mdates.MonthLocator`, `mdates.YearLocator`, or another rule locator with `mdates.DateFormatter`. Start a hydrological year on its own month: `mdates.YearLocator(month=10)` for an October start.
- Keep gaps. A missing period is NaN in the series, so the line breaks. Reindex to the full time step before plotting, because rows that are simply absent are joined by a straight segment.
- For a step quantity such as daily precipitation or a release decision, use `ax.step(..., where="post")` or bars with an explicit width in days, not a sloped line.
- For a log flow axis, call `ax.set_yscale("log")` and handle zero and negative values first: mask them and say so, or use `"symlog"` with a stated linear threshold.
- For panels that share time, create them with `sharex=True`, so that limits and ticks stay aligned.

## Scatter

Apply one joint mask to paired x and y, and to pointwise sizes, colors, and labels. Check nonfinite values and log-scale positivity before drawing. State how many rows were excluded when exclusions affect interpretation. Preserve aspect ratio when equal distances on the two axes have physical meaning.

For proportional bubbles, Matplotlib's `s` is marker area in points squared. For nonnegative reservoir capacities, use `ax.scatter(x, y, s=k * capacity, linewidths=0)`, with one positive scale factor `k` across panels. Draw the size-legend markers with the same shape and scale them by `k` times each labelled capacity. Doubling capacity then doubles marker area.

For dense clouds, use small markers with restrained alpha, then assess overplotting at final size. Consider hexbin or a density representation when individual points no longer resolve; that encoding choice belongs to `data-visualization`. Rasterize the point collection for very large vector files, while leaving text vector. Record any sample used for display and its seed.

## Heatmaps

Check matrix dimensions against row and column labels. Distinguish actual zero from missing values; mask missing entries and explain their visual treatment. Use nearest-cell rendering for discrete matrix cells. Use `pcolormesh` with explicit coordinates when cells have unequal spatial or temporal widths.

```python
from matplotlib.colors import Normalize

norm = Normalize(vmin=shared_min, vmax=shared_max)
image = ax.imshow(np.ma.masked_invalid(matrix), cmap=cmap, norm=norm,
                  interpolation="nearest", aspect="auto")
ax.set_xticks(np.arange(len(column_labels)), column_labels)
ax.set_yticks(np.arange(len(row_labels)), row_labels)
ax.figure.colorbar(image, ax=ax, label=quantity_with_units)
```

Reuse the same `norm` across comparable panels. Use `TwoSlopeNorm` for a meaningful midpoint and `LogNorm` only for positive data with a defensible log interpretation. Set a distinct bad-value color on a local colormap copy; document under/over colors and use colorbar extensions when saturation hides values. For correlation matrices, use the mathematical bounds and verify the matrix really contains correlations. A symmetric random matrix is not a synthetic correlation matrix. Annotate cells only when text fits and contrasts with each cell background.

API authority: [normalization guide](bibliography.md#^norms).
