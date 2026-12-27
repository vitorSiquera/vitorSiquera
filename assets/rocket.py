#!/usr/bin/env python3
"""Gera rocket.svg: nave voando pelo gráfico de contribuições, comendo os dias movimentados."""
import re
import urllib.request
from datetime import date, timedelta

USER = "vitorSiquera"
URL = f"https://github.com/users/{USER}/contributions"
COLORS = ["#24283b", "#3b4261", "#565f89", "#7aa2f7", "#bb9af7"]
CELL, GAP = 11, 3
STEP = CELL + GAP
WEEKS, DAYS = 53, 7
PAD_X, PAD_TOP, PAD_BOT = 46, 66, 18
PAD_RIGHT = 18
W = PAD_X + PAD_RIGHT + WEEKS * STEP - GAP
X1 = W + 40
H = PAD_TOP + DAYS * STEP - GAP + PAD_BOT
DUR = 14  # segundos por volta
X0 = -40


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
        for d in range(DAYS):
            day = start + timedelta(weeks=w, days=d)
            if day > today:
                continue
            lvl = levels.get(day, 0)
            x, y = PAD_X + w * STEP, PAD_TOP + d * STEP
            cx, cy = x + CELL / 2, y + CELL / 2
            t = (cx - X0) / (X1 - X0)  # instante exato em que a nave está sobre a célula
            if lvl >= 1:
                # dia movimentado: a nave come — encolhe e some, depois renasce
                rects.append(
                    f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" fill="{COLORS[lvl]}">'
                    f'<animate attributeName="width" values="{CELL};{CELL};1;1;{CELL}" '
                    f'keyTimes="0;{max(t-0.012,0):.3f};{t:.3f};{min(t+0.10,0.99):.3f};1" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="height" values="{CELL};{CELL};1;1;{CELL}" '
                    f'keyTimes="0;{max(t-0.012,0):.3f};{t:.3f};{min(t+0.10,0.99):.3f};1" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="x" values="{x};{x};{cx};{cx};{x}" '
                    f'keyTimes="0;{max(t-0.012,0):.3f};{t:.3f};{min(t+0.10,0.99):.3f};1" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" values="{y};{y};{cy-16};{cy-16};{y}" '
                    f'keyTimes="0;{max(t-0.012,0):.3f};{t:.3f};{min(t+0.10,0.99):.3f};1" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="1;1;0;0;1" '
                    f'keyTimes="0;{max(t-0.012,0):.3f};{t:.3f};{min(t+0.10,0.99):.3f};1" dur="{DUR}s" repeatCount="indefinite"/>'
                    f'</rect>'
                )
                bursts.append(
                    f'<circle cx="{cx}" cy="{cy}" r="2" fill="#bb9af7" opacity="0">'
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
    # rótulos de meses (topo) e dias da semana (esquerda), como no gráfico nativo
    MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    labels = []
    seen_months = set()
    for w in range(WEEKS):
        week_start = start + timedelta(weeks=w)
        for d in range(DAYS):
            day = week_start + timedelta(days=d)
            if day.day <= 7 and (day.year, day.month) not in seen_months:
                seen_months.add((day.year, day.month))
                labels.append(
                    f'<text x="{PAD_X + w * STEP}" y="{PAD_TOP - 8}" '
                    f'font-family="Segoe UI, Ubuntu, sans-serif" font-size="10" '
                    f'fill="#7aa2f7">{MONTHS[day.month - 1]}</text>')
                break
    for d, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        labels.append(
            f'<text x="{PAD_X - 8}" y="{PAD_TOP + d * STEP + CELL - 2}" '
            f'text-anchor="end" font-family="Segoe UI, Ubuntu, sans-serif" '
            f'font-size="10" fill="#7aa2f7">{name}</text>')
    gy = PAD_TOP + (DAYS * STEP) / 2
    # movimento: x linear (sincroniza com as células), y em onda suave
    ys = [gy + 20, gy - 34, gy + 26, gy - 30, gy + 22, gy - 18, gy + 6]
    y_vals = ";".join(f"{v:.0f}" for v in ys)
    y_keys = ";".join(f"{i/(len(ys)-1):.3f}" for i in range(len(ys)))
    def motion(lag=0.0):
        begin = f' begin="-{lag:.2f}s"' if lag else ''
        return (f'<animateTransform attributeName="transform" type="translate" '
                f'values="{X0} 0;{X1} 0" keyTimes="0;1" dur="{DUR}s"{begin} repeatCount="indefinite"/>')
    def bob(lag=0.0):
        begin = f' begin="-{lag:.2f}s"' if lag else ''
        return (f'<animateTransform attributeName="transform" type="translate" additive="sum" '
                f'values="0 {ys[0]:.0f};' + ";".join(f"0 {v:.0f}" for v in ys[1:]) +
                f'" keyTimes="{y_keys}" dur="{DUR}s"{begin} repeatCount="indefinite"/>')
    trail = "".join(
        f'<g>{motion(lag)}{bob(lag)}<circle r="{r}" fill="#7aa2f7" opacity="{op}"/></g>'
        for r, op, lag in [(3.2, 0.55, 0.16), (2.6, 0.42, 0.32), (2.0, 0.30, 0.48), (1.5, 0.20, 0.64)]
    )
    ship = f'''
<g filter="url(#glow)">
  {motion()}{bob()}
  <g transform="scale(0.62)">
    <path d="M -13 7 L 13 7 L 22 38 L -22 38 Z" fill="#bb9af7" opacity="0.14">
      <animate attributeName="opacity" values="0.14;0.26;0.14" dur="1.8s" repeatCount="indefinite"/>
    </path>
    <ellipse cx="0" cy="38" rx="22" ry="4" fill="#bb9af7" opacity="0.18">
      <animate attributeName="opacity" values="0.18;0.34;0.18" dur="1.8s" repeatCount="indefinite"/>
    </ellipse>
    <path d="M -15 2 A 15 13 0 0 1 15 2 Z" fill="#a9b1d6" opacity="0.55"/>
    <ellipse cx="0" cy="-4" rx="4.6" ry="6" fill="#24283b" opacity="0.85"/>
    <ellipse cx="0" cy="4" rx="27" ry="7.5" fill="#565f89"/>
    <ellipse cx="0" cy="2.2" rx="27" ry="7" fill="#a9b1d6"/>
    <ellipse cx="0" cy="6" rx="18" ry="4.2" fill="#3b4261"/>
    <circle cx="-16" cy="4.6" r="1.7" fill="#7aa2f7"><animate attributeName="opacity" values="1;0.3;1" dur="1.1s" repeatCount="indefinite"/></circle>
    <circle cx="0" cy="6.8" r="1.7" fill="#bb9af7"><animate attributeName="opacity" values="0.3;1;0.3" dur="1.1s" repeatCount="indefinite"/></circle>
    <circle cx="16" cy="4.6" r="1.7" fill="#7aa2f7"><animate attributeName="opacity" values="1;0.3;1" dur="1.1s" begin="0.55s" repeatCount="indefinite"/></circle>
  </g>
</g>'''
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <filter id="glow" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="3.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#1a1b26"/><stop offset="1" stop-color="#1f2335"/>
  </linearGradient>
</defs>
<rect width="{W}" height="{H}" rx="12" fill="url(#bg)" stroke="#292e42"/>
<text x="18" y="27" font-family="Segoe UI, Ubuntu, sans-serif" font-size="14.5" font-weight="700" fill="#c0caf5">CONTRIBUTION ACTIVITY</text>
{''.join(labels)}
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
