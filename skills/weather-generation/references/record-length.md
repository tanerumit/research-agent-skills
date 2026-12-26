# Record length in comparisons

Load at baseline validation when the observed and simulated records differ in length. The procedure step holds the rule; this file works through one case.

## Why the two classes differ

- **Climatological quantities.** Record length changes only their precision, not their target. The generator is fitted to the conditioning period, so a shorter observed window is a different target. In a nonstationary or strongly persistent climate a few decades can differ materially from the full period, and that difference then looks like generator bias.
- **Length-dependent statistics.** Record extremes, longest spells and worst deficits tend to grow with record length. Whichever record is longer looks more extreme and more persistent, whatever the generator's skill.

This is reasoning about sampling distributions; the bundled method sources do not state it.

## Worked example

A generator is conditioned on 70 complete water years of gridded daily precipitation and temperature. The study needs 30-year realizations, and the decision concerns multiyear drought for a carryover reservoir.

**The failure.** An evaluator that requires equal lengths cuts the observed record to a 30-year window and compares that window with each 30-year realization. If the window begins in an unusually dry decade, the realizations appear warmer and wetter than "observed", although they match the 70-year conditioning climate. A random window makes the apparent bias change from run to run. A fixed window removes the randomness but still discards 40 years and compares the generator against a climate it was not fitted to.

**Climatological diagnostics.** Compare monthly means and standard deviations, the seasonal cycle, wet-day frequency, daily precipitation quantiles and intersite correlations of all 70 observed years with the pooled statistics of each 30-year realization. The records need not be the same length, because each side is summarized independently. Use the spread across realizations to judge each difference.

**Length-dependent diagnostics.** For the longest run of consecutive dry years and the largest cumulative deficit within the storage horizon, a 30-year realization is not comparable with the 70-year observed value. Generate a separate set of 70-year realizations for these diagnostics and locate the observed value within their distribution. Do not join 30-year realizations into longer series: the joins break runs and low-frequency persistence. When producing the longer realizations is impractical, report each diagnostic with its record length, and do not claim the generator reproduces observed persistence.

**Serial-year displays.** A plot of annual totals by year can show each record over its full length on a common serial-year axis. If a common window is needed for display, fix it and report it, and keep it out of the fit statistics.

**Holdout.** When contiguous years were reserved for evaluation, the reserved block replaces the conditioning period as the reference. Apply the same split: use all reserved years for climatological diagnostics, and segments of the reserved block's length for length-dependent statistics.
