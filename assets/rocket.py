#!/usr/bin/env python3
"""Gera rocket.svg: foguete voando sobre o gráfico de contribuições do GitHub."""
import re
import urllib.request
from datetime import date, timedelta

USER = "vitorSiquera"
URL = f"https://github.com/users/{USER}/contributions"
COLORS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
CELL, GAP = 11, 3
STEP = CELL + GAP
WEEKS, DAYS = 53, 7
PAD_X, PAD_TOP, PAD_BOT = 16, 54, 18
W = PAD_X * 2 + WEEKS * STEP - GAP
H = PAD_TOP + DAYS * STEP - GAP + PAD_BOT


def fetch_levels():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    cells = re.findall(
        r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html
    ) or re.findall(r'data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)
    levels = {}
    for a, b in cells:
        d, lvl = (a, b) if "-" in a else (b, a)
        levels[date.fromisoformat(d)] = int(lvl)
    return levels


def main():
    levels = fetch_levels()
    today = date.today()
    # domingo da semana atual, volta 52 semanas
    start = today - timedelta(days=today.weekday() + 1) - timedelta(weeks=52)
    rects, stars = [], []
    for w in range(WEEKS):
        for d in range(DAYS):
            day = start + timedelta(weeks=w, days=d)
            if day > today:
                continue
            lvl = levels.get(day, 0)
            x = PAD_X + w * STEP
            y = PAD_TOP + d * STEP
            delay = (w / WEEKS) * 12
            rects.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" '
                f'fill="{COLORS[lvl]}">'
                f'<animate attributeName="opacity" values="1;1;0.35;1" '
                f'keyTimes="0;{max(delay/12-0.01,0):.3f};{delay/12:.3f};{min(delay/12+0.04,1):.3f}" '
                f'dur="12s" repeatCount="indefinite"/></rect>'
            )
            if lvl >= 3:
                stars.append((x + CELL / 2, y + CELL / 2, delay))
    star_svg = "".join(
        f'<circle cx="{x}" cy="{y}" r="2.2" fill="#f0c674" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;0" '
        f'keyTimes="0;{max(d/12-0.005,0):.3f};{d/12:.3f};{min(d/12+0.06,1):.3f}" '
        f'dur="12s" repeatCount="indefinite"/>'
        f'<animate attributeName="r" values="1;1;4;1" '
        f'keyTimes="0;{max(d/12-0.005,0):.3f};{d/12:.3f};{min(d/12+0.06,1):.3f}" '
        f'dur="12s" repeatCount="indefinite"/></circle>'
        for x, y, d in stars
    )
    gy = PAD_TOP + (DAYS * STEP) / 2
    path = (
        f"M -30 {gy + 18} "
        f"C {W*0.2} {gy - 46}, {W*0.35} {gy + 34}, {W*0.52} {gy - 30} "
        f"S {W*0.85} {gy + 26}, {W + 40} {gy - 22}"
    )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" rx="10" fill="#0d1117"/>
<text x="{PAD_X}" y="26" font-family="Segoe UI, Ubuntu, sans-serif" font-size="14" font-weight="600" fill="#e6edf3">🚀 contribuições de {USER}</text>
<text x="{PAD_X}" y="42" font-family="Segoe UI, Ubuntu, sans-serif" font-size="10.5" fill="#7d8590">o foguete passa e acende os dias mais movimentados</text>
{''.join(rects)}
{star_svg}
<g>
  <path d="M -16 0 L -30 -4 L -26 0 L -30 4 Z" fill="#f0883e">
    <animate attributeName="opacity" values="1;0.45;1" dur="0.28s" repeatCount="indefinite"/>
  </path>
  <path d="M -14 -6 Q 4 -11 18 0 Q 4 11 -14 6 Q -9 0 -14 -6 Z" fill="#e6edf3"/>
  <path d="M -10 5 L -18 13 L -5 8 Z" fill="#f85149"/>
  <path d="M -10 -5 L -18 -13 L -5 -8 Z" fill="#f85149"/>
  <circle cx="6" cy="0" r="3.6" fill="#2f81f7" stroke="#0d1117" stroke-width="1.2"/>
  <animateMotion dur="12s" repeatCount="indefinite" rotate="auto" path="{path}"/>
</g>
</svg>
'''
    with open("rocket.svg", "w") as f:
        f.write(svg)
    print(f"rocket.svg gerado: {len(levels)} dias, {len(stars)} dias quentes")


if __name__ == "__main__":
    main()
