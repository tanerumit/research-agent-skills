# Uncertainty and ensembles

Load whenever a figure shows a band, an error bar, a box, or several scenarios or ensemble members. The defaults here are general; a project's conventions take precedence. `climate-projections` owns what an ensemble or a scenario means; this reference covers drawing it without overstating it.

## First name the spread

Different kinds of spread look identical on a figure and mean different things. Decide which one is shown before choosing a form.

| Kind | What it describes | Common mistake |
|---|---|---|
| Observed variability | How much the quantity varies between years, events, or sites | Presenting it as uncertainty in an estimate |
| Estimation uncertainty | How well a statistic is known from a sample: a confidence or credible interval | Not stating the level or the method |
| Predictive uncertainty | The range a model gives for a new value, from parameters, structure, or residual error | Showing parameter spread alone and calling it total |
| Ensemble spread | The range across models or members that happened to be available | Calling it a confidence interval or a likely range |
| Scenario spread | The difference between assumed futures | Merging scenarios into one band, as though they had probabilities |

The caption states, for every band, bar, and whisker:

- which kind of spread it is;
- the statistic and level, such as the 10th to 90th percentile, or one standard deviation;
- the number of members or samples;
- what is not included, such as hydrological-model uncertainty in a climate-driven band.

An error bar with no definition cannot be read. Standard deviation, standard error, a 95% interval, and a full range differ by large factors.

## Forms

| Form | Use when | Take care |
|---|---|---|
| Band around a central line | A continuous series with many members | A band hides how individual members evolve; say which percentiles |
| Nested bands | Two levels help the reader, such as 50% and 90% | Lighter outward; label both |
| Individual member lines | Few members, or the trajectories themselves matter | Thin, semi-transparent lines; add a central line only if it is meaningful |
| Interval bar or point range | Discrete estimates being compared | Define the bar; put the estimates on a common scale |
| Box plot | Comparing distributions with enough values in each | Say what the whiskers are; with fewer than about ten values, show the points instead |
| Points | Few members | Jitter or stack to avoid overplotting; label notable members |
| Cumulative or exceedance curve | The question is the chance of crossing a threshold | Mark the threshold; say what the probability is over |

Choose the central line deliberately and name it: median or mean. A multi-model mean is smoother than any single member, so its variability must not be compared with observed variability.

## Ensembles and scenarios

- **One colour per scenario,** with a band and a central line each. Where the bands overlap so much that they cannot be read, use small multiples with shared axes.
- **Never pool scenarios** into one band or one box.
- **Show observations in black or dark grey,** and distinguish the historical simulation from the projection, for example with a vertical line where the scenarios begin.
- **Say how members were weighted or selected:** one member per model, all members, or a subset.
- **Phrase counts as counts:** "17 of 20 members show a decrease", not "an 85% probability".
- **Bias-adjusted and raw output** must not share a band without saying so.

## Uncertainty on a map

- Show the central estimate, and mark agreement or robustness with hatching or stippling. Define the rule in the caption, for example where fewer than 80% of members agree on the sign.
- Or use small multiples for a low, a central, and a high case, on one shared colour scale.
- Avoid a two-variable colour scheme unless the audience is expert and the legend is prominent.

## Uncertainty on a response surface

A stress-test surface shows a metric over two stressors. Overlaid projections show where the ensemble falls, not how likely each point is. Draw them as points, coloured by scenario, without a density shading that would suggest a probability. Draw the acceptability threshold as a labelled contour so that the reader sees which projections fall on the failing side.

## Thresholds

When a decision depends on a level, draw it as a labelled reference line or contour and name its source. A reader should see where the spread sits against the threshold without doing arithmetic.
