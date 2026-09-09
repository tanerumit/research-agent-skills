#!/usr/bin/env python3
"""
Generate a PNG visualization of a Vensim .mdl CLD file.

Usage:
    python mdl_visualizer.py <input.mdl> <output.png> [--figwidth W] [--figheight H] [--dpi D]

Renders nodes (ovals, rectangles, text-only) and arrows (with polarity labels)
from the sketch section of the .mdl file.
"""

import sys
import os
import re
import math
import argparse
import textwrap

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Ellipse, FancyBboxPatch
import matplotlib.patheffects as pe
import numpy as np

# Reuse parsers from mdl_editor
sys.path.insert(0, os.path.dirname(__file__))
from mdl_editor import MDLFile, parse_node_line, parse_arrow_line


# ─────────────────────────────────────────────────────────────────
# Color helpers
# ─────────────────────────────────────────────────────────────────

def parse_rgb(s, default=None):
    """
    Parse a Vensim 'R-G-B' color string to a matplotlib (r,g,b) tuple in [0,1].
    Returns default for '0', '-1--1--1', or unparseable strings.
    """
    if not s or s in ('0', '') or s.startswith('-'):
        return default
    m = re.match(r'^(\d+)-(\d+)-(\d+)$', s.strip())
    if m:
        return (int(m.group(1)) / 255.0, int(m.group(2)) / 255.0, int(m.group(3)) / 255.0)
    return default


def node_fill(node):
    """Return a fill color for a node, with sensible defaults."""
    c = parse_rgb(node.get('fill', '0'))
    if c is None or c == (0.0, 0.0, 0.0):
        return (1.0, 1.0, 1.0)   # white fill for '0' or black (= "use default")
    return c


def node_edge(node):
    """Return an edge/border color for a node."""
    c = parse_rgb(node.get('border', '0'))
    if c is None:
        return (0.0, 0.0, 0.0)   # default black border
    return c


def node_text_color(node):
    """Return text color for a node label."""
    c = parse_rgb(node['font'].get('color', '0'))
    if c is None:
        return (0.0, 0.0, 0.0)
    return c


def arrow_color(arrow):
    """Return a color for an arrow line."""
    c = parse_rgb(arrow.get('line_color', ''))
    if c is None:
        return (0.3, 0.3, 0.3)   # dark gray default
    return c


# ─────────────────────────────────────────────────────────────────
# Geometry helpers
# ─────────────────────────────────────────────────────────────────

def ellipse_boundary(cx, cy, a, b, tx, ty):
    """
    Point on the ellipse boundary (semi-axes a, b) centered at (cx, cy)
    in the direction from center toward (tx, ty).
    """
    dx = tx - cx
    dy = ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    denom = math.sqrt((dx / a) ** 2 + (dy / b) ** 2)
    t = 1.0 / denom
    return cx + dx * t, cy + dy * t


def rect_boundary(cx, cy, hw, hh, tx, ty):
    """
    Point on the rectangle boundary (half-width hw, half-height hh) centered
    at (cx, cy) in the direction toward (tx, ty).
    """
    dx = tx - cx
    dy = ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    tx_scale = hw / abs(dx) if dx != 0 else float('inf')
    ty_scale = hh / abs(dy) if dy != 0 else float('inf')
    t = min(tx_scale, ty_scale)
    return cx + dx * t, cy + dy * t


def node_boundary_point(node, tx, ty):
    """
    Return the point on the given node's boundary toward (tx, ty).
    shape 3 = oval, shape 8 = rectangle, shape 2 = text (point = center).
    """
    cx = float(node['x'])
    cy = float(node['y'])
    shape = int(node['shape'])
    hw = float(node['w'])
    hh = float(node['h'])

    if shape == 3:   # oval
        return ellipse_boundary(cx, cy, hw, hh, tx, ty)
    elif shape == 8:  # rectangle
        return rect_boundary(cx, cy, hw, hh, tx, ty)
    else:
        return cx, cy  # text node: use center


def parse_waypoint(wp_str):
    """Parse '|(wx,wy)|' waypoint string to (x, y) or None if trivial."""
    m = re.search(r'\|\((-?\d+),(-?\d+)\)\|', wp_str)
    if m:
        wx, wy = int(m.group(1)), int(m.group(2))
        if wx == 0 and wy == 0:
            return None
        return wx, wy
    return None


def quadratic_bezier_control(p0, p2, through):
    """
    Given endpoints p0, p2 and a pass-through point, compute the quadratic
    bezier control point P1 such that B(0.5) = through.
    B(0.5) = 0.25*P0 + 0.5*P1 + 0.25*P2 = through
    => P1 = 2*through - 0.5*(P0 + P2)
    """
    return (
        2 * through[0] - 0.5 * (p0[0] + p2[0]),
        2 * through[1] - 0.5 * (p0[1] + p2[1]),
    )


# ─────────────────────────────────────────────────────────────────
# Drawing helpers
# ─────────────────────────────────────────────────────────────────

def draw_node(ax, node, label_wrap=18):
    """Draw a single node (oval or rectangle) with its label."""
    cx = float(node['x'])
    cy = float(node['y'])
    hw = float(node['w'])
    hh = float(node['h'])
    shape = int(node['shape'])
    fill = node_fill(node)
    edge = node_edge(node)
    tcolor = node_text_color(node)

    lw = 1.5
    # Slightly thicker border for intervention-style nodes (style_flag 63)
    if node.get('style', '42') in ('63', '58'):
        lw = 2.5

    if shape == 3:  # oval
        patch = Ellipse(
            (cx, cy), width=2 * hw, height=2 * hh,
            facecolor=fill, edgecolor=edge, linewidth=lw, zorder=2
        )
        ax.add_patch(patch)
    elif shape == 8:  # rectangle
        patch = FancyBboxPatch(
            (cx - hw, cy - hh), 2 * hw, 2 * hh,
            boxstyle='round,pad=2', linewidth=lw,
            facecolor=fill, edgecolor=edge, zorder=2
        )
        ax.add_patch(patch)
    # shape 2 = text only, no box

    # Label
    label = textwrap.fill(node['name'], width=label_wrap)
    try:
        fontsize = max(5, min(11, int(node['font'].get('size', '10')) * 0.42))
    except (ValueError, TypeError):
        fontsize = 8

    ax.text(
        cx, cy, label,
        ha='center', va='center',
        fontsize=fontsize,
        color=tcolor,
        zorder=3,
        wrap=False,
        multialignment='center',
    )


def draw_arrow(ax, arrow, id_map):
    """Draw a single arrow between two nodes, with polarity label."""
    from_id = arrow.get('from_id')
    to_id = arrow.get('to_id')

    if from_id not in id_map or to_id not in id_map:
        return   # dangling arrow – skip

    from_node = id_map[from_id][1]
    to_node = id_map[to_id][1]

    fx = float(from_node['x'])
    fy = float(from_node['y'])
    tx = float(to_node['x'])
    ty = float(to_node['y'])

    # Compute boundary start/end points
    # End point: on to_node boundary toward from_node
    ex, ey = node_boundary_point(to_node, fx, fy)
    # Start point: on from_node boundary toward to_node
    sx, sy = node_boundary_point(from_node, tx, ty)

    color = arrow_color(arrow)
    try:
        lw = max(0.5, int(arrow.get('thickness', 192)) / 128.0)
    except (ValueError, TypeError):
        lw = 1.5

    # Check for curved waypoint
    wp = None
    if arrow.get('style') == 'new':
        wp = parse_waypoint(arrow.get('waypoint', ''))

    if wp is not None:
        # Draw quadratic bezier through waypoint
        ctrl = quadratic_bezier_control((sx, sy), (ex, ey), wp)
        t = np.linspace(0, 1, 80)
        bx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * ctrl[0] + t ** 2 * ex
        by = (1 - t) ** 2 * sy + 2 * (1 - t) * t * ctrl[1] + t ** 2 * ey
        ax.plot(bx, by, color=color, linewidth=lw, zorder=1, solid_capstyle='round')

        # Arrowhead at the end (last segment direction)
        dx = bx[-1] - bx[-5]
        dy = by[-1] - by[-5]
        ax.annotate(
            '', xy=(bx[-1], by[-1]), xytext=(bx[-5], by[-5]),
            arrowprops=dict(arrowstyle='->', color=color, lw=lw),
            zorder=1
        )
        # Polarity label position: near arrowhead
        px, py = bx[int(len(bx) * 0.85)], by[int(len(by) * 0.85)]
    else:
        # Straight arrow
        ax.annotate(
            '', xy=(ex, ey), xytext=(sx, sy),
            arrowprops=dict(arrowstyle='->', color=color, lw=lw),
            zorder=1
        )
        px = sx + 0.85 * (ex - sx)
        py = sy + 0.85 * (ey - sy)

    # Polarity label
    if arrow.get('style') == 'new':
        pcode = arrow.get('polarity_code', 0)
        if pcode == 43:
            ax.text(px, py, '+', fontsize=9, color=color, ha='center', va='center',
                    fontweight='bold', zorder=4)
        elif pcode == 45:
            ax.text(px, py, '−', fontsize=9, color=color, ha='center', va='center',
                    fontweight='bold', zorder=4)
    elif arrow.get('style') == 'old':
        pc = arrow.get('polarity_char', '')
        if pc in ('+', '-'):
            ax.text(px, py, pc, fontsize=9, color=color, ha='center', va='center',
                    fontweight='bold', zorder=4)


# ─────────────────────────────────────────────────────────────────
# Main render
# ─────────────────────────────────────────────────────────────────

def render_mdl(mdl_path, output_path, figwidth=18, figheight=12, dpi=150):
    with open(mdl_path, 'r', encoding='utf-8') as f:
        content = f.read()

    mdl = MDLFile(content)
    nodes = mdl.get_nodes()
    arrows = mdl.get_arrows()

    if not nodes:
        print("  WARNING: no nodes found in sketch section")
        return

    id_map = {n['id']: (li, n) for li, n in nodes}

    # Compute bounding box of all node centers
    xs = [float(n['x']) for _, n in nodes]
    ys = [float(n['y']) for _, n in nodes]
    ws = [float(n['w']) for _, n in nodes]
    hs = [float(n['h']) for _, n in nodes]

    xmin = min(x - w for x, w in zip(xs, ws)) - 80
    xmax = max(x + w for x, w in zip(xs, ws)) + 80
    ymin = min(y - h for y, h in zip(ys, hs)) - 80
    ymax = max(y + h for y, h in zip(ys, hs)) + 80

    fig, ax = plt.subplots(figsize=(figwidth, figheight))
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    # Invert y-axis: Vensim has y=0 at top, matplotlib default is y=0 at bottom
    ax.invert_yaxis()
    ax.set_aspect('equal')
    ax.axis('off')

    # Draw arrows first (behind nodes)
    for _, arrow in arrows:
        draw_arrow(ax, arrow, id_map)

    # Draw nodes on top
    for _, node in nodes:
        draw_node(ax, node)

    plt.tight_layout(pad=0.2)
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f"Visualization saved to: {output_path}")
    print(f"  {len(nodes)} nodes, {len(arrows)} arrows")


def main():
    # Ensure stdout handles Unicode on Windows consoles
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')

    parser = argparse.ArgumentParser(description='Visualize a Vensim .mdl CLD as PNG')
    parser.add_argument('input_mdl', help='Input .mdl file')
    parser.add_argument('output_png', help='Output .png file')
    parser.add_argument('--figwidth',  type=float, default=18,  help='Figure width in inches (default 18)')
    parser.add_argument('--figheight', type=float, default=12,  help='Figure height in inches (default 12)')
    parser.add_argument('--dpi',       type=int,   default=150, help='Resolution in DPI (default 150)')
    args = parser.parse_args()

    render_mdl(args.input_mdl, args.output_png,
               figwidth=args.figwidth, figheight=args.figheight, dpi=args.dpi)


if __name__ == '__main__':
    main()
