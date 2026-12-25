#!/usr/bin/env python3
"""Render bespoke dual-mode (dark / light) static SVGs for github.com/MontyCN (v3 visual-craft)."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES = {
    "dark": {
        "bg_a": "#0B1020",
        "bg_b": "#121A31",
        "card_bg": "#0F162A",
        "card_bg_2": "#131C35",
        "tile_bg": "#182342",
        "well_bg": "#0A0F1E",
        "border": "#26365E",
        "border_soft": "#1F2D50",
        "grid": "#5C73B0",
        "text": "#F4F7FF",
        "text_sub": "#C4D1ED",
        "text_muted": "#95A7D0",
        "accent": "#9A8CFF",
        "accent_2": "#5EB2FF",
        "accent_gold": "#F4BE58",
        "accent_rose": "#E57881",
        "pill_bg": "#1A2546",
        "pill_border": "#33477B",
        "pill_text": "#D8E3FD",
        "badge_bg": "#241E4A",
        "badge_border": "#6F5EEB",
        "badge_text": "#DAD2FF",
        "term_bg": "#090E1C",
        "term_border": "#283963",
        "term_prompt": "#9A8CFF",
        "term_text": "#D6E2FC",
        "term_flag": "#F4BE58",
        "orbit": "#7286CA",
        "ring_a": "#9A8CFF",
        "ring_b": "#5EB2FF",
        "ring_c": "#F4BE58",
        "spec_op": "0.18",
        "shadow_col": "#000000",
        "shadow_op": "0.28",
        "icon_bg_1": "#1D1B44",
        "icon_bg_2": "#331B29",
        "icon_bg_3": "#2F2619",
    },
    "light": {
        "bg_a": "#FAF8F4",
        "bg_b": "#F2EDE3",
        "card_bg": "#FAF8F4",
        "card_bg_2": "#F4EFE5",
        "tile_bg": "#EFE9DC",
        "well_bg": "#EDE7DA",
        "border": "#D8CEBC",
        "border_soft": "#E4DCCD",
        "grid": "#8D7F68",
        "text": "#162447",
        "text_sub": "#314062",
        "text_muted": "#54607C",
        "accent": "#244799",
        "accent_2": "#5443B0",
        "accent_gold": "#9C6710",
        "accent_rose": "#B23E31",
        "pill_bg": "#EFEAE0",
        "pill_border": "#D3C7B2",
        "pill_text": "#1D2F58",
        "badge_bg": "#F7E6E3",
        "badge_border": "#CF8075",
        "badge_text": "#9C3226",
        "term_bg": "#EFEAE0",
        "term_border": "#D3C7B2",
        "term_prompt": "#B23E31",
        "term_text": "#1A2B54",
        "term_flag": "#244799",
        "orbit": "#7382A8",
        "ring_a": "#244799",
        "ring_b": "#5443B0",
        "ring_c": "#B23E31",
        "spec_op": "0.72",
        "shadow_col": "#2B2111",
        "shadow_op": "0.06",
        "icon_bg_1": "#E9EEFA",
        "icon_bg_2": "#F6E6E3",
        "icon_bg_3": "#F4ECDB",
    },
}


def surface_defs(mode: str, t: dict[str, str]) -> str:
    """Visual-craft surface primitives: 1px top specular edge, soft contact shadow, subtle xuan-paper grain."""
    grain = (
        '    <filter id="paperGrain" x="0%" y="0%" width="100%" height="100%">\n'
        '      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" stitchTiles="stitch" result="n"/>\n'
        '      <feColorMatrix type="saturate" values="0" in="n" result="g"/>\n'
        '      <feComponentTransfer in="g"><feFuncA type="linear" slope="0.024"/></feComponentTransfer>\n'
        "    </filter>\n"
        if mode == "light"
        else ""
    )
    return (
        f'    <linearGradient id="topSpec" x1="0" y1="0" x2="1" y2="0">\n'
        f'      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>\n'
        f'      <stop offset="20%" stop-color="#FFFFFF" stop-opacity="{t["spec_op"]}"/>\n'
        f'      <stop offset="80%" stop-color="#FFFFFF" stop-opacity="{t["spec_op"]}"/>\n'
        f'      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>\n'
        f"    </linearGradient>\n"
        f'    <filter id="cardShadow" x="-2%" y="-4%" width="104%" height="114%">\n'
        f'      <feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="{t["shadow_col"]}" flood-opacity="{t["shadow_op"]}"/>\n'
        f"    </filter>\n"
        f"{grain}"
    )


def estimate_mono_width(text: str, font_size: float) -> float:
    w = 0.0
    for ch in text:
        w += (font_size * 1.05) if ord(ch) > 127 else (font_size * 0.605)
    return w


def pill_row(
    items: list[str],
    x0: float,
    y: float,
    t: dict[str, str],
    gap: float = 6.0,
    font_size: float = 9.8,
    pad: float = 14.5,
    max_right: float | None = None,
) -> str:
    """Render mathematically spaced rounded pills with compile-time overflow guard."""
    out = []
    cx = x0
    for label in items:
        pw = round(estimate_mono_width(label, font_size) + pad, 1)
        out.append(
            f'<rect x="{cx}" y="{y}" width="{pw}" height="22" rx="6" '
            f'fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<text x="{cx + pw / 2:.1f}" y="{y + 14.5}" text-anchor="middle" '
            f'font-family="{FONT_MONO}" font-size="{font_size}" font-weight="500" fill="{t["pill_text"]}">'
            f"{escape(label)}</text>"
        )
        cx = round(cx + pw + gap, 1)
    if max_right is not None and (cx - gap) > max_right:
        raise ValueError(f"pill_row overflow: right={cx - gap:.1f} > max_right={max_right}")
    return "\n    ".join(out)


def astrolabe_ticks(cx: float, cy: float, r_in: float, r_out: float, stroke: str) -> str:
    """Render 60 precision azimuth ticks around the Alkaid astrolabe ring."""
    import math

    lines = []
    for i in range(60):
        ang = math.radians(i * 6)
        major = i % 5 == 0
        ri = r_in - (3.0 if major else 0.0)
        x1 = cx + ri * math.cos(ang)
        y1 = cy + ri * math.sin(ang)
        x2 = cx + r_out * math.cos(ang)
        y2 = cy + r_out * math.sin(ang)
        op = "0.45" if major else "0.20"
        sw = "1.1" if major else "0.7"
        lines.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-opacity="{op}" stroke-width="{sw}"/>'
        )
    return "\n      ".join(lines)


def render_hero(mode: str) -> str:
    t = THEMES[mode]
    beacon = t["accent"] if mode == "dark" else t["accent_rose"]
    grid_op = "0.07" if mode == "dark" else "0.06"
    aura_op = "0.24" if mode == "dark" else "0.11"
    star_highlight = t["accent_gold"] if mode == "dark" else t["accent_rose"]

    grid_lines = []
    for gx in range(44, 880, 44):
        grid_lines.append(
            f'<line x1="{gx}" y1="0" x2="{gx}" y2="270" stroke="{t["grid"]}" stroke-opacity="{grid_op}" stroke-width="1"/>'
        )
    for gy in range(38, 270, 44):
        grid_lines.append(
            f'<line x1="0" y1="{gy}" x2="880" y2="{gy}" stroke="{t["grid"]}" stroke-opacity="{grid_op}" stroke-width="1"/>'
        )

    meta_pills = pill_row(
        ["10-Year GitHub Veteran", "Alkaid / 摇光 Author", "Indie Maker · 2027"],
        36,
        228,
        t,
        gap=8.0,
        font_size=10.0,
        max_right=580,
    )

    # Exact terminal command sizing so the blinking cursor sits snug right after `--green=false`
    cmd_full = "$ alkaid verify --boundary=strict --review=cross-model --green=false"
    cmd_w = estimate_mono_width(cmd_full, 11.4)
    cursor_x = round(50.0 + cmd_w + 6.0, 1)
    term_w = round(cursor_x + 22.0 - 36.0, 1)

    # Astrolabe center (right focal centerpiece — eliminates avatar duplication!)
    acx, acy = 738.0, 134.0
    ticks = astrolabe_ticks(acx, acy, 92.0, 96.5, t["orbit"])

    # True astronomical silhouette of the Big Dipper (北斗七星) centered in the astrolabe:
    # Dubhe -> Merak -> Phecda -> Megrez (-> Dubhe bowl) -> Alioth -> Mizar -> Alkaid (摇光 η UMa)
    stars = [
        ("Dubhe", 674.0, 148.0, 2.5, t["text_sub"]),
        ("Merak", 681.0, 175.0, 2.3, t["text_sub"]),
        ("Phecda", 713.0, 171.0, 2.4, t["accent_2"]),
        ("Megrez", 718.0, 144.0, 2.2, t["accent_2"]),
        ("Alioth", 745.0, 130.0, 2.7, t["accent"]),
        ("Mizar", 769.0, 112.0, 2.8, t["accent"]),
        ("Alkaid", 797.0, 102.0, 4.2, star_highlight),
    ]
    star_dots = "\n      ".join(
        f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{sc}"/>'
        for name, sx, sy, sr, sc in stars[:-1]
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="274" viewBox="0 0 880 274" role="img" aria-label="Monty — Systems Architect &amp; AI-Native Builder">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["bg_a"]}"/>
      <stop offset="100%" stop-color="{t["bg_b"]}"/>
    </linearGradient>
    <radialGradient id="aura" cx="84%" cy="46%" r="44%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="{aura_op}"/>
      <stop offset="52%" stop-color="{t["accent_2"]}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{t["bg_b"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="alkaidGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{star_highlight}" stop-opacity="0.58"/>
      <stop offset="55%" stop-color="{star_highlight}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{star_highlight}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ringGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["ring_a"]}"/>
      <stop offset="52%" stop-color="{t["ring_b"]}"/>
      <stop offset="100%" stop-color="{t["ring_c"]}"/>
    </linearGradient>
    <linearGradient id="dipperLine" x1="0" y1="1" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["accent_2"]}" stop-opacity="0.45"/>
      <stop offset="65%" stop-color="{t["accent"]}" stop-opacity="0.80"/>
      <stop offset="100%" stop-color="{star_highlight}" stop-opacity="0.95"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="2" y="2" width="876" height="266" rx="18"/>
    </clipPath>
{surface_defs(mode, t)}
  </defs>

  <style>
    @media (prefers-reduced-motion: no-preference) {{
      @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes spinRev {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes flow {{ from {{ stroke-dashoffset: 48; }} to {{ stroke-dashoffset: 0; }} }}
      .orbit-outer {{ transform-origin: 738px 134px; animation: spin 90s linear infinite; }}
      .orbit-inner {{ transform-origin: 738px 134px; animation: spinRev 52s linear infinite; }}
      .beacon {{ animation: pulse 2.6s ease-in-out infinite; }}
      .star-pulse {{ animation: pulse 3.2s ease-in-out infinite; }}
      .cursor {{ animation: blink 1.1s step-end infinite; }}
      .dash-flow {{ stroke-dasharray: 5 5; animation: flow 4.2s linear infinite; }}
    }}
  </style>

  <g filter="url(#cardShadow)">
    <g clip-path="url(#cardClip)">
      <rect x="2" y="2" width="876" height="266" fill="url(#bg)"/>
      <rect x="2" y="2" width="876" height="266" fill="url(#aura)"/>
      {('<rect x="2" y="2" width="876" height="266" filter="url(#paperGrain)"/>' if mode == 'light' else '')}
      {"".join(grid_lines)}

      <!-- Eyebrow -->
      <circle cx="42" cy="39" r="3.8" fill="{beacon}" class="beacon"/>
      <circle cx="42" cy="39" r="7.5" fill="{beacon}" opacity="0.18"/>
      <text x="56" y="43" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" letter-spacing="1.5" fill="{t["text_muted"]}">MONTYCN · EST. 2016 · GUANGZHOU, CN</text>

      <!-- Primary Title -->
      <text x="36" y="97" font-family="{FONT_SANS}" font-size="41" font-weight="800" letter-spacing="-0.9" fill="{t["text"]}">Monty</text>
      <text x="174" y="94" font-family="{FONT_MONO}" font-size="14.8" font-weight="500" fill="{t["accent"]}">// Systems Architect &amp; AI-Native Builder</text>

      <!-- Editorial Manifesto -->
      <text x="36" y="131" font-family="{FONT_SANS}" font-size="13.8" font-weight="500" fill="{t["text_sub"]}">Architecting <tspan font-weight="700" fill="{t["text"]}">Alkaid</tspan> (41 modules) &amp; <tspan font-weight="700" fill="{t["text"]}">Alkaid UI</tspan> (377+ components) — open-sourcing soon.</text>
      <text x="36" y="154" font-family="{FONT_SANS}" font-size="13.2" fill="{t["text_sub"]}">Multi-agent engineering governance by day · Unity indie strategy &amp; Rust modeling by night.</text>

      <!-- Snug Terminal Command Strip (cursor calibrated directly after command) -->
      <rect x="36" y="176" width="{term_w}" height="36" rx="9" fill="{t["term_bg"]}" stroke="{t["term_border"]}" stroke-width="1"/>
      <text x="50" y="198.2" font-family="{FONT_MONO}" font-size="11.4" fill="{t["term_text"]}">
        <tspan fill="{t["term_prompt"]}" font-weight="700">$</tspan> alkaid verify <tspan fill="{t["term_flag"]}">--boundary=strict</tspan> <tspan fill="{t["term_flag"]}">--review=cross-model</tspan> <tspan fill="{t["term_flag"]}">--green=false</tspan>
      </text>
      <rect x="{cursor_x}" y="187.5" width="7" height="13" rx="1.5" fill="{t["accent"]}" class="cursor"/>

      <!-- Footer Meta Pills -->
      {meta_pills}

      <!-- RIGHT FOCAL CENTERPIECE: ALKAID (摇光 · η UMa) CELESTIAL ASTROLABE -->
      <!-- Subtle recessed astronomical plate -->
      <circle cx="{acx}" cy="{acy}" r="96.5" fill="{t["well_bg"]}" fill-opacity="{('0.52' if mode == 'dark' else '0.55')}" stroke="{t["border"]}" stroke-width="1"/>
      <circle cx="{acx}" cy="{acy}" r="66" fill="none" stroke="{t["orbit"]}" stroke-opacity="0.18" stroke-width="0.9"/>
      <circle cx="{acx}" cy="{acy}" r="36" fill="none" stroke="{t["orbit"]}" stroke-opacity="0.14" stroke-width="0.8" stroke-dasharray="3 4"/>

      <!-- Fine astrolabe meridian crosshairs -->
      <line x1="{acx - 90}" y1="{acy}" x2="{acx + 90}" y2="{acy}" stroke="{t["orbit"]}" stroke-opacity="0.14" stroke-width="0.8"/>
      <line x1="{acx}" y1="{acy - 90}" x2="{acx}" y2="{acy + 90}" stroke="{t["orbit"]}" stroke-opacity="0.14" stroke-width="0.8"/>

      <!-- Rotating azimuth ring & satellite orbital tracks -->
      <g class="orbit-outer">
        {ticks}
        <circle cx="{acx}" cy="{acy - 96.5}" r="2.8" fill="{star_highlight}"/>
      </g>
      <g class="orbit-inner">
        <circle cx="{acx}" cy="{acy}" r="81" fill="none" stroke="url(#ringGrad)" stroke-opacity="0.52" stroke-width="1.2" stroke-dasharray="28 14 8 14"/>
        <circle cx="{acx + 81}" cy="{acy}" r="2.4" fill="{t["accent_2"]}"/>
        <circle cx="{acx - 81}" cy="{acy}" r="2.2" fill="{t["accent"]}"/>
      </g>

      <!-- Big Dipper (北斗七星) Constellation Lines -->
      <path d="M 674 148 L 681 175 L 713 171 L 718 144 Z" fill="none" stroke="url(#dipperLine)" stroke-width="1.35" stroke-opacity="0.72"/>
      <path d="M 718 144 L 745 130 L 769 112 L 797 102" fill="none" stroke="url(#dipperLine)" stroke-width="1.75" class="dash-flow"/>

      <!-- Bowl + Handle Stars -->
      {star_dots}

      <!-- Hero Star: 摇光 Alkaid (η UMa) -->
      <circle cx="797" cy="102" r="22" fill="url(#alkaidGlow)" class="star-pulse"/>
      <path d="M 797 92.5 L 799.6 99.4 L 806.5 102 L 799.6 104.6 L 797 111.5 L 794.4 104.6 L 787.5 102 L 794.4 99.4 Z" fill="{star_highlight}"/>
      <circle cx="797" cy="102" r="2.4" fill="#FFFFFF"/>

      <!-- Astronomical Callout Annotations -->
      <text x="738" y="68" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" letter-spacing="1.1" fill="{t["text_muted"]}">URSA MAJOR · η UMa</text>
      <text x="794" y="88" text-anchor="end" font-family="{FONT_SANS}" font-size="10.2" font-weight="700" fill="{star_highlight}">摇光 · Alkaid</text>
      <text x="738" y="205" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.4" style="font-variant-numeric:tabular-nums" fill="{t["text_muted"]}">23°07′N · 113°15′E</text>

      <!-- Subtle Outer Accent Sparkle -->
      <path d="M 636 60 L 637.8 65.2 L 643 67 L 637.8 68.8 L 636 74 L 634.2 68.8 L 629 67 L 634.2 65.2 Z" fill="{t["accent_2"]}" class="star-pulse"/>
    </g>

    <rect x="2" y="2" width="876" height="266" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
    <line x1="20" y1="3" x2="860" y2="3" stroke="url(#topSpec)" stroke-width="1"/>
  </g>
</svg>
'''


def render_alkaid_showcase(mode: str) -> str:
    t = THEMES[mode]

    def metric_tiles(cx: float, y: float, stats: list[tuple[str, str]]) -> str:
        out = []
        tw, gap = 92.5, 7.0
        for idx, (val, lbl) in enumerate(stats):
            tx = round(cx + idx * (tw + gap), 1)
            out.append(
                f'<rect x="{tx}" y="{y}" width="{tw}" height="46" rx="8" fill="{t["tile_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>'
                f'<text x="{tx + tw / 2:.1f}" y="{y + 21}" text-anchor="middle" font-family="{FONT_MONO}" font-size="16" font-weight="700" style="font-variant-numeric:tabular-nums" fill="{t["text"]}">{escape(val)}</text>'
                f'<text x="{tx + tw / 2:.1f}" y="{y + 37}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10" fill="{t["text_muted"]}">{escape(lbl)}</text>'
            )
        return "\n  ".join(out)

    left_tiles = metric_tiles(22, 102, [("41", "Maven Modules"), ("4.7K+", "Source Files"), ("236", "SQL Migrations"), ("0", "Cyclic Deps")])
    right_tiles = metric_tiles(469, 102, [("377", "Desktop Comps"), ("59", "Mobile Comps"), ("99", "App Patterns"), ("60", "Golden Gates")])

    left_pills = pill_row(
        ["JDK 25", "Boot 4.2", "Modulith 2.2", "Flowable 8", "NATS", "PgVector"],
        22,
        218,
        t,
        gap=5.0,
        font_size=9.4,
        pad=13.5,
        max_right=413,
    )
    right_pills = pill_row(
        ["React 19", "Vite", "APCA", "WCAG 2.2", "Chrome 102", "MCP / llms"],
        469,
        218,
        t,
        gap=5.0,
        font_size=9.4,
        pad=13.0,
        max_right=860,
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="268" viewBox="0 0 880 268" role="img" aria-label="Alkaid and Alkaid UI Open-Source Roadmap">
  <defs>
    <linearGradient id="cbg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["card_bg"]}"/>
      <stop offset="100%" stop-color="{t["card_bg_2"]}"/>
    </linearGradient>
    <radialGradient id="glowL" cx="12%" cy="8%" r="55%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="{('0.14' if mode == 'dark' else '0.05')}"/>
      <stop offset="100%" stop-color="{t["card_bg"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowR" cx="12%" cy="8%" r="55%">
      <stop offset="0%" stop-color="{t["accent_2"]}" stop-opacity="{('0.14' if mode == 'dark' else '0.05')}"/>
      <stop offset="100%" stop-color="{t["card_bg"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accentBarL" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["accent"]}"/>
      <stop offset="100%" stop-color="{t["accent_2"]}"/>
    </linearGradient>
    <linearGradient id="accentBarR" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["accent_2"]}"/>
      <stop offset="100%" stop-color="{t["accent_gold"]}"/>
    </linearGradient>
    <marker id="arrA" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="5" markerHeight="5" orient="auto">
      <path d="M 1 1 L 7 4 L 1 7 Z" fill="{t["accent"]}"/>
    </marker>
    <marker id="arrB" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="5" markerHeight="5" orient="auto">
      <path d="M 1 1 L 7 4 L 1 7 Z" fill="{t["accent_2"]}"/>
    </marker>
    <marker id="arrG" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="5" markerHeight="5" orient="auto">
      <path d="M 1 1 L 7 4 L 1 7 Z" fill="{t["accent_gold"]}"/>
    </marker>
    <clipPath id="clipL"><rect x="2" y="26" width="429" height="234" rx="16"/></clipPath>
    <clipPath id="clipR"><rect x="449" y="26" width="429" height="234" rx="16"/></clipPath>
{surface_defs(mode, t)}
  </defs>

  <style>
    @media (prefers-reduced-motion: no-preference) {{
      @keyframes flow {{ from {{ stroke-dashoffset: 24; }} to {{ stroke-dashoffset: 0; }} }}
      .flow-arrow {{ stroke-dasharray: 4 3; animation: flow 2.4s linear infinite; }}
    }}
  </style>

  <!-- Section Eyebrow -->
  <text x="2" y="15" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t["text_muted"]}">FLAGSHIP ARCHITECTURE · PREPARING FOR OPEN SOURCE</text>

  <!-- LEFT CARD: ALKAID -->
  <g filter="url(#cardShadow)">
    <g clip-path="url(#clipL)">
      <rect x="2" y="26" width="429" height="234" fill="url(#cbg)"/>
      <rect x="2" y="26" width="429" height="234" fill="url(#glowL)"/>
      {('<rect x="2" y="26" width="429" height="234" filter="url(#paperGrain)"/>' if mode == 'light' else '')}
    </g>
    <rect x="2" y="26" width="429" height="234" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
    <line x1="18" y1="27" x2="414" y2="27" stroke="url(#topSpec)" stroke-width="1"/>
    <rect x="22" y="26" width="88" height="3" rx="1.5" fill="url(#accentBarL)"/>

    <text x="22" y="60" font-family="{FONT_SANS}" font-size="20" font-weight="800" fill="{t["text"]}">Alkaid</text>
    <text x="93" y="59" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" fill="{t["text_muted"]}">· 摇光底座</text>
    <rect x="292" y="42" width="121" height="22" rx="11" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="1"/>
    <text x="352.5" y="56.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="0.5" fill="{t["badge_text"]}">OPEN-SOURCING SOON</text>

    <text x="22" y="84" font-family="{FONT_SANS}" font-size="12.5" fill="{t["text_sub"]}">Business-agnostic L1 PaaS kernel &amp; AIOS execution control plane</text>

    {left_tiles}

    <!-- Boundary Flow Schematic -->
    <rect x="22" y="162" width="391" height="42" rx="9" fill="{t["well_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>
    <rect x="31" y="171" width="108" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="85" y="186.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t["text"]}">io.alkaid:* L1</text>
    <line x1="142" y1="183" x2="167" y2="183" stroke="{t["accent"]}" stroke-width="1.4" marker-end="url(#arrA)" class="flow-arrow"/>
    <rect x="171" y="171" width="112" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="227" y="186.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t["accent_2"]}">SPI · Outbox</text>
    <line x1="286" y1="183" x2="311" y2="183" stroke="{t["accent_2"]}" stroke-width="1.4" marker-end="url(#arrB)" class="flow-arrow"/>
    <rect x="315" y="171" width="88" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="359" y="186.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t["text_sub"]}">ArchUnit</text>

    {left_pills}
  </g>

  <!-- RIGHT CARD: ALKAID UI -->
  <g filter="url(#cardShadow)">
    <g clip-path="url(#clipR)">
      <rect x="449" y="26" width="429" height="234" fill="url(#cbg)"/>
      <rect x="449" y="26" width="429" height="234" fill="url(#glowR)"/>
      {('<rect x="449" y="26" width="429" height="234" filter="url(#paperGrain)"/>' if mode == 'light' else '')}
    </g>
    <rect x="449" y="26" width="429" height="234" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
    <line x1="466" y1="27" x2="862" y2="27" stroke="url(#topSpec)" stroke-width="1"/>
    <rect x="469" y="26" width="88" height="3" rx="1.5" fill="url(#accentBarR)"/>

    <text x="469" y="60" font-family="{FONT_SANS}" font-size="20" font-weight="800" fill="{t["text"]}">Alkaid UI</text>
    <text x="566" y="59" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" fill="{t["text_muted"]}">· 摇光 UI</text>
    <rect x="739" y="42" width="121" height="22" rx="11" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="1"/>
    <text x="799.5" y="56.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="0.5" fill="{t["badge_text"]}">OPEN-SOURCING SOON</text>

    <text x="469" y="84" font-family="{FONT_SANS}" font-size="12.5" fill="{t["text_sub"]}">Pure white-label design system &amp; 4-axis Brand Adapter architecture</text>

    {right_tiles}

    <!-- 4-Axis Adapter Schematic -->
    <rect x="469" y="162" width="391" height="42" rx="9" fill="{t["well_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>
    <rect x="478" y="171" width="94" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="525" y="186.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.8" font-weight="600" fill="{t["text"]}">Neutral Core</text>
    <line x1="574" y1="183" x2="594" y2="183" stroke="{t["accent_2"]}" stroke-width="1.4" marker-end="url(#arrB)" class="flow-arrow"/>
    <rect x="598" y="171" width="154" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="675" y="186.2" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="600" fill="{t["accent_gold"]}">Shell · Tone · Care · i18n</text>
    <line x1="754" y1="183" x2="773" y2="183" stroke="{t["accent_gold"]}" stroke-width="1.4" marker-end="url(#arrG)" class="flow-arrow"/>
    <rect x="777" y="171" width="74" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="814" y="186.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.8" font-weight="600" fill="{t["text_sub"]}">Registry</text>

    {right_pills}
  </g>
</svg>
'''


def render_craft_bento(mode: str) -> str:
    t = THEMES[mode]

    # Bespoke 14x14 crisp geometric vector icons centered inside 26x26 badges
    icons = [
        # 1. Multi-model lanes converging into gate
        lambda x, y, c: (
            f'<circle cx="{x+7}" cy="{y+8}" r="2" fill="{c}"/>'
            f'<circle cx="{x+7}" cy="{y+18}" r="2" fill="{c}"/>'
            f'<path d="M {x+9} {y+8} L {x+15} {y+13} L {x+9} {y+18}" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<polygon points="{x+18},{y+9.5} {x+21.5},{y+13} {x+18},{y+16.5} {x+14.5},{y+13}" fill="none" stroke="{c}" stroke-width="1.5"/>'
        ),
        # 2. Ink-wash compass / strategic world crest
        lambda x, y, c: (
            f'<circle cx="{x+13}" cy="{y+13}" r="7.2" fill="none" stroke="{c}" stroke-width="1.4"/>'
            f'<polygon points="{x+13},{y+7.2} {x+15.2},{y+13} {x+13},{y+18.8} {x+10.8},{y+13}" fill="{c}" fill-opacity="0.25" stroke="{c}" stroke-width="1.2"/>'
            f'<circle cx="{x+13}" cy="{y+13}" r="1.4" fill="{c}"/>'
        ),
        # 3. Distributed node-graph prism
        lambda x, y, c: (
            f'<polygon points="{x+13},{y+6.5} {x+19},{y+10} {x+19},{y+16.5} {x+13},{y+20} {x+7},{y+16.5} {x+7},{y+10}" fill="none" stroke="{c}" stroke-width="1.4" stroke-linejoin="round"/>'
            f'<line x1="{x+13}" y1="{y+6.5}" x2="{x+13}" y2="{y+13.2}" stroke="{c}" stroke-width="1.2"/>'
            f'<line x1="{x+19}" y1="{y+16.5}" x2="{x+13}" y2="{y+13.2}" stroke="{c}" stroke-width="1.2"/>'
            f'<line x1="{x+7}" y1="{y+16.5}" x2="{x+13}" y2="{y+13.2}" stroke="{c}" stroke-width="1.2"/>'
            f'<circle cx="{x+13}" cy="{y+13.2}" r="1.8" fill="{c}"/>'
        ),
    ]

    cards = [
        (
            "AI-Native Engineering",
            t["accent"],
            t["icon_bg_1"],
            [
                "Heterogeneous multi-model lanes",
                "Zero-context cross-model blind review",
                "Physical quality & browser layout gates",
            ],
            "ArchUnit · japicmp · Layout Probes",
        ),
        (
            "Indie Game & Worlds",
            t["accent_rose"],
            t["icon_bg_2"],
            [
                "Historical strategy single-player",
                "Unity 3D · ink-wash visual direction",
                "Interactive fiction & OOUX discipline",
            ],
            "Target · Steam Next Fest 2027",
        ),
        (
            "Systems & Craft",
            t["accent_gold"],
            t["icon_bg_3"],
            [
                "Distributed backend & edge lease sync",
                "Rust axum · 29-engine modeling graph",
                "macOS HiDPI & open-source automation",
            ],
            "Edge Lease · Graph · Native macOS",
        ),
    ]

    clips = []
    blocks = []
    cw, gap = 281, 16
    for idx, (title, accent_col, icon_bg, lines, foot) in enumerate(cards):
        cx = 2 + idx * (cw + gap)
        clips.append(f'<clipPath id="cc{idx}"><rect x="{cx}" y="26" width="{cw}" height="142" rx="14"/></clipPath>')
        body = "\n    ".join(
            f'<text x="{cx + 18}" y="{86 + i * 20}" font-family="{FONT_SANS}" font-size="12" fill="{t["text_sub"]}">· {escape(ln)}</text>'
            for i, ln in enumerate(lines)
        )
        grain_rect = (
            f'<rect x="{cx}" y="26" width="{cw}" height="142" filter="url(#paperGrain)"/>'
            if mode == "light"
            else ""
        )
        blocks.append(
            f'  <g filter="url(#cardShadow)">\n'
            f'    <g clip-path="url(#cc{idx})">\n'
            f'      <rect x="{cx}" y="26" width="{cw}" height="142" fill="{t["card_bg"]}"/>\n'
            f'      {grain_rect}\n'
            f'    </g>\n'
            f'    <rect x="{cx}" y="26" width="{cw}" height="142" rx="14" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>\n'
            f'    <line x1="{cx + 16}" y1="27" x2="{cx + cw - 16}" y2="27" stroke="url(#topSpec)" stroke-width="1"/>\n'
            f'    <rect x="{cx + 18}" y="40" width="26" height="26" rx="7" fill="{icon_bg}" stroke="{accent_col}" stroke-opacity="0.35" stroke-width="1"/>\n'
            f'    {icons[idx](cx + 18, 40, accent_col)}\n'
            f'    <text x="{cx + 53}" y="58" font-family="{FONT_SANS}" font-size="14.2" font-weight="700" fill="{t["text"]}">{escape(title)}</text>\n'
            f'    {body}\n'
            f'    <line x1="{cx + 18}" y1="139" x2="{cx + cw - 18}" y2="139" stroke="{t["border_soft"]}" stroke-width="1"/>\n'
            f'    <text x="{cx + 18}" y="156" font-family="{FONT_MONO}" font-size="10" fill="{t["text_muted"]}">{escape(foot)}</text>\n'
            f'  </g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="176" viewBox="0 0 880 176" role="img" aria-label="Engineering Craft and Creative Labs">
  <defs>
    {"".join(clips)}
{surface_defs(mode, t)}
  </defs>
  <text x="2" y="15" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t["text_muted"]}">FOCUS AREAS · SYSTEMS, AI GOVERNANCE &amp; INDIE CREATION</text>
{"".join(blocks)}
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        (ASSETS / f"hero-{mode}.svg").write_text(render_hero(mode), encoding="utf-8")
        (ASSETS / f"alkaid-{mode}.svg").write_text(render_alkaid_showcase(mode), encoding="utf-8")
        (ASSETS / f"craft-{mode}.svg").write_text(render_craft_bento(mode), encoding="utf-8")
    print("Rendered v3 static assets (hero, alkaid, craft) for dark and light modes.")


if __name__ == "__main__":
    main()
