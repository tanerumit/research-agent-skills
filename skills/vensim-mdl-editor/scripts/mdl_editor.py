#!/usr/bin/env python3
"""
Vensim MDL CLD Editor
=====================
Edits the sketch/visual section of Vensim .mdl files used for Causal Loop Diagrams.

Handles: font sizes, color schemes, border colors, arrow thickness & polarity,
         adding new nodes (stocks/variables) and links.

Usage:
    python mdl_editor.py <input.mdl> <operations.json> <output.mdl>

Operations JSON format:
    {
        "operations": [
            {"type": "...", ...}
        ]
    }

See SKILL.md for full operations reference.
"""

import json
import re
import sys
import os
from copy import deepcopy
from typing import List, Dict, Optional, Tuple, Any


# ─────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────

def split_csv_respect_quotes(line: str) -> List[str]:
    """Split comma-separated values, respecting double-quoted strings."""
    parts = []
    current = []
    in_quotes = False
    for ch in line:
        if ch == '"':
            in_quotes = not in_quotes
            current.append(ch)
        elif ch == ',' and not in_quotes:
            parts.append(''.join(current))
            current = []
        else:
            current.append(ch)
    if current:
        parts.append(''.join(current))
    return parts


def needs_quoting(name: str) -> bool:
    """Return True if name needs double-quoting in a sketch line."""
    # Quote if contains special chars (but NOT simple alphanumeric+space)
    return any(c in name for c in ':&()[]{}%$#@!?')


def format_name_for_sketch(name: str) -> str:
    """Format a name for use in sketch line (quote if necessary)."""
    if needs_quoting(name) or '"' in name:
        clean = name.strip('"')
        return f'"{clean}"'
    return name


def parse_font_field(field: str) -> dict:
    """Parse 'FontName|size|style|R-G-B' into a dict."""
    fp = field.split('|')
    return {
        'name': fp[0] if len(fp) > 0 else '',
        'size': fp[1] if len(fp) > 1 else '12',
        'style': fp[2] if len(fp) > 2 else '',
        'color': fp[3] if len(fp) > 3 else '0-0-0',
    }


def build_font_field(font: dict) -> str:
    """Build 'FontName|size|style|R-G-B' from dict."""
    return f"{font['name']}|{font['size']}|{font['style']}|{font['color']}"


# ─────────────────────────────────────────────────────────────────
# Node parsing / reconstruction
# ─────────────────────────────────────────────────────────────────

def parse_node_line(line: str) -> Optional[dict]:
    """
    Parse a sketch node line (starts with '10,').

    Field layout:
      [0]  type=10
      [1]  id
      [2]  name (may be quoted)
      [3]  x
      [4]  y
      [5]  width
      [6]  height
      [7]  shape  (3=oval/cloud, 8=rectangle, 2=text)
      [8]  vis_flags
      [9]  f9
      [10] style_flags  (42=normal, 58=bold, 63=thick-border intervention)
      [11] group_id  (-1=ungrouped, integer=group)
      [12] f12
      [13] f13
      [14] f14
      [15] border_color  (R-G-B or '0')
      [16] fill_color    (R-G-B or '0')
      [17] font|size|style|text_color  (or '0' in old-style files)
      [18..] trailing fields
    """
    parts = split_csv_respect_quotes(line.strip())
    if len(parts) < 15:
        return None

    node = {
        '_type': '10',
        '_raw': line,
        'id': int(parts[1]),
        'name': parts[2].strip('"'),
        'raw_name': parts[2],          # preserve original quoting
        'x': parts[3],
        'y': parts[4],
        'w': parts[5],
        'h': parts[6],
        'shape': parts[7],
        'vis': parts[8],
        'f9': parts[9],
        'style': parts[10],
        'group': parts[11],
        'f12': parts[12],
        'f13': parts[13],
        'f14': parts[14],
        'border': parts[15] if len(parts) > 15 else '0',
        'fill':   parts[16] if len(parts) > 16 else '0',
    }

    # Font field – might be '0' in old-format files
    raw_font = parts[17] if len(parts) > 17 else '0'
    if '|' in raw_font:
        node['font'] = parse_font_field(raw_font)
    else:
        # Old-format: no explicit font → use placeholder
        node['font'] = {'name': '', 'size': raw_font if raw_font.isdigit() else '12',
                        'style': '', 'color': '0-0-0'}

    node['trailing'] = parts[18:] if len(parts) > 18 else []
    return node


def reconstruct_node(node: dict) -> str:
    """Reconstruct a node dict back to a sketch line string."""
    font_field = build_font_field(node['font'])
    parts = [
        node['_type'],
        str(node['id']),
        node['raw_name'],
        node['x'],
        node['y'],
        node['w'],
        node['h'],
        node['shape'],
        node['vis'],
        node['f9'],
        node['style'],
        node['group'],
        node['f12'],
        node['f13'],
        node['f14'],
        node['border'],
        node['fill'],
        font_field,
    ] + node.get('trailing', [])
    return ','.join(str(p) for p in parts)


# ─────────────────────────────────────────────────────────────────
# Arrow parsing / reconstruction
# ─────────────────────────────────────────────────────────────────

def parse_arrow_line(line: str) -> Optional[dict]:
    """
    Parse a sketch arrow line (starts with '1,' but NOT '10,').

    Two formats exist:

    NEW STYLE (used in wrt-* files):
      1,id,from_id,to_id,curved,f5,polarity_code,f7,label_size,thickness,
        f10,line_color,label_font,show_label,|(wx,wy)|

      polarity_code: 0=none, 43='+', 45='-'
      thickness: integer (64=thin, 128=medium, 192=standard, 256=thick)

    OLD STYLE (used in shire_basin):
      1,id,polarity_char,from_id,to_id,curved,f6,f7,f8,f9,f10,f11,wx,wy
      polarity_char: '+' or '-'
    """
    parts = split_csv_respect_quotes(line.strip())
    if len(parts) < 5:
        return None

    arrow = {'_raw': line, 'parts': parts}

    # Detect style: old-style has '+' or '-' as 3rd field
    if len(parts) > 2 and parts[2] in ('+', '-'):
        arrow['style'] = 'old'
        arrow['id'] = int(parts[1])
        arrow['polarity_char'] = parts[2]
        arrow['from_id'] = int(parts[3]) if len(parts) > 3 else 0
        arrow['to_id'] = int(parts[4]) if len(parts) > 4 else 0
        arrow['trailing'] = parts[5:]
    else:
        arrow['style'] = 'new'
        arrow['id'] = int(parts[1])
        arrow['from_id'] = int(parts[2]) if len(parts) > 2 else 0
        arrow['to_id'] = int(parts[3]) if len(parts) > 3 else 0
        arrow['curved'] = parts[4] if len(parts) > 4 else '1'
        arrow['f5'] = parts[5] if len(parts) > 5 else '0'
        arrow['polarity_code'] = int(parts[6]) if len(parts) > 6 and parts[6].lstrip('-').isdigit() else 0
        arrow['f7'] = parts[7] if len(parts) > 7 else '0'
        arrow['label_size'] = parts[8] if len(parts) > 8 else '42'
        arrow['thickness'] = parts[9] if len(parts) > 9 else '192'
        arrow['f10'] = parts[10] if len(parts) > 10 else '0'
        arrow['line_color'] = parts[11] if len(parts) > 11 else '-1--1--1'
        arrow['label_font'] = parts[12] if len(parts) > 12 else ''
        arrow['show_label'] = parts[13] if len(parts) > 13 else '1'
        arrow['waypoint'] = parts[14] if len(parts) > 14 else '|(0,0)|'

    return arrow


def reconstruct_arrow(arrow: dict) -> str:
    """Reconstruct an arrow dict back to a sketch line string."""
    if arrow['style'] == 'old':
        parts = (
            ['1', str(arrow['id']), arrow['polarity_char'],
             str(arrow['from_id']), str(arrow['to_id'])]
            + arrow.get('trailing', [])
        )
        return ','.join(parts)
    else:
        parts = [
            '1',
            str(arrow['id']),
            str(arrow['from_id']),
            str(arrow['to_id']),
            arrow['curved'],
            arrow['f5'],
            str(arrow['polarity_code']),
            arrow['f7'],
            arrow['label_size'],
            str(arrow['thickness']),
            arrow['f10'],
            arrow['line_color'],
            arrow['label_font'],
            arrow['show_label'],
            arrow['waypoint'],
        ]
        return ','.join(parts)


# ─────────────────────────────────────────────────────────────────
# MDL file parser
# ─────────────────────────────────────────────────────────────────

class MDLFile:
    """Holds a parsed Vensim .mdl file with mutable sketch lines."""

    SKETCH_START = r'\\\---///'
    SKETCH_END = '///---\\\\\\'

    def __init__(self, content: str):
        self.content = content
        self._parse()

    def _parse(self):
        start_marker = '\\\\---///'   # find \---/// within \\\---/// marker
        end_marker   = '///---\\\\'  # find ///---\\ within ///---\\\ marker

        si = self.content.find(start_marker)
        ei = self.content.find('///---\\\\')

        if si == -1:
            raise ValueError("Sketch section start marker not found in .mdl file")

        self.equations = self.content[:si]

        if ei == -1:
            sketch_raw = self.content[si:]
            self.post_sketch = ''
        else:
            sketch_raw = self.content[si:ei + len('///---\\\\')]
            self.post_sketch = self.content[ei + len('///---\\\\'):]

        self.sketch_lines = sketch_raw.split('\n')

    # ── accessors ──────────────────────────────────────────────

    def get_nodes(self) -> List[Tuple[int, dict]]:
        """Return [(line_idx, node_dict), ...] for all node lines."""
        result = []
        for i, raw in enumerate(self.sketch_lines):
            s = raw.strip()
            if s.startswith('10,'):
                n = parse_node_line(s)
                if n:
                    result.append((i, n))
        return result

    def get_arrows(self) -> List[Tuple[int, dict]]:
        """Return [(line_idx, arrow_dict), ...] for all arrow lines."""
        result = []
        for i, raw in enumerate(self.sketch_lines):
            s = raw.strip()
            # Arrow lines start with '1,' but NOT '10,'
            if re.match(r'^1,\d+,', s) and not s.startswith('10,'):
                a = parse_arrow_line(s)
                if a:
                    result.append((i, a))
        return result

    def get_view_header_line_idx(self) -> int:
        """Return the line index of the $... view header."""
        for i, line in enumerate(self.sketch_lines):
            if line.strip().startswith('$'):
                return i
        return -1

    def get_sketch_end_idx(self) -> int:
        """Return line index of ///---\\\\."""
        for i, line in enumerate(self.sketch_lines):
            if line.strip().startswith('///---'):
                return i
        return len(self.sketch_lines)

    def update_node(self, line_idx: int, node: dict):
        self.sketch_lines[line_idx] = reconstruct_node(node)

    def update_arrow(self, line_idx: int, arrow: dict):
        self.sketch_lines[line_idx] = reconstruct_arrow(arrow)

    def insert_before_end(self, new_line: str):
        """Insert a line just before ///---\\\\."""
        end_idx = self.get_sketch_end_idx()
        self.sketch_lines.insert(end_idx, new_line)

    def rebuild(self) -> str:
        """Reconstruct the complete .mdl file string."""
        return self.equations + '\n'.join(self.sketch_lines) + self.post_sketch

    def get_max_id(self) -> int:
        """Return the highest node/arrow ID found in sketch."""
        max_id = 0
        for _, n in self.get_nodes():
            max_id = max(max_id, n['id'])
        for _, a in self.get_arrows():
            max_id = max(max_id, a['id'])
        return max_id


# ─────────────────────────────────────────────────────────────────
# Operations engine
# ─────────────────────────────────────────────────────────────────

def build_name_map(nodes):
    """Build {name: (line_idx, node_dict)} from node list."""
    return {n['name']: (li, n) for li, n in nodes}


def build_id_map(nodes):
    """Build {id: (line_idx, node_dict)} from node list."""
    return {n['id']: (li, n) for li, n in nodes}


def apply_operations(mdl: MDLFile, operations: List[dict]) -> List[str]:
    """Apply all operations in order. Returns list of change descriptions."""
    nodes = mdl.get_nodes()
    arrows = mdl.get_arrows()
    name_map = build_name_map(nodes)
    id_map = build_id_map(nodes)
    arrow_map = {a['id']: (li, a) for li, a in arrows}
    changes = []

    def refresh():
        nonlocal nodes, arrows, name_map, id_map, arrow_map
        nodes = mdl.get_nodes()
        arrows = mdl.get_arrows()
        name_map = build_name_map(nodes)
        id_map = build_id_map(nodes)
        arrow_map = {a['id']: (li, a) for li, a in arrows}

    for op in operations:
        t = op.get('type', '')

        # ── Font operations ───────────────────────────────────────

        if t == 'set_font_global':
            # Apply font properties to ALL nodes
            for li, node in nodes:
                if 'font' in op:    node['font']['name'] = op['font']
                if 'size' in op:    node['font']['size'] = str(op['size'])
                if 'style' in op:   node['font']['style'] = op['style']
                if 'text_color' in op: node['font']['color'] = op['text_color']
                mdl.update_node(li, node)
            changes.append(f"set_font_global → {op}")

        elif t == 'set_font_size_global':
            size = str(op['size'])
            for li, node in nodes:
                node['font']['size'] = size
                mdl.update_node(li, node)
            changes.append(f"set_font_size_global → {size}")

        # ── Color / border operations ─────────────────────────────

        elif t == 'set_colors_global':
            # Apply border/fill/text_color to ALL nodes
            for li, node in nodes:
                if 'border' in op:      node['border'] = op['border']
                if 'fill' in op:        node['fill'] = op['fill']
                if 'text_color' in op:  node['font']['color'] = op['text_color']
                mdl.update_node(li, node)
            changes.append(f"set_colors_global → {op}")

        elif t == 'set_background_color':
            # Change the view background color in the $... header line
            hi = mdl.get_view_header_line_idx()
            if hi >= 0:
                header = mdl.sketch_lines[hi]
                new_header = re.sub(r'^\$[^,]+', f'${op["color"]}', header)
                mdl.sketch_lines[hi] = new_header
                changes.append(f"set_background_color → {op['color']}")

        elif t == 'set_node_style':
            # Apply styles to one specific node by name
            name = op.get('name')
            if name not in name_map:
                print(f"  WARNING: node '{name}' not found")
                continue
            li, node = name_map[name]
            for key in ('border', 'fill', 'shape', 'w', 'h', 'style'):
                if key in op:
                    node[key] = str(op[key])
            if 'font' in op:    node['font']['name'] = op['font']
            if 'size' in op:    node['font']['size'] = str(op['size'])
            if 'font_style' in op: node['font']['style'] = op['font_style']
            if 'text_color' in op: node['font']['color'] = op['text_color']
            mdl.update_node(li, node)
            changes.append(f"set_node_style '{name}'")

        elif t == 'set_nodes_by_name':
            # Apply styles to a list of named nodes
            names = op.get('names', [])
            styled = 0
            for name in names:
                if name not in name_map:
                    print(f"  WARNING: node '{name}' not found")
                    continue
                li, node = name_map[name]
                for key in ('border', 'fill'):
                    if key in op: node[key] = op[key]
                if 'font' in op:    node['font']['name'] = op['font']
                if 'size' in op:    node['font']['size'] = str(op['size'])
                if 'font_style' in op: node['font']['style'] = op['font_style']
                if 'text_color' in op: node['font']['color'] = op['text_color']
                mdl.update_node(li, node)
                styled += 1
            changes.append(f"set_nodes_by_name → {styled} nodes styled")

        elif t == 'set_group_colors':
            # Apply styles to all nodes belonging to a specific group_id
            group_id = str(op.get('group', ''))
            styled = 0
            for li, node in nodes:
                if node['group'] == group_id:
                    for key in ('border', 'fill'):
                        if key in op: node[key] = op[key]
                    if 'font' in op:    node['font']['name'] = op['font']
                    if 'size' in op:    node['font']['size'] = str(op['size'])
                    if 'font_style' in op: node['font']['style'] = op['font_style']
                    if 'text_color' in op: node['font']['color'] = op['text_color']
                    mdl.update_node(li, node)
                    styled += 1
            changes.append(f"set_group_colors group={group_id} → {styled} nodes")

        # ── Arrow operations ──────────────────────────────────────

        elif t == 'set_arrow_thickness_global':
            thickness = str(op['thickness'])
            count = 0
            for li, arrow in arrows:
                if arrow['style'] == 'new':
                    arrow['thickness'] = thickness
                    mdl.update_arrow(li, arrow)
                    count += 1
            changes.append(f"set_arrow_thickness_global → {thickness} ({count} arrows)")

        elif t == 'set_arrow_color_global':
            color = op['color']
            count = 0
            for li, arrow in arrows:
                if arrow['style'] == 'new':
                    arrow['line_color'] = color
                    mdl.update_arrow(li, arrow)
                    count += 1
            changes.append(f"set_arrow_color_global → {color} ({count} arrows)")

        elif t == 'set_polarity_font_global':
            # Change the font used to render polarity labels (+/-) on all arrows
            for li, arrow in arrows:
                if arrow['style'] == 'new':
                    lf = parse_font_field(arrow['label_font']) if '|' in arrow.get('label_font', '') else {'name': '', 'size': '28', 'style': '', 'color': '0-0-0'}
                    if 'font' in op:  lf['name'] = op['font']
                    if 'size' in op:  lf['size'] = str(op['size'])
                    if 'style' in op: lf['style'] = op['style']
                    if 'color' in op: lf['color'] = op['color']
                    arrow['label_font'] = build_font_field(lf)
                    mdl.update_arrow(li, arrow)
            changes.append(f"set_polarity_font_global → {op}")

        elif t == 'set_polarity_visibility_global':
            # show: true → ensure each arrow has a polarity code
            # show: false → set polarity_code to 0 (hide)
            show = op.get('show', True)
            count = 0
            for li, arrow in arrows:
                if arrow['style'] == 'new':
                    if not show:
                        arrow['polarity_code'] = 0
                    else:
                        # Only set default '+' if currently hidden (0)
                        if arrow['polarity_code'] == 0:
                            arrow['polarity_code'] = 43  # +
                    mdl.update_arrow(li, arrow)
                    count += 1
            changes.append(f"set_polarity_visibility_global show={show} ({count} arrows)")

        elif t == 'set_arrow_polarity':
            # Set polarity for arrow(s) matching from/to node names
            from_name = op.get('from')
            to_name = op.get('to')
            polarity = op.get('polarity', '+')
            p_code = 43 if polarity == '+' else 45

            from_id = name_map[from_name][1]['id'] if from_name and from_name in name_map else None
            to_id   = name_map[to_name][1]['id']   if to_name   and to_name   in name_map else None

            count = 0
            for li, arrow in arrows:
                match = True
                if from_id is not None and arrow.get('from_id') != from_id:
                    match = False
                if to_id is not None and arrow.get('to_id') != to_id:
                    match = False
                if match:
                    if arrow['style'] == 'new':
                        arrow['polarity_code'] = p_code
                        mdl.update_arrow(li, arrow)
                    elif arrow['style'] == 'old':
                        arrow['polarity_char'] = polarity
                        mdl.update_arrow(li, arrow)
                    count += 1
            changes.append(f"set_arrow_polarity {from_name}→{to_name} = {polarity} ({count} arrows)")

        elif t == 'set_arrow_style':
            # Set style for a specific arrow by its ID
            arrow_id = op.get('id')
            if arrow_id not in arrow_map:
                print(f"  WARNING: arrow id={arrow_id} not found")
                continue
            li, arrow = arrow_map[arrow_id]
            if arrow['style'] == 'new':
                if 'thickness' in op:   arrow['thickness'] = str(op['thickness'])
                if 'color' in op:       arrow['line_color'] = op['color']
                if 'polarity' in op:    arrow['polarity_code'] = 43 if op['polarity'] == '+' else 45 if op['polarity'] == '-' else 0
                if 'curved' in op:      arrow['curved'] = str(op['curved'])
                mdl.update_arrow(li, arrow)
            changes.append(f"set_arrow_style id={arrow_id}")

        # ── Add new elements ──────────────────────────────────────

        elif t == 'add_node':
            name = op['name']
            x = op.get('x', 500)
            y = op.get('y', 500)
            w = op.get('w', 80)
            h = op.get('h', 40)
            shape = op.get('shape', 8)
            border = op.get('border', '0-0-0')
            fill   = op.get('fill', '255-255-255')
            font_name  = op.get('font', 'Arial')
            font_size  = str(op.get('size', 16))
            font_style = op.get('font_style', '')
            text_color = op.get('text_color', '0-0-0')
            group      = str(op.get('group', '-1'))
            style_flag = str(op.get('style_flag', '42'))

            new_id = mdl.get_max_id() + 1
            raw_name = format_name_for_sketch(name)

            node = {
                '_type': '10',
                '_raw': '',
                'id': new_id,
                'name': name,
                'raw_name': raw_name,
                'x': str(x),
                'y': str(y),
                'w': str(w),
                'h': str(h),
                'shape': str(shape),
                'vis': '3',
                'f9': '0',
                'style': style_flag,
                'group': group,
                'f12': '1',
                'f13': '0',
                'f14': '0',
                'border': border,
                'fill': fill,
                'font': {'name': font_name, 'size': font_size,
                         'style': font_style, 'color': text_color},
                'trailing': ['0', '0', '0', '0', '0', '0'],
            }

            node_line = reconstruct_node(node)
            mdl.insert_before_end(node_line)

            # Add a stub equation in the equations section
            eq_name = f'"{name}"' if needs_quoting(name) else name
            stub_eq = f'\n{eq_name}=\n\t0\n\t~\tDmnl\n\t~\t\n\t|\n'
            mdl.equations += stub_eq

            refresh()
            changes.append(f"add_node '{name}' id={new_id} at ({x},{y})")

        elif t == 'add_link':
            from_name = op['from']
            to_name   = op['to']
            polarity  = op.get('polarity', '+')
            thickness = str(op.get('thickness', 192))
            curved    = str(op.get('curved', 1))
            color     = op.get('color', '-1--1--1')
            label_font = op.get('label_font', 'Arial|28||0-0-0')

            if from_name not in name_map:
                print(f"  WARNING: from node '{from_name}' not found – skipping add_link")
                continue
            if to_name not in name_map:
                print(f"  WARNING: to node '{to_name}' not found – skipping add_link")
                continue

            from_id = name_map[from_name][1]['id']
            to_id   = name_map[to_name][1]['id']
            p_code  = 43 if polarity == '+' else 45 if polarity == '-' else 0

            # Midpoint waypoint (approximate)
            fn = name_map[from_name][1]
            tn = name_map[to_name][1]
            mid_x = (int(fn['x']) + int(tn['x'])) // 2
            mid_y = (int(fn['y']) + int(tn['y'])) // 2

            new_id = mdl.get_max_id() + 1

            arrow = {
                '_raw': '',
                'style': 'new',
                'id': new_id,
                'from_id': from_id,
                'to_id': to_id,
                'curved': curved,
                'f5': '0',
                'polarity_code': p_code,
                'f7': '0',
                'label_size': '42',
                'thickness': thickness,
                'f10': '0',
                'line_color': color,
                'label_font': label_font,
                'show_label': '1',
                'waypoint': f'|({mid_x},{mid_y})|',
            }

            arrow_line = reconstruct_arrow(arrow)
            mdl.insert_before_end(arrow_line)

            # Update the to_node's equation (A FUNCTION OF) to include from_node
            _add_equation_dependency(mdl, to_name, from_name)

            refresh()
            changes.append(f"add_link '{from_name}' → '{to_name}' (polarity={polarity}) id={new_id}")

        elif t == 'rename_node':
            old_name = op['old_name']
            new_name = op['new_name']
            if old_name not in name_map:
                print(f"  WARNING: node '{old_name}' not found")
                continue
            li, node = name_map[old_name]
            node['name'] = new_name
            node['raw_name'] = format_name_for_sketch(new_name)
            mdl.update_node(li, node)
            # Also update equations section: simple text replace of the name
            old_eq = f'"{old_name}"' if needs_quoting(old_name) else old_name
            new_eq = f'"{new_name}"' if needs_quoting(new_name) else new_name
            mdl.equations = mdl.equations.replace(old_eq, new_eq)
            refresh()
            changes.append(f"rename_node '{old_name}' → '{new_name}'")

        elif t == 'delete_node':
            name = op['name']
            if name not in name_map:
                print(f"  WARNING: node '{name}' not found – skipping delete_node")
                continue
            li, node = name_map[name]
            node_id = node['id']

            # Collect sketch line indices: the node line + all connected arrow lines
            lines_to_remove = set([li])
            arrow_count = 0
            for ali, arrow in arrows:
                if arrow.get('from_id') == node_id or arrow.get('to_id') == node_id:
                    lines_to_remove.add(ali)
                    arrow_count += 1

            # Delete lines in reverse order to preserve lower indices
            for idx in sorted(lines_to_remove, reverse=True):
                del mdl.sketch_lines[idx]

            # Remove this node's own equation block
            dq = f'"{name}"' if needs_quoting(name) else name
            eq_pattern = re.compile(
                re.escape(dq) + r'[ \t]*=.*?\|[ \t]*\n\n?',
                re.DOTALL
            )
            mdl.equations = eq_pattern.sub('', mdl.equations)

            # Remove all references to this node from other equations' A FUNCTION OF
            _remove_equation_dependency_all(mdl, name)

            refresh()
            changes.append(f"delete_node '{name}' id={node_id} (removed {arrow_count} arrows)")

        elif t == 'delete_nodes_by_name':
            names = op.get('names', [])
            total_deleted = 0
            for name in names:
                if name not in name_map:
                    print(f"  WARNING: node '{name}' not found – skipping")
                    continue
                li, node = name_map[name]
                node_id = node['id']

                lines_to_remove = set([li])
                arrow_count = 0
                for ali, arrow in arrows:
                    if arrow.get('from_id') == node_id or arrow.get('to_id') == node_id:
                        lines_to_remove.add(ali)
                        arrow_count += 1

                for idx in sorted(lines_to_remove, reverse=True):
                    del mdl.sketch_lines[idx]

                dq = f'"{name}"' if needs_quoting(name) else name
                eq_pattern = re.compile(
                    re.escape(dq) + r'[ \t]*=.*?\|[ \t]*\n\n?',
                    re.DOTALL
                )
                mdl.equations = eq_pattern.sub('', mdl.equations)
                _remove_equation_dependency_all(mdl, name)

                refresh()  # refresh after each deletion so indices stay valid
                total_deleted += 1
                print(f"  deleted '{name}' id={node_id} ({arrow_count} arrows removed)")

            changes.append(f"delete_nodes_by_name → {total_deleted}/{len(names)} nodes deleted")

        else:
            print(f"  WARNING: unknown operation type '{t}'")

    return changes


def _add_equation_dependency(mdl: MDLFile, target: str, dep: str):
    """
    Add dep as a dependency in target's equation (A FUNCTION OF(...)).
    Silently does nothing if target is not found or not using A FUNCTION OF.
    """
    def qname(n):
        return f'"{n}"' if needs_quoting(n) else n

    tq = re.escape(qname(target))
    dq = qname(dep)

    pattern = re.compile(
        r'(' + tq + r'\s*=\s*A FUNCTION OF\(\s*)(.*?)(\s*\))',
        re.DOTALL
    )

    def replacer(m):
        existing = m.group(2).strip()
        if dq in existing:
            return m.group(0)  # already there
        if existing:
            return f'{m.group(1)}{existing}\\\n\t\t,{dq}{m.group(3)}'
        else:
            return f'{m.group(1)}{dq}{m.group(3)}'

    mdl.equations = pattern.sub(replacer, mdl.equations)


def _remove_equation_dependency_all(mdl: MDLFile, dep_name: str):
    """
    Remove all references to dep_name from other equations' A FUNCTION OF lists.

    Handles backslash-continuation lines used in Vensim multi-item A FUNCTION OF:
      Var = A FUNCTION OF( dep_name\\
              ,other_var)   ← dep_name is first, backslash continues to next item
      Var = A FUNCTION OF( other_var,dep_name\\
              )             ← dep_name is last before continuation close
      Var = A FUNCTION OF( other_var,dep_name,more)  ← dep_name inline middle/last/first
    """
    dq = f'"{dep_name}"' if needs_quoting(dep_name) else dep_name
    escaped = re.escape(dq)
    eqs = mdl.equations

    # Case 1: dep is FIRST item and backslash-continues to the next item
    # Pattern: ( dep\<newline><whitespace>,next  →  ( next
    eqs = re.sub(r'(\(\s*)' + escaped + r'\\\n[ \t]+,', r'\1', eqs)

    # Case 2: dep is MIDDLE/LAST item preceded by comma, then backslash-continues to next
    # Pattern: ,dep\<newline><whitespace>,next  →  ,next
    eqs = re.sub(r',' + escaped + r'\\\n[ \t]+,', ',', eqs)

    # Case 3: dep is preceded by comma, then backslash-continues to close paren
    # Pattern: ,dep\<newline><whitespace>)  →  )
    eqs = re.sub(r',' + escaped + r'\\\n[ \t]+\)', ')', eqs)

    # Case 4: dep is FIRST item inline (no backslash), followed by comma
    # Pattern: ( dep,  →  (
    eqs = re.sub(r'(\(\s*)' + escaped + r'\s*,\s*', r'\1', eqs)

    # Case 5: dep is LAST item inline, preceded by comma
    # Pattern: ,dep)  →  )
    eqs = re.sub(r',\s*' + escaped + r'\s*\)', ')', eqs)

    # Case 6: dep is MIDDLE item inline (surrounded by commas)
    # Pattern: ,dep,  →  ,
    eqs = re.sub(r',\s*' + escaped + r'\s*,', ',', eqs)

    # Case 7: dep is the ONLY item
    # Pattern: ( dep )  →  ()
    eqs = re.sub(r'\(\s*' + escaped + r'\s*\)', '()', eqs)

    mdl.equations = eqs


# ─────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────

def main():
    # Ensure stdout can handle Unicode on Windows consoles (cp1252 → utf-8)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')

    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)

    input_path  = sys.argv[1]
    ops_path    = sys.argv[2]
    output_path = sys.argv[3]

    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()

    with open(ops_path, 'r', encoding='utf-8') as f:
        ops_data = json.load(f)

    operations = ops_data.get('operations', [])
    if not operations:
        print("No operations found in JSON. Nothing to do.")
        sys.exit(0)

    mdl = MDLFile(content)
    changes = apply_operations(mdl, operations)
    output = mdl.rebuild()

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(output)

    print(f"\nApplied {len(changes)} operation(s):")
    for c in changes:
        print(f"  - {c}")
    print(f"\nOutput written to: {output_path}")


if __name__ == '__main__':
    main()
