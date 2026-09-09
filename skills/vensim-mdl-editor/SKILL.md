---
name: vensim-mdl-editor
description: >
  Use when editing Vensim .mdl files for causal loop diagrams. Trigger when
  Vensim, CLD, causal loop, .mdl, nodes, arrows, polarity signs, colors,
  fonts, groups, or sketch layout changes are involved. Invoke before
  mutating the sketch section with mdl_editor operations.
theme: modeling
version: v0.1.0
---

# Vensim MDL Editor

## Scope

Vensim `.mdl` sketch editing for causal loop diagrams: node and arrow operations, polarity signs, colors, font sizes, groups, diagram layout, visualizer export, and equation/sketch synchronization through the bundled scripts.

## Non-Goals

- Do not use this for system dynamics model calibration, simulation, or equation design.
- Do not hand-edit `.mdl` sketch lines when an operation can be expressed through `scripts/mdl_editor.py`.
- Use diagram or writing skills when the deliverable is conceptual explanation rather than a Vensim file.
- Treat the role/skill boundary as delivery versus rules: modeling roles own conceptual model choices; this skill supplies file-edit operations.

Edits `.mdl` files (Vensim Causal Loop Diagrams) by composing an operations JSON and running `scripts/mdl_editor.py`. The script mutates the **sketch section** (visual layout) and keeps the **equations section** (variable definitions) in sync.

## File format quick reference

Read [`references/mdl_format.md`](references/mdl_format.md) for the full specification. Key facts:

- **Sketch section** is between `\\\---///` and `///---\\\`.
- **Node lines** start with `10,` — they define variables/stocks visually.
- **Arrow lines** start with `1,` (but **not** `10,`) — they define causal links.
- **Colors** use `R-G-B` format with dashes (e.g. `255-128-0`), not slashes.
- **Polarity codes:** `43` = `+`, `45` = `-`, `0` = none (ASCII character codes).
- **Two file formats** exist: "new style" (`wrt-*` files with full color info) and "old style" (`shire_basin`-style, where `0` means use view defaults).

## Workflow

1. **Read the file.** Note format (old vs new style by checking node lines for `R-G-B` color values vs bare `0`). Identify `group_id`s used (field 11 of node lines). List node names and IDs for any targeted operations. Note existing font sizes and colors.
2. **Build an operations JSON.** Compose the changes as a list of typed operations. Operation types and JSON shapes are catalogued in [`references/operations.md`](references/operations.md). Load that reference when composing or reviewing operations.
3. **Run the script.**

   ```bash
   python <skill_dir>/scripts/mdl_editor.py <input.mdl> <operations.json> <output.mdl>
   ```

   Prints each applied operation and warnings about missing node names.
4. **Verify.** Read the output file and spot-check a few nodes/arrows. Always confirm before delivery — the script is regex-based, not a full parser.

## Operation families

The catalogue in [`references/operations.md`](references/operations.md) is organized into four families:

- **Font** — `set_font_global`, `set_font_size_global`.
- **Color** — `set_colors_global`, `set_background_color`, `set_node_style`, `set_nodes_by_name`, `set_group_colors`.
- **Arrow** — `set_arrow_thickness_global`, `set_arrow_color_global`, `set_polarity_visibility_global`, `set_polarity_font_global`, `set_arrow_polarity`, `set_arrow_style`.
- **Structural** — `add_node`, `add_link`, `rename_node`, `delete_node`, `delete_nodes_by_name`.

The reference also includes worked examples for common workflows (apply a global color theme, color subcomponents by group, add a variable with connections) and a "tips and edge cases" section covering name quoting, old-style file handling, group ID inspection, polarity-sign conventions, and coordinate ranges.

## Visualizer (PNG export)

```bash
python <skill_dir>/scripts/mdl_visualizer.py input.mdl output.png \
    [--figwidth 18] [--figheight 12] [--dpi 150]
```

Renders the sketch as a PNG using matplotlib: ovals (shape 3) and rectangles (shape 8) drawn with node colors, causal arrows with `+`/`−` labels, node text colored per the font color field. Requires `matplotlib` and `numpy` — use a conda environment that has them:

```bash
/path/to/envs/my_env/python.exe <skill_dir>/scripts/mdl_visualizer.py model.mdl model.png
```

## Verification

- Read the input file and identify old-style versus new-style format before composing operations.
- Run `scripts/mdl_editor.py` and inspect warnings about missing node names or unsupported operations.
- Read the output `.mdl` and spot-check changed node and arrow lines.
- Render a PNG with `scripts/mdl_visualizer.py` when visual layout matters.
- Report skipped render checks, regex-parser limitations, and residual risk.

## Output

- State the input path, output path, operation families used, warnings, visualizer status, and remaining risk.
- Preserve the operations JSON or summarize it clearly enough to replay.

## References

- `references/mdl_format.md` — Vensim sketch/equation structure and field meanings.
- `references/operations.md` — operation JSON schema, families, examples, and edge cases.
