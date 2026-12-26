# Methods and triage

Load at the divergence step for general transformations, and at the triage step for the labels, the candidate card, and routing.

## Choosing a transformation

Use at least two that change the problem in different ways.

| Situation | Move |
|---|---|
| The framing feels fixed | Reverse one assumption at a time: cause and effect, signal and noise, fixed and adaptive, system and boundary. Keep the useful intermediate cases, not only the opposite |
| Another field may hold the mechanism | Analogy by function: state the relation to reproduce, find systems that achieve it under other constraints, extract the mechanism, and note where the analogy breaks |
| Aggregation may hide behaviour | Shift scale in space, time, organization, or resolution, and look for mechanisms that appear, vanish, or change sign |
| A constraint seems to block everything | Classify it, then remove a provisional one, tighten a real one, or design for it instead of around it |
| The space has several dimensions | Lay out the dimensions and their values as a grid, and inspect the combinations before discarding any |
| Two requirements conflict | State "improve X without degrading Y", then look for separation in time, space, scale, or condition |
| The goal is clearer than the route | Work backwards from the resolved problem: the decisive observation, the method or data it needs, the earliest precursor available now |
| Ideas keep repeating | Introduce a deliberately impossible statement or an unrelated concept, and carry its properties back to the problem |

After diverging, check that each move produced a different kind of change. Keep contradictory directions when they expose competing theories or experiments.

## Triage

Cluster first, by shared mechanism, scale, method, required data, or type of contribution. Name hybrids, dependencies, and mutually exclusive assumptions. Then judge each direction in words:

| Dimension | Question |
|---|---|
| Proposed novelty | How does it differ from the current framing, and what has the prior-work lookup shown? |
| Scientific value | What would be better understood if it succeeded, or if it failed? |
| Tractability | Is there a plausible first observation, analysis, or experiment? |
| Discriminating power | Could the next step tell competing explanations apart? |
| Evidence dependency | What literature, data, or measurement must be confirmed first? |
| Downside | What ethical, interpretive, or resource risk needs early attention? |

Current feasibility is not scientific value. Do not score numerically.

| Label | Meaning |
|---|---|
| Advance | Clear and tractable enough for the next capability |
| Probe | High learning value from a small preliminary check |
| Verify | Depends on literature, data availability, or an uncertain premise |
| Combine | Gains value when joined with another direction |
| Park | Interesting, blocked by a named constraint that could be removed |
| Drop | Duplicates another idea or has no coherent scientific payoff |

## Candidate card

```text
Direction:
Why it is different:
Prior work: unchecked | none found for <terms> on <date> | found: <source>
Mechanism or framing:
Key assumption:
What would discriminate it:
Evidence or expertise needed:
Smallest useful next step:
Route:
```

## Routing

- Observations or preliminary data can anchor rival mechanisms: `hypothesis-generation`.
- The direction rests on an existing claim, protocol, or body of evidence that needs testing: `claim-evaluation`.
- Prior work, precedent, or data availability needs more than a quick lookup: the `academic-researcher` role, with `literature-review` when a review is commissioned.
- Implementation: only after the direction and its minimum evidence requirement are explicit.
