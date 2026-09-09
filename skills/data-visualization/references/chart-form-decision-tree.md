# Chart form decision tree

Load when starting a new figure or when more than one chart form fits the analytical question. Used by `SKILL.md` rules 1, 2, 3, and 9. The channel-effectiveness ranking below is the cross-cutting tiebreaker — it justifies the form choice, the no-3D rule, the bar-baseline rule, and the choice of position over hue for quantitative encoding.

## Channel-effectiveness ranking (canonical reference)

This ranking is the empirical foundation underneath every chart-form recommendation in this skill. Place a rule's most important quantity in the channel highest on this list that the form permits ([@cleveland-mcgill-1984](bibliography.md#^cleveland-mcgill-1984); [@munzner-2014](bibliography.md#^munzner-2014); [@healy-2018](bibliography.md#^healy-2018); [@bertin-1983](bibliography.md#^bertin-1983)).

### Ordered / quantitative data — channels in decreasing accuracy

1. Position along a common scale (single axis shared across all marks).
2. Position along non-aligned scales (small multiples; faceted axes).
3. Length (bar length on a common baseline).
4. Angle / direction (clock-style angle reading).
5. Area (bubble size, treemap rectangle, pie slice).
6. Volume, curvature.
7. Luminance / lightness (perceptually-uniform colour scale).
8. Saturation, hue (least accurate for quantity).

Cleveland & McGill established this ordering via paired-comparison psychophysical experiments across ten elementary tasks; Heer & Bostock replicated and extended to rectangular-area encodings (treemaps) with the same pattern ([@cleveland-mcgill-1984](bibliography.md#^cleveland-mcgill-1984); [@healy-2018](bibliography.md#^healy-2018)). Munzner formalises the same ordering as the *channel-effectiveness ranking* in her visualisation analysis-and-design framework [@munzner-2014](bibliography.md#^munzner-2014). Bertin's typology of *visual variables* anchored the ordering earlier and added the load-bearing claim that hue is *not* an ordered variable, only a selective and associative one — the canonical reason rainbow palettes fail for continuous data ([@bertin-1983](bibliography.md#^bertin-1983); [@crameri-2020](bibliography.md#^crameri-2020)).

### Categorical / nominal data — channels in decreasing distinguishability

1. Spatial region (separated panels, grouped positions).
2. Colour hue (with the caveats from `references/palette-decision-tree.md`).
3. Motion (only available on dynamic media).
4. Shape (limited resolution; pairs well with hue for redundant coding).

### Operational consequences

- For magnitude reading, prefer position; reserve area, angle, and colour-as-magnitude for cases where overview matters more than precise reading, or where the encoding is structurally forced (choropleth maps, treemaps).
- For categorical encoding, prefer spatial region (small multiples) over hue when accuracy of category identification matters.
- 3D encodings collapse the position channel onto a non-invertible 2D projection — they drop the most accurate channel for the least accurate one, which is why rule 9 rejects them.
- Bars on length encode in channel 3 (length); their baseline must anchor to zero for the channel to read truthfully, which is the proportional-ink rule. Dot plots encode in channel 1 (position); the baseline rule does not apply.

## Form by analytical question

The form follows the question the figure must answer ([@ft-visual-vocabulary](bibliography.md#^ft-visual-vocabulary); [@wilke-2019](bibliography.md#^wilke-2019); [@rougier-2014](bibliography.md#^rougier-2014)). Use this table to enter the selection; use the channel-effectiveness ranking above as tiebreaker when more than one form fits.

| Analytical question                              | Preferred chart forms                                                                            | Notes                                                                                                            |
|--------------------------------------------------|--------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|
| Magnitude across categories                      | Bar plot (length), dot plot (position)                                                           | Dot plots generalise to log / restricted scales without violating the baseline rule.                              |
| Ranking                                          | Ordered bar plot, ordered dot plot, slope chart                                                  | Sort by the comparison the reader makes, not alphabetically.                                                      |
| Part-to-whole, few large fractions               | Pie (defensible for 1/2, 1/3, 1/4 emphasis), single stacked bar                                  | Wilke defends pies for emphasising simple fractions [@wilke-2019](bibliography.md#^wilke-2019); reject them when many small slices appear.    |
| Part-to-whole, many parts or comparison across   | Stacked bar (composition emphasis), grouped/dodged bar (parts emphasis), 100 %-stacked area      | Choice between stacked and grouped depends on whether the reader compares parts to whole or parts to each other. |
| Distribution of one continuous variable          | Histogram, density plot, freqpoly                                                                | Histograms expose shape; density plots smooth it.                                                                 |
| Distribution by group                            | Box plot, violin plot, ridgeline plot, strip / jitter                                            | Tufte's minimalist box-plot is harder to interpret (Anderson via [@healy-2018](bibliography.md#^healy-2018)); keep convention.                |
| Change over time (continuous signal)             | Line plot (+ ribbon for uncertainty)                                                             | Lines for continuous trajectories; columns when observations are intrinsically discrete.                          |
| Change over time (discrete observations)         | Column chart                                                                                     |                                                                                                                  |
| Two quantitative variables                       | Scatter plot, then smoothed overlay if a trend is wanted                                         | Connected-scatter for ordered pairs (trajectories); biplot for dimension-reduction outputs.                       |
| Correlation across many pairs                    | Correlogram, scatterplot matrix                                                                  |                                                                                                                  |
| Deviation from a reference                       | Diverging bar chart, dumbbell plot                                                                | Pair with a diverging palette.                                                                                    |
| Flow                                             | Sankey, chord, alluvial                                                                          | Verify the reader can trace one strand without colour alone (apply rule 6).                                       |
| Spatial / geographic                             | Choropleth, dot-density, cartogram                                                               | Deferred to a future spatial-visualisation skill; this skill stays toolkit-agnostic on geospatial.                |
| Two categorical variables                        | Heatmap, mosaic plot                                                                              | Heatmaps inherit the palette rules — use sequential or diverging, not rainbow.                                    |

The FT Visual Vocabulary [@ft-visual-vocabulary](bibliography.md#^ft-visual-vocabulary) is the canonical finer-grain index across these nine question families. Wilke's "directory of visualisations" [@wilke-2019](bibliography.md#^wilke-2019) organises the same forms by question rather than by data type.

## Bar-baseline rule (encoding-conditional)

The proportional-ink rule applies to *the encoding channel*, not to *the axis* ([@wilke-2019](bibliography.md#^wilke-2019); [@tufte-2001](bibliography.md#^tufte-2001); [@healy-2018](bibliography.md#^healy-2018)). Apply it as follows.

- **Length encoding (bar plot, stacked bar, column chart):** baseline at zero on linear scales; baseline at one on logarithmic scales (logs' natural midpoint).
- **Area encoding (filled-area chart, area between curves, bubble chart):** baseline at zero on linear scales; one on log.
- **Position-only encoding (dot plot, scatter plot, line plot):** no zero-baseline requirement. Restrict the axis to the data range where it makes the comparison legible. Healy's law-school-enrolment example defends a non-zero-baseline dot plot on these grounds [@healy-2018](bibliography.md#^healy-2018).

Failure mode: a truncated y-axis bar plot visually multiplies a 5 % effect into a 50 % effect. The fix is either (a) restore the zero baseline, or (b) switch the encoding to position (dot plot, line plot) where the axis range can be restricted truthfully.

## 3D rejection rationale

Rule 9 (no 3D except for actual 3D objects in interactive or rotating media) follows directly from the channel-effectiveness ranking ([@wilke-2019](bibliography.md#^wilke-2019); [@healy-2018](bibliography.md#^healy-2018); [@rougier-2014](bibliography.md#^rougier-2014)):

- 3D perspective projection turns position (channel 1) into perceived-position-after-non-invertible-2D-mapping, which is a fundamentally less accurate channel.
- 3D pies and 3D bars distort the area / length encoding through foreshortening — the slice closest to the viewer reads larger than its data value.
- Isometric columns introduce the same distortion through the projection geometry.
- True 3D position scales on static media require the reader to mentally rotate the figure, which they cannot.

Small multiples (faceted panels) are the correct way to add a third variable. They keep every quantitative encoding on the most accurate channel.

## See also

- `palette-decision-tree.md` for palette class and palette selection.
- `accessibility-checklist.md` for CVD-safety and redundant-coding rules; the channel-effectiveness ranking gives the empirical reason redundant coding works.
- `operational-checklist.md` for the full pre-ship verification.
- `bibliography.md` for full citations.
