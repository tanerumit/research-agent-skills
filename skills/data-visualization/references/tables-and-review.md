# Tables and review

Load when designing a table, or when reviewing a finished figure or table.

## Table or figure

| Use a table when the reader | Use a figure when the reader |
|---|---|
| Looks up a specific value | Needs shape, trend, or distribution |
| Audits a few exact numbers | Compares many values at once |
| Compares two or three values to several decimals | Looks for outliers, clusters, or relationships |
| Compares entries that differ in unit or type | Needs one message at a glance |

## Table design

- **Lines:** a rule under the header and around the table. No vertical lines and no rules between data rows. Use light row shading only when rows are hard to follow across a wide table.
- **Alignment:** numbers right-aligned, or aligned on the decimal point when precision differs; text left-aligned; each header aligned like its column.
- **Numbers:** one number of decimal places per column, matched to the precision of the data. Units go in the header, not in every cell.
- **Order:** sort by what the reader compares (magnitude, time, group), not alphabetically by default.
- **Emphasis:** highlight only the cells that answer an expected question, at most about one in ten. Use weight together with a tint, so that the emphasis survives greyscale.
- **Caption:** above the table. It names the contents and the comparison the table supports.
- **Headers:** one header row where possible.

## Review list

Start with the comparison a reader is likely to infer. Report the finding most likely to change that conclusion first. For each finding, identify the mark, label or source value that supports it, explain the consequence for this reader, and give a specific fix. Consider the purpose before flagging a choice. Separate discharge scales can help readers compare peak timing on a shared time axis, but they can mislead readers comparing peak magnitudes. If a check needs the source data or plotting code, say what would settle it.

1. **Message.** The figure makes the comparison its sentence names, for its reader.
2. **Form.** The form answers that question, and the key quantity is on position.
3. **Honest magnitudes.** Bars and areas start at zero; no length or area on a log axis misleads.
4. **Values and groups.** Check plotted values, units and denominators against the source table. When the claim relies on a pooled relationship, compare it within relevant sites, seasons or model families. A rainfall–runoff slope across catchments can reverse within catchments. If it does, show the grouped results or narrow the claim to the pooled population.
5. **Scales.** Transforms are stated; compared panels share scales; baselines are named.
6. **Colour.** The palette class fits the data; breaks are deliberate and shared where compared.
7. **Spread.** Every band, bar, and whisker is defined, with level and count.
8. **Missing data.** Gaps and masked cells are visible and explained.
9. **Labels.** Units, direct labels where possible, and a caption that names what is plotted, the comparison, and the period and source.
10. **Ink.** Nothing decorative; no 3D; no second y-axis that manufactures a relationship.
11. **Size.** Text and marks are readable at the intended size. A slide needs heavier lines, larger text, and less detail than a journal figure.

## Accessibility checks

- **No reliance on colour.** Each categorical distinction also has a shape, line type, position, or direct label.

  | Form | Second cue |
  |---|---|
  | Lines | Line type, or labels at the line ends |
  | Scatter | Marker shape |
  | Bars | Small multiples, direct labels, or a pattern |
  | Heatmap | Values printed in the cells, where there are few |

- **Colour-deficiency simulation.** The distinctions still read under a deuteranopia simulation.
- **Greyscale.** Sequential values keep their order. On a diverging scale the sign stays readable through labels or contours.
- **Contrast.** The graphical marks a reader needs have at least 3:1 contrast against what they sit next to (WCAG 2.2, criterion 1.4.11). Axis and label text needs 4.5:1 (criterion 1.4.3). Decorative marks and every pair of palette colours do not have to meet 3:1.
- **At the target size.** Check at the dimensions of the page or slide, not at full screen.
- **Alternative text** for a figure published on the web or in an accessible document: what is plotted and the main finding.

A simulation supports the distinctions that were tested. It does not prove contrast compliance or complete accessibility; report which checks were done.
