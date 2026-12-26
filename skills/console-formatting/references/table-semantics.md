# Table semantics

Apply this contract to tables and their stacked equivalents. Inherit typography, spacing, width, and the blue/gray palette from [Plain visual contract](style.md).

## Assign roles before rendering

Declare each column's key, label, role, alignment, essential/optional status, and wrapping policy in the shared presentation schema. State-bearing columns also declare their state-to-style mapping. Commands provide values and normalized state; the renderer owns styling. Never infer a cell's meaning from its column number, arbitrary words in its display string, or the fact that it contains a number.

| Cell role | Default style | Meaning |
| --- | --- | --- |
| Primary identity | blue | First column: the row's name, test ID, command, or selectable target |
| Secondary identity | gray | Supporting identifiers such as branch, path, or revision |
| Description / context | gray | Explanation, metadata, evidence, or routine background state |
| Available / successful | green | Resource can be used now, or a check explicitly passed |
| Occupied / attention | yellow | Unavailable for allocation, pending work, or review needed |
| Ready / update | cyan | Transition or update; declare the precise meaning per column |
| Failed / blocked | red | Explicit failure or inability to proceed |
| Neutral reference | default foreground | Primary/reference item with no health implication |
| Unknown / absent | gray | `unknown`, `pending`, or `n/a`; never manufacture success |

Semantic state takes precedence over the generic blue/gray text role. Color only the cell or semantic span, never the entire row. Keep the value or state word visible: the table must carry the same meaning with color disabled. A text state cell already conveys meaning; do not add a redundant glyph column just for color. Use the same mapping for a value in the table, its legend, and stacked details.

Reserve blue for the first column's primary identity; later identifier columns are gray. Declare that primary role in the schema rather than blindly coloring column zero (which might be a row number or state marker). Keep headers neutral and bold. When stacked, the primary record label stays blue and supporting identifiers stay gray, including wrapped continuations. State colors still take precedence in every column. Commands and next-step hints outside the table retain their normal blue role.

Green and yellow are contextual, not a global keyword dictionary. A resource availability column uses green for `free` and yellow for `occupied`; yellow does not mean that occupied work has failed. A working-tree column can keep `clean` gray because it is routine context, while a diagnostic check may color `passed` green. Zero is not automatically green and a nonzero count is not automatically red.

## Worktree reference mapping

The `gw list` reference uses these rules:

| Column | Mapping |
| --- | --- |
| Worktree | Blue primary identity; retain the current-item marker |
| Branch | Gray secondary identity; retain full identifiers and bracket syntax |
| Lane | `free` green; `occupied`, `claimed`, `task` yellow; `ready` cyan; `primary` neutral |
| Vs Trunk | Gray; `ahead N`, `behind N`, `trunk`, and `detached` are context |
| Changes | Positive uncommitted-file count yellow; `clean` gray; unknown gray |

Do not classify `behind N` as failure without a command-specific rule that actually makes it blocking. A detached free slot is expected, not an error. Explain the current-item marker (`* current worktree`) once. Include only legend states present in the output. Legend descriptions remain gray; state words keep their cell color. Aggregate counts may use neutral foreground; do not color a whole mixed tally.

## Transfer to other tables

Choose the primary identity by what the user selects or acts on, not by a familiar column name. Keep it first among the data columns. A leading selection marker or row number is structural and does not acquire blue merely from its position.

| Table | Blue primary identity | Gray supporting identifiers | Explicit state cells |
| --- | --- | --- | --- |
| Jobs | Job name | Queue, worker, revision | success green; waiting yellow; failure red |
| Datasets | Dataset name | Source path, version | validated green; review needed yellow |
| Tests | Test case | Module, parameter ID | passed green; skipped yellow; failed red |

These are role mappings, not global keyword replacements. Derive states from the command's data model. For example, a dataset version is an identifier even when numeric; a failure count has a state meaning only if the column schema declares one. A column may supply a neutral fallback when a new state is not recognized.

A minimal schema records these decisions in the existing shared formatter:

```text
key          role                alignment  required  wrapping
name         primary-identity    left       yes       preserve full value
revision     secondary-identity  left       yes       flexible, declared minimum
state        semantic-state      left       yes       explicit mapping + unknown fallback
elapsed      measurement         right      no        number and unit together
```

The syntax is illustrative, not a new configuration format. Specify optional column removal order and flexible-column minimums in that same schema. Use the same schema for full, compact, and stacked output; headers are labels, not selectors for styling. Legends come from displayed states and share their style mapping.

## Width and verification

Measure unstyled terminal cells after ASCII substitution. Use two spaces between columns. Right-align genuinely numeric columns, including headers; mixed phrases such as `ahead 1` and `1 changed` are left-aligned state labels, not numeric columns.

A declared flexible column may wrap within a shared width, preserving every character and aligning continuations beneath that column. Define its minimum readable width once in the schema (the worktree preview uses 20 cells for Branch). Do not shrink other columns or vary widths per row. If the remaining essential columns plus that minimum cannot fit, stack the whole sibling set. Drop optional columns only in their declared priority order. Never truncate identities to fit.

Verify wide and stacked views, the columns immediately around the calculated breakpoint, long identifiers, unknown states, zero/positive counts, and color-off output. Check individual cell roles, not merely whether green/yellow appears somewhere. Width changes, accent experiments, and ASCII mode must not alter state classification, row order, counts, or the underlying values. JSON bypasses styling.

## Responsive layouts

Wrapping keeps one line inside the terminal; it does not make a dense table or aligned row legible. Before implementing any multi-column surface, define its minimum layout budget from **visible** cell widths:

```
indent + marker + essential columns + inter-column gaps
```

Exclude ANSI escape bytes from the calculation. Derive the transition from content needs rather than treating 80 columns as a universal breakpoint. Choose the least elaborate structure that preserves the information hierarchy:

The selected preset owns width caps, gaps, typography, and whole-set fallback. For `plain`, retain two-cell gaps during compaction and stack all siblings together when essential fields cannot fit. Do not reduce gaps independently.

| State | Use when | Treatment |
| --- | --- | --- |
| **Full** | every essential and secondary column fits | Keep the aligned row or table. |
| **Compact** | essentials fit after compression | Drop optional fields in declared order; keep preset gaps. |
| **Stacked** | essential columns no longer fit together | Render one subject followed by indented label/value rows. |

Degrade in that order. Preserve the subject identity, state or change marker, verdict, and any fix instruction at every width; optional descriptions and duplicated context yield first. Keep row order and semantic parents stable so a narrow rendering remains the same report rather than a different information model.

```
# full
  ✓ configuration  loaded from project config  12ms

# compact
  ✓ configuration  loaded  12ms

# stacked
  ✓ configuration
      state     loaded
      elapsed   12ms
```

`pad()` aligns visible cells but does not decide whether the columns still fit. Make that decision before padding. Test a representative wide, typical, and narrow terminal (for example 120, 80, and 50 columns), plus the widths directly above and below any explicit breakpoint. For a one-shot Python CLI, evaluating the width once per render is sufficient; persistent resize-reactive panels belong to a TUI framework.

This full-to-stacked pattern adapts the responsive row-to-column technique in [Han's Ink layout skill](bibliography.md#^han-ink-layout-styling) without copying its framework-specific React implementation.
