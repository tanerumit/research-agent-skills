# Color Palette & Brand Style

**This is the single source of truth for all colors and brand-specific styles.** To customize diagrams for your own brand, edit this file — everything else in the skill is universal.

---

## Shape Colors (Semantic)

Colors encode meaning, not decoration. Each semantic purpose has a fill, paired with a uniform near-black stroke (`#1e1e1e`) — this is the Excalidraw house style.

| Semantic Purpose | Fill | When to Use |
|------------------|------|------|
| Start / Trigger / Entry | `#ffd8a8` (peach) | First node in a sequence, sources, inputs |
| Decision | `#ffec99` (soft yellow) | Diamond shapes for human or branching calls |
| Process | `#a5d8ff` (sky blue) | Standard intermediate work step |
| Main act / Climactic process | `#74c0fc` (deeper blue) | The pivotal step in a workflow — pulls the eye |
| End / Success | `#b2f2bb` (mint) | Last node, completion, verification |
| Warning / Reset | `#fee2e2` | Errors, resets, breakpoints |
| AI / LLM | `#ddd6fe` | Steps backed by a model call |
| Inactive / Disabled | `#dbeafe` (use dashed stroke) | Skipped or deprecated steps |

**Strokes**: use `#1e1e1e` on every shape. Don't pair a stroke with each fill — uniform near-black outlines are part of the Excalidraw look.

**Legacy palette** (kept for backwards compatibility — prefer the table above for new diagrams):

| Purpose | Fill | Stroke |
|---|---|---|
| Primary/Neutral | `#3b82f6` | `#1e3a5f` |
| Secondary | `#60a5fa` | `#1e3a5f` |
| Tertiary | `#93c5fd` | `#1e3a5f` |
| Error | `#fecaca` | `#b91c1c` |

---

## Text Colors (Hierarchy)

Use color on free-floating text to create visual hierarchy without containers.

| Level | Color | Use For |
|-------|-------|---------|
| Title | `#1e40af` | Section headings, major labels |
| Subtitle | `#3b82f6` | Subheadings, secondary labels |
| Body/Detail | `#64748b` | Descriptions, annotations, metadata |
| On light fills | `#374151` | Text inside light-colored shapes |
| On dark fills | `#ffffff` | Text inside dark-colored shapes |

---

## Evidence Artifact Colors

Used for code snippets, data examples, and other concrete evidence inside technical diagrams.

| Artifact | Background | Text Color |
|----------|-----------|------------|
| Code snippet | `#1e293b` | Syntax-colored (language-appropriate) |
| JSON/data example | `#1e293b` | `#22c55e` (green) |

---

## Default Stroke & Line Colors

| Element | Color |
|---------|-------|
| Shape strokes | Near-black `#1e1e1e` (Excalidraw default) |
| Arrows | Near-black `#1e1e1e`, `roughness: 1` to match the shapes |
| Structural lines (dividers, trees, timelines) | Slate `#64748b` |
| Caption labels (e.g. "STEP 1" above a box) | Slate `#94a3b8` (cooler) or `#64748b` (warmer) |
| Marker dots (fill + stroke) | Slate `#64748b` |

---

## Background

| Property | Value |
|----------|-------|
| Canvas background | `#ffffff` |
