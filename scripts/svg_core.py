"""Core SVG geometry, escaping, layout, animation, and procedural art helpers."""

from __future__ import annotations

import html
import math
from typing import Any


def esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def display_width(text: str) -> float:
    """Estimate relative glyph width (CJK ~= 1.85 Latin chars) to prevent overflow."""
    w = 0.0
    for ch in text:
        code = ord(ch)
        if (
            0x4E00 <= code <= 0x9FFF
            or 0x3000 <= code <= 0x303F
            or 0xFF00 <= code <= 0xFFEF
            or 0x3400 <= code <= 0x4DBF
        ):
            w += 1.85
        elif ch in "WM@#%&":
            w += 1.25
        elif ch in "ilI1.,:;|!' ":
            w += 0.55
        else:
            w += 1.0
    return w


def truncate(text: str, max_units: float) -> str:
    if display_width(text) <= max_units:
        return text
    out = []
    cur = 0.0
    limit = max_units - 2.0
    for ch in text:
        cw = display_width(ch)
        if cur + cw > limit:
            break
        out.append(ch)
        cur += cw
    return "".join(out).rstrip() + "…"


def smooth_area_path(
    values: list[int],
    x0: float,
    y0: float,
    width: float,
    height: float,
) -> tuple[str, str, list[tuple[float, float]]]:
    """Generate smooth cubic Bezier stroke path and closed area fill path."""
    n = len(values)
    if n == 0:
        return "", "", []
    vmax = max(max(values), 1)
    step = width / max(1, n - 1)
    pts: list[tuple[float, float]] = []
    for i, val in enumerate(values):
        x = x0 + i * step
        # Gentle sqrt boost so smaller weeks remain visible alongside huge spikes
        norm = (val / vmax) ** 0.72 if val > 0 else 0.0
        y = y0 + height - norm * (height - 8)
        pts.append((round(x, 1), round(y, 1)))

    if n == 1:
        x, y = pts[0]
        return f"M {x} {y}", f"M {x} {y0+height} L {x} {y} L {x} {y0+height} Z", pts

    d = [f"M {pts[0][0]} {pts[0][1]}"]
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
        cp1y = max(y0, min(y0 + height, p1[1] + (p2[1] - p0[1]) / 6.0))
        cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
        cp2y = max(y0, min(y0 + height, p2[1] - (p3[1] - p1[1]) / 6.0))
        d.append(
            f"C {cp1x:.1f} {cp1y:.1f}, {cp2x:.1f} {cp2y:.1f}, {p2[0]:.1f} {p2[1]:.1f}"
        )
    stroke_d = " ".join(d)
    area_d = f"{stroke_d} L {pts[-1][0]:.1f} {y0 + height:.1f} L {pts[0][0]:.1f} {y0 + height:.1f} Z"
    return stroke_d, area_d, pts


def build_snake_route(
    grid_levels: list[list[int]],
    origin_x: float,
    origin_y: float,
    pitch: float,
    cell_size: float,
) -> tuple[str, float, dict[tuple[int, int], float]]:
    """Build a classic orthogonal Manhattan snake path hitting every active cell.

    Returns (svg_path_d, total_length_px, cell_hit_fraction_map).
    """
    cols = len(grid_levels)
    rows = 7
    active_by_col: dict[int, list[int]] = {}
    for c in range(cols):
        rs = [r for r in range(rows) if grid_levels[c][r] > 0]
        if rs:
            active_by_col[c] = rs

    # Construct orthogonal boustrophedon traversal across columns
    waypoints: list[tuple[int, int]] = []
    cur_r = 0
    direction = 1  # 1 = top->bottom, -1 = bottom->top

    for c in range(cols):
        if c not in active_by_col:
            # Glide straight along current row across empty weeks
            if not waypoints or waypoints[-1] != (c, cur_r):
                waypoints.append((c, cur_r))
            continue

        rs = active_by_col[c]
        target_min, target_max = min(rs), max(rs)
        # Enter column at current row
        waypoints.append((c, cur_r))
        if direction == 1:
            if cur_r > target_min:
                # Visit top-most active first, then sweep down
                waypoints.append((c, target_min))
            end_r = max(cur_r, target_max)
            waypoints.append((c, end_r))
            cur_r = end_r
            direction = -1
        else:
            if cur_r < target_max:
                waypoints.append((c, target_max))
            end_r = min(cur_r, target_min)
            waypoints.append((c, end_r))
            cur_r = end_r
            direction = 1

    # Deduplicate consecutive identical points and expand into unit grid steps
    steps: list[tuple[int, int]] = []
    for pt in waypoints:
        if not steps:
            steps.append(pt)
            continue
        lc, lr = steps[-1]
        tc, tr = pt
        while lc != tc:
            lc += 1 if tc > lc else -1
            steps.append((lc, lr))
        while lr != tr:
            lr += 1 if tr > lr else -1
            steps.append((lc, lr))

    if len(steps) < 2:
        steps = [(0, 3), (cols - 1, 3)]

    half = cell_size / 2.0
    coords = [(origin_x + c * pitch + half, origin_y + r * pitch + half) for c, r in steps]

    # Build clean polyline path (collapse ONLY same-direction collinear segments;
    # never drop turnaround vertices where the snake reverses along a column!)
    compact: list[tuple[float, float]] = [coords[0]]
    for i in range(1, len(coords) - 1):
        x0, y0 = compact[-1]
        x1, y1 = coords[i]
        x2, y2 = coords[i + 1]
        dx1, dy1 = x1 - x0, y1 - y0
        dx2, dy2 = x2 - x1, y2 - y1
        if (dx1 == 0 and dx2 == 0 and dy1 * dy2 > 0) or (dy1 == 0 and dy2 == 0 and dx1 * dx2 > 0):
            continue
        compact.append((x1, y1))
    compact.append(coords[-1])

    path_parts = [f"M {compact[0][0]:.1f} {compact[0][1]:.1f}"]
    for x, y in compact[1:]:
        path_parts.append(f"L {x:.1f} {y:.1f}")
    path_d = " ".join(path_parts)

    # Calculate exact distance fraction at first visit of each active cell
    total_len = (len(steps) - 1) * pitch
    hit_frac: dict[tuple[int, int], float] = {}
    for idx, cell in enumerate(steps):
        if cell not in hit_frac:
            c, r = cell
            if 0 <= c < cols and 0 <= r < rows and grid_levels[c][r] > 0:
                hit_frac[cell] = idx / max(1, len(steps) - 1)

    return path_d, total_len, hit_frac


def iso_prism(
    cx: float,
    cy: float,
    dx: float,
    dy: float,
    height: float,
    c_top: str,
    c_left: str,
    c_right: str,
    stroke_color: str | None = None,
    pulse_cls: str = "",
) -> str:
    """Render a 3-face isometric prism centered at base (cx, cy) rising `height` px."""
    # Top diamond (shifted up by height)
    tx, ty = cx, cy - height
    p_n = (tx, ty - dy)
    p_e = (tx + dx, ty)
    p_s = (tx, ty + dy)
    p_w = (tx - dx, ty)

    # Bottom visible vertices
    b_e = (cx + dx, cy)
    b_s = (cx, cy + dy)
    b_w = (cx - dx, cy)

    def pts(ps: list[tuple[float, float]]) -> str:
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)

    stroke_attr = f' stroke="{stroke_color}" stroke-width="0.45" stroke-linejoin="round"' if stroke_color else ""
    cls_attr = f' class="{pulse_cls}"' if pulse_cls else ""

    top_poly = f'<polygon points="{pts([p_n, p_e, p_s, p_w])}" fill="{c_top}"{stroke_attr}/>'
    left_poly = f'<polygon points="{pts([p_w, p_s, b_s, b_w])}" fill="{c_left}"{stroke_attr}/>'
    right_poly = f'<polygon points="{pts([p_s, p_e, b_e, b_s])}" fill="{c_right}"{stroke_attr}/>'
    return f"<g{cls_attr}>{left_poly}{right_poly}{top_poly}</g>"


def hud_brackets(x: float, y: float, w: float, h: float, color: str, size: float = 12, stroke: float = 1.6) -> str:
    """Futuristic sci-fi corner brackets for Cosmic Holo HUD modules."""
    x2, y2 = x + w, y + h
    s = size
    return (
        f'<path d="M {x} {y+s} L {x} {y} L {x+s} {y} '
        f'M {x2-s} {y} L {x2} {y} L {x2} {y+s} '
        f'M {x2} {y2-s} L {x2} {y2} L {x2-s} {y2} '
        f'M {x+s} {y2} L {x} {y2} L {x} {y2-s}" '
        f'fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="square"/>'
    )


def render_pixel_mascot(ox: float, oy: float, px: int, p: dict[str, str]) -> str:
    """Render a crisp 16x16 vector pixel-art cyber-cat coder mascot for Retro Arcade."""
    # Palette key:
    # . = transparent
    # k = dark outline, b = body purple/indigo, l = light fur, c = cyan visor,
    # g = gold accent, m = magenta neon, w = white highlight
    grid = [
        "....kk....kk....",
        "...kmmk..kmmk...",
        "...kbbkkkkbbk...",
        "..kbbbbbbbbbbk..",
        "..kbllbbbbllbk..",
        ".kbbbbbbbbbbbbk.",
        ".kbkcccccccckbk.",
        ".kbkcwwccwwckbk.",
        ".kbkcccccccckbk.",
        "..kbbbbggbbbbk..",
        "..kbbbmmmmbbbk..",
        "...kbbbbbbbbk...",
        "..kmmbbbbbbmmk..",
        "..kmmkbbbbkmmk..",
        "...kk.kggk.kk...",
        "......kkkk......",
    ]
    cmap = {
        "k": "#0D0719",
        "b": "#5B3CC4",
        "l": "#9D85F5",
        "c": p["accent1"],
        "m": p["accent2"],
        "g": p["accent3"],
        "w": "#FFFFFF",
    }
    rects = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in cmap:
                rects.append(
                    f'<rect x="{ox + c * px}" y="{oy + r * px}" width="{px}" height="{px}" fill="{cmap[ch]}"/>'
                )
    return "".join(rects)


def crt_scanline_defs(def_id: str, opacity: float = 0.09) -> str:
    return (
        f'<pattern id="{def_id}" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1.5" fill="#000000" fill-opacity="{opacity}"/>'
        f"</pattern>"
    )


def dot_grid_defs(def_id: str, color: str, opacity: float = 0.14, step: int = 24) -> str:
    return (
        f'<pattern id="{def_id}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="1.1" fill="{color}" fill-opacity="{opacity}"/>'
        f"</pattern>"
    )


def starfield_elements(seed_w: int, seed_h: int, count: int, p: dict[str, str], is_dark: bool) -> str:
    """Deterministic twinkling starfield for Cosmic Holo."""
    out = []
    colors = [p["text"], p["accent1"], p["accent2"], p["accent3"]]
    for i in range(count):
        # Deterministic pseudo-random golden-ratio distribution
        fx = ((i * 0.61803398875 + 0.13) % 1.0)
        fy = ((i * 0.38196601125 + 0.27) % 1.0)
        x = 18 + fx * (seed_w - 36)
        y = 14 + fy * (seed_h - 28)
        r = 0.8 + (i % 4) * 0.45
        col = colors[i % len(colors)]
        dur = 2.6 + (i % 5) * 0.8
        delay = (i % 7) * 0.45
        base_op = 0.72 if is_dark else 0.42
        out.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{col}" opacity="{base_op:.2f}">'
            f'<animate attributeName="opacity" values="{base_op*0.25:.2f};{base_op:.2f};{base_op*0.25:.2f}" '
            f'dur="{dur:.1f}s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )
    return "".join(out)
