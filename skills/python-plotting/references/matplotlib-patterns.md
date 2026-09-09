# Matplotlib publication patterns

Load this reference when implementing or revising figure code. Replace the
example dimensions, labels, and data with the target figure's actual contract.

## Single or multi-panel skeleton

```python
from collections.abc import Mapping
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
import numpy as np

MM_PER_INCH = 25.4
FIGURE_WIDTH_MM = 180.0
FIGURE_HEIGHT_MM = 95.0

STYLE: Mapping[str, object] = {
    "font.family": "sans-serif",
    "font.size": 8,
    "axes.labelsize": 8,
    "axes.titlesize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
    "axes.linewidth": 0.6,
    "lines.linewidth": 1.0,
}


def draw_timeseries(ax: Axes, x: np.ndarray, y: np.ndarray) -> None:
    ax.plot(x, y, color="#0072B2")
    ax.set(
        xlabel="Time (days)",
        ylabel="Discharge (m³ s⁻¹)",
        title="Observed hydrograph",
    )
    ax.spines[["top", "right"]].set_visible(False)


def build_figure(x: np.ndarray, y: np.ndarray) -> Figure:
    width = FIGURE_WIDTH_MM / MM_PER_INCH
    height = FIGURE_HEIGHT_MM / MM_PER_INCH

    with plt.rc_context(STYLE):
        fig, axes = plt.subplot_mosaic(
            [["hydrograph", "distribution"]],
            figsize=(width, height),
            layout="constrained",
        )

        draw_timeseries(axes["hydrograph"], x, y)
        axes["distribution"].hist(
            y,
            bins="auto",
            color="#56B4E9",
            edgecolor="white",
        )
        axes["distribution"].set(
            xlabel="Discharge (m³ s⁻¹)",
            ylabel="Count",
            title="Distribution",
        )

        for label, ax in zip(("a", "b"), axes.values(), strict=True):
            ax.text(
                -0.12,
                1.03,
                label,
                transform=ax.transAxes,
                fontweight="bold",
                va="bottom",
            )

    return fig


def save_figure(fig: Figure, output_stem: Path) -> tuple[Path, Path]:
    output_stem.parent.mkdir(parents=True, exist_ok=True)
    pdf_path = output_stem.with_suffix(".pdf")
    png_path = output_stem.with_suffix(".png")

    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=300)
    return pdf_path, png_path
```

Keep `rc_context()` active while artists are created: text and line properties
are resolved during construction. The resulting `Figure` remains valid after
the context exits.

## Seaborn inside a composed figure

Use axes-level functions when Matplotlib owns the layout:

```python
import seaborn as sns

fig, axes = plt.subplots(
    ncols=2,
    figsize=(180 / MM_PER_INCH, 80 / MM_PER_INCH),
    layout="constrained",
)

sns.scatterplot(data=observations, x="flow", y="error", hue="basin", ax=axes[0])
sns.boxplot(data=observations, x="scenario", y="error", ax=axes[1])
```

If a figure-level Seaborn function is the natural owner, keep the object it
returns and export through its figure:

```python
grid = sns.relplot(data=observations, x="time", y="flow", col="basin")
grid.figure.set_size_inches(180 / MM_PER_INCH, 90 / MM_PER_INCH)
grid.figure.savefig("figure.pdf")
```

## Export checks

After saving:

1. Open the PDF or SVG and confirm text remains text when zoomed.
2. Open the raster preview and inspect it at the declared physical size.
3. Confirm labels, legends, colorbars, and annotations are not clipped.
4. Check that transparent backgrounds and embedded fonts behave as required.
5. Record the output dimensions, formats, and generation command with the
   figure-producing workflow.
