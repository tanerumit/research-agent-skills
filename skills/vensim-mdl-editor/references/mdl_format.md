# Vensim .mdl File Format Reference

This document describes the structure of Vensim `.mdl` files as used in
Causal Loop Diagrams (CLD). Understanding this format is essential for
correctly editing node styles, arrow styles, and diagram structure.

---

## High-Level Structure

```
{UTF-8}

<EQUATIONS SECTION>

\\\---/// Sketch information - do not modify anything except names
V300  Do not put anything below this section - it will be ignored
*View 1
$<view header>
<node lines>
<arrow lines>
///---\\\

<optional :L<%^E!@ settings section>
```

---

## 1. Equations Section

Variables are defined before the sketch marker. Two common formats:

**Simple numeric assignment:**
```
"Variable Name"=
    1
    ~   Dmnl
    ~   Description text
    |
```

**Functional dependency (CLD style):**
```
Variable Name  = A FUNCTION OF( Dep1,Dep2\
        ,Dep3)
    ~
    ~
    |
```

---

## 2. Sketch Section

The sketch section lives between `\\\---///` and `///---\\\`.

### View Header

Immediately follows `*View N`:

```
$<bg_color>,<padding>,<default_font>|<size>||<text_color>|<border_color>|...|<zoom_x>,<zoom_y>,<origin_x>,<origin_y>
```

| Field | Description |
|-------|-------------|
| bg_color | Background color R-G-B, e.g. `192-192-192` or `-1--1--1` (transparent/default) |
| padding | Integer (usually 0) |
| default_font | Font name (may be empty) |
| size | Default font size |
| text_color, border_color | Default colors R-G-B format |
| zoom_x, zoom_y | Zoom level (e.g. 96,96 = 100%) |
| origin_x, origin_y | View origin offset |

**Example:**
```
$-1--1--1,0,|12||-1--1--1|-1--1--1|-1--1--1|-1--1--1|-1--1--1|96,96,75,2
$192-192-192,0,Times New Roman|12||0-0-0|0-0-0|0-0-255|-1--1--1|-1--1--1|96,96,100,0
```

---

### Node Lines

Format:
```
10,<id>,<name>,<x>,<y>,<w>,<h>,<shape>,<vis>,<f9>,<style_flags>,<group_id>,<f12>,<f13>,<f14>,<border_color>,<fill_color>,<font_field>,<trailing...>
```

| Field | Position | Description |
|-------|----------|-------------|
| type | 0 | Always `10` |
| id | 1 | Unique integer ID |
| name | 2 | Variable name (quoted with `"` if contains `:`, `&`, etc.) |
| x, y | 3–4 | Position in pixels |
| w, h | 5–6 | Width, height in pixels |
| shape | 7 | `3`=oval/cloud, `8`=rectangle, `2`=text/comment |
| vis | 8 | Visibility flags (usually `3`) |
| f9 | 9 | Usually `0` |
| style_flags | 10 | `42`=normal, `58`=bold outline, `63`=thick border (interventions) |
| group_id | 11 | `-1`=no group, integer=group number for color coding |
| f12–f14 | 12–14 | Extra flags (usually 0 or 1) |
| border_color | 15 | `R-G-B`, e.g. `0-0-0`=black, `-1--1--1`=default, `0-0-255`=blue |
| fill_color | 16 | `R-G-B`, e.g. `255-255-255`=white, `0-0-0`=black |
| font_field | 17 | `FontName\|size\|style\|R-G-B` |
| trailing | 18+ | Extra fields (usually six zeros: `0,0,0,0,0,0`) |

**Font field examples:**
```
Arial|26|B|255-128-0     → Arial, size 26, Bold, orange text
Arial|22||0-0-0          → Arial, size 22, normal, black text
Vensim Sans|28||0-0-255  → Vensim Sans, size 28, normal, blue text
```

Font style codes: `B`=Bold, `I`=Italic, `BI`=Bold+Italic, empty=normal.

**Shape codes:**
- `3` = oval/ellipse (classic CLD variable bubble)
- `8` = rectangle (good for interventions or stocks)
- `2` = plain text (no border)

**Old-format files** (e.g. `shire_basin`) may have `0` in color/font fields,
meaning "use view defaults." When editing, the script replaces `0` with
explicit values.

**Example node lines:**
```
10,1,Drought severity,1439,661,77,73,8,3,0,42,-1,1,0,0,0-0-0,0-0-0,Arial|26|B|255-128-0,0,0,0,0,0,0
10,9,"INTERVENTION 1: Climate-resilient small-scale irrigation development",2327,1932,147,101,3,3,0,63,-1,2,0,0,0-0-255,255-255-255,Arial|24|B|0-0-0,0,0,1,0,0,0
```

---

### Arrow Lines

Two formats exist, distinguished by whether field index 2 is `+` or `-`.

#### New Style (wrt-* files)

```
1,<id>,<from_id>,<to_id>,<curved>,<f5>,<polarity_code>,<f7>,<label_size>,<thickness>,<f10>,<line_color>,<label_font>,<show_label>,|(<wx>,<wy>)|
```

| Field | Position | Description |
|-------|----------|-------------|
| type | 0 | Always `1` |
| id | 1 | Unique integer ID |
| from_id | 2 | Source node ID |
| to_id | 3 | Target node ID |
| curved | 4 | `0`=straight, `1`=curved |
| f5 | 5 | Usually `0` |
| polarity_code | 6 | `0`=no label, `43`=`+` (ASCII), `45`=`-` (ASCII) |
| f7 | 7 | Usually `0` |
| label_size | 8 | Polarity label size (e.g. `42`) |
| thickness | 9 | Line thickness: `64`=thin, `128`=medium, `192`=standard, `256`=thick |
| f10 | 10 | Usually `0` |
| line_color | 11 | `R-G-B`, e.g. `-1--1--1`=default, `255-0-0`=red |
| label_font | 12 | Font for polarity label: `FontName\|size\|style\|R-G-B` |
| show_label | 13 | `1`=show, `0`=hide |
| waypoint | 14 | `\|(x,y)\|` — midpoint for curved arrows |

**Example:**
```
1,13,1,4,1,0,45,0,42,192,0,-1--1--1,Vensim Sans|28||0-0-255,1|(841,403)|
```
→ Arrow id=13, from node 1 to node 4, curved, polarity=`-`, thickness=192, label font=Vensim Sans 28pt blue.

#### Old Style (shire_basin files)

```
1,<id>,<polarity_char>,<from_id>,<to_id>,<curved>,<f6>,<f7>,<f8>,<f9>,<f10>,<f11>,<wx>,<wy>
```

| Field | Position | Description |
|-------|----------|-------------|
| polarity_char | 2 | `+` or `-` (literal character) |
| from_id | 3 | Source node ID |
| to_id | 4 | Target node ID |
| wx, wy | 12–13 | Waypoint x, y coordinates |

**Example:**
```
1,13,-,1,4,1,0,0,0,0,0,0,375,100
```

---

## 3. Colors

Colors are specified as `R-G-B` using `-` as separator (not `/` or `,`).
The value `-1` means "use default" (Vensim renders this as system default).

**Common colors:**
| Color | R-G-B |
|-------|-------|
| Black | `0-0-0` |
| White | `255-255-255` |
| Red | `255-0-0` |
| Green | `0-174-0` |
| Blue | `0-0-255` |
| Orange | `255-128-0` |
| Dark red | `181-0-0` |
| Purple | `128-0-255` |
| Dark green | `0-128-0` |
| Gray | `192-192-192` |
| Default/transparent | `-1--1--1` |

---

## 4. Group IDs

Group IDs (field 11 in node lines) are integers assigned to visually group
related nodes. All nodes with the same group_id can receive the same color
scheme via the `set_group_colors` operation. Typical values from examples:

- `1` = water/hydrology group
- `2` = intervention group
- `-1` = no group (ungrouped)

---

## 5. Arrow Thickness Reference

| Value | Visual Result |
|-------|--------------|
| 64 | Thin / dashed |
| 128 | Medium |
| 192 | Standard (default in wrt files) |
| 256 | Thick / emphasis |
| 384 | Very thick |
