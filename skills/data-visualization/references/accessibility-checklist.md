# Accessibility checklist

Load when restyling a figure for accessibility, when reviewing `SKILL.md` rule 6 or rule 7, or when a figure must clear an accessibility gate. Pairs with `palette-decision-tree.md` for the CVD-safe palette mechanics; this file owns the redundant-coding patterns, the WCAG mapping, and the verification procedure.

## CVD prevalence and operational stance

Roughly 8 % of men and 0.5 % of women of Northern-European ancestry have red–green colour-vision deficiency (deuteranomaly or protanomaly); blue–yellow (tritanomaly) is rare; total colour blindness (achromatopsia) is rarer still but the greyscale-degradability test in `palette-decision-tree.md` covers it incidentally ([@wong-2011](bibliography.md#^wong-2011); [@crameri-2020](bibliography.md#^crameri-2020); [@wilke-2019](bibliography.md#^wilke-2019)).

The operational stance, agreed across the palette and accessibility literature, is one rule: **do not rely on colour alone to convey information** ([@wong-2011](bibliography.md#^wong-2011); [@wcag-2.2](bibliography.md#^wcag-2-2); [@wilke-2019](bibliography.md#^wilke-2019)). CVD-safe palette selection (`palette-decision-tree.md`) reduces the cost of CVD readers reading the figure; redundant coding makes CVD-safety robust to palette failures, small-element rendering, low-contrast monitors, greyscale printing, and thumbnail-size search-result previews.

## Redundant coding patterns

For every information-carrying categorical encoding, pair colour with at least one of ([@wilke-2019](bibliography.md#^wilke-2019); [@wong-2011](bibliography.md#^wong-2011)):

- **Shape.** Different glyphs for different categories on scatter plots; different line types on line plots.
- **Line type / line weight.** Solid, dashed, dotted; thick vs thin. Particularly effective on line plots where multiple series overlap.
- **Position.** Small multiples (faceted panels) replace colour with spatial region — the most distinguishable categorical channel.
- **Direct labelling.** Annotate each line, cluster, or group at its location on the canvas; eliminate the legend altogether where possible.
- **Texture / pattern fill.** Stripes, hatches, dot patterns on bars and areas. Use sparingly; can introduce moiré on thin elements.

Pick the redundant channel by the chart form:

| Chart form                | Primary redundant channel                | Secondary redundant channel              |
|---------------------------|------------------------------------------|------------------------------------------|
| Line plot                 | Line type (solid / dashed / dotted)      | Direct labels at line endpoints          |
| Scatter plot              | Shape (filled / open / square / triangle)| Direct labels for highlighted points     |
| Bar plot                  | Position (small multiples) or pattern    | Direct labels on / above bars            |
| Heatmap                   | Numeric annotation in cells              | Cell border weight                       |
| Box / violin plot         | Small multiples                          | Pattern fill                             |

## WCAG 2.2 mapping for data figures

WCAG 2.2 is normative for web-published figures and transfers to print figures by analogy. Two success criteria apply directly to data visualisations [@wcag-2.2](bibliography.md#^wcag-2-2).

### SC 1.4.1 Use of Color — Level A

"Color is not used as the only visual means of conveying information, indicating an action, prompting a response, or distinguishing a visual element."

Mapping to data figures: every categorical encoding that the reader must extract has a redundant non-colour channel (shape, line type, position, direct label). Examples of violations: a multi-line plot where the only difference between series is hue; a scatter plot whose subgroup membership is encoded only by point colour; a heatmap whose cells differ only by hue (apply a sequential palette with a luminance gradient instead).

### SC 1.4.11 Non-text Contrast — Level AA

"The visual presentation of […] graphical objects required to understand the content have a contrast ratio of at least 3:1 against adjacent color(s)."

Mapping to data figures:

- Data marks (points, lines, bar segments) maintain at least 3:1 contrast against the panel background.
- Adjacent categorical colours maintain at least 3:1 contrast against each other when adjacency is the reader's primary cue (overlapping series; touching bars).
- Axis labels and tick text fall under the text-contrast criteria (SC 1.4.3 Contrast Minimum, AA, 4.5:1 for normal text), not under 1.4.11.

A 3:1 ratio is verifiable with browser developer tools, WebAIM's contrast checker, or programmatic colour-distance computation in CIELAB.

## Element-size caveats

CVD-safe palettes lose distinguishability on thin lines, small markers, and isolated single-pixel regions [@wilke-2019](bibliography.md#^wilke-2019). Compensate by:

- Using larger graphical elements when the figure will appear at small print size or in a thumbnail.
- Doubling up on encoding: pair colour with line weight or marker size in addition to shape / line type.
- Verifying the figure at the target print dimensions, not at full-screen render size.

## Verification procedure

Run this checklist before declaring a figure accessibility-clean.

1. **CVD simulation pass.** Run the figure through a deuteranopia simulator (`colorblind` R package, `colorspacious` Python package, Coblis web tool). The categorical distinctions still read.
2. **Greyscale conversion pass.** Convert the figure to greyscale (or apply `colorspace::desaturate()`). The quantitative encoding still reads in order; the categorical encoding still distinguishes (via shape / line type, since colour is now constant).
3. **Redundant coding present.** Every information-carrying categorical encoding has at least one non-colour redundant channel (table above).
4. **WCAG SC 1.4.1 pass.** No information depends on colour alone.
5. **WCAG SC 1.4.11 pass.** Data marks and adjacent categorical colours meet the 3:1 contrast ratio.
6. **Element-size pass.** The figure verifies at the target output dimensions, not the authoring-screen dimensions.
7. **Label, do not rely on simulator label alone.** "Colour-blind safe" labels on palette pickers indicate intent, not proof — the simulator pass is the proof ([@wilke-2019](bibliography.md#^wilke-2019); [@rougier-2014](bibliography.md#^rougier-2014)).

## Why this matters beyond CVD

Redundant coding compounds across many reading conditions: print B&W, low-quality projector, search-result thumbnail, low-contrast monitor, screen reader for the alt-text writer who needs to describe the figure. Accessibility is not a special-case constraint; it is a robustness constraint [@wilke-2019](bibliography.md#^wilke-2019).

## See also

- `palette-decision-tree.md` for the palette selection mechanics and the three perceptual tests.
- `chart-form-decision-tree.md` for the channel-effectiveness ranking (which justifies why redundant coding via shape or position works).
- `bibliography.md` for full citations.
