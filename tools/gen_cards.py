"""Generate animated SVG interest cards for the GitHub profile README."""
import os
import sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

import random

_rng = random.Random(5)
_SAKURA = ["#ffc2e0", "#ff8fc8", "#ff5fae", "#d93d8f"]


def PETALS(w, h, n=7):
    """A few pixel sakura petals drifting through the card."""
    out = []
    for _ in range(n):
        s = _rng.choice([3, 4, 4])
        dur = _rng.uniform(7, 12)
        x = _rng.uniform(0, w)
        dx = _rng.uniform(30, 110)
        path = f"M{x:.0f},-10 C{x+dx*0.6:.0f},{h*0.3:.0f} {x-dx*0.3:.0f},{h*0.6:.0f} {x+dx:.0f},{h+10}"
        out.append(f'<g opacity="0.8"><rect width="{s}" height="{s}" fill="{_rng.choice(_SAKURA[:3])}"/>'
                   f'<rect x="{s}" y="{s}" width="{s//2+1}" height="{s//2+1}" fill="{_SAKURA[3]}"/>'
                   f'<animateMotion path="{path}" dur="{dur:.1f}s" begin="-{_rng.uniform(0, dur):.1f}s" '
                   f'repeatCount="indefinite"/></g>')
    return "".join(out)


def rounded_path(w, h, r=16, m=2):
    x0, y0, x1, y1 = m, m, w - m, h - m
    return (f"M{x0+r},{y0} H{x1-r} A{r},{r} 0 0 1 {x1},{y0+r} V{y1-r} "
            f"A{r},{r} 0 0 1 {x1-r},{y1} H{x0+r} A{r},{r} 0 0 1 {x0},{y1-r} "
            f"V{y0+r} A{r},{r} 0 0 1 {x0+r},{y0} Z")


def card(w, h, icon, title, lines, title_x, title_y, title_size=22, extra="", accent="#00d4ff"):
    p = rounded_path(w, h)
    sub = "".join(
        f'<text class="sub" x="{title_x}" y="{title_y + 38 + i * 23}">{t}</text>' for i, t in enumerate(lines)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#0f0c29"/><stop offset="1" stop-color="#1d1450"/>
  </linearGradient>
  <linearGradient id="edge" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="{h}">
    <stop offset="0" stop-color="#00d4ff"/><stop offset="0.5" stop-color="#b14cff"/><stop offset="1" stop-color="#ff2bd6"/>
  </linearGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="1" fill="#ffffff" opacity="0.05"/>
  </pattern>
  <clipPath id="clip"><path d="{p}"/></clipPath>
</defs>
<style>
  .title {{ font: 700 {title_size}px 'Courier New', Consolas, monospace; fill: #ffffff; letter-spacing: 2px;
           animation: flicker 5s infinite; }}
  .sub {{ font: 15px 'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif; fill: #b8c2e0; }}
  .run {{ stroke-dasharray: 160 340; animation: run 5s linear infinite; }}
  .scan {{ animation: scan 7s linear infinite; }}
  @keyframes run {{ to {{ stroke-dashoffset: -1000; }} }}
  @keyframes scan {{ from {{ transform: translateY(-{h}px); }} to {{ transform: translateY(0); }} }}
  @keyframes flicker {{ 0%,17%,21%,60%,62%,100% {{ opacity: 1; }} 19%,61% {{ opacity: .35; }} }}
</style>
<g clip-path="url(#clip)">
  <rect width="{w}" height="{h}" fill="url(#bg)"/>
  {icon}
  {PETALS(w, h)}
  <rect class="scan" y="0" width="{w}" height="{h * 2}" fill="url(#scan)"/>
</g>
<path d="{p}" fill="none" stroke="#2c2466" stroke-width="2"/>
<path class="run" d="{p}" pathLength="1000" fill="none" stroke="url(#edge)" stroke-width="3" filter="url(#glow)"/>
<text class="title" x="{title_x}" y="{title_y}" filter="url(#glow)">{title}</text>
{sub}
{extra}
</svg>
'''


def spin(cx, cy, dur, reverse=False):
    to = -360 if reverse else 360
    return (f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" '
            f'to="{to} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/>')


def gear(cx, cy, r, teeth, color, dur, reverse=False):
    t = "".join(
        f'<rect x="{cx - 5}" y="{cy - r - 9}" width="10" height="13" rx="2" fill="{color}" '
        f'transform="rotate({i * 360 / teeth} {cx} {cy})"/>' for i in range(teeth)
    )
    return (f'<g filter="url(#glow)">{t}<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.4}" fill="#14103a"/>{spin(cx, cy, dur, reverse)}</g>')


# ---------- Automate everything: gears + conveyor ----------
boxes = "".join(
    f'<rect x="0" y="176" width="16" height="14" rx="2" fill="#ff2bd6" opacity="0.9">'
    f'<animate attributeName="x" from="10" to="150" dur="3s" begin="{i}s" repeatCount="indefinite"/></rect>'
    for i in range(3)
)
automation_icon = (
    gear(68, 92, 30, 10, "#00d4ff", 6)
    + gear(118, 132, 20, 8, "#b14cff", 4, reverse=True)
    + '<line x1="10" y1="191" x2="150" y2="191" stroke="#5a4fb0" stroke-width="3" stroke-dasharray="6 4">'
    '<animate attributeName="stroke-dashoffset" from="0" to="-20" dur="0.6s" repeatCount="indefinite"/></line>'
    + boxes
)
open(f"{OUT}/automation.svg", "w", encoding="utf-8").write(card(
    400, 220, automation_icon, "AUTOMATE", ["If I did it twice, a bot", "does it the third time."],
    170, 90, extra='<text class="title" x="170" y="62" style="font-size:13px;fill:#00d4ff;letter-spacing:4px">FAVOURITE</text>'))

# ---------- Voice AI: equalizer ----------
bars = ""
durs = [0.9, 0.7, 1.1, 0.6, 0.8, 1.0, 0.65, 0.95, 0.75]
for i, d in enumerate(durs):
    x = 22 + i * 14
    bars += (f'<rect x="{x}" width="9" rx="3" fill="url(#edge)" filter="url(#glow)">'
             f'<animate attributeName="height" values="12;80;30;64;12" dur="{d}s" repeatCount="indefinite"/>'
             f'<animate attributeName="y" values="104;70;95;78;104" dur="{d}s" repeatCount="indefinite"/></rect>')
voice_icon = bars + '<circle cx="85" cy="175" r="6" fill="#ff2bd6"><animate attributeName="opacity" values="1;0.2;1" dur="1.2s" repeatCount="indefinite"/></circle><text x="97" y="180" style="font:700 12px Courier New,monospace;fill:#ff2bd6">REC</text>'
open(f"{OUT}/voice.svg", "w", encoding="utf-8").write(card(
    400, 220, voice_icon, "VOICE AI", ["Talk to the machine.", "It talks back."], 170, 90))

# ---------- Offline AI: pulsing chip ----------
pins = ""
for i in range(4):
    o = 62 + i * 18
    for (x1, y1, x2, y2) in [(o, 50, o, 30), (o, 140, o, 160), (40, o + 2, 20, o + 2), (130, o + 2, 150, o + 2)]:
        pins += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#5a4fb0" stroke-width="4" stroke-linecap="round"/>'
sparks = ""
for i, (path, d) in enumerate([("M85,50 V25", 1.1), ("M130,96 H155", 0.9), ("M67,140 V165", 1.3), ("M40,78 H15", 1.0)]):
    sparks += (f'<circle r="3.5" fill="#00d4ff" filter="url(#glow)">'
               f'<animateMotion path="{path}" dur="{d}s" begin="{i * 0.3}s" repeatCount="indefinite"/></circle>')
offline_icon = (
    pins + sparks
    + '<rect x="40" y="50" width="90" height="90" rx="12" fill="#1a1450" stroke="url(#edge)" stroke-width="3" filter="url(#glow)"/>'
    + '<circle cx="85" cy="95" r="22" fill="none" stroke="#ff2bd6" stroke-width="2">'
      '<animate attributeName="r" values="14;30;14" dur="2s" repeatCount="indefinite"/>'
      '<animate attributeName="opacity" values="1;0;1" dur="2s" repeatCount="indefinite"/></circle>'
    + '<text x="85" y="103" text-anchor="middle" style="font:700 22px Courier New,monospace;fill:#ffffff" filter="url(#glow)">AI</text>'
    + '<text x="85" y="196" text-anchor="middle" style="font:700 11px Courier New,monospace;fill:#ff2bd6;letter-spacing:2px">'
      'NO WIFI NEEDED<animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite"/></text>'
)
open(f"{OUT}/offline.svg", "w", encoding="utf-8").write(card(
    400, 220, offline_icon, "OFFLINE AI", ["No internet. No API bill.", "Still smart."], 170, 90))

# ---------- Robots: bobbing robot ----------
robot_icon = (
    '<g><animateTransform attributeName="transform" type="translate" values="0,0;0,-7;0,0" dur="1.6s" repeatCount="indefinite"/>'
    '<line x1="85" y1="52" x2="85" y2="34" stroke="#b14cff" stroke-width="4"/>'
    '<circle cx="85" cy="30" r="7" fill="#ff2bd6" filter="url(#glow)">'
    '<animate attributeName="fill" values="#ff2bd6;#00d4ff;#ff2bd6" dur="1s" repeatCount="indefinite"/></circle>'
    '<rect x="38" y="52" width="94" height="74" rx="16" fill="#1a1450" stroke="url(#edge)" stroke-width="3" filter="url(#glow)"/>'
    '<rect x="26" y="76" width="12" height="26" rx="4" fill="#5a4fb0"/><rect x="132" y="76" width="12" height="26" rx="4" fill="#5a4fb0"/>'
    '<ellipse cx="66" cy="84" rx="10" ry="10" fill="#00d4ff" filter="url(#glow)">'
    '<animate attributeName="ry" values="10;10;1;10;10" keyTimes="0;0.45;0.5;0.55;1" dur="3s" repeatCount="indefinite"/></ellipse>'
    '<ellipse cx="104" cy="84" rx="10" ry="10" fill="#00d4ff" filter="url(#glow)">'
    '<animate attributeName="ry" values="10;10;1;10;10" keyTimes="0;0.45;0.5;0.55;1" dur="3s" repeatCount="indefinite"/></ellipse>'
    + "".join(f'<rect x="{62 + i * 12}" y="106" width="8" height="8" rx="2" fill="#ff2bd6">'
              f'<animate attributeName="opacity" values="0.2;1;0.2" dur="1.2s" begin="{i * 0.2}s" repeatCount="indefinite"/></rect>'
              for i in range(4))
    + '<rect x="58" y="132" width="54" height="40" rx="10" fill="#1a1450" stroke="#5a4fb0" stroke-width="3"/>'
    '<circle cx="85" cy="152" r="7" fill="#b14cff"><animate attributeName="r" values="5;8;5" dur="1s" repeatCount="indefinite"/></circle>'
    '</g>'
    '<ellipse cx="85" cy="196" rx="34" ry="5" fill="#000" opacity="0.4">'
    '<animate attributeName="rx" values="34;26;34" dur="1.6s" repeatCount="indefinite"/></ellipse>'
)
open(f"{OUT}/robots.svg", "w", encoding="utf-8").write(card(
    400, 220, robot_icon, "ROBOTS", ["Little machines that figure out", "where they are and go do stuff."], 170, 90))

# ---------- AI in games: hero card ----------
W, H = 820, 240
slime_px = ["...XXX...", "..XXXXX..", ".XX.X.XX.", "XXXXXXXXX", "XXXXXXXXX", "X.X.X.X.X"]
slime = "".join(
    f'<rect x="{c * 5}" y="{r * 5}" width="5" height="5" fill="#39d353"/>'
    for r, row in enumerate(slime_px) for c, ch in enumerate(row) if ch == "X"
)
stars = "".join(
    f'<rect x="{x}" y="{y}" width="3" height="3" fill="#ffffff">'
    f'<animate attributeName="opacity" values="0.1;1;0.1" dur="{d}s" repeatCount="indefinite"/></rect>'
    for x, y, d in [(300, 30, 1.4), (420, 205, 2.1), (560, 28, 1.7), (700, 60, 2.4), (770, 190, 1.2),
                    (35, 30, 1.9), (250, 215, 1.5), (650, 222, 2.0), (480, 45, 2.6)]
)
abxy = "".join(
    f'<circle cx="{x}" cy="{y}" r="9" fill="{c}" filter="url(#glow)">'
    f'<animate attributeName="opacity" values="0.25;1;0.25" dur="2s" begin="{i * 0.5}s" repeatCount="indefinite"/>'
    f'<animate attributeName="r" values="8;11;8" dur="2s" begin="{i * 0.5}s" repeatCount="indefinite"/></circle>'
    for i, (x, y, c) in enumerate([(222, 98, "#00d4ff"), (240, 116, "#ff2bd6"), (222, 134, "#39d353"), (204, 116, "#ffd60a")])
)
games_icon = (
    stars
    + '<g><animateTransform attributeName="transform" type="rotate" values="-4 150 120;4 150 120;-4 150 120" dur="3s" repeatCount="indefinite"/>'
    '<path d="M58,104 C58,78 84,68 112,70 H188 C216,68 242,78 242,104 L256,164 C260,192 232,202 216,182 L196,158 H104 L84,182 '
    'C68,202 40,192 44,164 Z" fill="#1a1450" stroke="url(#edge)" stroke-width="3.5" filter="url(#glow)"/>'
    '<rect x="72" y="110" width="40" height="13" rx="3" fill="#b14cff"/><rect x="85" y="97" width="13" height="40" rx="3" fill="#b14cff"/>'
    + abxy
    + '<circle cx="128" cy="146" r="11" fill="#2c2466" stroke="#5a4fb0" stroke-width="2"/>'
      '<circle cx="172" cy="146" r="11" fill="#2c2466" stroke="#5a4fb0" stroke-width="2"/>'
      '<rect x="138" y="100" width="24" height="7" rx="3" fill="#5a4fb0"/></g>'
    + f'<g>{slime}<animateTransform attributeName="transform" type="translate" '
      'values="300,200;420,188;540,200;660,188;780,200;660,188;540,200;420,188;300,200" dur="9s" repeatCount="indefinite"/></g>'
)
press = ('<text x="788" y="44" text-anchor="end" style="font:700 14px Courier New,monospace;fill:#ff2bd6;letter-spacing:3px" '
         'filter="url(#glow)">PRESS START &#9654;<animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></text>')
open(f"{OUT}/games.svg", "w", encoding="utf-8").write(card(
    W, H, games_icon, "AI IN GAMES",
    ["Games are my favourite playground for AI.", "Smarter characters, worlds that react,", "fewer scripted lines."],
    310, 100, title_size=34, extra=press))

print(sorted(os.listdir(OUT)))
