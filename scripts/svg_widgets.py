"""Secondary interactive/visual SVG widgets for all 4 E9C50 themes:
- Contribution Snake Animation
- 3D Isometric Contribution Skyline
- Tech Stack Matrix
- Clickable Featured Project Cards
- Interactive Cyber Guestbook Wall
- Animated Footer
"""

from __future__ import annotations

from typing import Any

from svg_core import (
    build_snake_route,
    crt_scanline_defs,
    esc,
    hud_brackets,
    starfield_elements,
    truncate,
)
from theme_config import TECH_CATEGORIES, THEMES


# =============================================================================
# 4. ANIMATED CONTRIBUTION SNAKE (900 x 216)
# =============================================================================
def render_snake(theme_id: str, mode: str, ctx: dict[str, Any]) -> str:
    t = THEMES[theme_id]
    p = t[mode]
    is_dark = mode == "dark"
    w, h = 900, 216
    sans = t["font_sans"]
    mono = t["font_mono"]
    r_outer = t["radius"]

    levels = ctx["grid_levels"]
    cols = len(levels)
    pitch = 15.0
    cell = 11.5
    grid_w = cols * pitch
    ox = (w - grid_w) / 2.0 + 1.5
    oy = 66.0

    path_d, total_len, hit_frac = build_snake_route(levels, ox, oy, pitch, cell)
    dur = 15.0
    t_end_pct = 94.0
    snake_len = 84.0
    head_len = 12.0
    travel = total_len + snake_len
    gap = travel + 300.0

    # Render 53x7 cells; active cells use PURE CSS @keyframes on the exact same
    # CSS animation timeline as the snake (eliminates SMIL vs CSS clock desync
    # when browser tabs are backgrounded or suspended!).
    cell_rx = 2.6 if theme_id != "retro-arcade" else 1.0
    cells_svg = []
    cell_keyframes = []
    empty_col = p["heat"][0]
    anim_idx = 0
    for c in range(cols):
        for r in range(7):
            lvl = levels[c][r]
            cx = ox + c * pitch
            cy = oy + r * pitch
            fill = p["heat"][min(4, lvl)]
            if lvl > 0 and (c, r) in hit_frac:
                d_cell = hit_frac[(c, r)] * total_len
                p_hit = t_end_pct * (d_cell / max(1.0, travel))
                p_start = max(0.05, min(93.6, p_hit))
                p_eaten = min(94.4, p_start + 0.45)
                cname = f"c{anim_idx}"
                anim_idx += 1
                cell_keyframes.append(
                    f"@keyframes {cname}{{0%,{p_start:.2f}%{{fill:{fill}}}{p_eaten:.2f}%,95.5%{{fill:{empty_col}}}98.8%,100%{{fill:{fill}}}}}"
                    f".{cname}{{animation:{cname} {dur}s linear infinite}}"
                )
                cells_svg.append(
                    f'<rect class="{cname}" x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="{cell_rx}" fill="{fill}"/>'
                )
            else:
                cells_svg.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="{cell_rx}" fill="{fill}"/>'
                )

    # Month labels along top of grid (enforce spacing so Nov/Dec never collide)
    months_svg = []
    last_mx = -999.0
    for w_idx, m_name in ctx["month_labels"]:
        mx = ox + w_idx * pitch
        if mx < ox + grid_w - 24 and (mx - last_mx) >= 34.0:
            months_svg.append(
                f'<text x="{mx:.1f}" y="{oy - 8:.1f}" class="mono" font-size="9.5" fill="{p["text_muted"]}">{esc(m_name)}</text>'
            )
            last_mx = mx

    # Legend swatches bottom-right
    legend_svg = [
        f'<text x="722" y="196" text-anchor="end" class="mono" font-size="10" fill="{p["text_muted"]}">LESS</text>'
    ]
    for i, col in enumerate(p["heat"]):
        legend_svg.append(
            f'<rect x="{730 + i*16}" y="187" width="11" height="11" rx="{cell_rx}" fill="{col}"/>'
        )
    legend_svg.append(
        f'<text x="816" y="196" class="mono" font-size="10" fill="{p["text_muted"]}">MORE</text>'
    )

    title_map = {
        "aurora-bento": "CONTRIBUTION SNAKE · 贡献热力图贪吃蛇动画",
        "terminal-geek": "$ snk --user E9C50 --palette=phosphor --live",
        "cosmic-holo": "NEBULA COMET TRAIL // LIVE CONTRIBUTION MATRIX",
        "retro-arcade": "[ SNAKE.ROM // EATING REAL COMMITS · SCORE " + str(ctx["total_contribs"]) + " ]",
    }

    extra_chrome = hud_brackets(10, 10, w - 20, h - 20, p["accent1"], 14, 1.4) if theme_id == "cosmic-holo" else ""
    crt_def = crt_scanline_defs("ra-snk-crt", 0.08 if is_dark else 0.03) if theme_id == "retro-arcade" else ""
    crt_ov = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="url(#ra-snk-crt)"/>' if theme_id == "retro-arcade" else ""

    body_end = snake_len - travel
    head_end = head_len - travel
    cell_css = "\n      ".join(cell_keyframes)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Contribution Snake">
  <defs>
    <style>
      .mono {{ font-family: {mono}; }}
      .sans {{ font-family: {sans}; }}
      @keyframes snakeRun {{
        0% {{ stroke-dashoffset: {snake_len:.1f}; opacity: 1; }}
        {t_end_pct:.0f}% {{ stroke-dashoffset: {body_end:.1f}; opacity: 1; }}
        95%, 100% {{ stroke-dashoffset: {body_end:.1f}; opacity: 0; }}
      }}
      @keyframes headRun {{
        0% {{ stroke-dashoffset: {head_len:.1f}; opacity: 1; }}
        {t_end_pct:.0f}% {{ stroke-dashoffset: {head_end:.1f}; opacity: 1; }}
        95%, 100% {{ stroke-dashoffset: {head_end:.1f}; opacity: 0; }}
      }}
      .snk-glow {{
        stroke-dasharray: {snake_len:.1f} {gap:.1f};
        animation: snakeRun {dur}s linear infinite;
      }}
      .snk-body {{
        stroke-dasharray: {snake_len:.1f} {gap:.1f};
        animation: snakeRun {dur}s linear infinite;
      }}
      .snk-head {{
        stroke-dasharray: {head_len:.1f} {gap:.1f};
        animation: headRun {dur}s linear infinite;
      }}
      {cell_css}
    </style>
    <filter id="snk-blur" x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="3.2"/>
    </filter>
    {crt_def}
  </defs>

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="{p['card']}" stroke="{p['border']}" stroke-width="1.3"/>
  {extra_chrome}

  <text x="24" y="34" class="mono" font-size="12" font-weight="700" letter-spacing="0.9" fill="{p['accent1']}">{esc(title_map[theme_id])}</text>
  <text x="876" y="34" text-anchor="end" class="mono" font-size="11" fill="{p['text_sub']}">{ctx['total_contribs']} COMMITS · {ctx['active_days']} ACTIVE DAYS</text>

  {"".join(months_svg)}
  {"".join(cells_svg)}

  <!-- Animated Glowing Snake -->
  <path class="snk-glow" d="{path_d}" fill="none" stroke="{p['snake_glow']}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" opacity="0.55" filter="url(#snk-blur)"/>
  <path class="snk-body" d="{path_d}" fill="none" stroke="{p['snake_body']}" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path class="snk-head" d="{path_d}" fill="none" stroke="{p['snake_head']}" stroke-width="8.5" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Footer legend -->
  <text x="{ox:.1f}" y="196" class="mono" font-size="10.5" fill="{p['text_muted']}">POWERED BY LIVE CONTRIBUTION CALENDAR · AUTO-UPDATED DAILY</text>
  {"".join(legend_svg)}
  {crt_ov}
</svg>'''


# =============================================================================
# 5. 3D ISOMETRIC CONTRIBUTION SKYLINE (900 x 312)
# =============================================================================
def render_contrib_3d(theme_id: str, mode: str, ctx: dict[str, Any]) -> str:
    t = THEMES[theme_id]
    p = t[mode]
    is_dark = mode == "dark"
    w, h = 900, 312
    sans = t["font_sans"]
    mono = t["font_mono"]
    r_outer = t["radius"]

    counts = ctx["grid_counts"]
    levels = ctx["grid_levels"]
    cols = len(counts)
    max_cnt = max([c for col in counts for c in col] or [1])

    # Oblique-isometric projection spanning cleanly inside 900x312
    ox, oy = 148.0, 120.0
    step_cx, step_cy = 13.0, 2.05
    step_rx, step_ry = -11.4, 7.6
    ux, uy = 5.6, 0.88
    vx, vy = -4.9, 3.28

    # Base isometric platform shadow
    def base_pt(c: float, r: float) -> tuple[float, float]:
        return (ox + c * step_cx + r * step_rx, oy + c * step_cy + r * step_ry)

    p00 = base_pt(-0.8, -0.8)
    p10 = base_pt(cols - 0.2, -0.8)
    p11 = base_pt(cols - 0.2, 6.8)
    p01 = base_pt(-0.8, 6.8)
    plat_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (p00, p10, p11, p01))

    prisms = []
    stroke_col = p["bg"] if is_dark else "#FFFFFF"
    for c in range(cols):
        for r in range(7):
            cnt = counts[c][r]
            lvl = levels[c][r]
            cx, cy = base_pt(c, r)
            if cnt == 0:
                ph = 3.2
            else:
                ph = 8.0 + ((cnt / max_cnt) ** 0.65) * 68.0
            c_top = p["iso_top"][lvl]
            c_left = p["iso_left"][lvl]
            c_right = p["iso_right"][lvl]

            # 4 corners of top diamond
            tx, ty = cx, cy - ph
            tn = (tx - ux - vx, ty - uy - vy)
            te = (tx + ux - vx, ty + uy - vy)
            ts = (tx + ux + vx, ty + uy + vy)
            tw = (tx - ux + vx, ty - uy + vy)

            # Bottom visible corners
            be = (cx + ux - vx, cy + uy - vy)
            bs = (cx + ux + vx, cy + uy + vy)
            bw = (cx - ux + vx, cy - uy + vy)

            def fp(pts: list[tuple[float, float]]) -> str:
                return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

            glow_dot = ""
            if lvl == 4 and cnt >= max(6, max_cnt * 0.55):
                glow_dot = (
                    f'<circle cx="{tx:.1f}" cy="{ty - 6:.1f}" r="2.2" fill="{p["accent3"]}">'
                    f'<animate attributeName="opacity" values="0.3;1;0.3" dur="2.4s" begin="{(c%5)*0.4:.1f}s" repeatCount="indefinite"/>'
                    f"</circle>"
                )

            prisms.append(
                f'<polygon points="{fp([tw, ts, bs, bw])}" fill="{c_left}" stroke="{stroke_col}" stroke-width="0.35"/>'
                f'<polygon points="{fp([ts, te, be, bs])}" fill="{c_right}" stroke="{stroke_col}" stroke-width="0.35"/>'
                f'<polygon points="{fp([tn, te, ts, tw])}" fill="{c_top}" stroke="{stroke_col}" stroke-width="0.35"/>'
                f"{glow_dot}"
            )

    # Month markers along front edge
    month_svg = []
    for idx, (w_idx, m_name) in enumerate(ctx["month_labels"]):
        if idx % 2 == 0:
            mx, my = base_pt(w_idx, 7.6)
            month_svg.append(
                f'<text x="{mx:.1f}" y="{my:.1f}" class="mono" font-size="9.5" fill="{p["text_muted"]}">{esc(m_name)}</text>'
            )

    title_map = {
        "aurora-bento": "3D ISOMETRIC CONTRIBUTION SKYLINE · 立体贡献天际线",
        "terminal-geek": "$ git log --3d-skyline --weeks=53 --user=E9C50",
        "cosmic-holo": "HOLOGRAPHIC 3D CITADEL // ANNUAL COMMIT TOPOGRAPHY",
        "retro-arcade": "[ VOXEL WORLD // 3D CONTRIBUTION BLOCKS ]",
    }

    bg_stars = starfield_elements(w, h, 28, p, is_dark) if theme_id == "cosmic-holo" else ""
    extra_chrome = hud_brackets(10, 10, w - 20, h - 20, p["accent1"], 14, 1.4) if theme_id == "cosmic-holo" else ""
    crt_def = crt_scanline_defs("ra-3d-crt", 0.08 if is_dark else 0.03) if theme_id == "retro-arcade" else ""
    crt_ov = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="url(#ra-3d-crt)"/>' if theme_id == "retro-arcade" else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 3D Isometric Contribution Skyline">
  <defs>
    <style>
      .mono {{ font-family: {mono}; }}
      .sans {{ font-family: {sans}; }}
    </style>
    {crt_def}
  </defs>

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="{p['card']}" stroke="{p['border']}" stroke-width="1.3"/>
  {bg_stars}
  {extra_chrome}

  <!-- Header -->
  <text x="24" y="34" class="mono" font-size="12" font-weight="700" letter-spacing="0.9" fill="{p['accent1']}">{esc(title_map[theme_id])}</text>
  <text x="876" y="34" text-anchor="end" class="mono" font-size="11" fill="{p['accent2']}">PEAK TOWER: {ctx['peak_day']} COMMITS ({esc(ctx['peak_date'])})</text>

  <!-- Isometric Base Plate -->
  <polygon points="{plat_pts}" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1.2"/>

  <!-- 3D Extruded Towers -->
  {"".join(prisms)}
  {"".join(month_svg)}

  <!-- Bottom Left Callout -->
  <text x="24" y="294" class="mono" font-size="10.5" fill="{p['text_sub']}">371-DAY ISOMETRIC PROJECTION · {ctx['total_contribs']} COMMITS · LONGEST STREAK {ctx['longest_streak']}D</text>
  {crt_ov}
</svg>'''


# =============================================================================
# 6. TECH STACK MATRIX (900 x 342)
# =============================================================================
def render_tech_stack(theme_id: str, mode: str, ctx: dict[str, Any]) -> str:
    t = THEMES[theme_id]
    p = t[mode]
    is_dark = mode == "dark"
    w, h = 900, 342
    sans = t["font_sans"]
    mono = t["font_mono"]
    r_outer = t["radius"]
    r_inner = t["card_radius"]

    accents = [p["accent1"], p["accent2"], p["accent3"], p["accent4"], p["accent1"]]

    # Terminal Geek renders as a sleek syntax-highlighted `stack.toml` window!
    if theme_id == "terminal-geek":
        body_svg = [
            f'<text x="26" y="54" class="mono" font-size="11.5" fill="{p["text_muted"]}"># ~/E9C50/stack.toml — Full-Stack, AI Agents, GameDev &amp; Infra</text>'
        ]
        # 2 columns of 2-line TOML blocks (zero overflow!) + full-width infra row
        positions = [
            (26, 70, 412, 84), (462, 70, 412, 84),
            (26, 166, 412, 84), (462, 166, 412, 84),
            (26, 262, 848, 62),
        ]
        for idx, (cat, (cx, cy, box_w, box_h)) in enumerate(zip(TECH_CATEGORIES, positions)):
            col = accents[idx]
            body_svg.append(
                f'<rect x="{cx}" y="{cy}" width="{box_w}" height="{box_h}" rx="6" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1"/>'
                f'<text x="{cx+14}" y="{cy+22}" class="mono" font-size="12" font-weight="700" fill="{col}">[{cat["id"]}] <tspan fill="{p["text_muted"]}" font-weight="400"># {esc(cat["title_zh"])}</tspan></text>'
            )
            if idx == 4:
                items_str = ", ".join(f'"{it}"' for it in cat["items"])
                body_svg.append(
                    f'<text x="{cx+14}" y="{cy+45}" class="mono" font-size="11.5" fill="{p["text"]}">skills = <tspan fill="{p["accent2"]}">[{esc(items_str)}]</tspan></text>'
                )
            else:
                line1 = ", ".join(f'"{it}"' for it in cat["items"][:3])
                line2 = ", ".join(f'"{it}"' for it in cat["items"][3:])
                body_svg.append(
                    f'<text x="{cx+14}" y="{cy+45}" class="mono" font-size="11.2" fill="{p["text"]}">skills = <tspan fill="{p["accent2"]}">[{esc(line1)},</tspan></text>'
                    f'<text x="{cx+82}" y="{cy+66}" class="mono" font-size="11.2" fill="{p["accent2"]}">{esc(line2)}]</text>'
                )
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Tech Stack">
  <defs><style>.mono {{ font-family: {mono}; }}</style></defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="{p['card']}" stroke="{p['border']}" stroke-width="1.3"/>
  <rect x="1" y="1" width="{w-2}" height="30" rx="{r_outer}" fill="{p['surface']}"/>
  <rect x="1" y="16" width="{w-2}" height="15" fill="{p['surface']}"/>
  <line x1="1" y1="31" x2="{w-1}" y2="31" stroke="{p['border']}" stroke-width="1"/>
  <text x="18" y="21" class="mono" font-size="12" font-weight="700" fill="{p['accent1']}">$ cat stack.toml</text>
  <text x="880" y="21" text-anchor="end" class="mono" font-size="11" fill="{p['text_muted']}">TOML · 5 DOMAINS · 26 SKILLS</text>
  {"".join(body_svg)}
</svg>'''

    # Aurora Bento / Cosmic Holo / Retro Arcade: 5-card asymmetric Bento Grid with clean 2-row pill wrapping!
    boxes = [
        (20, 52, 422, 96),
        (458, 52, 422, 96),
        (20, 158, 422, 96),
        (458, 158, 422, 96),
        (20, 264, 860, 62),
    ]
    cards_svg = []
    for idx, (cat, (bx, by, bw, bh)) in enumerate(zip(TECH_CATEGORIES, boxes)):
        col = accents[idx]
        if theme_id == "cosmic-holo":
            hdr = f'{cat["code"]} // {cat["title_en"]}'
        elif theme_id == "retro-arcade":
            hdr = f'[{cat["rpg"]}] {cat["title_en"]}'
        else:
            hdr = f'{cat["title_en"]}'

        cards_svg.append(
            f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="{r_inner}" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1"/>'
            f'<rect x="{bx}" y="{by+10}" width="3" height="{bh-20}" rx="1.5" fill="{col}"/>'
            f'<text x="{bx+16}" y="{by+22}" class="mono" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="{col}">{esc(hdr)}</text>'
            f'<text x="{bx+bw-14}" y="{by+22}" text-anchor="end" class="sans" font-size="11" fill="{p["text_muted"]}">{esc(cat["title_zh"])}</text>'
        )

        # Render ALL skill pills cleanly, auto-wrapping to row 2 inside tall cards!
        px = bx + 16
        py = by + 32
        for item in cat["items"]:
            pw = max(56, int(len(item) * 6.9 + 22))
            if px + pw > bx + bw - 14:
                px = bx + 16
                py += 30
            cards_svg.append(
                f'<rect x="{px}" y="{py}" width="{pw}" height="23" rx="{6 if theme_id != "retro-arcade" else 2}" fill="{p["pill_bg"]}" stroke="{p["pill_border"]}" stroke-width="1"/>'
                f'<circle cx="{px+10}" cy="{py+11.5}" r="2.7" fill="{col}"/>'
                f'<text x="{px+19}" y="{py+15.5}" class="mono" font-size="10.6" font-weight="600" fill="{p["text"]}">{esc(item)}</text>'
            )
            px += pw + 8

    title_map = {
        "aurora-bento": "TECH ARSENAL MATRIX · 技术栈矩阵",
        "cosmic-holo": "SHIP SUBSYSTEMS // FULL-STACK ARSENAL",
        "retro-arcade": "[ RPG INVENTORY & SKILL TREE // 装备技能树 ]",
    }
    extra_chrome = hud_brackets(10, 10, w - 20, h - 20, p["accent1"], 14, 1.4) if theme_id == "cosmic-holo" else ""
    crt_def = crt_scanline_defs("ra-tech-crt", 0.07 if is_dark else 0.03) if theme_id == "retro-arcade" else ""
    crt_ov = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="url(#ra-tech-crt)"/>' if theme_id == "retro-arcade" else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Tech Stack Matrix">
  <defs>
    <style>
      .sans {{ font-family: {sans}; }}
      .mono {{ font-family: {mono}; }}
    </style>
    {crt_def}
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="{p['card']}" stroke="{p['border']}" stroke-width="1.3"/>
  {extra_chrome}
  <text x="24" y="34" class="mono" font-size="12" font-weight="700" letter-spacing="1" fill="{p['accent1']}">{esc(title_map[theme_id])}</text>
  <text x="876" y="34" text-anchor="end" class="mono" font-size="10.5" fill="{p['text_muted']}">5 DOMAINS · 26 TECHNOLOGIES</text>
  {"".join(cards_svg)}
  {crt_ov}
</svg>'''


# =============================================================================
# 7. INDIVIDUAL CLICKABLE FEATURED PROJECT CARD (440 x 164)
# =============================================================================
def render_project_card(theme_id: str, mode: str, proj: dict[str, Any], idx: int) -> str:
    t = THEMES[theme_id]
    p = t[mode]
    is_dark = mode == "dark"
    w, h = 440, 164
    sans = t["font_sans"]
    mono = t["font_mono"]
    r = t["card_radius"]

    accent_cycle = [p["accent1"], p["accent2"], p["accent3"], p["accent1"], p["accent2"], p["accent4"]]
    accent = accent_cycle[idx % len(accent_cycle)]

    # Tag pill text depends on theme flavor
    if theme_id == "retro-arcade":
        badge_txt = f"{proj['rarity']} · {proj['tag']}"
        badge_col = p["accent3"] if proj["rarity"] == "LEGENDARY" else (p["accent2"] if proj["rarity"] == "EPIC" else p["accent1"])
    elif theme_id == "cosmic-holo":
        badge_txt = f"MISSION 0{idx+1} · {proj['tag']}"
        badge_col = accent
    elif theme_id == "terminal-geek":
        badge_txt = f"repo/{proj['tag'].lower().replace(' ', '-')}"
        badge_col = accent
    else:
        badge_txt = proj["tag"]
        badge_col = accent

    badge_w = max(84, int(len(badge_txt) * 6.8 + 20))
    zh_line = truncate(proj["summary_zh"], 56)
    en_line = truncate(proj["summary_en"], 58)

    top_accent = ""
    if theme_id == "aurora-bento":
        top_accent = f'<rect x="1" y="1" width="{w-2}" height="3.5" rx="2" fill="url(#pc-grad)"/>'
    elif theme_id == "retro-arcade":
        top_accent = f'<rect x="2" y="2" width="{w-4}" height="4" fill="{badge_col}"/>'
    elif theme_id == "terminal-geek":
        top_accent = (
            f'<rect x="1" y="1" width="{w-2}" height="28" rx="{r}" fill="{p["surface"]}"/>'
            f'<rect x="1" y="16" width="{w-2}" height="13" fill="{p["surface"]}"/>'
            f'<line x1="1" y1="29" x2="{w-1}" y2="29" stroke="{p["border"]}" stroke-width="1"/>'
            f'<text x="16" y="19" class="mono" font-size="11" fill="{p["accent1"]}">$ gh repo view {esc(proj.get("owner_repo") or "E9C50/" + proj["repo"])}</text>'
        )

    title_y = 58 if theme_id == "terminal-geek" else 56
    zh_y = 84 if theme_id == "terminal-geek" else 84
    en_y = 107 if theme_id == "terminal-geek" else 106

    extra_chrome = hud_brackets(8, 8, w - 16, h - 16, accent, 10, 1.3) if theme_id == "cosmic-holo" else ""
    crt_def = crt_scanline_defs(f"ra-p{idx}-crt", 0.07 if is_dark else 0.03) if theme_id == "retro-arcade" else ""
    crt_ov = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="url(#ra-p{idx}-crt)"/>' if theme_id == "retro-arcade" else ""

    header_row = (
        f'<rect x="{w - badge_w - 18}" y="38" width="{badge_w}" height="22" rx="{6 if theme_id != "retro-arcade" else 2}" fill="{p["pill_bg"]}" stroke="{badge_col}" stroke-opacity="0.6" stroke-width="1"/>'
        f'<text x="{w - badge_w/2 - 18:.1f}" y="53" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="{badge_col}">{esc(badge_txt)}</text>'
        if theme_id != "terminal-geek"
        else f'<text x="{w - 18}" y="19" text-anchor="end" class="mono" font-size="10" fill="{p["text_muted"]}">{esc(proj["tag"])}</text>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Project {esc(proj['repo'])}">
  <defs>
    <style>
      .sans {{ font-family: {sans}; }}
      .mono {{ font-family: {mono}; }}
    </style>
    <linearGradient id="pc-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['accent1']}"/>
      <stop offset="100%" stop-color="{p['accent2']}"/>
    </linearGradient>
    <clipPath id="pc-clip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}"/></clipPath>
    {crt_def}
  </defs>

  <g clip-path="url(#pc-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{p['card']}"/>
    {top_accent}
    {extra_chrome}
    {header_row}

    <!-- Repo Name -->
    <text x="20" y="{title_y}" class="sans" font-size="20" font-weight="800" fill="{p['text']}">{esc(proj['repo'])}</text>

    <!-- Bilingual Descriptions -->
    <text x="20" y="{zh_y}" class="sans" font-size="12.2" font-weight="500" fill="{p['text_sub']}">{esc(zh_line)}</text>
    <text x="20" y="{en_y}" class="mono" font-size="10.5" fill="{p['text_muted']}">{esc(en_line)}</text>

    <!-- Bottom Metadata Bar -->
    <line x1="20" y1="126" x2="{w-20}" y2="126" stroke="{p['border']}" stroke-opacity="0.65" stroke-width="1"/>
    <circle cx="26" cy="144" r="4.5" fill="{proj['lang_color']}"/>
    <text x="38" y="148" class="mono" font-size="11.5" font-weight="600" fill="{p['text']}">{esc(proj['lang'])}</text>

    <text x="284" y="148" text-anchor="end" class="mono" font-size="12" font-weight="700" fill="{p['accent3'] if theme_id != 'aurora-bento' else p['accent4']}">★ {proj['stars']}</text>
    <text x="342" y="148" text-anchor="end" class="mono" font-size="12" fill="{p['text_sub']}">⑂ {proj['forks']}</text>
    <text x="420" y="148" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="{accent}">OPEN ↗</text>
    {crt_ov}
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="none" stroke="{p['border']}" stroke-width="1.3"/>
</svg>'''


# =============================================================================
# 8. INTERACTIVE CYBER GUESTBOOK / CHECK-IN WALL (900 x 222)
# =============================================================================
def render_guestbook(theme_id: str, mode: str, ctx: dict[str, Any]) -> str:
    t = THEMES[theme_id]
    p = t[mode]
    is_dark = mode == "dark"
    w, h = 900, 222
    sans = t["font_sans"]
    mono = t["font_mono"]
    r_outer = t["radius"]
    r_inner = t["card_radius"]

    gb = ctx["guestbook"]
    coins = int(gb.get("coins", 1))
    checkins = int(gb.get("checkins", 1))
    entries = list(gb.get("entries", []))[:3]

    rows_svg = []
    for idx in range(3):
        ey = 80 + idx * 36
        if idx < len(entries):
            entry = entries[idx]
            user = esc(entry.get("user", "guest"))
            msg = esc(truncate(str(entry.get("message", "Hello!")), 84))
            date = esc(entry.get("date", ""))
            badge_col = p["accent3"] if entry.get("action") == "coin" else p["accent1"]
            icon = "🪙" if entry.get("action") == "coin" else "⚡"
            rows_svg.append(
                f'<rect x="24" y="{ey}" width="852" height="30" rx="{max(4, r_inner-4)}" fill="{p["surface"]}" stroke="{p["border"]}" stroke-opacity="0.75" stroke-width="1"/>'
                f'<text x="38" y="{ey+19}" class="mono" font-size="11.5" font-weight="700" fill="{badge_col}">{icon} @{user}</text>'
                f'<text x="164" y="{ey+19}" class="sans" font-size="12" fill="{p["text"]}">{msg}</text>'
                f'<text x="862" y="{ey+19}" text-anchor="end" class="mono" font-size="10.5" fill="{p["text_muted"]}">{date}</text>'
            )
        else:
            slot_hint = (
                "等待下一位访客签到 · Click 'Sign Guestbook' below to claim this slot"
                if idx == 1
                else "路过投个币吧 · Click 'Drop a Coin' below to leave your mark on this wall"
            )
            rows_svg.append(
                f'<rect x="24" y="{ey}" width="852" height="30" rx="{max(4, r_inner-4)}" fill="{p["bg"]}" fill-opacity="0.55" stroke="{p["border"]}" stroke-opacity="0.55" stroke-width="1" stroke-dasharray="4 4"/>'
                f'<text x="38" y="{ey+19}" class="mono" font-size="11" fill="{p["text_muted"]}">[ SLOT #0{idx+1} ]</text>'
                f'<text x="164" y="{ey+19}" class="sans" font-size="11.5" fill="{p["text_muted"]}">{esc(slot_hint)}</text>'
                f'<text x="862" y="{ey+19}" text-anchor="end" class="mono" font-size="10.5" fill="{p["text_muted"]}">OPEN</text>'
            )

    title_map = {
        "aurora-bento": "CYBER GUESTBOOK & CHECK-IN · 访客赛博签到墙",
        "terminal-geek": "$ tail -n 3 /var/log/guestbook.log",
        "cosmic-holo": "SUBSPACE BEACON // INTERSTELLAR VISITOR LOG",
        "retro-arcade": "[ INSERT COIN · HIGH-SCORE GUESTBOOK // 投币留名榜 ]",
    }

    extra_chrome = hud_brackets(10, 10, w - 20, h - 20, p["accent2"], 14, 1.4) if theme_id == "cosmic-holo" else ""
    crt_def = crt_scanline_defs("ra-gb-crt", 0.07 if is_dark else 0.03) if theme_id == "retro-arcade" else ""
    crt_ov = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="url(#ra-gb-crt)"/>' if theme_id == "retro-arcade" else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Cyber Guestbook">
  <defs>
    <style>
      .sans {{ font-family: {sans}; }}
      .mono {{ font-family: {mono}; }}
    </style>
    {crt_def}
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="{p['card']}" stroke="{p['border']}" stroke-width="1.3"/>
  {extra_chrome}

  <!-- Header & Counters -->
  <text x="24" y="36" class="mono" font-size="12" font-weight="700" letter-spacing="0.9" fill="{p['accent2']}">{esc(title_map[theme_id])}</text>
  <rect x="616" y="18" width="124" height="24" rx="12" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1"/>
  <text x="678" y="34" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="{p['accent3'] if theme_id != 'aurora-bento' else p['accent4']}">🪙 {coins} COINS</text>
  <rect x="750" y="18" width="126" height="24" rx="12" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1"/>
  <text x="813" y="34" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="{p['accent1']}">⚡ {checkins} CHECK-INS</text>

  <text x="24" y="64" class="sans" font-size="12.5" fill="{p['text_sub']}">点击下方交互按钮发起 Issue，GitHub Action 会自动把你的 ID 和留言实时刻录到这面墙上！</text>

  {"".join(rows_svg)}

  <text x="450" y="206" text-anchor="middle" class="mono" font-size="11" fill="{p['accent1']}">▼ CLICK THE INTERACTIVE ACTION BUTTONS BELOW TO SIGN OR DROP A COIN ▼</text>
  {crt_ov}
</svg>'''


# =============================================================================
# 9. ANIMATED FOOTER (900 x 110)
# =============================================================================
def render_footer(theme_id: str, mode: str, ctx: dict[str, Any]) -> str:
    t = THEMES[theme_id]
    p = t[mode]
    is_dark = mode == "dark"
    w, h = 900, 110
    sans = t["font_sans"]
    mono = t["font_mono"]
    r = t["radius"]

    if theme_id == "terminal-geek":
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Terminal Footer">
  <defs><style>.mono {{ font-family: {mono}; }}</style></defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="{p['card']}" stroke="{p['border']}" stroke-width="1.3"/>
  <text x="450" y="42" text-anchor="middle" class="mono" font-size="13.5" font-weight="700" fill="{p['text']}">"Coding makes the world a better place."</text>
  <text x="450" y="64" text-anchor="middle" class="mono" font-size="11.5" fill="{p['text_sub']}">If you enjoy my projects, consider leaving a ★ Star or connecting via {esc(ctx['email'])}</text>
  <!-- Tmux Status Bar -->
  <rect x="1" y="80" width="{w-2}" height="29" rx="0" fill="{p['surface']}"/>
  <line x1="1" y1="80" x2="{w-1}" y2="80" stroke="{p['border']}" stroke-width="1"/>
  <rect x="1" y="80" width="96" height="29" fill="{p['accent1']}"/>
  <text x="49" y="99" text-anchor="middle" class="mono" font-size="11" font-weight="800" fill="{p['bg']}">[0] E9C50</text>
  <text x="114" y="99" class="mono" font-size="11" fill="{p['text_sub']}">1:backend*  2:ai-agents  3:game-dev  4:devtools</text>
  <text x="884" y="99" text-anchor="end" class="mono" font-size="11" fill="{p['accent2']}">SHANGHAI · UTC+8 · EOF</text>
</svg>'''

    stars = starfield_elements(w, h, 24, p, is_dark) if theme_id == "cosmic-holo" else ""
    crt_def = crt_scanline_defs("ra-ft-crt", 0.08 if is_dark else 0.03) if theme_id == "retro-arcade" else ""
    crt_ov = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="url(#ra-ft-crt)"/>' if theme_id == "retro-arcade" else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Footer">
  <defs>
    <style>
      .sans {{ font-family: {sans}; }}
      .mono {{ font-family: {mono}; }}
      @keyframes waveSlide {{ 0% {{ transform: translateX(0px); }} 50% {{ transform: translateX(-45px); }} 100% {{ transform: translateX(0px); }} }}
      .wave1 {{ animation: waveSlide 9s ease-in-out infinite; }}
      .wave2 {{ animation: waveSlide 13s ease-in-out infinite reverse; }}
    </style>
    <linearGradient id="ft-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['accent1']}" stop-opacity="0.32"/>
      <stop offset="50%" stop-color="{p['accent2']}" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="{p['accent3']}" stop-opacity="0.28"/>
    </linearGradient>
    <clipPath id="ft-clip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}"/></clipPath>
    {crt_def}
  </defs>

  <g clip-path="url(#ft-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{p['card']}"/>
    {stars}
    <path class="wave1" d="M -60 72 Q 120 46 300 72 T 660 72 T 1020 72 L 1020 120 L -60 120 Z" fill="url(#ft-grad)"/>
    <path class="wave2" d="M -60 82 Q 160 62 340 82 T 700 82 T 1020 82 L 1020 120 L -60 120 Z" fill="{p['accent1']}" fill-opacity="0.14"/>

    <text x="450" y="42" text-anchor="middle" class="sans" font-size="15" font-weight="700" fill="{p['text']}">Coding makes the world a better place ✨</text>
    <text x="450" y="66" text-anchor="middle" class="mono" font-size="11.5" fill="{p['text_sub']}">MADE WITH PASSION IN SHANGHAI · STAR MY REPOS IF THEY INSPIRE YOU · {esc(ctx['email'])}</text>
    {crt_ov}
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="none" stroke="{p['border']}" stroke-width="1.3"/>
</svg>'''


# =============================================================================
# 10. CLICKABLE UNIFIED ACTION BUTTONS (248 x 42)
# =============================================================================
def render_action_button(theme_id: str, mode: str, icon: str, label: str, accent_key: str) -> str:
    t = THEMES[theme_id]
    p = t[mode]
    w, h = 256, 42
    sans = t["font_sans"]
    mono = t["font_mono"]
    r = max(4, t["card_radius"] - 2)
    accent = p[accent_key]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">
  <defs>
    <style>
      .sans {{ font-family: {sans}; }}
      .mono {{ font-family: {mono}; }}
    </style>
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="{p['surface']}" stroke="{accent}" stroke-opacity="0.75" stroke-width="1.3"/>
  <rect x="1" y="1" width="5" height="{h-2}" rx="2" fill="{accent}"/>
  <text x="132" y="26" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{p['text']}">{esc(icon)}  {esc(label)}</text>
</svg>'''

