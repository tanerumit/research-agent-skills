# Chunk & Formatting Conventions

## Chunk labels

Use Quarto's `#|` comment syntax for all chunk options. Every chunk must have
a descriptive `label`:

```{r}
#| label: configure-model
#| eval: true
```

Label rules:
- Lowercase kebab-case: `fit-model`, `plot-results`, `inspect-output`
- Never use generic labels: `chunk1`, `unnamed-chunk-3`, `r-code`
- Group by workflow step: `setup-*`, `configure-*`, `run-*`, `inspect-*`, `plot-*`

## Chunk visibility defaults

| Scenario | Options |
|---|---|
| Normal code the reader should see and run | (defaults from YAML — no overrides needed) |
| Setup / housekeeping code | `#| include: false` |
| Code that produces noisy console output | `#| message: false` (already global, but repeat if overridden) |
| Code the reader cannot run (missing data) | `#| eval: false` — **always** add a prose sentence explaining why |
| Long output that distracts | `#| output: false` or show only `head()` |

## Callout boxes

Use Quarto's fenced-div callout syntax. Reserve for supplementary material —
never as primary narrative.

```markdown
::: callout-tip
## Short descriptive title
One to three sentences of practical advice.
:::
```

| Type | Use for |
|---|---|
| `callout-tip` | Practical advice, shortcuts, best practices |
| `callout-note` | Supplementary context, parameter tables, deeper detail |
| `callout-warning` | Caveats, common mistakes, data requirements |
| `callout-important` | Critical prerequisites or breaking constraints |

Rules:
- Always include a `## Title` line inside the callout.
- Keep callouts short (≤10 lines of content).
- Never nest a callout inside another callout.
- No more than 2–3 callouts per major section.

## Parameter tables

Use Markdown pipe tables to document function arguments or output columns:

```markdown
| Parameter | Description |
|-----------|-------------|
| `search_radius_km` | Maximum distance (km) from site to consider storm tracks. |
```

Rules:
- Show only parameters the user needs to decide on. Omit internal/advanced ones.
- Always include units in the description.
- Add "default: X" in the description if the default matters.

## Section cross-references

Use Quarto's `{#sec-*}` anchors on major sections:

```markdown
## Run the Model {#sec-run}
```

Reference elsewhere with `@sec-run` or `[Section title](#sec-run)`.

## Math

Use LaTeX math sparingly and only when the formula genuinely aids understanding.
Always accompany a formula with a plain-language sentence.

```markdown
The annual probability of at least one event is $1 - e^{-\lambda}$, where
$\lambda$ is the average number of events per year.
```