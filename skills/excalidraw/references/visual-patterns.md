# Visual Patterns

## Visual Pattern Library

### Fan-Out (One-to-Many)
Central element with arrows radiating to multiple targets. Use for: sources, PRDs, root causes, central hubs.
```
        ○
       ↗
  □ → ○
       ↘
        ○
```

### Convergence (Many-to-One)
Multiple inputs merging through arrows to single output. Use for: aggregation, funnels, synthesis.
```
  ○ ↘
  ○ → □
  ○ ↗
```

### Y-Shape (Fan-Out then Converge)
Single input → parallel streams → synthesis. Use for: multi-agent workflows, map-reduce pipelines, parallel evidence collection, A/B exploration with merge, "gather context from N sources then decide."

```
        □  (input / brief)
        │
   ┌────┼────┐         FAN-OUT
   ▼    ▼    ▼
   □    □    □         parallel work (independent)
   │    │    │
   ▼    ▼    ▼
   □    □    □         per-stream output (optional artifact row)
   └────┼────┘         CONVERGE
        ▼
        □  (synthesis / decision)
        ▼
        □  (continued spine)
```

Recipe:
- **Single trunk anchor** for the fan-out: all N arrows leave the same connection point on the input and diverge with a short shared trunk before splitting horizontally. Symmetry around the spine reads cleaner than per-stream diagonal arrows.
- **Equal-width parallel boxes** in one row. If a stream is conditional (e.g., "only on `improve` path"), dash that single box's stroke — don't add another shape.
- **Mirror the fan-in** at the convergence point: all N arrows arrive at the same connection point on the synthesis node.
- **Spine is vertical, fan is horizontal.** Don't tilt the spine.
- **Cap N at 4.** Beyond 4 parallel streams, group into 2 sub-categories or use a different pattern.

This pattern is the workhorse for diagrams where one decision triggers parallel work that has to be reconciled — most multi-agent designs reduce to a Y-shape (or a chain of Y-shapes).

### Tree (Hierarchy)
Parent-child branching with connecting lines and free-floating text (no boxes needed). Use for: file systems, org charts, taxonomies.
```
  label
  ├── label
  │   ├── label
  │   └── label
  └── label
```
Use `line` elements for the trunk and branches, free-floating text for labels.

### Spiral/Cycle (Continuous Loop)
Elements in sequence with arrow returning to start. Use for: feedback loops, iterative processes, evolution.
```
  □ → □
  ↑     ↓
  □ ← □
```

### Cloud (Abstract State)
Overlapping ellipses with varied sizes. Use for: context, memory, conversations, mental states.

### Assembly Line (Transformation)
Input → Process Box → Output with clear before/after. Use for: transformations, processing, conversion.
```
  ○○○ → [PROCESS] → □□□
  chaos              order
```

### Side-by-Side (Comparison)
Two parallel structures with visual contrast. Use for: before/after, options, trade-offs.

### Gap/Break (Separation)
Visual whitespace or barrier between sections. Use for: phase changes, context resets, boundaries.

### Sequential Workflow (Numbered Pipeline)
N-step left-to-right pipelines where each step hands off to the next. Combines several primitives:

```
   STEP 1     STEP 2     STEP 3     STEP 4
  ┌───────┐  ┌───────┐  ┌───────┐  ┌───────┐
  │ Pull  │→ │ Score │→ │Activate│→ │ Status │
  │ skills│  │       │  │ links │  │ check │
  └───────┘  └───────┘  └───────┘  └───────┘
```

Recipe:
- **Above each box**: small dim caption (`STEP N`, ~14pt, slate `#64748b` or `#94a3b8`).
- **Box**: 180×100 (taller than wide), bound text on 2 lines (2–3 words per line, e.g. `"Pull borrowed\nskills"`).
- **Between boxes**: long arrows (~85px) so the row fills the document column rather than clustering at the left.
- **Shape variety per role**: `ellipse` for entry/exit (start, end), `diamond` for a decision step, `rectangle` for a process step. Mark the climactic step with a deeper-fill rectangle so it visually dominates.
- **Row alignment**: keep ellipses and diamonds close to the row's rectangle height unless the shape needs emphasis. A decision diamond that is much taller than neighboring process boxes reads as a formatting error, not a semantic signal.
- **Subsystem frames**: when a rectangle acts as a lane, subsystem, or phase boundary, size it after placing the child elements. Every child shape and its label must sit fully inside the frame with visible padding on all sides.
- **Pastel fills, near-black `#1e1e1e` strokes, `roughness: 1`**: the Excalidraw house style.
- **Title + subtitle**: free-floating text above the row (28pt title in primary blue; 16pt subtitle in slate). No containers.

This pattern fits "do A, then B, then C" workflows in process docs, README pipelines, and runbooks. Each H4 prose section that follows the diagram should match a step number, so the diagram and the prose can be read together.

### Lines as Structure
Use lines (type: `line`, not arrows) as primary structural elements instead of boxes:
- **Timelines**: Vertical or horizontal line with small dots (10-20px ellipses) at intervals, free-floating labels beside each dot
- **Tree structures**: Vertical trunk line + horizontal branch lines, with free-floating text labels (no boxes needed)
- **Dividers**: Thin dashed lines to separate sections
- **Flow spines**: A central line that elements relate to, rather than connecting boxes

```
Timeline:           Tree:
  ●─── Label 1        │
  │                   ├── item
  ●─── Label 2        │   ├── sub
  │                   │   └── sub
  ●─── Label 3        └── item
```

Lines + free-floating text often creates a cleaner result than boxes + contained text.

---

## Shape Meaning

Choose shape based on what it represents—or use no shape at all:

| Concept Type | Shape | Why |
|--------------|-------|-----|
| Labels, descriptions, details | **none** (free-floating text) | Typography creates hierarchy |
| Section titles, annotations | **none** (free-floating text) | Font size/weight is enough |
| Markers on a timeline | small `ellipse` (10-20px) | Visual anchor, not container |
| Start, trigger, input | `ellipse` | Soft, origin-like |
| End, output, result | `ellipse` | Completion, destination |
| Decision, condition | `diamond` | Classic decision symbol |
| Process, action, step | `rectangle` | Contained action |
| Abstract state, context | overlapping `ellipse` | Fuzzy, cloud-like |
| Hierarchy node | lines + text (no boxes) | Structure through lines |

**Rule**: Use containers for meaningful entities or grouping; omit decorative boxes. Consistent shapes suit equivalent roles. There is no container quota.

---

## Actor vs. Artifact Discipline

When a diagram contains both **actors** (who does the work) and **artifacts** (what they produce), distinguish them with two different visual classes — not just two fills. Reusing the same shape for "the researcher" and "the report the researcher writes" forces readers to parse every label to figure out which is which.

The Shape Meaning table above covers start, end, decision, and process. This subsection adds the actor/artifact split inside the process-rectangle class, plus a "main act" treatment for the climactic step:

| Class | Shape | Stroke | Fill |
|---|---|---|---|
| Actor / role / agent | rounded rectangle | solid near-black `#1e1e1e` | semantic fill (e.g. lavender `#ddd6fe` for LLM/agent) |
| Artifact / deliverable | square-corner rectangle (slightly smaller) | dashed slate `#64748b` | neutral `#f8fafc` |
| Main act (climactic step) | rounded rectangle, ~120 % size | solid near-black | deeper blue `#74c0fc`, larger bound text |

Refer to `color-palette.md` for the exact semantic fills; this table specifies only the *shape-class* additions on top of the palette.

Why this matters: a caption can then say "lavender = agent role; dashed gray = artifact produced" in one line, and the reader scans the figure correctly without reading every label. The reverse — uniform boxes distinguished only by fill — works on screen but fails at column width in print.

Apply this discipline whenever a workflow has both actors and outputs (most agent pipelines, ETL diagrams, editorial workflows, review processes). Skip it when the diagram has only actors *or* only artifacts.

---

## Color as Meaning

Colors encode information, not decoration. Every color choice should come from `references/color-palette.md` — the semantic shape colors, text hierarchy colors, and evidence artifact colors are all defined there.

**Key principles:**
- Each semantic purpose (start, end, decision, AI, error, etc.) has a specific fill/stroke pair
- Free-floating text uses color for hierarchy (titles, subtitles, details — each at a different level)
- Evidence artifacts (code snippets, JSON examples) use their own dark background + colored text scheme
- Always pair a darker stroke with a lighter fill for contrast

**Do not invent new colors.** If a concept doesn't fit an existing semantic category, use Primary/Neutral or Secondary.

---

## Modern Aesthetics

For clean, professional diagrams:

### Roughness
- `roughness: 1` — Excalidraw's signature hand-drawn look. Pairs with the pastel palette to give diagrams the recognisable Excalidraw character.
- `roughness: 0` — Clean, crisp edges. Use only when precision matters more than warmth (engineering schematics, formal architecture diagrams).

**Default to 1.** The diagram should look like Excalidraw, not a generic flowchart tool. Set `roughness: 0` explicitly when the brief calls for it.

### Stroke Width
- `strokeWidth: 1` — Thin, elegant. Good for lines, dividers, subtle connections.
- `strokeWidth: 2` — Standard. Good for shapes and primary arrows.
- `strokeWidth: 3` — Bold. Use sparingly for emphasis (main flow line, key connections).

### Opacity
**Default to `opacity: 100`.** Transparency may express overlap or context when intentional; verify contrast against the actual background.

### Small Markers Instead of Shapes
Instead of full shapes, use small dots (10-20px ellipses) as:
- Timeline markers
- Bullet points
- Connection nodes
- Visual anchors for free-floating text

---

## Layout Principles

### Hierarchy Through Scale
- **Hero**: 300×150 - visual anchor, most important
- **Primary**: 180×90
- **Secondary**: 120×60
- **Small**: 60×40

### Whitespace = Importance
The most important element has the most empty space around it (200px+).

### Flow Direction
Guide the eye: typically left→right or top→bottom for sequences, radial for hub-and-spoke.

### Connections Required
Position alone doesn't show relationships. If A relates to B, there must be an arrow.

---

## Text Rules

**Rule:** the JSON `text` property contains only readable words.

```json
{
  "id": "myElement1",
  "text": "Start",
  "originalText": "Start"
}
```

Settings: `fontSize: 18`, `fontFamily: 5`, `textAlign: "center"`, `verticalAlign: "middle"`

### Multi-line text inside bound shapes

Aim for **2–3 words per line** in shape labels. Embed `\n` directly in the `text` and `originalText` strings:

```json
{
  "text": "Pull borrowed\nskills",
  "originalText": "Pull borrowed\nskills"
}
```

Break lines between words, not inside words. If a label only fits by splitting a word, widen the container, lower the font size, or add another line.

For multi-line bound text to vertically centre inside its container, set the text element's `height` to the actual rendered text height and its `y` so the centre matches the box centre:

```
text.height = lines × fontSize × lineHeight       // e.g. 2 × 16 × 1.25 = 40
text.y      = box.y + (box.height − text.height) / 2
```

A bound text with `verticalAlign: "middle"` and `containerId` set will visually center *only when these values are correct*; mismatched height creates a 5–10px upper drift that looks subtly broken.

### Emoji caveat (headless rendering)

The headless-Chromium renderer doesn't reliably draw emoji glyphs inside bound shape text — they often render as missing-glyph boxes. Keep emojis in surrounding markdown prose (titles, captions, headings outside the diagram), not inside the `.excalidraw` shapes.

---

