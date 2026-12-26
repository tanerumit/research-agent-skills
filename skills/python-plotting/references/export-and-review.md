# Export and review

## Minimal complete example

This example uses explicitly synthetic data and illustrative dimensions, fonts, and resolution. Replace them with the figure's delivery contract. It implements all its own behavior; it requires only Matplotlib and NumPy.

```python
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Batch entry point, before importing pyplot.
import matplotlib.pyplot as plt
import numpy as np


def main(output_stem: Path) -> None:
    width_mm, height_mm = 160.0, 75.0  # Working example, not journal rules.
    days = np.arange(7)
    flow = np.array([4.0, 5.0, 9.0, 12.0, 8.0, 6.0, 4.0])
    style = {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.linewidth": 0.6,
        "legend.frameon": False,
        "pdf.fonttype": 42,
        "savefig.bbox": None,
    }
    output_stem.parent.mkdir(parents=True, exist_ok=True)
    with plt.rc_context(style):
        fig, ax = plt.subplots(figsize=(width_mm / 25.4, height_mm / 25.4),
                               layout="constrained")
        try:
            ax.plot(days, flow, color="#0072B2", marker="o")
            ax.set(xlabel="Time (days)", ylabel="Discharge (m³ s⁻¹)")
            ax.spines[["top", "right"]].set_visible(False)
            fig.savefig(output_stem.with_suffix(".pdf"),
                        bbox_inches=None, facecolor="white", transparent=False)
            fig.savefig(output_stem.with_suffix(".png"), dpi=300,
                        bbox_inches=None, facecolor="white", transparent=False)
        finally:
            plt.close(fig)


if __name__ == "__main__":
    main(Path("figures/synthetic-hydrograph"))
```

The explicit `savefig.bbox` setting clears inherited tight cropping. Running this example establishes file generation; visual inspection is still required. Its constants are design choices, not hand-computed expected numerical results.

## Choose formats and resolution

Use PDF or SVG for text and line art when the destination supports them. Choose PNG or TIFF when raster delivery is required; confirm backend support rather than asserting that every format is universally available. DPI controls raster resolution and rasterized artists in vector files, not the resolution of vector text and lines. Dense point clouds or meshes may benefit from `artist.set_rasterized(True)`; preserve vector labels and axes.

Make background color explicit. Use transparent output only when the destination requires it, and inspect alpha compositing on its actual background. Check format restrictions before using EPS for transparent artists.

With strict canvas dimensions, save without tight cropping. With content-tight delivery, use `bbox_inches="tight"` intentionally and measure the resulting page or image rather than claiming it retains `figsize`. Padding belongs to the crop operation and is not a substitute for layout management.

## Fonts and portability

Keep font-related rcParams active while saving. Use `pdf.fonttype=42` only when TrueType embedding fits the target requirements; verify the resulting file's fonts. For SVG, `svg.fonttype="none"` preserves text but makes display depend on recipient fonts; paths preserve appearance while sacrificing editable text. Choose and report that tradeoff. Zooming proves that edges look sharp, not that text is editable or fonts embedded. Check through an appropriate document tool when those properties are required.

## Inspect every deliverable

When the same figure appears in reports and as a standalone image, keep its unnumbered scientific caption in a recoverable source separate from plot labels. Let the report apply numbering and placement. If an image with an embedded caption is needed, export it as an explicit variant with reserved space below the axes; inspect wrapping, clipping, and the resulting physical dimensions. The caption should identify the quantity, encoding, data support, and method or qualification needed to read the image independently.

1. Open the PDF, SVG, or raster output actually saved, not just the notebook.
2. Inspect at final physical or presentation size: label readability, line and marker visibility, overlap, clipping, whitespace, and category identification.
3. Confirm the PNG pixel size and DPI metadata, and the vector page bounds when exact dimensions matter. Allow pixel rounding from physical-unit conversion.
4. Compare plotted values, units, masks, and interval definitions with the prepared data. Verify that shared colorbars match all participating panels.
5. Check grayscale and the host's color-vision review when category encodings change. Strong bar outlines alone do not distinguish colored categories.
6. Retain the source and input identity in the project's existing reproducibility workflow; record the generation command and relevant library versions there.

Re-run only the narrowest affected generation path after a fix. State which formats were inspected and any unavailable tooling. Avoid snapshot tests of entire figures unless the host requires them; test consequential data alignment or scientific transformations independently of rendering.

API authority: [Figure.savefig documentation](bibliography.md#^savefig).
