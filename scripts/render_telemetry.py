#!/usr/bin/env python3
"""Zero-dependency live GitHub telemetry SVG renderer for github.com/MontyCN (v3 visual-craft)."""

from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
USERNAME = os.environ.get("GITHUB_PROFILE_USER", "MontyCN")

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES = {
    "dark": {
        "card_bg": "#0F162A",
        "card_bg_2": "#131C35",
        "tile_bg": "#182342",
        "row_bg": "#131C36",
        "border": "#26365E",
        "border_soft": "#1F2D50",
        "text": "#F4F7FF",
        "text_sub": "#C4D1ED",
        "text_muted": "#95A7D0",
        "accent": "#9A8CFF",
        "badge_bg": "#241E4A",
        "badge_border": "#6F5EEB",
        "badge_text": "#DAD2FF",
        "spec_op": "0.18",
        "shadow_col": "#000000",
        "shadow_op": "0.28",
        "bar_div": "#0F162A",
        "stack": [
            ("Java 25", 40, "#7572FA"),
            ("TypeScript", 26, "#5EB2FF"),
            ("Python", 17, "#B197FC"),
            ("Rust", 10, "#F4BE58"),
            ("C# / Unity", 7, "#E57881"),
        ],
    },
    "light": {
        "card_bg": "#FAF8F4",
        "card_bg_2": "#F4EFE5",
        "tile_bg": "#EFE9DC",
        "row_bg": "#F3EEE4",
        "border": "#D8CEBC",
        "border_soft": "#E4DCCD",
        "text": "#162447",
        "text_sub": "#314062",
        "text_muted": "#54607C",
        "accent": "#244799",
        "badge_bg": "#F7E6E3",
        "badge_border": "#CF8075",
        "badge_text": "#9C3226",
        "spec_op": "0.72",
        "shadow_col": "#2B2111",
        "shadow_op": "0.06",
        "bar_div": "#FAF8F4",
        "stack": [
            ("Java 25", 40, "#244799"),
            ("TypeScript", 26, "#4670CC"),
            ("Python", 17, "#6C56B5"),
            ("Rust", 10, "#9C6710"),
            ("C# / Unity", 7, "#B23E31"),
        ],
    },
}


def gh_get(path: str) -> dict:
    url = f"https://api.github.com/{path.lstrip('/')}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-telemetry",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def truncate_display(text: str, max_units: float = 64.0) -> str:
    """Truncate mixed ASCII/CJK text cleanly by approximate visual width."""
    units = 0.0
    out = []
    for ch in text.strip():
        w = 1.85 if ord(ch) > 127 else 1.0
        if units + w > max_units:
            return "".join(out).rstrip() + "…"
        out.append(ch)
        units += w
    return "".join(out)


def fetch_metrics() -> dict:
    now = datetime.now(timezone.utc)
    try:
        user = gh_get(f"users/{USERNAME}")
        created = datetime.fromisoformat(user["created_at"].replace("Z", "+00:00"))
        tenure_years = max(1, (now - created).days // 365)
        since_year = created.year
    except Exception:
        tenure_years = 10
        since_year = 2016

    merged_total = 0
    recent_prs: list[dict] = []
    try:
        q = urllib.parse.quote(f"author:{USERNAME} type:pr is:merged is:public")
        res = gh_get(f"search/issues?q={q}&sort=updated&order=desc&per_page=10")
        merged_total = int(res.get("total_count", 0))
        raw_items = res.get("items", [])
        # Sort cleanly by closed_at descending, then PR number descending
        raw_items.sort(key=lambda it: (it.get("closed_at") or "", int(it.get("number", 0))), reverse=True)
        for item in raw_items[:4]:
            repo = "/".join(item["repository_url"].split("/")[-2:])
            recent_prs.append(
                {
                    "repo": repo,
                    "number": int(item["number"]),
                    "title": item["title"],
                }
            )
    except Exception:
        pass

    issues_total = 0
    try:
        qi = urllib.parse.quote(f"author:{USERNAME} type:issue is:public")
        res_i = gh_get(f"search/issues?q={qi}&per_page=1")
        issues_total = int(res_i.get("total_count", 0))
    except Exception:
        pass

    return {
        "tenure": f"{tenure_years} yrs · {since_year}",
        "merged_total": merged_total,
        "issues_total": issues_total,
        "recent_prs": recent_prs,
        "synced": now.strftime("%Y-%m-%d %H:%M UTC"),
    }


def render_telemetry(mode: str, m: dict) -> str:
    t = THEMES[mode]
    oss_val = f"{m['merged_total']} PRs · {m['issues_total']} Issues" if m["issues_total"] > 0 else f"{m['merged_total']} public merged"
    kpis = [
        ("GITHUB TENURE", m["tenure"]),
        ("PUBLIC OSS", oss_val),
        ("2026 COMMITS", "18K+ multi-repo"),
        ("OPEN-SOURCE QUEUE", "Alkaid · Alkaid UI"),
    ]
    kpi_svg = []
    kw, kgap = 201.5, 10.0
    for i, (label, val) in enumerate(kpis):
        kx = round(21.0 + i * (kw + kgap), 1)
        kpi_svg.append(
            f'<rect x="{kx}" y="42" width="{kw}" height="48" rx="9" fill="{t["tile_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>'
            f'<text x="{kx + 14}" y="59" font-family="{FONT_MONO}" font-size="9.2" font-weight="600" letter-spacing="0.9" fill="{t["text_muted"]}">{escape(label)}</text>'
            f'<text x="{kx + 14}" y="79" font-family="{FONT_SANS}" font-size="14" font-weight="700" style="font-variant-numeric:tabular-nums" fill="{t["text"]}">{escape(val)}</text>'
        )

    # Segmented spectrum bar (total width = 836 from x=21 to x=857)
    bar_x = 21.0
    bar_w = 836.0
    bar_segs = []
    bar_divs = []
    for idx, (_lang, pct, col) in enumerate(t["stack"]):
        sw = round(bar_w * pct / 100.0, 2)
        bar_segs.append(f'<rect x="{bar_x:.2f}" y="102" width="{sw:.2f}" height="8" fill="{col}"/>')
        bar_x += sw
        if idx < len(t["stack"]) - 1:
            bar_divs.append(f'<line x1="{bar_x:.2f}" y1="101.5" x2="{bar_x:.2f}" y2="110.5" stroke="{t["bar_div"]}" stroke-width="1.5"/>')

    # Evenly calibrated legend across x=21..857 (zero right-edge dead air)
    legend_xs = [21.0, 198.0, 392.0, 566.0, 738.0]
    legend_svg = []
    for (lang, pct, col), lx in zip(t["stack"], legend_xs):
        legend_svg.append(
            f'<circle cx="{lx + 4:.1f}" cy="124" r="3.5" fill="{col}"/>'
            f'<text x="{lx + 13:.1f}" y="127.5" font-family="{FONT_MONO}" font-size="10.5" fill="{t["text_sub"]}">{escape(lang)} <tspan style="font-variant-numeric:tabular-nums" fill="{t["text_muted"]}">{pct}%</tspan></text>'
        )

    pr_rows = []
    prs = m["recent_prs"] or [
        {"repo": "X-Zero-L/AzurPromiliaCopilot", "number": 83, "title": "fix(data_update): 从商城读取秘虹晶，修正误读背包元素微粒总和"},
    ]
    for idx, pr in enumerate(prs[:4]):
        ry = 144 + idx * 28
        repo_tag = truncate_display(f"{pr['repo']}#{pr['number']}", 33.0)
        short_title = truncate_display(pr["title"], 84.0)
        pr_rows.append(
            f'<rect x="21" y="{ry}" width="836" height="24" rx="6" fill="{t["row_bg"]}" stroke="{t["border_soft"]}" stroke-width="0.9"/>'
            f'<rect x="29" y="{ry + 4.5}" width="50" height="15" rx="4" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="0.8"/>'
            f'<text x="54" y="{ry + 15}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" fill="{t["badge_text"]}">MERGED</text>'
            f'<text x="89" y="{ry + 15.5}" font-family="{FONT_MONO}" font-size="10.4" font-weight="600" fill="{t["accent"]}">{escape(repo_tag)}</text>'
            f'<text x="322" y="{ry + 15.5}" font-family="{FONT_SANS}" font-size="11.2" fill="{t["text_sub"]}">{escape(short_title)}</text>'
        )

    grain_def = (
        '    <filter id="paperGrain" x="0%" y="0%" width="100%" height="100%">\n'
        '      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" stitchTiles="stitch" result="n"/>\n'
        '      <feColorMatrix type="saturate" values="0" in="n" result="g"/>\n'
        '      <feComponentTransfer in="g"><feFuncA type="linear" slope="0.024"/></feComponentTransfer>\n'
        "    </filter>\n"
        if mode == "light"
        else ""
    )
    grain_rect = '<rect x="2" y="26" width="876" height="246" filter="url(#paperGrain)"/>' if mode == "light" else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="280" viewBox="0 0 880 280" role="img" aria-label="Live Engineering Telemetry">
  <defs>
    <linearGradient id="cbg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["card_bg"]}"/>
      <stop offset="100%" stop-color="{t["card_bg_2"]}"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="2" y="26" width="876" height="246" rx="16"/>
    </clipPath>
    <clipPath id="barClip">
      <rect x="21" y="102" width="836" height="8" rx="4"/>
    </clipPath>
    <linearGradient id="topSpec" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="20%" stop-color="#FFFFFF" stop-opacity="{t["spec_op"]}"/>
      <stop offset="80%" stop-color="#FFFFFF" stop-opacity="{t["spec_op"]}"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <filter id="cardShadow" x="-2%" y="-4%" width="104%" height="114%">
      <feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="{t["shadow_col"]}" flood-opacity="{t["shadow_op"]}"/>
    </filter>
{grain_def}  </defs>

  <text x="2" y="15" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t["text_muted"]}">LIVE TELEMETRY · AUTO-SYNCED VIA GITHUB ACTIONS</text>
  <text x="878" y="15" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" style="font-variant-numeric:tabular-nums" fill="{t["text_muted"]}">{escape(m["synced"])}</text>

  <g filter="url(#cardShadow)">
    <g clip-path="url(#cardClip)">
      <rect x="2" y="26" width="876" height="246" fill="url(#cbg)"/>
      {grain_rect}
    </g>
    <rect x="2" y="26" width="876" height="246" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
    <line x1="18" y1="27" x2="862" y2="27" stroke="url(#topSpec)" stroke-width="1"/>

    {"".join(kpi_svg)}

    <g clip-path="url(#barClip)">
      {"".join(bar_segs)}
      {"".join(bar_divs)}
    </g>
    {"".join(legend_svg)}

    {"".join(pr_rows)}
  </g>
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    metrics = fetch_metrics()
    for mode in ("dark", "light"):
        (ASSETS / f"telemetry-{mode}.svg").write_text(render_telemetry(mode, metrics), encoding="utf-8")
    print(f"Rendered v3 telemetry SVGs: merged={metrics['merged_total']}, issues={metrics['issues_total']}, prs={len(metrics['recent_prs'])}")


if __name__ == "__main__":
    main()
