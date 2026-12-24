#!/usr/bin/env python3
"""Gera rocket.svg: nave voando pelo gráfico de contribuições, comendo os dias movimentados."""
import re
import urllib.request
from datetime import date, timedelta

USER = "vitorSiquera"
URL = f"https://github.com/users/{USER}/contributions"
COLORS = ["#131a2e", "#1e3a5f", "#2563a8", "#38bdf8", "#7dd3fc"]
CELL, GAP = 11, 3
STEP = CELL + GAP
WEEKS, DAYS = 53, 7
PAD_X, PAD_TOP, PAD_BOT = 18, 58, 20
W = PAD_X * 2 + WEEKS * STEP - GAP
H = PAD_TOP + DAYS * STEP - GAP + PAD_BOT
DUR = 14  # segundos por volta


def fetch_levels():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    pairs = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
    if not pairs:
        pairs = [(b, a) for a, b in
                 re.findall(r'data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)]
    return {date.fromisoformat(d): int(l) for d, l in pairs}


def main():
    levels = fetch_levels()
    today = date.today()
    start = today - timedelta(days=today.weekday() + 1) - timedelta(weeks=52)
    total = sum(1 for v in levels.values() if v > 0)
    rects, bursts = [], []
    for w in range(WEEKS):
        t = w / WEEKS  # fração da volta quando a nave passa nesta coluna
        for d in range(DAYS):
            day = start + timedelta(weeks=w, days=d)
            if day > today:
                continue
            lvl = levels.get(day, 0)
            x, y = PAD_X + w * STEP, PAD_TOP + d * STEP
            cx, cy = x + CELL / 2, y + CELL / 2
            if lvl >= 2:
                # dia movimentado: a nave come — encolhe e some, depois renasce
                rects.append(
                    f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" fill="{COLORS[lvl]}">'
                    f'<animate attributeName="width" values="{CELL};{CELL};1;1;{CELL}" '
                    f'keyTimes="0;{max(t-0.012,0):.3f};{t:.3f};{min(t+0.10,0.99):.3f};1" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="height" values="{CELL};{CELL};1;1;{CELL}" '
                    f'keyTimes="0;{max(t-0.012,0):.3f};{t:.3f};{min(t+0.10,0.99):.3f};1" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="x" values="{x};{x};{cx};{cx};{x}" '
                    f'keyTimes="0;{max(t-0.012,0):.3f};{t:.3f};{min(t+0.10,0.99):.3f};1" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" values="{y};{y};{cy};{cy};{y}" '
                    f'keyTimes="0;{max(t-0.012,0):.3f};{t:.3f};{min(t+0.10,0.99):.3f};1" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'</rect>'
                )
                bursts.append(
                    f'<circle cx="{cx}" cy="{cy}" r="2" fill="#fb923c" opacity="0">'
                    f'<animate attributeName="opacity" values="0;0;0.95;0" '
                    f'keyTimes="0;{max(t-0.004,0):.3f};{t:.3f};{min(t+0.05,1):.3f}" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="r" values="2;2;9;12" '
                    f'keyTimes="0;{max(t-0.004,0):.3f};{t:.3f};{min(t+0.05,1):.3f}" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'</circle>'
                )
            else:
                rects.append(
                    f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" fill="{COLORS[lvl]}"/>'
                )
    gy = PAD_TOP + (DAYS * STEP) / 2
    path = (
        f"M -40 {gy + 22} "
        f"C {W*0.16} {gy - 52}, {W*0.30} {gy + 40}, {W*0.47} {gy - 38} "
        f"S {W*0.78} {gy + 34}, {W*0.90} {gy - 28} "
        f"S {W + 50} {gy - 6}, {W + 60} {gy - 6}"
    )
    # rastro de partículas atrás da nave (mesmo caminho, atrasadas)
    trail = "".join(
        f'<circle r="{r}" fill="#38bdf8" opacity="{op}">'
        f'<animateMotion dur="{DUR}s" begin="-{DUR - lag:.2f}s" repeatCount="indefinite" path="{path}"/>'
        f'</circle>'
        for r, op, lag in [(3.2, 0.55, 0.16), (2.6, 0.42, 0.32), (2.0, 0.30, 0.48), (1.5, 0.20, 0.64)]
    )
    ship = f'''
<g filter="url(#glow)">
  <path d="M -14 8 L 14 8 L 26 44 L -26 44 Z" fill="#fb923c" opacity="0.16">
    <animate attributeName="opacity" values="0.16;0.30;0.16" dur="1.6s" repeatCount="indefinite"/>
  </path>
  <ellipse cx="0" cy="44" rx="26" ry="5" fill="#fb923c" opacity="0.22">
    <animate attributeName="opacity" values="0.22;0.42;0.22" dur="1.6s" repeatCount="indefinite"/>
  </ellipse>
  <path d="M -17 2 A 17 15 0 0 1 17 2 Z" fill="#bae6fd" opacity="0.85"/>
  <circle cx="0" cy="-6" r="6.5" fill="#4ade80"/>
  <ellipse cx="-2.6" cy="-7" rx="1.9" ry="2.7" fill="#052e16" transform="rotate(-18 -2.6 -7)"/>
  <ellipse cx="2.6" cy="-7" rx="1.9" ry="2.7" fill="#052e16" transform="rotate(18 2.6 -7)"/>
  <path d="M -1.6 -1.4 Q 0 -0.4 1.6 -1.4" stroke="#052e16" stroke-width="0.9" fill="none" stroke-linecap="round"/>
  <ellipse cx="0" cy="4" rx="30" ry="8.5" fill="#cbd5e1"/>
  <ellipse cx="0" cy="2.4" rx="30" ry="8" fill="#e2e8f0"/>
  <ellipse cx="0" cy="6.5" rx="21" ry="5" fill="#64748b"/>
  <circle cx="-19" cy="5" r="2.1" fill="#fb923c"><animate attributeName="opacity" values="1;0.25;1" dur="0.9s" repeatCount="indefinite"/></circle>
  <circle cx="-7" cy="7.6" r="2.1" fill="#38bdf8"><animate attributeName="opacity" values="0.25;1;0.25" dur="0.9s" repeatCount="indefinite"/></circle>
  <circle cx="7" cy="7.6" r="2.1" fill="#fb923c"><animate attributeName="opacity" values="1;0.25;1" dur="0.9s" begin="0.45s" repeatCount="indefinite"/></circle>
  <circle cx="19" cy="5" r="2.1" fill="#38bdf8"><animate attributeName="opacity" values="0.25;1;0.25" dur="0.9s" begin="0.45s" repeatCount="indefinite"/></circle>
  <animateMotion dur="{DUR}s" repeatCount="indefinite" path="{path}"/>
  <animateTransform attributeName="transform" type="rotate" values="-4;4;-4" dur="3.2s" repeatCount="indefinite" additive="sum"/>
</g>'''
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <filter id="glow" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="3.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#070b1a"/><stop offset="0.6" stop-color="#0b1226"/><stop offset="1" stop-color="#1a1033"/>
  </linearGradient>
</defs>
<rect width="{W}" height="{H}" rx="12" fill="url(#bg)" stroke="#1e3a5f"/>
<text x="{PAD_X}" y="27" font-family="Segoe UI, Ubuntu, sans-serif" font-size="14.5" font-weight="700" fill="#7dd3fc">CONTRIBUTION ACTIVITY</text>
<text x="{PAD_X}" y="45" font-family="Segoe UI, Ubuntu, sans-serif" font-size="10.5" fill="#8b9dc3">o disco voador voa pelo meu gráfico real e abduz cada dia movimentado · {total} dias ativos no ano</text>
{''.join(rects)}
{''.join(bursts)}
{trail}
{ship}
</svg>
'''
    with open("rocket.svg", "w") as f:
        f.write(svg)
    print(f"rocket.svg v2: {len(levels)} dias, {total} ativos")


if __name__ == "__main__":
    main()
