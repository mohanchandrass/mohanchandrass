"""Generate the cyberpunk-sakura pixel scenes for the profile README.

Writes header.svg, divider.svg, footer.svg, character.svg, quest.svg into the given folder.
Everything is self-contained SVG with SMIL/CSS animation, so it animates inside a GitHub <img>.
"""
import os
import random
import sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

PINK, CYAN, PURPLE, YELLOW = "#ff2bd6", "#00d4ff", "#b14cff", "#ffd60a"
SAKURA = ["#ffc2e0", "#ff8fc8", "#ff5fae", "#d93d8f"]

DEFS = f'''
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="bigglow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="7" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#07051a"/><stop offset="0.55" stop-color="#1d0b45"/><stop offset="1" stop-color="#5a1460"/>
  </linearGradient>
  <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{YELLOW}"/><stop offset="0.5" stop-color="#ff7a59"/><stop offset="1" stop-color="{PINK}"/>
  </linearGradient>
  <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#2a0b4a"/><stop offset="1" stop-color="#07051a"/>
  </linearGradient>
  <linearGradient id="neonline" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1000" y2="0">
    <stop offset="0" stop-color="{CYAN}"/><stop offset="0.5" stop-color="{PINK}"/><stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
  <linearGradient id="neon" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{CYAN}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{PINK}"/>
  </linearGradient>
'''

STYLE = '''
  .flicker { animation: flicker 4s infinite; }
  .flicker2 { animation: flicker 6.5s infinite 1.3s; }
  .blink { animation: blink 1.1s steps(1) infinite; }
  .g1 { animation: g1 3.5s infinite; }
  .g2 { animation: g2 3.5s infinite; }
  @keyframes flicker { 0%,17%,21%,60%,62%,100% { opacity: 1; } 19%,61% { opacity: .3; } }
  @keyframes blink { 0% { opacity: 1; } 50% { opacity: 0; } }
  @keyframes g1 { 0%,88%,100% { transform: translate(-3px,0); } 90% { transform: translate(-10px,3px); }
                  93% { transform: translate(5px,-2px); } 96% { transform: translate(-6px,0); } }
  @keyframes g2 { 0%,88%,100% { transform: translate(3px,0); } 90% { transform: translate(10px,-3px); }
                  93% { transform: translate(-5px,2px); } 96% { transform: translate(6px,0); } }
'''


def svg(w, h, body, extra_style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges">\n<defs>{DEFS}</defs>\n<style>{STYLE}{extra_style}</style>\n{body}\n</svg>\n')


def petals(rng, n, w, h, top=-20, x_range=None, sideways=False):
    """Pixel sakura petals drifting down (or across), pre-spread with negative begin times."""
    out = []
    x0, x1 = x_range or (0, w)
    for _ in range(n):
        c = rng.choice(SAKURA[:3])
        s = rng.choice([3, 4, 4, 5])
        dur = rng.uniform(7, 14)
        if sideways:
            y = rng.uniform(4, h - 8)
            path = f"M-20,{y:.0f} C{w*0.3:.0f},{y-12:.0f} {w*0.6:.0f},{y+12:.0f} {w+20},{y:.0f}"
        else:
            x = rng.uniform(x0, x1)
            dx = rng.uniform(40, 140)
            path = (f"M{x:.0f},{top} C{x+dx*0.6:.0f},{h*0.3:.0f} {x-dx*0.3:.0f},{h*0.6:.0f} {x+dx:.0f},{h+20}")
        out.append(
            f'<g><rect width="{s}" height="{s}" fill="{c}"/><rect x="{s}" y="{s}" width="{s//2+1}" height="{s//2+1}" fill="{SAKURA[3]}"/>'
            f'<animateMotion path="{path}" dur="{dur:.1f}s" begin="-{rng.uniform(0, dur):.1f}s" repeatCount="indefinite"/></g>')
    return "".join(out)


def stars(rng, n, w, hmax):
    return "".join(
        f'<rect x="{rng.uniform(0, w):.0f}" y="{rng.uniform(0, hmax):.0f}" width="2" height="2" fill="#fff">'
        f'<animate attributeName="opacity" values="0.1;1;0.1" dur="{rng.uniform(1.2, 3.5):.1f}s" '
        f'begin="-{rng.uniform(0, 3):.1f}s" repeatCount="indefinite"/></rect>' for _ in range(n))


def sun(cx, cy, r):
    bars = "".join(
        f'<rect x="{cx - r}" y="{cy - r * 0.45 + i * r * 0.16:.1f}" width="{2 * r}" height="{2 + i * 1.6:.1f}" fill="black"/>'
        for i in range(7))
    return (f'<mask id="sunmask"><rect x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" fill="white"/>{bars}</mask>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#sun)" mask="url(#sunmask)" filter="url(#bigglow)" opacity="0.95"/>')


def skyline(rng, w, horizon, signs=True, gap=0):
    far, near, win = [], [], []
    x = -10
    while x < w:
        bw = rng.randint(30, 60)
        bh = rng.randint(50, 110)
        if gap and abs(x + bw / 2 - w / 2) < gap:
            bh = rng.randint(14, 34)
        far.append(f'<rect x="{x}" y="{horizon - bh}" width="{bw}" height="{bh}" fill="#24104f"/>')
        x += bw + rng.randint(-8, 4)
    x = -10
    sign_slots = []
    while x < w:
        bw = rng.randint(36, 74)
        bh = rng.randint(30, 85)
        if gap and abs(x + bw / 2 - w / 2) < gap:
            bh = rng.randint(10, 26)
        top = horizon - bh
        near.append(f'<rect x="{x}" y="{top}" width="{bw}" height="{bh}" fill="#12072b"/>')
        for wx in range(x + 6, x + bw - 6, 10):
            for wy in range(top + 8, horizon - 6, 11):
                if rng.random() < 0.22:
                    c = rng.choice([YELLOW, CYAN, PINK, "#ffe9a8"])
                    anim = ""
                    if rng.random() < 0.12:
                        anim = (f'<animate attributeName="opacity" values="0.9;0.1;0.9" dur="{rng.uniform(2, 6):.1f}s" '
                                f'repeatCount="indefinite"/>')
                    win.append(f'<rect x="{wx}" y="{wy}" width="4" height="5" fill="{c}" opacity="0.85">{anim}</rect>')
        if bh > 60 and bw > 50:
            sign_slots.append((x, top, bw))
        x += bw + rng.randint(0, 6)
    sign_svg = ""
    if signs:
        labels = [("AI", CYAN), ("24H", PINK), ("GAME", YELLOW), ("BOT", CYAN), ("RAMEN", PINK)]
        rng.shuffle(sign_slots)
        for (sx, top, bw), (label, col) in zip(sign_slots[:5], labels):
            cls = rng.choice(["flicker", "flicker2"])
            sign_svg += (f'<g class="{cls}" filter="url(#glow)"><rect x="{sx + 6}" y="{top + 6}" width="{bw - 12}" height="18" '
                         f'fill="none" stroke="{col}" stroke-width="2"/>'
                         f'<text x="{sx + bw / 2}" y="{top + 20}" text-anchor="middle" '
                         f'style="font:700 12px \'Courier New\',monospace;fill:{col}">{label}</text></g>')
    return "".join(far) + "".join(near) + "".join(win) + sign_svg


def floor(w, horizon, h):
    vx = w / 2
    lines = "".join(
        f'<line x1="{vx}" y1="{horizon}" x2="{vx + i * (w / 11):.0f}" y2="{h}" stroke="{PINK}" stroke-width="1.5" opacity="0.55"/>'
        for i in range(-14, 15))
    moving = "".join(
        f'<line x1="0" x2="{w}" stroke="{PINK}" stroke-width="1.5" opacity="0.7">'
        f'<animate attributeName="y1" values="{horizon};{h}" dur="3s" begin="-{i * 0.5}s" repeatCount="indefinite" '
        f'calcMode="spline" keyTimes="0;1" keySplines="0.7 0 1 1"/>'
        f'<animate attributeName="y2" values="{horizon};{h}" dur="3s" begin="-{i * 0.5}s" repeatCount="indefinite" '
        f'calcMode="spline" keyTimes="0;1" keySplines="0.7 0 1 1"/></line>' for i in range(6))
    return (f'<rect x="0" y="{horizon}" width="{w}" height="{h - horizon}" fill="url(#floor)"/>{lines}{moving}'
            f'<line x1="0" y1="{horizon}" x2="{w}" y2="{horizon}" stroke="{CYAN}" stroke-width="2" filter="url(#glow)"/>')


def sakura_tree(rng, base_x, base_y, scale=1.0, flip=False, p=6):
    """Pixel-art cherry tree: rasterised blob canopy over a branching trunk."""
    s = scale
    blobs = [(0, -150, 58), (-55, -125, 46), (55, -130, 48), (-30, -185, 42), (35, -180, 44),
             (-85, -95, 34), (85, -100, 36), (0, -105, 40)]
    trunk_col, trunk_dark = "#3b1a3f", "#24102a"
    cells = {}
    for bx, by, br in blobs:
        bx, by, br = bx * s, by * s, br * s
        if flip:
            bx = -bx
        for gx in range(int((bx - br) // p) - 1, int((bx + br) // p) + 2):
            for gy in range(int((by - br) // p) - 1, int((by + br) // p) + 2):
                cx, cy = gx * p + p / 2, gy * p + p / 2
                d = ((cx - bx) ** 2 + (cy - by) ** 2) ** 0.5
                if d < br - rng.uniform(0, p * 1.4):
                    shade = (cx - bx) * 0.6 + (cy - by)  # light from the top-left
                    level = 0 if shade < -br * 0.5 else 1 if shade < 0 else 2 if shade < br * 0.55 else 3
                    if rng.random() < 0.12:
                        level = max(0, level - 1)
                    cells[(gx, gy)] = min(cells.get((gx, gy), 3), level)
    canopy = [[] for _ in SAKURA]
    for (gx, gy), lvl in cells.items():
        canopy[lvl].append(f"M{base_x + gx * p},{base_y + gy * p}h{p}v{p}h-{p}z")
    canopy_svg = "".join(f'<path d="{"".join(c)}" fill="{SAKURA[i]}"/>' for i, c in enumerate(canopy) if c)

    def limb(x1, y1, x2, y2, wdt):
        steps = max(1, int(max(abs(x2 - x1), abs(y2 - y1)) / p))
        out = []
        for k in range(steps + 1):
            t = k / steps
            x = x1 + (x2 - x1) * t
            y = y1 + (y2 - y1) * t
            gx, gy = round(x / p) * p, round(y / p) * p
            out.append(f"M{base_x + gx - wdt // 2},{base_y + gy}h{wdt}v{p}h-{wdt}z")
        return "".join(out)

    m = -1 if flip else 1
    tr = (limb(0, 0, 0, -70 * s, round(18 * s / p) * p)
          + limb(0, -60 * s, -45 * s * m, -115 * s, p * 2) + limb(0, -65 * s, 50 * s * m, -120 * s, p * 2)
          + limb(0, -70 * s, 5 * s * m, -140 * s, p * 2) + limb(-45 * s * m, -115 * s, -75 * s * m, -95 * s, p))
    trunk = f'<path d="{tr}" fill="{trunk_col}"/>'
    shadow = f'<ellipse cx="{base_x}" cy="{base_y + 4}" rx="{70 * s:.0f}" ry="{8 * s:.0f}" fill="#000" opacity="0.45"/>'
    sway = (f'<animateTransform attributeName="transform" type="rotate" values="-0.8 {base_x} {base_y};0.8 {base_x} {base_y};'
            f'-0.8 {base_x} {base_y}" dur="{rng.uniform(5, 7):.1f}s" repeatCount="indefinite"/>')
    return f'{shadow}<g>{trunk}{canopy_svg}{sway}</g>'


# ---------- 5x7 pixel font for the name ----------
GLYPHS = {
    "M": ["X...X", "XX.XX", "X.X.X", "X.X.X", "X...X", "X...X", "X...X"],
    "O": [".XXX.", "X...X", "X...X", "X...X", "X...X", "X...X", ".XXX."],
    "H": ["X...X", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"],
    "A": [".XXX.", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"],
    "N": ["X...X", "XX..X", "X.X.X", "X..XX", "X...X", "X...X", "X...X"],
    "C": [".XXXX", "X....", "X....", "X....", "X....", "X....", ".XXXX"],
    "D": ["XXXX.", "X...X", "X...X", "X...X", "X...X", "X...X", "XXXX."],
    "R": ["XXXX.", "X...X", "X...X", "XXXX.", "X.X..", "X..X.", "X...X"],
    "S": [".XXXX", "X....", "X....", ".XXX.", "....X", "....X", "XXXX."],
    " ": ["....."] * 7,
}


def pixel_text_path(text, x0, y0, p):
    d = []
    for i, ch in enumerate(text):
        for r, row in enumerate(GLYPHS[ch]):
            for c, v in enumerate(row):
                if v == "X":
                    d.append(f"M{x0 + (i * 6 + c) * p},{y0 + r * p}h{p}v{p}h-{p}z")
    return "".join(d)


def pixel_width(text, p):
    return (len(text) * 6 - 1) * p


# ================= HEADER =================
rng = random.Random(7)
W, H, HZ = 1000, 400, 300
name = "MOHAN CHANDRA S S"
P = 7
nx = (W - pixel_width(name, P)) / 2
name_d = pixel_text_path(name, nx, 62, P)
header = (
    f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    + stars(rng, 70, W, 220)
    + sun(W / 2, HZ, 112)
    + skyline(rng, W, HZ, gap=150)
    + floor(W, HZ, H)
    + sakura_tree(rng, 112, 372, 1.0)
    + sakura_tree(rng, 890, 376, 1.05, flip=True)
    + f'<path class="g1" d="{name_d}" fill="{PINK}" opacity="0.85"/>'
    + f'<path class="g2" d="{name_d}" fill="{CYAN}" opacity="0.85"/>'
    + f'<path d="{name_d}" fill="#ffffff" filter="url(#glow)"/>'
    + f'<text x="{W / 2}" y="140" text-anchor="middle" filter="url(#glow)" class="flicker" '
      f'style="font:700 15px \'Courier New\',monospace;fill:{CYAN};letter-spacing:3px">'
      f'AI ENGINEER // GAME AI // AUTOMATION // ROBOTS</text>'
    + f'<text x="26" y="34" class="blink" style="font:700 14px \'Courier New\',monospace;fill:{PINK};letter-spacing:3px">PLAYER 1</text>'
    + f'<text x="{W - 26}" y="34" text-anchor="end" style="font:700 14px \'Courier New\',monospace;fill:{YELLOW};letter-spacing:3px">LVL 99</text>'
    + petals(rng, 55, W, H)
)
open(f"{OUT}/header.svg", "w", encoding="utf-8").write(svg(W, H, header))

# ================= DIVIDER =================
rng = random.Random(11)
DW, DH = 1000, 46
divider = (
    f'<g><rect x="40" y="17" width="{DW - 80}" height="12" rx="6" fill="url(#neonline)" opacity="0.25"/>'
    f'<rect x="40" y="22" width="{DW - 80}" height="3" fill="url(#neonline)"/>'
    f'<animate attributeName="opacity" values="0.5;1;0.5" dur="2.5s" repeatCount="indefinite"/></g>'
    f'<g><circle cy="23" r="10" fill="{PINK}" opacity="0.35"/><circle cy="23" r="4" fill="#fff"/>'
    f'<animateTransform attributeName="transform" type="translate" values="40,0;{DW - 40},0;40,0" dur="6s" '
    f'repeatCount="indefinite"/></g>'
    + petals(rng, 14, DW, DH, sideways=True)
)
open(f"{OUT}/divider.svg", "w", encoding="utf-8").write(svg(DW, DH, divider))

# ================= FOOTER =================
rng = random.Random(23)
FW, FH, FZ = 1000, 260, 170
footer = (
    f'<rect width="{FW}" height="{FH}" fill="url(#sky)"/>'
    + stars(rng, 40, FW, 120)
    + sun(FW / 2, FZ, 80)
    + skyline(rng, FW, FZ, signs=True, gap=110)
    + floor(FW, FZ, FH)
    + sakura_tree(rng, 110, 228, 0.8)
    + sakura_tree(rng, 890, 232, 0.85, flip=True)
    + f'<text x="{FW / 2}" y="62" text-anchor="middle" class="flicker" filter="url(#glow)" '
      f'style="font:700 28px \'Courier New\',monospace;fill:{PINK};letter-spacing:6px">GG // THANKS FOR VISITING</text>'
    + f'<text x="{FW / 2}" y="96" text-anchor="middle" class="blink" '
      f'style="font:700 15px \'Courier New\',monospace;fill:{CYAN};letter-spacing:5px">CONTINUE? &#9654; PRESS FOLLOW</text>'
    + petals(rng, 35, FW, FH)
)
open(f"{OUT}/footer.svg", "w", encoding="utf-8").write(svg(FW, FH, footer))


# ================= shared panel frame =================
def panel(w, h, body, rng, n_petals=10):
    frame = (f'<rect x="0" y="0" width="{w}" height="{h}" rx="0" fill="#0f0a26"/>'
             f'<rect x="6" y="6" width="{w - 12}" height="{h - 12}" fill="none" stroke="url(#neon)" stroke-width="3" filter="url(#glow)"/>'
             f'<rect x="14" y="14" width="{w - 28}" height="{h - 28}" fill="none" stroke="#2c2466" stroke-width="2"/>'
             + "".join(f'<rect x="{x}" y="{y}" width="10" height="10" fill="{PINK}"/>'
                       for x, y in [(2, 2), (w - 12, 2), (2, h - 12), (w - 12, h - 12)]))
    return frame + petals(rng, n_petals, w, h) + body


MONO = "'Courier New',monospace"

# ================= CHARACTER SELECT =================
rng = random.Random(31)
CW, CH = 820, 280
rows = [("PLAYER", "Mohan", "#ffffff"), ("CLASS", "AI Engineer", CYAN), ("MAIN QUEST", "put real AI inside games", "#ffffff"),
        ("PASSIVE", "automates anything done twice", "#ffffff"), ("WEAKNESS", "open-world games at 3 AM", PINK)]
left = "".join(
    f'<text x="44" y="{78 + i * 38}" style="font:700 13px {MONO};fill:{PURPLE};letter-spacing:2px">{k}</text>'
    f'<text x="44" y="{96 + i * 38}" style="font:600 16px \'Segoe UI\',Ubuntu,Arial,sans-serif;fill:{c}">{v}</text>'
    for i, (k, v, c) in enumerate(rows))
stats = [("AI / ML", 92, CYAN), ("GAMES", 88, PINK), ("AUTOMATION", 90, YELLOW), ("ROBOTS", 80, PURPLE), ("SLEEP", 12, "#ff4d4d")]
bars = ""
for i, (label, val, col) in enumerate(stats):
    y = 74 + i * 38
    full = 300
    bars += (f'<text x="440" y="{y}" style="font:700 13px {MONO};fill:#b8c2e0;letter-spacing:2px">{label}</text>'
             f'<text x="{440 + full + 30}" y="{y}" text-anchor="end" style="font:700 13px {MONO};fill:{col}">{val}</text>'
             f'<rect x="440" y="{y + 8}" width="{full}" height="12" fill="#1d1640"/>'
             f'<rect x="440" y="{y + 8}" width="{full * val / 100:.0f}" height="12" fill="{col}" filter="url(#glow)">'
             f'<animate attributeName="width" values="0;0;{full * val / 100:.0f}" keyTimes="0;{0.15 + i * 0.1:.2f};1" '
             f'dur="2.4s" fill="freeze"/></rect>'
             + "".join(f'<rect x="{440 + k * 15 + 13}" y="{y + 8}" width="2" height="12" fill="#0f0a26"/>' for k in range(19)))
title = (f'<text x="44" y="46" style="font:700 15px {MONO};fill:{PINK};letter-spacing:4px" filter="url(#glow)">'
         f'CHARACTER SELECT</text>'
         f'<text x="{CW - 44}" y="46" text-anchor="end" class="blink" style="font:700 13px {MONO};fill:{YELLOW};'
         f'letter-spacing:3px">&#9654; P1 READY</text>'
         f'<line x1="410" y1="64" x2="410" y2="{CH - 30}" stroke="#2c2466" stroke-width="2"/>')
open(f"{OUT}/character.svg", "w", encoding="utf-8").write(svg(CW, CH, panel(CW, CH, title + left + bars, rng)))

# ================= QUEST DIALOG =================
rng = random.Random(41)
QW, QH = 820, 190
quest = (
    f'<text x="44" y="50" class="blink" style="font:700 14px {MONO};fill:{YELLOW};letter-spacing:4px">! NEW QUEST UNLOCKED</text>'
    f'<text x="44" y="92" class="flicker" filter="url(#glow)" style="font:700 32px {MONO};fill:{PINK};letter-spacing:6px">ANIMA</text>'
    f'<text x="44" y="124" style="font:16px \'Segoe UI\',Ubuntu,Arial,sans-serif;fill:#d6dcf0">'
    f'Giving game characters a mind of their own. Ask a peasant and a royal adviser</text>'
    f'<text x="44" y="146" style="font:16px \'Segoe UI\',Ubuntu,Arial,sans-serif;fill:#d6dcf0">'
    f'the same question and get two very different answers.</text>'
    f'<text x="{QW - 44}" y="50" text-anchor="end" style="font:700 12px {MONO};fill:{CYAN};letter-spacing:2px">IN PROGRESS</text>'
    f'<rect x="{QW - 244}" y="60" width="200" height="10" fill="#1d1640"/>'
    f'<rect x="{QW - 244}" y="60" width="130" height="10" fill="{CYAN}" filter="url(#glow)">'
    f'<animate attributeName="opacity" values="0.6;1;0.6" dur="1.4s" repeatCount="indefinite"/></rect>'
    f'<text x="{QW - 44}" y="168" text-anchor="end" class="blink" style="font:700 13px {MONO};fill:{YELLOW};'
    f'letter-spacing:3px">&#9660; CLICK TO VIEW</text>'
)
open(f"{OUT}/quest.svg", "w", encoding="utf-8").write(svg(QW, QH, panel(QW, QH, quest, rng, 8)))

print(sorted(os.listdir(OUT)))
