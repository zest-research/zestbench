#!/usr/bin/env python3
"""
Generate the ZestBench headline static bar chart using the Zest "Yuzu Grove" brand aesthetic
(warm alabaster linen `#FAF7F0`, Charter serif title + official Zest Citrus Peel "Z" emblem,
warm stone / botanical citrus-leaf emerald / rich clementine zest bars) directly from
`analysis/scorecards/full_leaderboard.json` and `assets/zest_logo.png`.

Outputs:
  - assets/zestbench_headline_chart.svg
  - assets/zestbench_headline_chart.png
"""

from __future__ import annotations

import base64
import html
import io
import json
from pathlib import Path
import shutil
import subprocess

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
LB_JSON = REPO_ROOT / "analysis" / "scorecards" / "full_leaderboard.json"
ASSETS_DIR = REPO_ROOT / "assets"
LOGO_PNG = ASSETS_DIR / "zest_logo_transparent.png"
OUT_SVG = ASSETS_DIR / "zestbench_headline_chart.svg"
OUT_PNG = ASSETS_DIR / "zestbench_headline_chart.png"

SHORT_LABELS = {
    "Claude Opus 5.5": ("Claude", "Opus 5.5"),
    "Gemini Helium": ("Gemini", "Helium"),
    "Gemini 4 Hydrogen": ("Gemini 4", "Hydrogen"),
    "GPT-6.3-Astra": ("GPT-6.3", "Astra"),
    "GPT-6-Sol": ("GPT-6", "Sol"),
    "GPT-6.2-Sol": ("GPT-6.2", "Sol"),
    "Gemini 4 Neon": ("Gemini 4", "Neon"),
    "GPT-6.2-Astra": ("GPT-6.2", "Astra"),
    "Claude Sonnet 5.5": ("Claude", "Sonnet 5.5"),
    "Gemini 4 Carbon": ("Gemini 4", "Carbon"),
}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def encode_logo_data_uri(logo_path: Path, px: int = 128) -> str:
    """Downsample transparent RGBA `assets/zest_logo_transparent.png` cleanly to 4x Retina icon size."""
    im = Image.open(logo_path).convert("RGBA").resize((px, px), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def top_rounded_bar_path(x: float, y: float, w: float, h: float, r: float) -> str:
    """SVG path for a vertical bar with rounded top corners and flat 90-degree bottom corners flush on Y1."""
    rr = max(0.0, min(r, h, w / 2.0))
    y_bot = y + h
    if rr <= 0.1:
        return f"M {x:.2f},{y_bot:.2f} V {y:.2f} H {x + w:.2f} V {y_bot:.2f} Z"
    return (
        f"M {x:.2f},{y_bot:.2f} "
        f"V {y + rr:.2f} "
        f"Q {x:.2f},{y:.2f} {x + rr:.2f},{y:.2f} "
        f"H {x + w - rr:.2f} "
        f"Q {x + w:.2f},{y:.2f} {x + w:.2f},{y + rr:.2f} "
        f"V {y_bot:.2f} Z"
    )


def build_svg(lb: dict, logo_uri: str) -> str:
    W, H = 1080, 492
    models = lb["models"]

    # Yuzu Grove Brand Tokens
    CANVAS_BG = "#FAF7F0"
    CANVAS_BORDER = "#E4DDD0"
    INK_PRIMARY = "#1C1917"
    INK_AXIS = "#44403C"
    INK_MUTED = "#78716C"
    SPINE_COLOR = "#57534E"
    GRID_COLOR = "#DDD6C8"

    TITLE_FONT = "'Charter', 'Georgia', serif"
    BODY_FONT = "'Avenir Next', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"

    X0, X1 = 82.0, 1042.0
    Y0, Y1 = 84.0, 412.0
    PW = X1 - X0
    PH = Y1 - Y0

    def y_pct(p: float) -> float:
        return Y1 - (p / 100.0) * PH

    logo_s = 32.0
    logo_x = X0 - 2.0
    logo_y = 17.5

    out: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '  <defs>',
        '    <linearGradient id="gPrompt" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#D6CFC2"/>',
        '      <stop offset="100%" stop-color="#CBC3B5"/>',
        '    </linearGradient>',
        '    <linearGradient id="gPython" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#2A7B6F"/>',
        '      <stop offset="100%" stop-color="#1E5E54"/>',
        '    </linearGradient>',
        '    <linearGradient id="gData" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#F46A25"/>',
        '      <stop offset="100%" stop-color="#E04D0B"/>',
        '    </linearGradient>',
        '  </defs>',
        '',
        f'  <rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="12" fill="{CANVAS_BG}" stroke="{CANVAS_BORDER}" stroke-width="1.2"/>',
        '',
        '  <!-- Official Transparent Zest Citrus Peel "Z" Logo + Wordmark -->',
        f'  <image x="{logo_x:.1f}" y="{logo_y:.1f}" width="{logo_s:.1f}" height="{logo_s:.1f}" preserveAspectRatio="xMidYMid meet" href="{logo_uri}" xlink:href="{logo_uri}"/>',
        f'  <text x="{logo_x + logo_s + 7:.1f}" y="41" font-family="{TITLE_FONT}" font-size="19.5" font-weight="700" fill="{INK_PRIMARY}">ZestBench</text>',
        '',
        '  <!-- Minimal 3-item legend -->',
        '  <rect x="640.0" y="27.5" width="13" height="13" rx="3" fill="url(#gPrompt)"/>',
        f'  <text x="659.0" y="38.5" font-family="{BODY_FONT}" font-size="12.2" font-weight="500" fill="{INK_AXIS}">Prompt Only</text>',
        '  <rect x="760.0" y="27.5" width="13" height="13" rx="3" fill="url(#gPython)"/>',
        f'  <text x="779.0" y="38.5" font-family="{BODY_FONT}" font-size="12.2" font-weight="500" fill="{INK_AXIS}">Python Only</text>',
        '  <rect x="880.0" y="27.5" width="13" height="13" rx="3" fill="url(#gData)"/>',
        f'  <text x="899.0" y="38.5" font-family="{BODY_FONT}" font-size="12.2" font-weight="700" fill="{INK_PRIMARY}">Python + Lab Data</text>',
        '',
        '  <!-- Y-axis grid and ticks -->',
    ]

    for tick in (0, 20, 40, 60, 80, 100):
        yy = y_pct(tick)
        if tick > 0:
            out.append(
                f'  <line x1="{X0:.1f}" y1="{yy:.1f}" x2="{X1:.1f}" y2="{yy:.1f}" '
                f'stroke="{GRID_COLOR}" stroke-width="1.1" stroke-dasharray="2,4"/>'
            )
        out.append(
            f'  <line x1="{X0 - 5:.1f}" y1="{yy:.1f}" x2="{X0:.1f}" y2="{yy:.1f}" '
            f'stroke="{SPINE_COLOR}" stroke-width="1.3"/>'
        )
        out.append(
            f'  <text x="{X0 - 10:.1f}" y="{yy + 4:.1f}" text-anchor="end" '
            f'font-family="{BODY_FONT}" font-size="11.2" fill="{INK_MUTED}">{tick}%</text>'
        )

    ymid = (Y0 + Y1) / 2.0
    out.append(
        f'  <text x="24" y="{ymid:.1f}" text-anchor="middle" transform="rotate(-90 24 {ymid:.1f})" '
        f'font-family="{BODY_FONT}" font-size="12.5" font-weight="600" fill="{INK_AXIS}">Accuracy (%)</text>'
    )

    n = len(models)
    gw = PW / n
    bw = 19.0
    gap = 3.5
    cw = 3 * bw + 2 * gap
    rad = 4.0

    for i, m in enumerate(models):
        cx = X0 + (i + 0.5) * gw
        x_left = cx - cw / 2.0
        vals = [
            (m["trackA_blind"]["paired_crossover_pct"], "url(#gPrompt)"),
            (m["trackP_python_no_data"]["paired_crossover_pct"], "url(#gPython)"),
            (m["trackB_python_calibrated"]["paired_crossover_pct"], "url(#gData)"),
        ]
        for j, (val, fill_ref) in enumerate(vals):
            if val <= 0:
                continue
            bx = x_left + j * (bw + gap)
            bh = (val / 100.0) * PH
            by = Y1 - bh
            b_path = top_rounded_bar_path(bx, by, bw, bh, rad)
            out.append(f'  <path d="{b_path}" fill="{fill_ref}"/>')

        l1, l2 = SHORT_LABELS.get(m["base_model"], (m["base_model"], ""))
        out.append(
            f'  <line x1="{cx:.1f}" y1="{Y1:.1f}" x2="{cx:.1f}" y2="{Y1 + 5:.1f}" '
            f'stroke="{SPINE_COLOR}" stroke-width="1.3"/>'
        )
        out.append(
            f'  <text x="{cx:.1f}" y="{Y1 + 23:.1f}" text-anchor="middle" '
            f'font-family="{BODY_FONT}" font-size="11.5" font-weight="600" fill="{INK_PRIMARY}">{esc(l1)}</text>'
        )
        if l2:
            out.append(
                f'  <text x="{cx:.1f}" y="{Y1 + 38:.1f}" text-anchor="middle" '
                f'font-family="{BODY_FONT}" font-size="11.5" font-weight="500" fill="{INK_AXIS}">{esc(l2)}</text>'
            )

    out.extend([
        f'  <line x1="{X0:.1f}" y1="{Y0:.1f}" x2="{X0:.1f}" y2="{Y1:.1f}" stroke="{SPINE_COLOR}" stroke-width="1.4"/>',
        f'  <line x1="{X0:.1f}" y1="{Y1:.1f}" x2="{X1:.1f}" y2="{Y1:.1f}" stroke="{SPINE_COLOR}" stroke-width="1.4"/>',
        '</svg>',
        '',
    ])
    return "\n".join(out)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    lb = json.loads(LB_JSON.read_text())
    logo_uri = encode_logo_data_uri(LOGO_PNG, px=120)
    svg_str = build_svg(lb, logo_uri)
    OUT_SVG.write_text(svg_str)
    print(f"Wrote {OUT_SVG.relative_to(REPO_ROOT)} ({len(svg_str):,} bytes)")

    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        subprocess.run(
            [rsvg, "-w", "2160", "-b", "#FAF7F0", "-o", str(OUT_PNG), str(OUT_SVG)],
            check=True,
        )
        print(f"Rendered PNG -> {OUT_PNG.relative_to(REPO_ROOT)} ({OUT_PNG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
