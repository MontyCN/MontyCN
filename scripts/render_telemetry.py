#!/usr/bin/env python3
"""Zero-dependency live GitHub telemetry SVG renderer for github.com/MontyCN."""

from __future__ import annotations

import json
import os
import urllib.error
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
        "card_bg": "#0F1629",
        "tile_bg": "#182341",
        "row_bg": "#131C35",
        "border": "#26355C",
        "border_soft": "#1F2C4E",
        "text": "#F4F7FF",
        "text_sub": "#C2CFEB",
        "text_muted": "#94A6CF",
        "accent": "#9A8CFF",
        "badge_bg": "#241E4A",
        "badge_border": "#6B5AE8",
        "badge_text": "#D7CEFF",
        "spec_op": "0.18",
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
        "tile_bg": "#EFE9DC",
        "row_bg": "#F4EFE4",
        "border": "#D9CFBD",
        "border_soft": "#E4DCCD",
        "text": "#162447",
        "text_sub": "#324163",
        "text_muted": "#54607C",
        "accent": "#244799",
        "badge_bg": "#F7E6E3",
        "badge_border": "#CF8075",
        "badge_text": "#9C3226",
        "spec_op": "0.65",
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
        res = gh_get(f"search/issues?q={q}&sort=updated&order=desc&per_page=5")
        merged_total = int(res.get("total_count", 0))
        for item in res.get("items", [])[:3]:
            repo = "/".join(item["repository_url"].split("/")[-2:])
            recent_prs.append(
                {
                    "repo": repo,
                    "number": item["number"],
                    "title": item["title"],
                }
            )
    except Exception:
        pass

    return {
        "tenure": f"{tenure_years} yrs · {since_year}",
        "merged_total": merged_total,
        "recent_prs": recent_prs,
        "synced": now.strftime("%Y-%m-%d %H:%M UTC"),
    }


def render_telemetry(mode: str, m: dict) -> str:
    t = THEMES[mode]
    kpis = [
        ("GITHUB TENURE", m["tenure"]),
        ("MERGED OSS PRs", f"{m['merged_total']} public merged"),
        ("2026 COMMITS", "18K+ multi-repo"),
        ("OPEN-SOURCE QUEUE", "Alkaid · Alkaid UI"),
    ]
    kpi_svg = []
    kw, kgap = 202.0, 10.0
    for i, (label, val) in enumerate(kpis):
        kx = round(20.0 + i * (kw + kgap), 1)
        kpi_svg.append(
            f'<rect x="{kx}" y="42" width="{kw}" height="48" rx="9" fill="{t["tile_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>'
            f'<text x="{kx + 14}" y="59" font-family="{FONT_MONO}" font-size="9.2" font-weight="600" letter-spacing="0.9" fill="{t["text_muted"]}">{escape(label)}</text>'
            f'<text x="{kx + 14}" y="79" font-family="{FONT_SANS}" font-size="14" font-weight="700" style="font-variant-numeric:tabular-nums" fill="{t["text"]}">{escape(val)}</text>'
        )

    # Segmented spectrum bar (total width = 838 from x=20 to x=858)
    bar_x = 20.0
    bar_w = 838.0
    bar_segs = []
    legend_svg = []
    lx = 20.0
    for idx, (lang, pct, col) in enumerate(t["stack"]):
        sw = round(bar_w * pct / 100.0, 2)
        bar_segs.append(f'<rect x="{bar_x:.2f}" y="102" width="{sw:.2f}" height="8" fill="{col}"/>')
        bar_x += sw
        legend_svg.append(
            f'<circle cx="{lx + 4:.1f}" cy="124" r="3.5" fill="{col}"/>'
            f'<text x="{lx + 13:.1f}" y="127.5" font-family="{FONT_MONO}" font-size="10.5" fill="{t["text_sub"]}">{escape(lang)} <tspan fill="{t["text_muted"]}">{pct}%</tspan></text>'
        )
        lx += 168.0 if idx < 4 else 140.0

    pr_rows = []
    prs = m["recent_prs"] or [
        {"repo": "X-Zero-L/AzurPromiliaCopilot", "number": 83, "title": "fix(data_update): read 秘虹晶 from 商城"},
    ]
    for idx, pr in enumerate(prs[:3]):
        ry = 144 + idx * 27
        repo_tag = f"{pr['repo']}#{pr['number']}"
        short_title = truncate_display(pr["title"], 78.0)
        pr_rows.append(
            f'<rect x="20" y="{ry}" width="838" height="23" rx="6" fill="{t["row_bg"]}" stroke="{t["border_soft"]}" stroke-width="0.9"/>'
            f'<rect x="28" y="{ry + 4}" width="50" height="15" rx="4" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="0.8"/>'
            f'<text x="53" y="{ry + 14.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["badge_text"]}">MERGED</text>'
            f'<text x="88" y="{ry + 15}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{t["accent"]}">{escape(repo_tag)}</text>'
            f'<text x="315" y="{ry + 15}" font-family="{FONT_SANS}" font-size="11.2" fill="{t["text_sub"]}">{escape(short_title)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="248" viewBox="0 0 880 248" role="img" aria-label="Live Engineering Telemetry">
  <defs>
    <clipPath id="barClip">
      <rect x="20" y="102" width="838" height="8" rx="4"/>
    </clipPath>
    <linearGradient id="topSpec" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="22%" stop-color="#FFFFFF" stop-opacity="{t["spec_op"]}"/>
      <stop offset="78%" stop-color="#FFFFFF" stop-opacity="{t["spec_op"]}"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <text x="2" y="15" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t["text_muted"]}">LIVE TELEMETRY · AUTO-SYNCED VIA GITHUB ACTIONS</text>
  <text x="878" y="15" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" style="font-variant-numeric:tabular-nums" fill="{t["text_muted"]}">{escape(m["synced"])}</text>

  <rect x="1" y="26" width="878" height="220" rx="16" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <line x1="18" y1="27" x2="862" y2="27" stroke="url(#topSpec)" stroke-width="1"/>

  {"".join(kpi_svg)}

  <g clip-path="url(#barClip)">
    {"".join(bar_segs)}
  </g>
  {"".join(legend_svg)}

  {"".join(pr_rows)}
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    metrics = fetch_metrics()
    for mode in ("dark", "light"):
        (ASSETS / f"telemetry-{mode}.svg").write_text(render_telemetry(mode, metrics), encoding="utf-8")
    print(f"Rendered telemetry SVGs: merged={metrics['merged_total']}, prs={len(metrics['recent_prs'])}")


if __name__ == "__main__":
    main()
