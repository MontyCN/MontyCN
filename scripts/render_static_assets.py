#!/usr/bin/env python3
"""Render bespoke dual-mode (dark / light) static SVGs for github.com/MontyCN."""

from __future__ import annotations

import base64
import io
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
AVATAR_SRC = ASSETS / "avatar.png"

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES = {
    "dark": {
        "bg_a": "#0B1020",
        "bg_b": "#131A30",
        "card_bg": "#0F1629",
        "card_bg_2": "#131C34",
        "tile_bg": "#182341",
        "border": "#26355C",
        "border_soft": "#1F2C4E",
        "grid": "#5A70AA",
        "text": "#F4F7FF",
        "text_sub": "#C2CFEB",
        "text_muted": "#94A6CF",
        "accent": "#9A8CFF",
        "accent_2": "#5EB2FF",
        "accent_gold": "#F4BE58",
        "accent_rose": "#E57881",
        "pill_bg": "#1B2647",
        "pill_border": "#334678",
        "pill_text": "#D6E1FC",
        "badge_bg": "#241E4A",
        "badge_border": "#6B5AE8",
        "badge_text": "#D7CEFF",
        "term_bg": "#090E1C",
        "term_border": "#26365D",
        "term_prompt": "#9A8CFF",
        "term_text": "#D4E0FA",
        "term_flag": "#F4BE58",
        "orbit": "#6A7BBF",
        "ring_a": "#9A8CFF",
        "ring_b": "#5EB2FF",
        "ring_c": "#F4BE58",
        "spec_op": "0.18",
    },
    "light": {
        "bg_a": "#FAF8F4",
        "bg_b": "#F2EDE3",
        "card_bg": "#FAF8F4",
        "card_bg_2": "#F4EFE5",
        "tile_bg": "#EFE9DC",
        "border": "#D9CFBD",
        "border_soft": "#E4DCCD",
        "grid": "#8D7F68",
        "text": "#162447",
        "text_sub": "#324163",
        "text_muted": "#54607C",
        "accent": "#244799",
        "accent_2": "#5443B0",
        "accent_gold": "#9C6710",
        "accent_rose": "#B23E31",
        "pill_bg": "#EFEAE0",
        "pill_border": "#D4C8B4",
        "pill_text": "#1E3059",
        "badge_bg": "#F7E6E3",
        "badge_border": "#CF8075",
        "badge_text": "#9C3226",
        "term_bg": "#EFEAE0",
        "term_border": "#D4C8B4",
        "term_prompt": "#B23E31",
        "term_text": "#1A2B54",
        "term_flag": "#244799",
        "orbit": "#7281A8",
        "ring_a": "#244799",
        "ring_b": "#5443B0",
        "ring_c": "#B23E31",
        "spec_op": "0.65",
    },
}


def surface_defs(mode: str, t: dict[str, str]) -> str:
    """Visual-craft surface primitives: 1px top specular highlight + subtle xuan-paper grain in light mode."""
    spec_col = "#FFFFFF"
    grain = (
        '<filter id="paperGrain" x="0%" y="0%" width="100%" height="100%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="3" stitchTiles="stitch" result="n"/>'
        '<feColorMatrix type="saturate" values="0" in="n" result="g"/>'
        '<feComponentTransfer in="g"><feFuncA type="linear" slope="0.028"/></feComponentTransfer>'
        "</filter>"
        if mode == "light"
        else ""
    )
    return f'''    <linearGradient id="topSpec" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{spec_col}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{spec_col}" stop-opacity="{t["spec_op"]}"/>
      <stop offset="78%" stop-color="{spec_col}" stop-opacity="{t["spec_op"]}"/>
      <stop offset="100%" stop-color="{spec_col}" stop-opacity="0"/>
    </linearGradient>
    {grain}'''


def encode_avatar_data_uri(size: int = 260) -> str:
    im = Image.open(AVATAR_SRC).convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=92, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def pill_row(items: list[str], x0: float, y: float, t: dict[str, str], gap: float = 6.0, font_size: float = 10.0) -> str:
    """Render mathematically spaced rounded pills with zero overlap."""
    out = []
    cx = x0
    for label in items:
        est_w = 0.0
        for ch in label:
            est_w += (font_size * 1.05) if ord(ch) > 127 else (font_size * 0.61)
        pw = round(est_w + 15.0, 1)
        out.append(
            f'<rect x="{cx}" y="{y}" width="{pw}" height="22" rx="6" '
            f'fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<text x="{cx + pw / 2:.1f}" y="{y + 14.5}" text-anchor="middle" '
            f'font-family="{FONT_MONO}" font-size="{font_size}" font-weight="500" fill="{t["pill_text"]}">'
            f"{escape(label)}</text>"
        )
        cx = round(cx + pw + gap, 1)
    return "\n    ".join(out)


def render_hero(mode: str, avatar_uri: str) -> str:
    t = THEMES[mode]
    beacon = t["accent"] if mode == "dark" else t["accent_rose"]
    grid_op = "0.08" if mode == "dark" else "0.07"
    glow_op = "0.22" if mode == "dark" else "0.10"

    grid_lines = []
    for gx in range(40, 880, 44):
        grid_lines.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="268" stroke="{t["grid"]}" stroke-opacity="{grid_op}" stroke-width="1"/>')
    for gy in range(36, 268, 44):
        grid_lines.append(f'<line x1="0" y1="{gy}" x2="880" y2="{gy}" stroke="{t["grid"]}" stroke-opacity="{grid_op}" stroke-width="1"/>')

    meta_pills = pill_row(
        ["10-Year GitHub Veteran", "Alkaid / 摇光 Author", "Indie Maker · 2027"],
        36,
        228,
        t,
        gap=8.0,
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="268" viewBox="0 0 880 268" role="img" aria-label="Monty — Systems Architect &amp; AI-Native Builder">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["bg_a"]}"/>
      <stop offset="100%" stop-color="{t["bg_b"]}"/>
    </linearGradient>
    <radialGradient id="aura" cx="84%" cy="50%" r="44%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="{glow_op}"/>
      <stop offset="55%" stop-color="{t["accent_2"]}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{t["bg_b"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ringGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["ring_a"]}"/>
      <stop offset="52%" stop-color="{t["ring_b"]}"/>
      <stop offset="100%" stop-color="{t["ring_c"]}"/>
    </linearGradient>
    <linearGradient id="constellation" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="0.1"/>
      <stop offset="50%" stop-color="{t["accent_2"]}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{t["accent_gold"]}" stop-opacity="0.15"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="1" y="1" width="878" height="266" rx="18"/>
    </clipPath>
    <clipPath id="avatarClip">
      <circle cx="742" cy="134" r="76"/>
    </clipPath>
{surface_defs(mode, t)}
  </defs>

  <style>
    @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes spinRev {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes flow {{ from {{ stroke-dashoffset: 48; }} to {{ stroke-dashoffset: 0; }} }}
    .orbit-outer {{ transform-origin: 742px 134px; animation: spin 46s linear infinite; }}
    .orbit-inner {{ transform-origin: 742px 134px; animation: spinRev 30s linear infinite; }}
    .beacon {{ animation: pulse 2.4s ease-in-out infinite; }}
    .star-a {{ animation: pulse 3.2s ease-in-out infinite; }}
    .star-b {{ animation: pulse 4.1s ease-in-out infinite 1.2s; }}
    .cursor {{ animation: blink 1.1s step-end infinite; }}
    .dash-flow {{ stroke-dasharray: 6 6; animation: flow 3.6s linear infinite; }}
  </style>

  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="880" height="268" fill="url(#bg)"/>
    <rect x="0" y="0" width="880" height="268" fill="url(#aura)"/>
    {('<rect x="0" y="0" width="880" height="268" filter="url(#paperGrain)"/>' if mode == 'light' else '')}
    {"".join(grid_lines)}

    <!-- Subtle Dipper / Alkaid constellation arc -->
    <path d="M 420 26 L 492 42 L 552 34 L 616 56" fill="none" stroke="url(#constellation)" stroke-width="1.2" class="dash-flow"/>
    <circle cx="420" cy="26" r="2.2" fill="{t["accent"]}" opacity="0.7"/>
    <circle cx="492" cy="42" r="2.0" fill="{t["accent_2"]}" opacity="0.7"/>
    <circle cx="552" cy="34" r="2.4" fill="{t["accent_gold"]}" opacity="0.8"/>
    <circle cx="616" cy="56" r="2.8" fill="{t["accent"]}" class="star-a"/>

    <!-- Eyebrow -->
    <circle cx="42" cy="38" r="4" fill="{beacon}" class="beacon"/>
    <circle cx="42" cy="38" r="7.5" fill="{beacon}" opacity="0.18"/>
    <text x="56" y="42" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="1.5" fill="{t["text_muted"]}">MONTYCN · EST. 2016 · GUANGZHOU, CN</text>

    <!-- Primary Title -->
    <text x="36" y="96" font-family="{FONT_SANS}" font-size="40" font-weight="800" letter-spacing="-0.8" fill="{t["text"]}">Monty</text>
    <text x="172" y="93" font-family="{FONT_MONO}" font-size="15" font-weight="500" fill="{t["accent"]}">// Systems Architect &amp; AI-Native Builder</text>

    <!-- Bio Manifesto -->
    <text x="36" y="130" font-family="{FONT_SANS}" font-size="13.8" font-weight="500" fill="{t["text_sub"]}">Architecting <tspan font-weight="700" fill="{t["text"]}">Alkaid</tspan> (41 modules) &amp; <tspan font-weight="700" fill="{t["text"]}">Alkaid UI</tspan> (377+ components) — open-sourcing soon.</text>
    <text x="36" y="153" font-family="{FONT_SANS}" font-size="13.3" fill="{t["text_sub"]}">Multi-agent engineering governance by day · Unity indie strategy &amp; Rust modeling by night.</text>

    <!-- Terminal Command Strip -->
    <rect x="36" y="175" width="562" height="36" rx="9" fill="{t["term_bg"]}" stroke="{t["term_border"]}" stroke-width="1"/>
    <text x="50" y="197.5" font-family="{FONT_MONO}" font-size="11.5" fill="{t["term_text"]}">
      <tspan fill="{t["term_prompt"]}" font-weight="700">$</tspan> alkaid verify <tspan fill="{t["term_flag"]}">--boundary=strict</tspan> <tspan fill="{t["term_flag"]}">--review=cross-model</tspan> <tspan fill="{t["term_flag"]}">--green=false</tspan>
    </text>
    <rect x="577" y="187" width="7" height="13" rx="1.5" fill="{t["accent"]}" class="cursor"/>

    <!-- Footer Meta Pills -->
    {meta_pills}

    <!-- Right Constellation Medallion + Neon Hakimi Avatar -->
    <g class="orbit-outer">
      <circle cx="742" cy="134" r="97" fill="none" stroke="{t["orbit"]}" stroke-opacity="0.38" stroke-width="1.2" stroke-dasharray="5 7"/>
      <circle cx="742" cy="37" r="3.2" fill="{t["accent_gold"]}"/>
      <circle cx="826" cy="182" r="2.6" fill="{t["accent_2"]}"/>
      <circle cx="658" cy="182" r="2.4" fill="{t["accent"]}"/>
    </g>
    <g class="orbit-inner">
      <circle cx="742" cy="134" r="85" fill="none" stroke="url(#ringGrad)" stroke-opacity="0.45" stroke-width="1" stroke-dasharray="18 10"/>
    </g>

    <circle cx="742" cy="134" r="79" fill="none" stroke="url(#ringGrad)" stroke-width="2.6"/>
    <image href="{avatar_uri}" x="666" y="58" width="152" height="152" clip-path="url(#avatarClip)" preserveAspectRatio="xMidYMid slice"/>

    <!-- Four-point star sparkles -->
    <path d="M 824 52 L 826.5 59.5 L 834 62 L 826.5 64.5 L 824 72 L 821.5 64.5 L 814 62 L 821.5 59.5 Z" fill="{t["accent_gold"]}" class="star-a"/>
    <path d="M 656 198 L 657.8 203.2 L 663 205 L 657.8 206.8 L 656 212 L 654.2 206.8 L 649 205 L 654.2 203.2 Z" fill="{t["accent_2"]}" class="star-b"/>
  </g>

  <rect x="1" y="1" width="878" height="266" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
  <line x1="20" y1="2" x2="860" y2="2" stroke="url(#topSpec)" stroke-width="1"/>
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

    left_tiles = metric_tiles(21, 102, [("41", "Maven Modules"), ("4.7K+", "Source Files"), ("236", "SQL Migrations"), ("0", "Cyclic Deps")])
    right_tiles = metric_tiles(468, 102, [("377", "Desktop Comps"), ("59", "Mobile Comps"), ("99", "App Patterns"), ("60", "Golden Gates")])

    left_pills = pill_row(["JDK 25", "Boot 4.2", "Modulith 2.2", "Flowable 8", "NATS", "PgVector"], 21, 218, t, gap=5.5, font_size=9.8)
    right_pills = pill_row(["React 19", "Vite", "WCAG 2.2 AA", "Chrome 102", "MCP / llms.txt"], 468, 218, t, gap=5.5, font_size=9.8)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="262" viewBox="0 0 880 262" role="img" aria-label="Alkaid and Alkaid UI Open-Source Roadmap">
  <defs>
    <linearGradient id="cbg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["card_bg"]}"/>
      <stop offset="100%" stop-color="{t["card_bg_2"]}"/>
    </linearGradient>
    <linearGradient id="accentBarL" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["accent"]}"/>
      <stop offset="100%" stop-color="{t["accent_2"]}"/>
    </linearGradient>
    <linearGradient id="accentBarR" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["accent_2"]}"/>
      <stop offset="100%" stop-color="{t["accent_gold"]}"/>
    </linearGradient>
{surface_defs(mode, t)}
  </defs>

  <style>
    @keyframes flow {{ from {{ stroke-dashoffset: 24; }} to {{ stroke-dashoffset: 0; }} }}
    .flow-arrow {{ stroke-dasharray: 4 4; animation: flow 2.4s linear infinite; }}
  </style>

  <!-- Section Eyebrow -->
  <text x="2" y="15" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t["text_muted"]}">FLAGSHIP ARCHITECTURE · PREPARING FOR OPEN SOURCE</text>

  <!-- LEFT CARD: ALKAID -->
  <rect x="1" y="26" width="431" height="234" rx="16" fill="url(#cbg)" stroke="{t["border"]}" stroke-width="1.2"/>
  <line x1="18" y1="27" x2="414" y2="27" stroke="url(#topSpec)" stroke-width="1"/>
  <rect x="21" y="26" width="88" height="3" rx="1.5" fill="url(#accentBarL)"/>

  <text x="21" y="60" font-family="{FONT_SANS}" font-size="20" font-weight="800" fill="{t["text"]}">Alkaid</text>
  <text x="92" y="59" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" fill="{t["text_muted"]}">· 摇光底座</text>
  <rect x="291" y="42" width="121" height="22" rx="11" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="1"/>
  <text x="351.5" y="56.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="0.5" fill="{t["badge_text"]}">OPEN-SOURCING SOON</text>

  <text x="21" y="84" font-family="{FONT_SANS}" font-size="12.5" fill="{t["text_sub"]}">Business-agnostic L1 PaaS kernel &amp; AIOS execution control plane</text>

  {left_tiles}

  <!-- Boundary Flow Schematic -->
  <rect x="21" y="162" width="391" height="42" rx="9" fill="{t["term_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>
  <rect x="31" y="171" width="108" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="85" y="186.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t["text"]}">io.alkaid:* L1</text>
  <line x1="143" y1="183" x2="167" y2="183" stroke="{t["accent"]}" stroke-width="1.5" class="flow-arrow"/>
  <rect x="171" y="171" width="112" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="227" y="186.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t["accent_2"]}">SPI · Outbox</text>
  <line x1="287" y1="183" x2="311" y2="183" stroke="{t["accent_2"]}" stroke-width="1.5" class="flow-arrow"/>
  <rect x="315" y="171" width="87" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="358.5" y="186.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t["text_sub"]}">ArchUnit</text>

  {left_pills}

  <!-- RIGHT CARD: ALKAID UI -->
  <rect x="448" y="26" width="431" height="234" rx="16" fill="url(#cbg)" stroke="{t["border"]}" stroke-width="1.2"/>
  <line x1="466" y1="27" x2="862" y2="27" stroke="url(#topSpec)" stroke-width="1"/>
  <rect x="468" y="26" width="88" height="3" rx="1.5" fill="url(#accentBarR)"/>

  <text x="468" y="60" font-family="{FONT_SANS}" font-size="20" font-weight="800" fill="{t["text"]}">Alkaid UI</text>
  <text x="565" y="59" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" fill="{t["text_muted"]}">· 摇光 UI</text>
  <rect x="738" y="42" width="121" height="22" rx="11" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="1"/>
  <text x="798.5" y="56.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="0.5" fill="{t["badge_text"]}">OPEN-SOURCING SOON</text>

  <text x="468" y="84" font-family="{FONT_SANS}" font-size="12.5" fill="{t["text_sub"]}">Pure white-label design system &amp; 4-axis Brand Adapter architecture</text>

  {right_tiles}

  <!-- 4-Axis Adapter Schematic -->
  <rect x="468" y="162" width="391" height="42" rx="9" fill="{t["term_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>
  <rect x="477" y="171" width="96" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="525" y="186.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.8" font-weight="600" fill="{t["text"]}">Neutral Core</text>
  <line x1="576" y1="183" x2="594" y2="183" stroke="{t["accent_2"]}" stroke-width="1.5" class="flow-arrow"/>
  <rect x="597" y="171" width="154" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="674" y="186.2" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="600" fill="{t["accent_gold"]}">Shell · Tone · Care · i18n</text>
  <line x1="754" y1="183" x2="772" y2="183" stroke="{t["accent_gold"]}" stroke-width="1.5" class="flow-arrow"/>
  <rect x="775" y="171" width="75" height="24" rx="5" fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="812.5" y="186.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.8" font-weight="600" fill="{t["text_sub"]}">Registry</text>

  {right_pills}
</svg>
'''


def render_craft_bento(mode: str) -> str:
    t = THEMES[mode]
    cards = [
        (
            "AI-Native Engineering",
            t["accent"],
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
            [
                "Distributed backend & edge lease sync",
                "Rust axum · 29-engine modeling graph",
                "macOS HiDPI & open-source automation",
            ],
            "Edge Lease · Graph · Native macOS",
        ),
    ]

    blocks = []
    cw, gap = 282, 16
    for idx, (title, dot_col, lines, foot) in enumerate(cards):
        cx = 1 + idx * (cw + gap)
        body = "\n  ".join(
            f'<text x="{cx + 18}" y="{80 + i * 20}" font-family="{FONT_SANS}" font-size="12" fill="{t["text_sub"]}">· {escape(ln)}</text>'
            for i, ln in enumerate(lines)
        )
        blocks.append(
            f'<rect x="{cx}" y="26" width="{cw}" height="134" rx="14" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
            f'<line x1="{cx + 16}" y1="27" x2="{cx + cw - 16}" y2="27" stroke="url(#topSpec)" stroke-width="1"/>'
            f'<circle cx="{cx + 22}" cy="49" r="4" fill="{dot_col}"/>'
            f'<text x="{cx + 34}" y="53" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="{t["text"]}">{escape(title)}</text>'
            f"{body}"
            f'<line x1="{cx + 18}" y1="131" x2="{cx + cw - 18}" y2="131" stroke="{t["border_soft"]}" stroke-width="1"/>'
            f'<text x="{cx + 18}" y="148" font-family="{FONT_MONO}" font-size="10" fill="{t["text_muted"]}">{escape(foot)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="162" viewBox="0 0 880 162" role="img" aria-label="Engineering Craft and Creative Labs">
  <defs>
{surface_defs(mode, t)}
  </defs>
  <text x="2" y="15" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t["text_muted"]}">FOCUS AREAS · SYSTEMS, AI GOVERNANCE &amp; INDIE CREATION</text>
  {"".join(blocks)}
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    avatar_uri = encode_avatar_data_uri(260)
    for mode in ("dark", "light"):
        (ASSETS / f"hero-{mode}.svg").write_text(render_hero(mode, avatar_uri), encoding="utf-8")
        (ASSETS / f"alkaid-{mode}.svg").write_text(render_alkaid_showcase(mode), encoding="utf-8")
        (ASSETS / f"craft-{mode}.svg").write_text(render_craft_bento(mode), encoding="utf-8")
    print("Rendered static assets (hero, alkaid, craft) for dark and light modes.")


if __name__ == "__main__":
    main()
