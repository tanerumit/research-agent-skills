# Table design

Load when authoring or revising a table for a journal article or technical report, or when assessing `SKILL.md` rule 11. The table-vs-chart decision lives here too.

## Table or chart?

Pick a **table** when the reader's task is ([@few-2012](bibliography.md#^few-2012); [@wilke-2019](bibliography.md#^wilke-2019)):

- Lookup of a specific value (the row for *my* unit, the column for *this* period).
- Audit of a small number of precise figures (regulatory submission, supplementary materials).
- Comparison of two or three exact values to several decimal places.
- Side-by-side comparison of figures that differ in unit, scale, or type (mixed numeric and categorical entries that resist visual encoding).

Pick a **chart** when the reader's task is ([@few-2012](bibliography.md#^few-2012); [@wilke-2019](bibliography.md#^wilke-2019)):

- Shape, trend, or distribution.
- Comparison across many entries at once.
- Identification of outliers, clusters, or correlations.
- Communication of a single quantitative message across a wide audience.

When both precise values and visual comparison matter, pair the artefacts: ship the chart in the body and the underlying values in a table or supplement.

## Table-design rules (Few + Wilke convergence)

Few and Wilke converge on a small operational rule set ([@few-2012](bibliography.md#^few-2012); [@wilke-2019](bibliography.md#^wilke-2019)). Apply every rule unless a specific reason overrides it.

### Lines and separators

- Use a horizontal line under the header row and an outer frame; do not put horizontal lines between data rows.
- Do not use vertical lines between columns.
- Use alternating subtle row shading (zebra striping) only when row tracking is genuinely difficult — typically more than ten data rows wide on a narrow column.

The reasoning: heavy rule lines are chartjunk on a table — they compete with the data for ink without encoding anything. The reader's eye tracks rows and columns more accurately when the cells are open.

### Alignment

- Right-align numbers. Decimal-align when precision differs across cells (e.g. some entries have 2 decimal places, some 3).
- Left-align text columns.
- Centre single-character columns (Y/N, flags, asterisks).
- Header alignment matches the data column's alignment. A right-aligned numeric column gets a right-aligned header label.

### Decimal places and units

- Use a consistent number of decimal places within a column. Mixed precision within a column is hard to scan.
- State units in the column header, not in every cell.
- Use thousands separators consistently (or not at all) within a column.

### Sort order

- Sort by what the reader is comparing — magnitude, time, treatment group — not alphabetically by default.
- For tables with multiple comparison axes, sort by the primary axis the reader's question implies; document the sort in the caption.

### Emphasis hierarchy

- Use font weight (bold), background tint, or sparingly-applied colour to highlight cells that answer a specific anticipated reader question (the row their unit is in; the column for the current period; the row with the maximum value).
- Do not highlight more than ~10 % of cells; emphasis loses meaning at scale.
- Apply the redundant-coding rule from `accessibility-checklist.md`: highlight via background tint *and* font weight, not background tint alone, so the emphasis survives greyscale conversion and CVD.

### Captions

- Captions go **above** tables, unlike figures where captions sit below. Tables are read top-to-bottom like prose; the caption must precede the content to establish context [@wilke-2019](bibliography.md#^wilke-2019).
- The caption names what is in the table and the comparison it supports; numerical totals at the foot of the table need a one-line summary in the caption if they carry the message.

### Header rows

- Use one header row when possible. Multi-row headers force the reader to track header span; reach for them only when a hierarchical column structure genuinely cannot be flattened.
- For multi-row headers, use a horizontal rule beneath the deepest header level only.

## Common failure modes

- Vertical lines between every column (Excel's default; turn them off).
- Left-aligned numbers — the eye cannot scan magnitudes when the decimal point wanders.
- Inconsistent decimal places within a column.
- Alphabetical sort when the reader's question is "which is largest?"
- Highlighting many cells with colour fill, then losing the highlights in greyscale.
- Caption below the table.

## Authority note

Few's *Show Me the Numbers* [@few-2012](bibliography.md#^few-2012) is the canonical practitioner reference for table design and is the source for the operational rules above; the brain's curation flags Few as `genre: technical-trade` because the book is industry-trade rather than peer-reviewed [@few-2012](bibliography.md#^few-2012). For the table-design rules in this file, that distinction does not matter — Few's prescriptions converge with Wilke chapter 22.3 [@wilke-2019](bibliography.md#^wilke-2019). For Few's theoretical attributions (chartjunk, data-ink, perception), cross-check against Tufte and Cleveland-McGill before citing at the theoretical level ([@tufte-2001](bibliography.md#^tufte-2001); [@cleveland-mcgill-1984](bibliography.md#^cleveland-mcgill-1984)).

## See also

- `chart-form-decision-tree.md` for the chart side of the table-vs-chart decision.
- `accessibility-checklist.md` for redundant coding on highlighted cells.
- `bibliography.md` for full citations.
