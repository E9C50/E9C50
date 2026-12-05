"""Primary SVG section renderers: Hero Banner, Profile Card, and Telemetry Dashboard.

Each of the 4 themes (aurora-bento, terminal-geek, cosmic-holo, retro-arcade)
has its own bespoke geometry, animations, iconography, and typography layout
in both dark and light modes.
"""

from __future__ import annotations

import math
from typing import Any

from svg_core import (
    crt_scanline_defs,
    dot_grid_defs,
    esc,
    hud_brackets,
    render_pixel_mascot,
    smooth_area_path,
    starfield_elements,
    truncate,
)
from theme_config import THEMES


def _cycle_tagline_styles() -> str:
    return """
      @keyframes phrase1 { 0%, 28% { opacity: 1; transform: translateY(0); } 33%, 96% { opacity: 0; transform: translateY(-6px); } 100% { opacity: 1; transform: translateY(0); } }
      @keyframes phrase2 { 0%, 30% { opacity: 0; transform: translateY(6px); } 34%, 62% { opacity: 1; transform: translateY(0); } 67%, 100% { opacity: 0; transform: translateY(-6px); } }
      @keyframes phrase3 { 0%, 64% { opacity: 0; transform: translateY(6px); } 68%, 95% { opacity: 1; transform: translateY(0); } 100% { opacity: 0; transform: translateY(-6px); } }
      @keyframes pulseDot { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
      @keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
      @keyframes driftA { 0%, 100% { transform: translate(0px, 0px); } 50% { transform: translate(22px, -12px); } }
      @keyframes driftB { 0%, 100% { transform: translate(0px, 0px); } 50% { transform: translate(-20px, 14px); } }
      @keyframes slowSpin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
      @keyframes revSpin { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }
      @keyframes floatY { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-5px); } }
      @keyframes scanMove { 0% { transform: translateY(-10px); opacity: 0; } 15% { opacity: 0.6; } 85% { opacity: 0.6; } 100% { transform: translateY(230px); opacity: 0; } }
      .p1 { animation: phrase1 11s ease-in-out infinite; }
      .p2 { animation: phrase2 11s ease-in-out infinite; }
      .p3 { animation: phrase3 11s ease-in-out infinite; }
      .pulse { animation: pulseDot 2.2s ease-in-out infinite; }
      .blink { animation: blink 1s step-end infinite; }
      .drift-a { animation: driftA 9s ease-in-out infinite; }
      .drift-b { animation: driftB 11s ease-in-out infinite; }
      .float-y { animation: floatY 3.4s ease-in-out infinite; }
    """


# =============================================================================
# 1. HERO BANNER (900 x 248)
# =============================================================================
def render_hero(theme_id: str, mode: str, ctx: dict[str, Any]) -> str:
    t = THEMES[theme_id]
    p = t[mode]
    is_dark = mode == "dark"
    w, h = 900, 248
    sans = t["font_sans"]
    mono = t["font_mono"]

    phrases = [
        "Java · Go · Rust · Python · Vue Full-Stack Engineer",
        "Building AI Agents, Multiplayer MMO Games & DevTools",
        "Shanghai · Coding to make the world a better place",
    ]

    if theme_id == "aurora-bento":
        bg_op1 = "0.26" if is_dark else "0.14"
        bg_op2 = "0.22" if is_dark else "0.12"
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Aurora Hero">
  <defs>
    <style>
      .sans {{ font-family: {sans}; }}
      .mono {{ font-family: {mono}; }}
      {_cycle_tagline_styles()}
    </style>
    <linearGradient id="ab-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['accent1']}" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="{p['accent2']}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{p['accent3']}" stop-opacity="0.65"/>
    </linearGradient>
    <linearGradient id="ab-title" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['text']}"/>
      <stop offset="52%" stop-color="{p['accent1']}"/>
      <stop offset="100%" stop-color="{p['accent2']}"/>
    </linearGradient>
    <radialGradient id="ab-blob1" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{p['accent1']}" stop-opacity="{bg_op1}"/>
      <stop offset="100%" stop-color="{p['accent1']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="ab-blob2" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{p['accent2']}" stop-opacity="{bg_op2}"/>
      <stop offset="100%" stop-color="{p['accent2']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="ab-blob3" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{p['accent3']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{p['accent3']}" stop-opacity="0"/>
    </radialGradient>
    {dot_grid_defs("ab-dots", p["text_sub"], 0.14 if is_dark else 0.16, 26)}
    <clipPath id="ab-clip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18"/></clipPath>
    <clipPath id="ab-hero-av"><circle cx="0" cy="0" r="32"/></clipPath>
  </defs>

  <g clip-path="url(#ab-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{p['bg']}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#ab-dots)"/>
    <ellipse class="drift-a" cx="195" cy="52" rx="260" ry="145" fill="url(#ab-blob1)"/>
    <ellipse class="drift-b" cx="725" cy="195" rx="280" ry="155" fill="url(#ab-blob2)"/>
    <ellipse class="drift-a" cx="540" cy="24" rx="190" ry="105" fill="url(#ab-blob3)"/>

    <!-- Decorative right orbital crest with real GitHub avatar -->
    <g transform="translate(756, 124)">
      <circle cx="0" cy="0" r="76" fill="none" stroke="{p['border']}" stroke-width="1" stroke-dasharray="4 6"/>
      <g style="animation: slowSpin 26s linear infinite;">
        <circle cx="0" cy="0" r="58" fill="none" stroke="{p['accent1']}" stroke-opacity="0.5" stroke-width="1.4" stroke-dasharray="42 22 12 22"/>
        <circle cx="58" cy="0" r="4" fill="{p['accent1']}"/>
      </g>
      <g style="animation: revSpin 18s linear infinite;">
        <circle cx="0" cy="0" r="44" fill="none" stroke="{p['accent2']}" stroke-opacity="0.55" stroke-width="1.4" stroke-dasharray="28 18"/>
        <circle cx="-44" cy="0" r="3.5" fill="{p['accent2']}"/>
      </g>
      <circle cx="0" cy="0" r="34" fill="{p['card']}" stroke="url(#ab-border)" stroke-width="2"/>
      {f'<image href="{ctx["avatar_data_uri"]}" x="-32" y="-32" width="64" height="64" preserveAspectRatio="xMidYMid slice" clip-path="url(#ab-hero-av)"/>' if ctx.get("avatar_data_uri") else f'<text x="0" y="6" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{p["accent1"]}">&lt;/&gt;</text>'}
    </g>

    <!-- Status Pill -->
    <g transform="translate(42, 34)">
      <rect x="0" y="0" width="246" height="28" rx="14" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
      <circle class="pulse" cx="16" cy="14" r="4" fill="{p['accent3']}"/>
      <text x="29" y="18" class="mono" font-size="11.5" font-weight="600" fill="{p['text_sub']}">ONLINE · SHANGHAI · UTC+8</text>
    </g>

    <!-- Brand Identity -->
    <text x="42" y="122" class="sans" font-size="52" font-weight="800" letter-spacing="1.5" fill="url(#ab-title)">E9C50</text>
    <rect x="236" y="88" width="128" height="26" rx="6" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1"/>
    <text x="300" y="105" text-anchor="middle" class="mono" font-size="11.5" font-weight="600" fill="{p['accent1']}">SINCE {ctx['created_year']} · DEV</text>

    <!-- Animated Cycling Tagline -->
    <g transform="translate(42, 158)">
      <text x="0" y="0" class="mono" font-size="14.5" font-weight="600" fill="{p['accent2']}">&gt;</text>
      <text x="18" y="0" class="sans p1" font-size="15.5" font-weight="600" fill="{p['text']}">{esc(phrases[0])}</text>
      <text x="18" y="0" class="sans p2" font-size="15.5" font-weight="600" fill="{p['text']}">{esc(phrases[1])}</text>
      <text x="18" y="0" class="sans p3" font-size="15.5" font-weight="600" fill="{p['text']}">{esc(phrases[2])}</text>
    </g>

    <!-- Chinese subtitle -->
    <text x="42" y="186" class="sans" font-size="13.5" fill="{p['text_sub']}">{esc(t['tagline_zh'])}</text>

    <!-- Bottom live metric chips -->
    <g transform="translate(42, 204)">
      <rect x="0" y="0" width="132" height="26" rx="8" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
      <text x="14" y="17" class="mono" font-size="11.5" font-weight="600" fill="{p['accent4']}">★ {ctx['total_stars']} STARS</text>

      <rect x="144" y="0" width="154" height="26" rx="8" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
      <text x="158" y="17" class="mono" font-size="11.5" font-weight="600" fill="{p['accent1']}">⚡ {ctx['total_contribs']} CONTRIBS/YR</text>

      <rect x="310" y="0" width="146" height="26" rx="8" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
      <text x="324" y="17" class="mono" font-size="11.5" font-weight="600" fill="{p['accent3']}">🔥 {ctx['longest_streak']}D STREAK</text>

      <rect x="468" y="0" width="122" height="26" rx="8" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
      <text x="482" y="17" class="mono" font-size="11.5" font-weight="600" fill="{p['accent2']}">📦 {ctx['public_repos']} REPOS</text>
    </g>
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="none" stroke="url(#ab-border)" stroke-width="1.4"/>
</svg>'''

    if theme_id == "terminal-geek":
        ascii_logo = [
            " ███████╗ █████╗  ██████╗███████╗ ██████╗ ",
            " ██╔════╝██╔══██╗██╔════╝██╔════╝██╔═████╗",
            " █████╗  ╚██████║██║     ███████╗██║██╔██║",
            " ██╔══╝   ╚═══██║██║     ╚════██║████╔╝██║",
            " ███████╗ █████╔╝╚██████╗███████║╚██████╔╝",
            " ╚══════╝ ╚════╝  ╚═════╝╚══════╝ ╚═════╝ ",
        ]
        logo_svg = "".join(
            f'<text x="34" y="{88 + i*16}" class="mono" font-size="14" font-weight="700" fill="{p["accent1"]}" xml:space="preserve">{esc(line)}</text>'
            for i, line in enumerate(ascii_logo)
        )
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Terminal Hero">
  <defs>
    <style>
      .mono {{ font-family: {mono}; }}
      .sans {{ font-family: {sans}; }}
      {_cycle_tagline_styles()}
    </style>
    <clipPath id="tg-clip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10"/></clipPath>
  </defs>

  <g clip-path="url(#tg-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{p['bg']}"/>
    <!-- macOS / Tmux title bar -->
    <rect x="0" y="0" width="{w}" height="34" fill="{p['card']}"/>
    <line x1="0" y1="34" x2="{w}" y2="34" stroke="{p['border']}" stroke-width="1"/>
    <circle cx="22" cy="17" r="5.5" fill="#FF5F56"/>
    <circle cx="40" cy="17" r="5.5" fill="#FFBD2E"/>
    <circle cx="58" cy="17" r="5.5" fill="#27C93F"/>
    <text x="450" y="21" text-anchor="middle" class="mono" font-size="12" fill="{p['text_sub']}">e9c50@shanghai: ~/github/E9C50 — zsh — 110×26</text>
    <text x="876" y="21" text-anchor="end" class="mono" font-size="11" fill="{p['accent1']}">● LIVE</text>

    <!-- Command prompt line -->
    <text x="34" y="62" class="mono" font-size="13" fill="{p['accent1']}">e9c50@shanghai</text>
    <text x="150" y="62" class="mono" font-size="13" fill="{p['text_muted']}">:</text>
    <text x="160" y="62" class="mono" font-size="13" fill="{p['accent2']}">~</text>
    <text x="172" y="62" class="mono" font-size="13" fill="{p['text_sub']}">$ cat banner.txt &amp;&amp; ./status --live</text>

    <!-- ASCII Banner -->
    {logo_svg}

    <!-- Right-side compact telemetry readout -->
    <g transform="translate(540, 74)">
      <rect x="0" y="0" width="326" height="104" rx="6" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
      <text x="16" y="24" class="mono" font-size="11.5" font-weight="700" fill="{p['accent2']}">// RUNTIME STATUS</text>
      <text x="16" y="46" class="mono" font-size="12" fill="{p['text_sub']}">UPTIME  : <tspan fill="{p['text']}">{ctx['years_age']}y {ctx['months_age']}m on GitHub</tspan></text>
      <text x="16" y="66" class="mono" font-size="12" fill="{p['text_sub']}">METRICS : <tspan fill="{p['accent3']}">★{ctx['total_stars']}</tspan> · <tspan fill="{p['accent1']}">+{ctx['total_contribs']}/yr</tspan> · <tspan fill="{p['accent2']}">{ctx['public_repos']} repos</tspan></text>
      <text x="16" y="86" class="mono" font-size="12" fill="{p['text_sub']}">STREAK  : <tspan fill="{p['accent1']}">{ctx['longest_streak']}d max</tspan> · <tspan fill="{p['text']}">Shanghai UTC+8</tspan></text>
    </g>

    <!-- Dynamic stdout cycling line -->
    <line x1="34" y1="194" x2="866" y2="194" stroke="{p['border']}" stroke-width="1" stroke-dasharray="3 4"/>
    <g transform="translate(34, 218)">
      <text x="0" y="0" class="mono" font-size="13" font-weight="700" fill="{p['accent1']}">[OK]</text>
      <text x="44" y="0" class="mono p1" font-size="13" fill="{p['text']}">{esc(phrases[0])}</text>
      <text x="44" y="0" class="mono p2" font-size="13" fill="{p['text']}">{esc(phrases[1])}</text>
      <text x="44" y="0" class="mono p3" font-size="13" fill="{p['text']}">{esc(phrases[2])}</text>
    </g>
    <text x="34" y="237" class="mono" font-size="12" fill="{p['text_sub']}"># {esc(t['tagline_zh'])} <tspan class="blink" fill="{p['accent1']}">█</tspan></text>
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="none" stroke="{p['border']}" stroke-width="1.4"/>
</svg>'''

    if theme_id == "cosmic-holo":
        stars = starfield_elements(w, h, 42, p, is_dark)
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Cosmic Holo Hero">
  <defs>
    <style>
      .sans {{ font-family: {sans}; }}
      .mono {{ font-family: {mono}; }}
      {_cycle_tagline_styles()}
    </style>
    <linearGradient id="ch-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['accent1']}"/>
      <stop offset="55%" stop-color="{p['accent2']}"/>
      <stop offset="100%" stop-color="{p['accent3']}"/>
    </linearGradient>
    <radialGradient id="ch-nebula1" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{p['accent2']}" stop-opacity="{'0.25' if is_dark else '0.12'}"/>
      <stop offset="100%" stop-color="{p['accent2']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="ch-nebula2" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{p['accent1']}" stop-opacity="{'0.25' if is_dark else '0.12'}"/>
      <stop offset="100%" stop-color="{p['accent1']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ch-scan" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['accent1']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{p['accent1']}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{p['accent2']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="ch-clip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14"/></clipPath>
    <clipPath id="ch-hero-av"><circle cx="0" cy="0" r="32"/></clipPath>
  </defs>

  <g clip-path="url(#ch-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{p['bg']}"/>
    <ellipse class="drift-a" cx="220" cy="180" rx="280" ry="130" fill="url(#ch-nebula2)"/>
    <ellipse class="drift-b" cx="700" cy="70" rx="270" ry="135" fill="url(#ch-nebula1)"/>
    {stars}

    <!-- Sweeping holographic scanline -->
    <rect x="0" y="0" width="{w}" height="2" fill="url(#ch-scan)" style="animation: scanMove 6.5s linear infinite;"/>

    <!-- Rotating holographic planet/rings with pilot avatar on right -->
    <g transform="translate(744, 124)">
      <ellipse cx="0" cy="0" rx="102" ry="30" fill="none" stroke="{p['accent1']}" stroke-opacity="0.4" stroke-width="1.2" transform="rotate(-16)"/>
      <ellipse cx="0" cy="0" rx="84" ry="24" fill="none" stroke="{p['accent2']}" stroke-opacity="0.45" stroke-width="1.2" stroke-dasharray="8 6" transform="rotate(14)"/>
      <g style="animation: slowSpin 20s linear infinite;">
        <circle cx="0" cy="0" r="56" fill="none" stroke="{p['accent1']}" stroke-opacity="0.55" stroke-width="1.3" stroke-dasharray="16 10 4 10"/>
        <circle cx="56" cy="0" r="4.5" fill="{p['accent3']}"/>
      </g>
      <circle cx="0" cy="0" r="34" fill="{p['card']}" stroke="url(#ch-grad)" stroke-width="2.2"/>
      {f'<image href="{ctx["avatar_data_uri"]}" x="-32" y="-32" width="64" height="64" preserveAspectRatio="xMidYMid slice" clip-path="url(#ch-hero-av)"/>' if ctx.get("avatar_data_uri") else f'<text x="0" y="5" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{p["accent1"]}">E9C50</text>'}
    </g>

    <!-- HUD Header strip -->
    <text x="38" y="42" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.6" fill="{p['accent1']}">// SECTOR: SHANGHAI [31.2°N, 121.5°E] · TELEMETRY ONLINE</text>
    <circle class="pulse" cx="852" cy="38" r="4.5" fill="{p['accent2']}"/>

    <!-- Main Spaced Sci-Fi Wordmark -->
    <text x="38" y="116" class="sans" font-size="50" font-weight="800" letter-spacing="8" fill="url(#ch-grad)">E9C50</text>
    <text x="38" y="146" class="mono" font-size="12" letter-spacing="2.2" fill="{p['accent3']}">{esc(t['tagline_en'])}</text>

    <!-- Animated Cycling Telemetry Line -->
    <g transform="translate(38, 178)">
      <text x="0" y="0" class="mono" font-size="13.5" font-weight="700" fill="{p['accent2']}">◈</text>
      <text x="20" y="0" class="sans p1" font-size="14.5" font-weight="600" fill="{p['text']}">{esc(phrases[0])}</text>
      <text x="20" y="0" class="sans p2" font-size="14.5" font-weight="600" fill="{p['text']}">{esc(phrases[1])}</text>
      <text x="20" y="0" class="sans p3" font-size="14.5" font-weight="600" fill="{p['text']}">{esc(phrases[2])}</text>
    </g>

    <text x="38" y="214" class="sans" font-size="13" fill="{p['text_sub']}">{esc(t['tagline_zh'])}  ·  ★ {ctx['total_stars']}  ·  ⚡ {ctx['total_contribs']}/yr  ·  🔥 {ctx['longest_streak']}d</text>

    {hud_brackets(14, 14, w-28, h-28, p['accent1'], 16, 1.6)}
  </g>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="none" stroke="{p['border']}" stroke-width="1.3"/>
</svg>'''

    # Theme 4: retro-arcade
    grid_lines = []
    # Synthwave perspective floor grid at bottom of hero
    for gx in range(-180, 1120, 70):
        grid_lines.append(
            f'<line x1="{450 + (gx-450)*0.32:.0f}" y1="186" x2="{gx}" y2="248" stroke="{p["accent2"]}" stroke-opacity="0.28" stroke-width="1"/>'
        )
    for gy in [186, 198, 212, 228, 246]:
        grid_lines.append(
            f'<line x1="0" y1="{gy}" x2="{w}" y2="{gy}" stroke="{p["accent2"]}" stroke-opacity="0.26" stroke-width="1"/>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Retro Arcade Hero">
  <defs>
    <style>
      .mono {{ font-family: {mono}; }}
      .sans {{ font-family: {sans}; }}
      {_cycle_tagline_styles()}
    </style>
    {crt_scanline_defs("ra-crt", 0.12 if is_dark else 0.04)}
    <linearGradient id="ra-sun" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p['accent3']}"/>
      <stop offset="55%" stop-color="{p['accent2']}"/>
      <stop offset="100%" stop-color="{p['border']}"/>
    </linearGradient>
    <clipPath id="ra-clip"><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="4"/></clipPath>
  </defs>

  <g clip-path="url(#ra-clip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{p['bg']}"/>

    <!-- Synthwave Retro Sunset Disc -->
    <g transform="translate(746, 128)" opacity="{'0.88' if is_dark else '0.55'}">
      <circle cx="0" cy="0" r="64" fill="url(#ra-sun)"/>
      <rect x="-68" y="8" width="136" height="4" fill="{p['bg']}"/>
      <rect x="-68" y="19" width="136" height="5" fill="{p['bg']}"/>
      <rect x="-68" y="31" width="136" height="6" fill="{p['bg']}"/>
      <rect x="-68" y="44" width="136" height="8" fill="{p['bg']}"/>
    </g>

    <!-- Perspective Neon Floor -->
    {"".join(grid_lines)}

    <!-- Arcade Top HUD Bar -->
    <rect x="0" y="0" width="{w}" height="32" fill="{p['card']}"/>
    <line x1="0" y1="32" x2="{w}" y2="32" stroke="{p['accent2']}" stroke-width="2"/>
    <text x="24" y="21" class="mono" font-size="12" font-weight="700" fill="{p['accent1']}">1UP  E9C50</text>
    <text x="450" y="21" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{p['accent3']}">HI-SCORE  {ctx['total_stars']:05d}★  ·  MAX COMBO {ctx['longest_streak']}D</text>
    <text x="876" y="21" text-anchor="end" class="mono" font-size="12" font-weight="700" fill="{p['accent2']}">CREDIT 99</text>

    <!-- Pixel Block Emblem + Title -->
    <text x="40" y="108" class="mono" font-size="52" font-weight="800" letter-spacing="4" fill="{p['accent2']}">E9C50</text>
    <text x="37" y="105" class="mono" font-size="52" font-weight="800" letter-spacing="4" fill="{p['accent1']}">E9C50</text>

    <rect x="262" y="72" width="124" height="28" rx="3" fill="{p['card']}" stroke="{p['accent3']}" stroke-width="2"/>
    <text x="324" y="91" text-anchor="middle" class="mono" font-size="13" font-weight="800" fill="{p['accent3']}">LV.{ctx['rpg_level']} DEV</text>

    <!-- Cycling Quest Ticker -->
    <g transform="translate(40, 144)">
      <text x="0" y="0" class="mono" font-size="14" font-weight="800" fill="{p['accent3']}">▶</text>
      <text x="22" y="0" class="mono p1" font-size="14" font-weight="700" fill="{p['text']}">{esc(phrases[0])}</text>
      <text x="22" y="0" class="mono p2" font-size="14" font-weight="700" fill="{p['text']}">{esc(phrases[1])}</text>
      <text x="22" y="0" class="mono p3" font-size="14" font-weight="700" fill="{p['text']}">{esc(phrases[2])}</text>
    </g>

    <text x="40" y="174" class="sans" font-size="13" fill="{p['text_sub']}">{esc(t['tagline_zh'])}</text>

    <!-- Blinking Press Start -->
    <rect x="40" y="196" width="368" height="30" rx="2" fill="{p['card']}" stroke="{p['accent1']}" stroke-width="1.8"/>
    <text x="56" y="216" class="mono" font-size="12.5" font-weight="700" fill="{p['accent1']}">PRESS START · EXPLORE QUESTS BELOW <tspan class="blink" fill="{p['accent3']}">▼</tspan></text>

    <!-- CRT Scanline overlay -->
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#ra-crt)"/>
  </g>
  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="4" fill="none" stroke="{p['accent2']}" stroke-width="2.5"/>
  <rect x="6" y="6" width="{w-12}" height="{h-12}" rx="2" fill="none" stroke="{p['accent1']}" stroke-opacity="0.4" stroke-width="1"/>
</svg>'''


# =============================================================================
# 2. PROFILE / NEOFETCH / HUD / RPG CHARACTER CARD (900 x 296)
# =============================================================================
def render_profile_card(theme_id: str, mode: str, ctx: dict[str, Any]) -> str:
    t = THEMES[theme_id]
    p = t[mode]
    is_dark = mode == "dark"
    w, h = 900, 296
    sans = t["font_sans"]
    mono = t["font_mono"]

    specs = [
        ("IDENTITY", "E9C50 · Shanghai, China (UTC+8)"),
        ("ROLE", "Full-Stack / Backend Engineer · 全栈与后端开发者"),
        ("CORE STACK", "Java · Go · Rust · Python · Vue 3 · TypeScript"),
        ("EXPLORING", "AI Agents · MMO / Indie Games · DevTools · CV"),
        ("UPTIME", f"{ctx['years_age']} Years, {ctx['months_age']} Months on GitHub (Since {ctx['created_year']})"),
        ("HIGHLIGHTS", f"★ {ctx['total_stars']} Stars · ⑂ {ctx['total_forks']} Forks · {ctx['public_repos']} Public Repos"),
        ("CONTACT", f"{ctx['email']}  |  github.com/E9C50"),
    ]

    if theme_id == "aurora-bento":
        rows_svg = []
        for idx, (k, v) in enumerate(specs):
            y = 78 + idx * 29
            rows_svg.append(
                f'<text x="328" y="{y}" class="mono" font-size="11.5" font-weight="700" fill="{p["accent1"]}">{esc(k)}</text>'
                f'<text x="436" y="{y}" class="sans" font-size="13" fill="{p["text"]}">{esc(truncate(v, 46))}</text>'
                + (
                    f'<line x1="328" y1="{y+9}" x2="862" y2="{y+9}" stroke="{p["border"]}" stroke-opacity="0.55" stroke-width="1"/>'
                    if idx < len(specs) - 1
                    else ""
                )
            )
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Aurora Profile">
  <defs>
    <style>
      .sans {{ font-family: {sans}; }}
      .mono {{ font-family: {mono}; }}
      {_cycle_tagline_styles()}
    </style>
    <linearGradient id="ap-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['accent1']}"/>
      <stop offset="100%" stop-color="{p['accent2']}"/>
    </linearGradient>
    <clipPath id="ap-av-clip"><circle cx="0" cy="0" r="52"/></clipPath>
  </defs>

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{p['card']}" stroke="{p['border']}" stroke-width="1.2"/>

  <!-- Left Avatar & Identity Panel -->
  <rect x="18" y="18" width="282" height="260" rx="14" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1"/>
  <g transform="translate(159, 108)">
    <g style="animation: slowSpin 24s linear infinite;">
      <circle cx="0" cy="0" r="64" fill="none" stroke="url(#ap-grad)" stroke-width="2.2" stroke-dasharray="38 14 10 14"/>
    </g>
    <circle cx="0" cy="0" r="55" fill="{p['card']}" stroke="url(#ap-grad)" stroke-width="2"/>
    {f'<image href="{ctx["avatar_data_uri"]}" x="-52" y="-52" width="104" height="104" preserveAspectRatio="xMidYMid slice" clip-path="url(#ap-av-clip)"/>' if ctx.get("avatar_data_uri") else f'<text x="0" y="7" text-anchor="middle" class="mono" font-size="22" font-weight="800" fill="url(#ap-grad)">E9C50</text>'}
    <circle cx="39" cy="39" r="9" fill="{p['surface']}"/>
    <circle class="pulse" cx="39" cy="39" r="5.5" fill="{p['accent3']}"/>
  </g>
  <text x="159" y="198" text-anchor="middle" class="sans" font-size="16" font-weight="800" fill="{p['text']}">E9C50</text>
  <text x="159" y="218" text-anchor="middle" class="mono" font-size="11" fill="{p['accent1']}">Maker &amp; Problem Solver</text>
  <text x="159" y="238" text-anchor="middle" class="sans" font-size="12" fill="{p['text_sub']}">写高并发后端，也造好玩的世界</text>
  <rect x="64" y="248" width="190" height="20" rx="10" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
  <circle class="pulse" cx="80" cy="258" r="3.5" fill="{p['accent3']}"/>
  <text x="92" y="262" class="mono" font-size="10.5" fill="{p['text_sub']}">OPEN TO COOL IDEAS</text>

  <!-- Right Spec Header & Rows -->
  <text x="328" y="44" class="mono" font-size="12" font-weight="700" letter-spacing="1.4" fill="{p['accent2']}">SYSTEM PROFILE // DEVELOPER SPEC</text>
  <text x="862" y="44" text-anchor="end" class="mono" font-size="11" fill="{p['text_muted']}">AUTO-SYNCED</text>
  <line x1="328" y1="54" x2="862" y2="54" stroke="{p['border']}" stroke-width="1"/>
  {"".join(rows_svg)}
</svg>'''

    if theme_id == "terminal-geek":
        nf_rows = [
            ("OS", "macOS / Windows / Ubuntu / Kali"),
            ("Host", "Shanghai, China (UTC+8)"),
            ("Uptime", f"{ctx['years_age']} years, {ctx['months_age']} months on GitHub"),
            ("Role", "Full-Stack & Backend Engineer"),
            ("Languages", "Java, Go, Rust, Python, Vue, TS, C#"),
            ("Focus", "AI Agents, MMO Games, DevTools"),
            ("GitHub", f"{ctx['public_repos']} repos · ★{ctx['total_stars']} · ⑂{ctx['total_forks']} · {ctx['followers']} followers"),
            ("Activity", f"{ctx['total_contribs']} contribs/yr · {ctx['longest_streak']}d longest streak"),
            ("Contact", ctx["email"]),
        ]
        rows_svg = []
        for idx, (k, v) in enumerate(nf_rows):
            dots = "." * max(2, 13 - len(k))
            y = 74 + idx * 21
            rows_svg.append(
                f'<text x="314" y="{y}" class="mono" font-size="12.5" xml:space="preserve">'
                f'<tspan fill="{p["accent3"]}" font-weight="700">{esc(k)}</tspan>'
                f'<tspan fill="{p["text_muted"]}"> {dots} </tspan>'
                f'<tspan fill="{p["text"]}">{esc(truncate(v, 44))}</tspan></text>'
            )
        swatches = ["#161B22", "#F85149", "#3FB950", "#F0B429", "#58A6FF", "#BC8CFF", "#39C5CF", "#E6EDF3"]
        sw_svg = "".join(
            f'<rect x="{314 + i*28}" y="266" width="24" height="14" rx="2" fill="{c}" stroke="{p["border"]}" stroke-width="0.6"/>'
            for i, c in enumerate(swatches)
        )
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Neofetch">
  <defs>
    <style>
      .mono {{ font-family: {mono}; }}
      {_cycle_tagline_styles()}
    </style>
    <clipPath id="tg-av-clip"><rect x="82" y="56" width="128" height="128" rx="14"/></clipPath>
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="{p['card']}" stroke="{p['border']}" stroke-width="1.3"/>
  <rect x="1" y="1" width="{w-2}" height="30" rx="10" fill="{p['surface']}"/>
  <rect x="1" y="16" width="{w-2}" height="15" fill="{p['surface']}"/>
  <line x1="1" y1="31" x2="{w-1}" y2="31" stroke="{p['border']}" stroke-width="1"/>
  <text x="18" y="21" class="mono" font-size="12" font-weight="700" fill="{p['accent1']}">$ neofetch --profile E9C50</text>
  <text x="880" y="21" text-anchor="end" class="mono" font-size="11" fill="{p['text_muted']}">PID 9527 · LIVE</text>

  <!-- Vertical separator -->
  <line x1="292" y1="46" x2="292" y2="278" stroke="{p['border']}" stroke-width="1" stroke-dasharray="3 4"/>

  <!-- Real Terminal-Framed Avatar -->
  <rect x="78" y="52" width="136" height="136" rx="16" fill="{p['surface']}" stroke="{p['accent1']}" stroke-width="1.8"/>
  {f'<image href="{ctx["avatar_data_uri"]}" x="82" y="56" width="128" height="128" preserveAspectRatio="xMidYMid slice" clip-path="url(#tg-av-clip)"/>' if ctx.get("avatar_data_uri") else ''}
  <text x="146" y="214" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{p['accent1']}">&gt; whoami: E9C50</text>
  <text x="146" y="236" text-anchor="middle" class="mono" font-size="11.5" fill="{p['accent2']}">SHANGHAI // UTC+8</text>
  <text x="146" y="260" text-anchor="middle" class="mono" font-size="10.5" fill="{p['text_muted']}">[tty0 · online · zsh]</text>

  <text x="314" y="52" class="mono" font-size="13.5" font-weight="800" fill="{p['accent1']}">e9c50<tspan fill="{p['text_muted']}">@</tspan><tspan fill="{p['accent2']}">shanghai</tspan> <tspan fill="{p['text_muted']}">─────────────────────────────────────</tspan></text>
  {"".join(rows_svg)}
  {sw_svg}
  <text x="556" y="277" class="mono" font-size="11" fill="{p['text_muted']}">// Coding makes the world better</text>
</svg>'''

    if theme_id == "cosmic-holo":
        # Holographic Radar Scope on left + Pilot Dossier on right
        # (poly_x, poly_y, label_x, label_y, anchor, label, color)
        radar_nodes = [
            (0, -50, 0, -68, "middle", "BACKEND", p["accent1"]),
            (46, -24, 66, -24, "start", "AI AGENT", p["accent2"]),
            (42, 30, 64, 34, "start", "GAME DEV", p["accent3"]),
            (0, 52, 0, 76, "middle", "FULL-STACK", p["accent1"]),
            (-44, 28, -64, 34, "end", "SYSTEMS", p["accent4"]),
            (-46, -24, -66, -24, "end", "DEVTOOLS", p["accent2"]),
        ]
        nodes_svg = []
        poly_pts = []
        for px_n, py_n, lx, ly, anchor, lbl, col in radar_nodes:
            poly_pts.append(f"{px_n:.1f},{py_n:.1f}")
            nodes_svg.append(
                f'<circle cx="{px_n:.1f}" cy="{py_n:.1f}" r="3.8" fill="{col}"/>'
                f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" class="mono" font-size="9.5" font-weight="700" fill="{p["text_sub"]}">{lbl}</text>'
            )
        rows_svg = []
        for idx, (k, v) in enumerate(specs):
            y = 76 + idx * 29
            rows_svg.append(
                f'<text x="348" y="{y}" class="mono" font-size="11" font-weight="700" letter-spacing="1" fill="{p["accent2"]}">{esc(k)}</text>'
                f'<text x="458" y="{y}" class="sans" font-size="13" fill="{p["text"]}">{esc(truncate(v, 44))}</text>'
                + (
                    f'<line x1="348" y1="{y+9}" x2="862" y2="{y+9}" stroke="{p["border"]}" stroke-opacity="0.6" stroke-width="1"/>'
                    if idx < len(specs) - 1
                    else ""
                )
            )
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Cosmic Pilot Dossier">
  <defs>
    <style>
      .sans {{ font-family: {sans}; }}
      .mono {{ font-family: {mono}; }}
      {_cycle_tagline_styles()}
    </style>
    <linearGradient id="ch-radar-wedge" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['accent1']}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{p['accent1']}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{p['card']}" stroke="{p['border']}" stroke-width="1.2"/>
  {hud_brackets(10, 10, w-20, h-20, p['accent1'], 14, 1.5)}

  <!-- Left Radar Scope -->
  <rect x="24" y="24" width="296" height="248" rx="10" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1"/>
  <text x="38" y="44" class="mono" font-size="10.5" font-weight="700" fill="{p['accent1']}">SKILL RADAR // 6-AXIS</text>
  <g transform="translate(172, 156)">
    <circle cx="0" cy="0" r="58" fill="none" stroke="{p['border']}" stroke-width="1" stroke-dasharray="3 4"/>
    <circle cx="0" cy="0" r="38" fill="none" stroke="{p['border']}" stroke-width="1"/>
    <circle cx="0" cy="0" r="19" fill="none" stroke="{p['border']}" stroke-width="1"/>
    <line x1="-60" y1="0" x2="60" y2="0" stroke="{p['border']}" stroke-width="0.8"/>
    <line x1="0" y1="-60" x2="0" y2="60" stroke="{p['border']}" stroke-width="0.8"/>
    <!-- Rotating sweep -->
    <g style="animation: slowSpin 7s linear infinite;">
      <path d="M 0 0 L 0 -58 A 58 58 0 0 1 41 -41 Z" fill="url(#ch-radar-wedge)"/>
      <line x1="0" y1="0" x2="0" y2="-58" stroke="{p['accent1']}" stroke-width="1.6"/>
    </g>
    <polygon points="{' '.join(poly_pts)}" fill="{p['accent1']}" fill-opacity="0.18" stroke="{p['accent1']}" stroke-width="1.5"/>
    {"".join(nodes_svg)}
  </g>

  <!-- Right Dossier -->
  <text x="348" y="44" class="mono" font-size="12" font-weight="700" letter-spacing="1.6" fill="{p['accent1']}">PILOT DOSSIER // CALLSIGN E9C50</text>
  <text x="862" y="44" text-anchor="end" class="mono" font-size="11" fill="{p['accent3']}">SIGNAL 99.8%</text>
  <line x1="348" y1="54" x2="862" y2="54" stroke="{p['border']}" stroke-width="1"/>
  {"".join(rows_svg)}
</svg>'''

    # Theme 4: retro-arcade RPG Character Sheet!
    mascot = render_pixel_mascot(64, 58, 9, p)
    bars = [
        ("HP  STAMINA", 94, p["accent2"], "940 / 1000"),
        ("MP  AI & CODE", 98, p["accent1"], "980 / 1000"),
        ("XP  TO LV." + str(ctx["rpg_level"] + 1), ctx["xp_pct"], p["accent3"], f"{ctx['xp_pct']}% · {ctx['years_age']}Y {ctx['months_age']}M"),
    ]
    bars_svg = []
    for i, (label, pct, col, val_txt) in enumerate(bars):
        by = 68 + i * 38
        fill_w = int(340 * pct / 100.0)
        bars_svg.append(
            f'<text x="318" y="{by}" class="mono" font-size="11.5" font-weight="700" fill="{col}">{esc(label)}</text>'
            f'<text x="858" y="{by}" text-anchor="end" class="mono" font-size="11" fill="{p["text_sub"]}">{esc(val_txt)}</text>'
            f'<rect x="318" y="{by+7}" width="540" height="14" rx="2" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1.2"/>'
            f'<rect x="320" y="{by+9}" width="{int(536 * pct / 100.0)}" height="10" rx="1" fill="{col}"/>'
        )
    attrs = [
        ("CLASS", "Full-Stack Alchemist & Game Forger"),
        ("GUILD", "Shanghai · China (UTC+8)"),
        ("MAIN GEAR", "Java · Go · Rust · Python · Vue 3 · UE5"),
        ("PASSIVE", "快速上手任意新技术的全栈折腾天赋"),
        ("LOOT", f"★ {ctx['total_stars']} Stars · ⑂ {ctx['total_forks']} Forks · {ctx['longest_streak']}d Max Combo"),
    ]
    attrs_svg = []
    for i, (k, v) in enumerate(attrs):
        ay = 194 + i * 20
        attrs_svg.append(
            f'<text x="318" y="{ay}" class="mono" font-size="11.5" font-weight="700" fill="{p["accent3"]}">{esc(k):10s}</text>'
            f'<text x="414" y="{ay}" class="sans" font-size="12.5" fill="{p["text"]}">{esc(truncate(v, 46))}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 RPG Character Sheet">
  <defs>
    <style>
      .mono {{ font-family: {mono}; }}
      .sans {{ font-family: {sans}; }}
      {_cycle_tagline_styles()}
    </style>
    {crt_scanline_defs("ra-prof-crt", 0.08 if is_dark else 0.03)}
    <clipPath id="ra-av-clip"><rect x="88" y="48" width="132" height="132" rx="4"/></clipPath>
  </defs>

  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="4" fill="{p['card']}" stroke="{p['border']}" stroke-width="2"/>
  <rect x="20" y="20" width="268" height="256" rx="4" fill="{p['bg']}" stroke="{p['accent1']}" stroke-width="1.6"/>

  <!-- Floating Arcade P1 Avatar Portrait -->
  <g class="float-y">
    <rect x="83" y="43" width="142" height="142" rx="4" fill="{p['surface']}" stroke="{p['accent2']}" stroke-width="2.4"/>
    <rect x="87" y="47" width="134" height="134" rx="3" fill="none" stroke="{p['accent1']}" stroke-width="1.4"/>
    {f'<image href="{ctx["avatar_data_uri"]}" x="88" y="48" width="132" height="132" preserveAspectRatio="xMidYMid slice" clip-path="url(#ra-av-clip)"/>' if ctx.get("avatar_data_uri") else mascot}
    <rect x="88" y="48" width="44" height="18" fill="{p['accent2']}"/>
    <text x="110" y="61" text-anchor="middle" class="mono" font-size="10.5" font-weight="800" fill="#FFFFFF">P1</text>
  </g>
  <rect x="44" y="210" width="220" height="24" rx="2" fill="{p['surface']}" stroke="{p['accent3']}" stroke-width="1.4"/>
  <text x="154" y="226" text-anchor="middle" class="mono" font-size="12" font-weight="800" fill="{p['accent3']}">★ LV.{ctx['rpg_level']} CYBER BUILDER ★</text>
  <text x="154" y="258" text-anchor="middle" class="mono" font-size="11" fill="{p['text_sub']}">PLAYER: E9C50 · ONLINE</text>

  <!-- Right RPG Stats -->
  <text x="318" y="42" class="mono" font-size="13" font-weight="800" fill="{p['accent1']}">[ CHARACTER STATUS // 角色属性面板 ]</text>
  <line x1="318" y1="50" x2="858" y2="50" stroke="{p['border']}" stroke-width="1.5"/>
  {"".join(bars_svg)}
  <line x1="318" y1="176" x2="858" y2="176" stroke="{p['border']}" stroke-width="1" stroke-dasharray="4 4"/>
  {"".join(attrs_svg)}
  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="4" fill="url(#ra-prof-crt)" pointer-events="none"/>
</svg>'''


# =============================================================================
# 3. LIVE TELEMETRY DASHBOARD (900 x 348)
# =============================================================================
def render_telemetry(theme_id: str, mode: str, ctx: dict[str, Any]) -> str:
    t = THEMES[theme_id]
    p = t[mode]
    is_dark = mode == "dark"
    w, h = 900, 348
    sans = t["font_sans"]
    mono = t["font_mono"]
    r_outer = t["radius"]
    r_inner = t["card_radius"]

    # 4 KPI cards at top
    kpis = [
        ("TOTAL STARS", f"{ctx['total_stars']}", f"⑂ {ctx['total_forks']} forks", p["accent4"] if theme_id == "aurora-bento" else p["accent3"]),
        ("CONTRIBUTIONS", f"{ctx['total_contribs']}", f"{ctx['active_days']} active days", p["accent1"]),
        ("LONGEST STREAK", f"{ctx['longest_streak']}d", f"Peak {ctx['peak_day']}/day", p["accent2"]),
        ("PUBLIC REPOS", f"{ctx['public_repos']}", f"{ctx['followers']} followers", p["accent3"] if theme_id != "retro-arcade" else p["accent4"]),
    ]

    kpi_svg = []
    for i, (label, val, sub, col) in enumerate(kpis):
        kx = 20 + i * 218
        kpi_svg.append(
            f'<rect x="{kx}" y="52" width="206" height="76" rx="{r_inner}" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1"/>'
            f'<rect x="{kx}" y="52" width="206" height="3" rx="1.5" fill="{col}"/>'
            f'<text x="{kx+16}" y="74" class="mono" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="{p["text_sub"]}">{esc(label)}</text>'
            f'<text x="{kx+16}" y="106" class="sans" font-size="28" font-weight="800" fill="{p["text"]}">{esc(val)}</text>'
            f'<text x="{kx+192}" y="105" text-anchor="end" class="mono" font-size="11" fill="{col}">{esc(sub)}</text>'
        )

    # Bottom-left: 52-week contribution curve / equalizer (x=20..568, y=144..328)
    chart_x, chart_y, chart_w, chart_h = 36, 178, 514, 118
    weeks = ctx["weekly_totals"]
    stroke_d, area_d, pts = smooth_area_path(weeks, chart_x, chart_y, chart_w, chart_h)
    max_wk = max(weeks) if weeks else 1
    peak_idx = weeks.index(max_wk) if weeks else 0
    peak_pt = pts[peak_idx] if pts else (chart_x, chart_y)

    # Retro Arcade uses retro chunky equalizer bars; others use smooth glowing Bezier curve!
    if theme_id == "retro-arcade":
        bar_w = chart_w / max(1, len(weeks))
        chart_body = []
        for i, val in enumerate(weeks):
            bh = max(3, int(((val / max(1, max_wk)) ** 0.72) * (chart_h - 6))) if val > 0 else 2
            bx = chart_x + i * bar_w
            by = chart_y + chart_h - bh
            col = p["accent1"] if val >= max_wk * 0.6 else (p["accent2"] if val >= max_wk * 0.25 else p["accent3"])
            if val == 0:
                col = p["grid_empty"]
            chart_body.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{max(2.5, bar_w-2.2):.1f}" height="{bh}" fill="{col}"/>')
        chart_visual = "".join(chart_body)
    else:
        chart_visual = (
            f'<path d="{area_d}" fill="url(#tel-area)"/>'
            f'<path d="{stroke_d}" fill="none" stroke="url(#tel-line)" stroke-width="2.6" stroke-linecap="round"/>'
            f'<circle cx="{peak_pt[0]}" cy="{peak_pt[1]}" r="5" fill="{p["accent2"]}" stroke="{p["bg"]}" stroke-width="2"/>'
            f'<circle class="pulse" cx="{peak_pt[0]}" cy="{peak_pt[1]}" r="9" fill="none" stroke="{p["accent2"]}" stroke-width="1.4"/>'
        )

    # Horizontal subtle gridlines inside chart
    grid_h = "".join(
        f'<line x1="{chart_x}" y1="{chart_y + int(chart_h*f)}" x2="{chart_x+chart_w}" y2="{chart_y + int(chart_h*f)}" stroke="{p["border"]}" stroke-opacity="0.5" stroke-dasharray="3 4"/>'
        for f in (0.25, 0.5, 0.75, 1.0)
    )

    # Bottom-right: Language DNA + Weekday Rhythm (x=584..880, y=144..328)
    langs = ctx["top_langs"]
    bar_x, bar_y, bar_total_w = 602, 180, 260
    seg_svg = []
    cur_x = float(bar_x)
    for idx, lg in enumerate(langs):
        sw = max(4.0, bar_total_w * (lg["pct"] / 100.0))
        if idx == len(langs) - 1:
            sw = max(4.0, (bar_x + bar_total_w) - cur_x)
        seg_svg.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{sw:.1f}" height="12" fill="{lg["color"]}"/>'
        )
        cur_x += sw

    legend_svg = []
    for idx, lg in enumerate(langs[:6]):
        col_i = idx % 2
        row_i = idx // 2
        lx = 602 + col_i * 134
        ly = 212 + row_i * 22
        legend_svg.append(
            f'<circle cx="{lx+5}" cy="{ly-4}" r="4" fill="{lg["color"]}"/>'
            f'<text x="{lx+15}" y="{ly}" class="mono" font-size="11" fill="{p["text"]}">{esc(lg["name"])}</text>'
            f'<text x="{lx+124}" y="{ly}" text-anchor="end" class="mono" font-size="10.5" fill="{p["text_sub"]}">{lg["pct"]:.1f}%</text>'
        )

    # Mini 7-day coding rhythm bars at bottom-right
    wd_names = ["S", "M", "T", "W", "T", "F", "S"]
    wd_vals = ctx["weekday_totals"]
    wd_max = max(max(wd_vals), 1)
    wd_svg = []
    for i, (wn, wv) in enumerate(zip(wd_names, wd_vals)):
        wx = 606 + i * 37
        wh = max(4, int((wv / wd_max) * 28))
        wy = 306 - wh
        wcol = p["accent1"] if wv == wd_max else p["accent2"]
        wd_svg.append(
            f'<rect x="{wx}" y="{wy}" width="18" height="{wh}" rx="3" fill="{wcol}" fill-opacity="{"0.95" if wv == wd_max else "0.55"}"/>'
            f'<text x="{wx+9}" y="320" text-anchor="middle" class="mono" font-size="9.5" fill="{p["text_muted"]}">{wn}</text>'
        )

    header_title = {
        "aurora-bento": "LIVE TELEMETRY DASHBOARD · 实时开源数据面板",
        "terminal-geek": "┌─ btop :: GITHUB TELEMETRY MONITOR ──────────────────────────",
        "cosmic-holo": "ORBITAL TELEMETRY // 52-WEEK PULSE & LANGUAGE SPECTRUM",
        "retro-arcade": "[ HIGH-SCORE TELEMETRY // 战绩排行榜 ]",
    }[theme_id]

    extra_chrome = hud_brackets(10, 10, w - 20, h - 20, p["accent1"], 14, 1.4) if theme_id == "cosmic-holo" else ""
    crt_def = crt_scanline_defs("ra-tel-crt", 0.07 if is_dark else 0.03) if theme_id == "retro-arcade" else ""
    crt_ov = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="url(#ra-tel-crt)"/>' if theme_id == "retro-arcade" else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="E9C50 Live Telemetry">
  <defs>
    <style>
      .sans {{ font-family: {sans}; }}
      .mono {{ font-family: {mono}; }}
      {_cycle_tagline_styles()}
    </style>
    <linearGradient id="tel-line" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['accent1']}"/>
      <stop offset="55%" stop-color="{p['accent2']}"/>
      <stop offset="100%" stop-color="{p['accent3']}"/>
    </linearGradient>
    <linearGradient id="tel-area" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p['accent1']}" stop-opacity="{'0.34' if is_dark else '0.22'}"/>
      <stop offset="100%" stop-color="{p['accent2']}" stop-opacity="0.01"/>
    </linearGradient>
    <clipPath id="lang-bar-clip"><rect x="{bar_x}" y="{bar_y}" width="{bar_total_w}" height="12" rx="6"/></clipPath>
    {crt_def}
  </defs>

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r_outer}" fill="{p['card']}" stroke="{p['border']}" stroke-width="1.3"/>
  {extra_chrome}

  <!-- Header -->
  <text x="22" y="34" class="mono" font-size="12" font-weight="700" letter-spacing="1.1" fill="{p['accent1']}">{esc(header_title)}</text>
  <text x="878" y="34" text-anchor="end" class="mono" font-size="10.5" fill="{p['text_muted']}">SYNC: {esc(ctx['updated_at'])}</text>

  <!-- KPI Row -->
  {"".join(kpi_svg)}

  <!-- Bottom Left Panel: 52-Week Activity Curve -->
  <rect x="20" y="144" width="548" height="184" rx="{r_inner}" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1"/>
  <text x="36" y="167" class="mono" font-size="11.5" font-weight="700" fill="{p['text']}">52-WEEK CONTRIBUTION PULSE</text>
  <text x="550" y="167" text-anchor="end" class="mono" font-size="11" fill="{p['accent2']}">PEAK WEEK: {max_wk} COMMITS</text>
  {grid_h}
  {chart_visual}
  <text x="36" y="316" class="mono" font-size="10.5" fill="{p['text_muted']}">52W AGO</text>
  <text x="293" y="316" text-anchor="middle" class="mono" font-size="10.5" fill="{p['text_muted']}">ANNUAL RHYTHM · {ctx['total_contribs']} TOTAL</text>
  <text x="550" y="316" text-anchor="end" class="mono" font-size="10.5" fill="{p['accent1']}">NOW</text>

  <!-- Bottom Right Panel: Language DNA & Weekday Rhythm -->
  <rect x="584" y="144" width="296" height="184" rx="{r_inner}" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1"/>
  <text x="602" y="167" class="mono" font-size="11.5" font-weight="700" fill="{p['text']}">LANGUAGE DNA</text>
  <text x="862" y="167" text-anchor="end" class="mono" font-size="10.5" fill="{p['text_muted']}">ORIGINAL REPOS</text>
  <g clip-path="url(#lang-bar-clip)">{"".join(seg_svg)}</g>
  {"".join(legend_svg)}
  <line x1="602" y1="268" x2="862" y2="268" stroke="{p['border']}" stroke-opacity="0.6" stroke-width="1"/>
  {"".join(wd_svg)}
  {crt_ov}
</svg>'''
