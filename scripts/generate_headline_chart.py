#!/usr/bin/env python3
"""
Generate a clean, minimal headline bar chart for ZestBench
from `analysis/scorecards/full_leaderboard.json`.

Outputs:
  - assets/zestbench_headline_chart.svg
  - assets/zestbench_headline_chart.png
"""

from __future__ import annotations

import html
import json
from pathlib import Path
import shutil
import subprocess

REPO_ROOT = Path(__file__).resolve().parent.parent
LB_JSON = REPO_ROOT / "analysis" / "scorecards" / "full_leaderboard.json"
ASSETS_DIR = REPO_ROOT / "assets"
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


def build_svg(lb: dict) -> str:
    W, H = 1080, 480
    models = lb["models"]

    FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Inter, Roboto, Helvetica, Arial, sans-serif"

    INK = "#0F172A"
    AXIS = "#334155"
    MUTED = "#64748B"
    GRID = "#E2E8F0"

    C_PROMPT = "#CBD5E1"
    C_PYTHON = "#64748B"
    C_DATA = "#0F766E"

    X0, X1 = 78.0, 1044.0
    Y0, Y1 = 74.0, 404.0
    PW = X1 - X0
    PH = Y1 - Y0

    def y_pct(p: float) -> float:
        return Y1 - (p / 100.0) * PH

    out: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f'  <rect x="0" y="0" width="{W}" height="{H}" rx="8" fill="#FFFFFF"/>',
        '',
        f'  <text x="{X0:.0f}" y="38" font-family="{FONT}" font-size="16" font-weight="700" fill="{INK}">ZestBench</text>',
        '',
        '  <!-- Minimal 3-item legend -->',
        f'  <rect x="652" y="25" width="12" height="12" rx="2" fill="{C_PROMPT}"/>',
        f'  <text x="670" y="35.5" font-family="{FONT}" font-size="12" font-weight="500" fill="{AXIS}">Prompt Only</text>',
        f'  <rect x="768" y="25" width="12" height="12" rx="2" fill="{C_PYTHON}"/>',
        f'  <text x="786" y="35.5" font-family="{FONT}" font-size="12" font-weight="500" fill="{AXIS}">Python Only</text>',
        f'  <rect x="884" y="25" width="12" height="12" rx="2" fill="{C_DATA}"/>',
        f'  <text x="902" y="35.5" font-family="{FONT}" font-size="12" font-weight="600" fill="{INK}">Python + Lab Data</text>',
        '',
        '  <!-- Y-axis grid and ticks -->',
    ]

    for tick in (0, 20, 40, 60, 80, 100):
        yy = y_pct(tick)
        if tick > 0:
            out.append(f'  <line x1="{X0:.1f}" y1="{yy:.1f}" x2="{X1:.1f}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'  <line x1="{X0 - 5:.1f}" y1="{yy:.1f}" x2="{X0:.1f}" y2="{yy:.1f}" stroke="{AXIS}" stroke-width="1.2"/>')
        out.append(
            f'  <text x="{X0 - 10:.1f}" y="{yy + 4:.1f}" text-anchor="end" '
            f'font-family="{FONT}" font-size="11.5" fill="{MUTED}">{tick}%</text>'
        )

    # Y-axis title
    ymid = (Y0 + Y1) / 2.0
    out.append(
        f'  <text x="22" y="{ymid:.1f}" text-anchor="middle" transform="rotate(-90 22 {ymid:.1f})" '
        f'font-family="{FONT}" font-size="12.5" font-weight="600" fill="{AXIS}">Accuracy (%)</text>'
    )

    # Grouped bars across the 10 models
    n = len(models)
    gw = PW / n
    bw = 19.0
    gap = 3.0
    cw = 3 * bw + 2 * gap

    for i, m in enumerate(models):
        cx = X0 + (i + 0.5) * gw
        x_left = cx - cw / 2.0
        vals = [
            (m["trackA_blind"]["paired_crossover_pct"], C_PROMPT),
            (m["trackP_python_no_data"]["paired_crossover_pct"], C_PYTHON),
            (m["trackB_python_calibrated"]["paired_crossover_pct"], C_DATA),
        ]
        for j, (val, col) in enumerate(vals):
            if val <= 0:
                continue
            bx = x_left + j * (bw + gap)
            bh = (val / 100.0) * PH
            by = Y1 - bh
            out.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2" fill="{col}"/>')

        # X-axis tick + 2-line model label
        l1, l2 = SHORT_LABELS.get(m["base_model"], (m["base_model"], ""))
        out.append(f'  <line x1="{cx:.1f}" y1="{Y1:.1f}" x2="{cx:.1f}" y2="{Y1 + 5:.1f}" stroke="{AXIS}" stroke-width="1.2"/>')
        out.append(f'  <text x="{cx:.1f}" y="{Y1 + 22:.1f}" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="500" fill="{INK}">{esc(l1)}</text>')
        if l2:
            out.append(f'  <text x="{cx:.1f}" y="{Y1 + 37:.1f}" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="500" fill="{INK}">{esc(l2)}</text>')

    # Crisp Y and X axis spines drawn on top of bar bottoms
    out.extend([
        f'  <line x1="{X0:.1f}" y1="{Y0:.1f}" x2="{X0:.1f}" y2="{Y1:.1f}" stroke="{AXIS}" stroke-width="1.3"/>',
        f'  <line x1="{X0:.1f}" y1="{Y1:.1f}" x2="{X1:.1f}" y2="{Y1:.1f}" stroke="{AXIS}" stroke-width="1.3"/>',
        '</svg>',
        '',
    ])
    return "\n".join(out)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    lb = json.loads(LB_JSON.read_text())
    svg_str = build_svg(lb)
    OUT_SVG.write_text(svg_str)
    print(f"Wrote {OUT_SVG.relative_to(REPO_ROOT)} ({len(svg_str):,} bytes)")

    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        subprocess.run(
            [rsvg, "-w", "2160", "-b", "#ffffff", "-o", str(OUT_PNG), str(OUT_SVG)],
            check=True,
        )
        print(f"Rendered PNG -> {OUT_PNG.relative_to(REPO_ROOT)} ({OUT_PNG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
