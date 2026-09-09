# Vensim MDL Operations Reference

Full catalogue of operations accepted by `scripts/mdl_editor.py`. Operations go in an `"operations"` array in the JSON file:

```json
{
  "operations": [
    { "type": "...", ... }
  ]
}
```

## Font operations

### `set_font_global`

Change font for **all** nodes.

```json
{
  "type": "set_font_global",
  "font": "Arial",
  "size": 16,
  "style": "B",
  "text_color": "0-0-0"
}
```

All fields optional. `style`: `"B"`=bold, `"I"`=italic, `"BI"`=bold+italic, `""`=normal.

### `set_font_size_global`

Quick shorthand to change only font size for all nodes.

```json
{ "type": "set_font_size_global", "size": 14 }
```

## Color operations

### `set_colors_global`

Apply border/fill/text colors to **all** nodes.

```json
{
  "type": "set_colors_global",
  "border": "0-0-0",
  "fill": "240-248-255",
  "text_color": "0-0-128"
}
```

### `set_background_color`

Change the view background color (the `$...` header line in the sketch).

```json
{ "type": "set_background_color", "color": "240-240-240" }
```

### `set_node_style`

Style a **single** node by name.

```json
{
  "type": "set_node_style",
  "name": "Drought severity",
  "border": "255-0-0",
  "fill": "255-240-240",
  "text_color": "128-0-0",
  "font": "Arial",
  "size": 18,
  "font_style": "B",
  "shape": 8
}
```

All fields except `name` are optional.

### `set_nodes_by_name`

Apply the same style to a **list** of named nodes.

```json
{
  "type": "set_nodes_by_name",
  "names": ["Drought severity", "Extreme rainfall & flooding"],
  "border": "255-128-0",
  "fill": "255-240-220",
  "text_color": "180-60-0"
}
```

### `set_group_colors`

Apply styles to all nodes sharing the same `group_id` (field 11 in node lines). Use this for subcomponent color coding — first inspect the file to find group IDs.

```json
{
  "type": "set_group_colors",
  "group": 1,
  "border": "0-0-200",
  "fill": "220-230-255",
  "text_color": "0-0-128",
  "font": "Arial",
  "size": 14
}
```

## Arrow operations

### `set_arrow_thickness_global`

Change line thickness for all arrows. `64`=thin, `128`=medium, `192`=standard, `256`=thick, `384`=very thick.

```json
{ "type": "set_arrow_thickness_global", "thickness": 192 }
```

### `set_arrow_color_global`

Change line color for all arrows.

```json
{ "type": "set_arrow_color_global", "color": "64-64-64" }
```

### `set_polarity_visibility_global`

Show or hide `+`/`-` polarity labels on all arrows. When `show: true`, any arrow currently showing no label gets `+` as default.

```json
{ "type": "set_polarity_visibility_global", "show": true }
```

### `set_polarity_font_global`

Change the font used to render polarity sign labels on all arrows.

```json
{
  "type": "set_polarity_font_global",
  "font": "Arial",
  "size": 24,
  "style": "B",
  "color": "0-0-0"
}
```

### `set_arrow_polarity`

Set the polarity for the arrow(s) connecting two specific nodes.

```json
{
  "type": "set_arrow_polarity",
  "from": "Drought severity",
  "to": "River flow",
  "polarity": "-"
}
```

### `set_arrow_style`

Modify properties of a specific arrow by its ID number.

```json
{
  "type": "set_arrow_style",
  "id": 13,
  "thickness": 256,
  "color": "255-0-0",
  "polarity": "+",
  "curved": 1
}
```

## Structural operations

### `add_node`

Add a new variable/stock node to the diagram. Also adds a stub equation. Shape options: `3`=oval (classic CLD bubble), `8`=rectangle, `2`=plain text.

```json
{
  "type": "add_node",
  "name": "Water stress index",
  "x": 900,
  "y": 400,
  "w": 100,
  "h": 50,
  "shape": 8,
  "border": "0-0-200",
  "fill": "220-230-255",
  "text_color": "0-0-128",
  "font": "Arial",
  "size": 16,
  "font_style": "",
  "group": "-1"
}
```

### `add_link`

Add a causal arrow from one node to another. Also updates the target's equation.

```json
{
  "type": "add_link",
  "from": "Drought severity",
  "to": "Water stress index",
  "polarity": "-",
  "thickness": 192,
  "curved": 1,
  "color": "-1--1--1",
  "label_font": "Arial|24|B|0-0-0"
}
```

### `rename_node`

Rename a node (updates both sketch and equations section).

```json
{
  "type": "rename_node",
  "old_name": "Old Variable Name",
  "new_name": "New Variable Name"
}
```

### `delete_node`

Delete a single node: removes its sketch line, all connected arrows, its equation block, and all references to it from other equations' `A FUNCTION OF(...)` lists.

```json
{
  "type": "delete_node",
  "name": "INTERVENTION 1: Climate Resilient WASH Infras."
}
```

### `delete_nodes_by_name`

Delete multiple nodes in one operation. Applies `delete_node` logic sequentially (refreshing state after each removal so IDs stay consistent).

```json
{
  "type": "delete_nodes_by_name",
  "names": [
    "INTERVENTION 1: Climate Resilient WASH Infras.",
    "INTERVENTION 2: National GW Monitoring & Management Sys.",
    "INTERVENTION 3: WASH Emergency Preparedness and Response Sys.",
    "INTERVENTION 4: Governance and Coordination Strengthening"
  ]
}
```

## Typical workflows

### Apply a global color theme

```json
{
  "operations": [
    { "type": "set_background_color", "color": "245-245-250" },
    { "type": "set_font_global", "font": "Arial", "size": 14, "style": "" },
    { "type": "set_colors_global", "border": "80-80-120", "fill": "230-235-255", "text_color": "20-20-80" },
    { "type": "set_arrow_thickness_global", "thickness": 192 },
    { "type": "set_arrow_color_global", "color": "80-80-120" },
    { "type": "set_polarity_font_global", "font": "Arial", "size": 20, "style": "B", "color": "0-0-0" }
  ]
}
```

### Color subcomponents differently

First inspect the file to find which group_ids are used:

```python
import re
content = open('model.mdl').read()
sketch = content[content.find('\\\\\\---///'):content.find('///---\\\\\\')]
groups = set(re.findall(r'^10,\d+,[^,]+,\d+,\d+,\d+,\d+,\d+,\d+,\d+,\d+,(-?\d+)', sketch, re.MULTILINE))
print("Group IDs:", groups)
for line in sketch.split('\n'):
    if line.startswith('10,'):
        parts = line.split(',')
        if len(parts) > 11:
            print(f"  Group {parts[11]}: {parts[2]}")
```

Then apply:

```json
{
  "operations": [
    { "type": "set_group_colors", "group": 1, "border": "200-50-0", "fill": "255-230-210", "text_color": "150-30-0" },
    { "type": "set_group_colors", "group": 2, "border": "0-150-0",  "fill": "210-255-210", "text_color": "0-100-0" },
    { "type": "set_group_colors", "group": 3, "border": "0-0-200",  "fill": "210-220-255", "text_color": "0-0-150" }
  ]
}
```

### Add a new variable with connections

```json
{
  "operations": [
    {
      "type": "add_node",
      "name": "Climate risk index",
      "x": 1200, "y": 600,
      "w": 110, "h": 50,
      "shape": 8,
      "border": "150-0-0", "fill": "255-220-220",
      "text_color": "100-0-0", "font": "Arial", "size": 16
    },
    {
      "type": "add_link",
      "from": "Drought severity",
      "to": "Climate risk index",
      "polarity": "+",
      "thickness": 192
    },
    {
      "type": "add_link",
      "from": "Extreme rainfall & flooding",
      "to": "Climate risk index",
      "polarity": "+",
      "thickness": 192
    }
  ]
}
```

## Tips and edge cases

**Quoting in sketch names.** Names containing `:`, `&`, `(`, `)` are quoted with double-quotes in sketch lines (e.g. `"Extreme rainfall & flooding"`). The script handles this automatically — always pass unquoted names in operations JSON.

**Old-style files (shire_basin format).** These have `0` in color/font fields. When you apply any color/font operation, the script replaces `0` with explicit values. This is correct — Vensim will render explicit values identically.

**Group IDs.** Inspect the file first (see Typical workflows above) to discover which group_ids are in use before applying `set_group_colors`. If group_ids are all `-1`, use `set_nodes_by_name` or `set_node_style` instead.

**Polarity signs in old-style arrows.** Old-style arrows embed the polarity character directly (`+` or `-`). The `set_arrow_polarity` operation handles both styles.

**Position coordinates.** Vensim uses pixel coordinates. Typical diagrams span 0–3000 in x and 0–2000 in y. When adding nodes, inspect existing node positions to choose coordinates that don't overlap.

**Adding links updates equations.** `add_link` automatically adds the `from` node as a dependency in the `to` node's `A FUNCTION OF(...)` equation. For simple numeric equations (not using `A FUNCTION OF`), the equation is left as-is.
