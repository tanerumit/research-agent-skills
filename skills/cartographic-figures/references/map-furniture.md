# Map Furniture

Placement and sizing for scale bars, north arrows, graticules, and locator
insets. Load when adding furniture to a map or resolving a collision between
items.

## What each item is for

| Item | Answers | Include when |
|---|---|---|
| Scale bar | "How big is this?" | The reader may measure or compare distances |
| North arrow | "Which way is up?" | North is not up, or the audience expects one |
| Graticule | "Where exactly?" | Coordinates matter, or the map must be relocated |
| Locator inset | "Where in the world?" | The area is not recognisable on its own |
| Legend | "What am I looking at?" | Any layer whose meaning is not self-evident |

A north arrow on a north-up map that already carries labelled latitude and
longitude ticks is redundant — the graticule states orientation more precisely
than the arrow does. Keep it only when a convention or an audience expects it.

## Scale bars

Compute the bar's ground length at the map's **centre latitude**:

```python
metres_per_degree_lat = math.pi * 6_371_000 / 180
metres_per_degree_lon = metres_per_degree_lat * math.cos(math.radians(centre_lat))
```

Then take a target fraction of the map width (about a quarter reads well),
convert to kilometres, and **round down** to a 1/2/5 × 10ⁿ value. Rounding down
keeps the bar inside its target; rounding up can push it past the map edge.

Alternating filled and open segments let a reader step off a fraction of the
total rather than only reading the endpoint. Use an even number of segments so
the midpoint label lands on a segment boundary. Label the ends and the midpoint
only — a tick under every boundary crowds at print size.

On a projection whose scale varies across the map (any conformal or plate-carrée
map of a large extent), a single bar is an approximation. State the latitude it
applies to, or use a graticule instead.

## Graticules

Choose tick positions with a general-purpose "nice number" locator, not a
degrees/minutes/seconds subdivider. On a sub-degree extent a DMS locator returns
values like 0.33 / 0.36 / 0.39 where a decimal locator returns 0.35 / 0.40 /
0.45 — fewer ticks and rounder numbers.

Drive the grid **lines** and the axis **labels** from one tick list so they
cannot drift apart. Where the plotting toolkit offers its own map-gridline
labeller, check that the layout engine can see those labels: a labeller that
draws outside the layout system's knowledge gets no room reserved and clips
silently.

Clamp latitude to ±90 before choosing ticks. Leave longitude unclamped — past
±180 is a legitimate way to express an extent crossing the antimeridian, while
past ±90 is always meaningless.

Gridlines *behind* a map are a cartographic choice, not a plot style: keep them
light and thin, or omit them. A default chart grid under a map reads as a plot
of coordinates rather than as a map.

## Locator insets

**Window width.** Size it from the subject rather than pinning it. Take the
subject's long axis, divide by a target share of the frame, and snap up to a
round width:

```python
half_width = subject_span / (2 * target_fraction)   # target_fraction ≈ 0.03
half_width = max(half_width, subject_span * 0.75)   # the subject must fit
half_width = next(rung for rung in LADDER if rung >= half_width)
```

Snapping *up* rather than to the nearest value errs toward more context: a wider
window costs some apparent size, a narrower one can crop the coastline or border
the reader is orienting against.

**What to draw for the subject.** Prefer the real outline; fall back to a mark
when the outline would be smaller than about 2% of the inset's width. Between
those, a filled outline with a contrasting halo reads at sizes an unfilled one
does not.

**Where to put it.** An inset is opaque, so it hides whatever it covers. Two
placements:

- *In a map corner* — reads immediately as "this window contains that map", and
  costs whatever the corner holds. Choose the corner from the subject's actual
  footprint rather than pinning it, unless consistency across a figure series
  matters more.
- *In the side panel* — covers nothing and stacks naturally with the legend and
  colourbar, at the cost of reading slightly less as a window onto the map.

**Content.** Land, sea, and borders establish the frame. Cities orient the
reader, but filter them — by a prominence rank first, then a count cap — so a
dense region does not fill the inset with labels. Expect the nearest city label
to collide with the subject, because settlements and the features studied share
rivers and coastlines; solve it with a halo on the subject rather than a smaller
font.

## Resolving collisions

Budget positions in one place, in a fixed priority order, so two items cannot
claim the same corner. A workable order: north arrow (smallest, most
constrained), then locator inset (opaque, so it must avoid content), then scale
bar (see-through, so it tolerates crowding).

Pinning furniture to fixed corners makes two maps of one study directly
comparable; auto-placing it against the subject's footprint keeps it off the
content. Pin by default for a figure series, and auto-place for a one-off map of
an unknown area.

Items sharing an edge of the map should share one inset value, derived once, so
they align without being tuned against each other.
