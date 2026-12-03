"""Generate the pixel-art SVGs for the GitHub profile README.

Usage: python tools/gen_profile.py assets
Writes header.svg, footer.svg and the interest cards. All SVGs are self-contained and animate inside a GitHub <img>.
"""
import os
import random
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- palette
BG0, BG1 = "#070912", "#151b3d"
PANEL, PANEL_EDGE, TILE = "#11142a", "#252c52", "#0b0d1e"
TEXT, MUTED = "#e9ecf5", "#a3abc2"
CYAN, MAGENTA, AMBER = "#3ee6ff", "#ff4fa3", "#ffc65c"
SANS = "'Segoe UI', system-ui, -apple-system, 'Helvetica Neue', Arial, sans-serif"

# ---------------------------------------------------------------- 5x7 pixel font
FONT = {
    "A": ".XXX.X...XX...XXXXXXX...XX...XX...X", "B": "XXXX.X...XX...XXXXX.X...XX...XXXXX.",
    "C": ".XXXXX....X....X....X....X.....XXXX", "D": "XXXX.X...XX...XX...XX...XX...XXXXX.",
    "E": "XXXXXX....X....XXXX.X....X....XXXXX", "F": "XXXXXX....X....XXXX.X....X....X....",
    "G": ".XXXXX....X....X.XXXX...XX...X.XXX.", "H": "X...XX...XX...XXXXXXX...XX...XX...X",
    "I": "XXXXX..X....X....X....X....X..XXXXX", "J": "..XXX...X....X....X....X.X..X..XX..",
    "K": "X...XX..X.X.X..XX...X.X..X..X.X...X", "L": "X....X....X....X....X....X....XXXXX",
    "M": "X...XXX.XXX.X.XX.X.XX...XX...XX...X", "N": "X...XXX..XX.X.XX..XXX...XX...XX...X",
    "O": ".XXX.X...XX...XX...XX...XX...X.XXX.", "P": "XXXX.X...XX...XXXXX.X....X....X....",
    "Q": ".XXX.X...XX...XX...XX.X.XX..X..XX.X", "R": "XXXX.X...XX...XXXXX.X.X..X..X.X...X",
    "S": ".XXXXX....X.....XXX.....X....XXXXX.", "T": "XXXXX..X....X....X....X....X....X..",
    "U": "X...XX...XX...XX...XX...XX...X.XXX.", "V": "X...XX...XX...XX...XX...X.X.X...X..",
    "W": "X...XX...XX...XX.X.XX.X.XXX.XXX...X", "X": "X...XX...X.X.X...X...X.X.X...XX...X",
    "Y": "X...XX...X.X.X...X....X....X....X..", "Z": "XXXXX....X...X...X...X...X....XXXXX",
    "0": ".XXX.X..XXX.X.XX.X.XXX..XX...X.XXX.", "1": "..X...XX....X....X....X....X...XXX.",
    "2": ".XXX.X...X....X...X...X...X...XXXXX", "4": "...X...XX..X.X.X..X.XXXXX...X....X.",
    "%": "XX..XXX..X...X...X...X...X..XXX..XX", "-": "...............XXXXX...............",
    "/": "....X....X...X...X...X...X....X....", ".": "......................X............",
    "'": "..X....X....X......................", "!": "..X....X....X....X....X.........X..",
    ":": "...........X.........X.............", " ": "." * 35,
}


def pixel_text(text, x, y, p):
    """Path data for text in the 5x7 pixel font. Returns (d, width)."""
    d = []
    for i, ch in enumerate(text.upper()):
        g = FONT.get(ch, FONT[" "])
        for k, v in enumerate(g):
            if v == "X":
                d.append(f"M{x + (i * 6 + k % 5) * p},{y + (k // 5) * p}h{p}v{p}h-{p}z")
    return "".join(d), (len(text) * 6 - 1) * p


# ---------------------------------------------------------------- sprites
def sprite(rows, colors, x, y, s, skip=""):
    """Pixel sprite from string rows. colors maps char -> fill. Chars in skip are left out."""
    by = {}
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch in colors and ch not in skip:
                by.setdefault(ch, []).append(f"M{x + c * s},{y + r * s}h{s}v{s}h-{s}z")
    return "".join(f'<path d="{"".join(v)}" fill="{colors[k]}"/>' for k, v in by.items())


def svg(w, h, body, defs="", style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges">\n<defs>{defs}</defs>\n<style>{style}</style>\n{body}\n</svg>\n')


GLOW = '''<filter id="glow" x="-20%" y="-60%" width="140%" height="220%">
  <feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>'''

FLICKER = '''
.flicker { animation: flicker 9s infinite; }
@keyframes flicker { 0%,91%,93%,95%,100% { opacity: 1; } 92%,94% { opacity: .15; } }
'''

PERSON_ROWS = ["....UUUUU....", "..UUUUUUUUU..", ".UUUUUUUUUUU.", ".u.u.u.u.u.u.", "....hhh.|....",
               "....hss.|....", "....sss.|....", "...cccccs....", "...ccccc.....", "...cCccc.....",
               "...ccccc.....", "...ccccc....."]
PERSON_A = ["....l.l......", "...l...l.....", "...b...b....."]
PERSON_B = ["....ll.......", "....ll.......", "....bb......."]
PERSON_COL = {"U": MAGENTA, "u": "#b83a7c", "|": "#8a8fa8", "h": "#24203a", "s": "#e8b48a", "c": "#3a4a80",
              "C": "#2a3560", "l": "#1a1d33", "b": "#0b0c16"}

ROBOT_ROWS = [".GGGGGGGGGG.", "GGGGGGGGGGGG", "GGDDDDDDDDGG", "GGDeDDDDeDGG", "GGDDDDDDDDGG", "GGGGGGGGGGGG",
              "GGGmmGGGGGGG", "GGGGGGGGGGGG", ".ww......ww.", ".ww......ww."]
ROBOT_COL = {"G": "#c8cfe6", "D": "#0b0d17", "e": CYAN, "m": MAGENTA, "w": "#1a1d33"}

CAT_ROWS = ["k...k...", "kk.kk...", "kkkkk...", "kykyk...", "kkkkk...", ".kkkk...", ".kkkkk..", ".kkkkkk.",
            ".kkkkkk."]
CAT_COL = {"k": "#6a7090", "y": AMBER}

VENDOR_ROWS = ["..wwww..", ".wwwwww.", "..ssss..", "..dsds..", "..ssss..", ".aaaaaa.", "saaaaaas", "saaaaaas"]
VENDOR_COL = {"w": "#f2f2f2", "s": "#d9a074", "d": "#2a2233", "a": "#3e6fa8"}

CAR_ROWS = ["......CCCCCC........", "....CCWWWWWWCC......", "..CCCCCCCCCCCCCCCC..", "RCCCCCCCCCCCCCCCCCCY",
            ".CCCCCCCCCCCCCCCCCC.", "...mmm........mmm..."]
CAR_COL = {"C": "#4b5584", "W": "#7fe9ff", "R": "#ff3b5c", "Y": "#fff3b0", "m": MAGENTA}


PHONE_ROWS = ["...hhh...", "..hhhhh..", "..hhsss..", "...sss...", "..jjjjj..", ".jjjjjjP.", ".jjjjjsP.",
              ".jjjjj...", ".jjjjj...", "..ll.ll..", "..ll.ll..", "..ll.ll..", "..bb.bb.."]
PHONE_COL = {"h": "#1d1b2e", "s": "#c98d6a", "j": "#4a3a7a", "P": CYAN, "l": "#22264a", "b": "#0b0c16"}
CUSTOMER_ROWS = ["..hhhh..", ".hhhhhh.", ".hhhhhh.", "..hhhh..", ".jjjjjj.", "jjjjjjjj", "jjjjjjjj", "jjjjjjjj"]
CUSTOMER_COL = {"h": "#3a2a24", "j": "#2f7a7a"}


def walker(x0, x1, y, s, dur, rng):
    """Umbrella person walking right with a two-frame step."""
    body = sprite(PERSON_ROWS, PERSON_COL, 0, 0, s)
    fa = sprite(PERSON_A, PERSON_COL, 0, len(PERSON_ROWS) * s, s)
    fb = sprite(PERSON_B, PERSON_COL, 0, len(PERSON_ROWS) * s, s)
    h = (len(PERSON_ROWS) + 3) * s
    return (f'<g>{body}<g>{fa}<animate attributeName="opacity" values="1;0" dur="0.6s" calcMode="discrete" repeatCount="indefinite"/></g>'
            f'<g opacity="0">{fb}<animate attributeName="opacity" values="0;1" dur="0.6s" calcMode="discrete" repeatCount="indefinite"/></g>'
            f'<animateTransform attributeName="transform" type="translate" values="{x0},{y - h};{x1},{y - h}" dur="{dur}s" '
            f'begin="-{rng.uniform(0, dur):.1f}s" repeatCount="indefinite"/></g>')


def delivery_robot(x0, x1, y, s, dur, begin):
    h = len(ROBOT_ROWS) * s
    light = (f'<rect x="{9 * s}" y="{-4 * s}" width="{s}" height="{4 * s}" fill="#8a8fa8"/>'
             f'<rect x="{9 * s}" y="{-5 * s}" width="{s}" height="{s}" fill="{MAGENTA}">'
             f'<animate attributeName="opacity" values="1;0.2;1" dur="1.4s" repeatCount="indefinite"/></rect>')
    bob = (f'<animateTransform attributeName="transform" type="translate" values="0,0;0,-{s};0,0" dur="0.5s" '
           f'calcMode="discrete" repeatCount="indefinite"/>')
    return (f'<g><g>{sprite(ROBOT_ROWS, ROBOT_COL, 0, 0, s)}{light}{bob}</g>'
            f'<animateTransform attributeName="transform" type="translate" values="{x0},{y - h};{x1},{y - h}" dur="{dur}s" '
            f'begin="{begin}s" repeatCount="indefinite"/></g>')


def cat(x, y, s):
    h = len(CAT_ROWS) * s
    eyes_blink = (f'<rect x="{x + s}" y="{y - h + 3 * s}" width="{3 * s}" height="{s}" fill="#6a7090" opacity="0">'
                  f'<animate attributeName="opacity" values="0;0;1;0" keyTimes="0;0.92;0.95;1" dur="5s" repeatCount="indefinite"/></rect>')
    tail_a = f'<path d="M{x + 7 * s},{y - h + 5 * s}h{s}v{3 * s}h-{s}z" fill="#6a7090"/>'
    tail_b = f'<path d="M{x + 7 * s},{y - h + 7 * s}h{2 * s}v{s}h-{2 * s}z" fill="#6a7090"/>'
    return (sprite(CAT_ROWS, CAT_COL, x, y - h, s) + eyes_blink
            + f'<g>{tail_a}<animate attributeName="opacity" values="1;0" dur="2.4s" calcMode="discrete" repeatCount="indefinite"/></g>'
            + f'<g opacity="0">{tail_b}<animate attributeName="opacity" values="0;1" dur="2.4s" calcMode="discrete" repeatCount="indefinite"/></g>')


def windows(rng, x0, x1, top, bottom, lit=0.3):
    out = []
    for wx in range(x0 + 8, x1 - 10, 14):
        for wy in range(top + 10, bottom - 12, 16):
            if rng.random() < lit:
                c = rng.choices([AMBER, CYAN, MAGENTA, "#ffe3a8"], [5, 2, 1, 2])[0]
                anim = ""
                if rng.random() < 0.08:
                    anim = (f'<animate attributeName="opacity" values="0.85;0.85;0;0;0.85" keyTimes="0;0.5;0.52;0.9;1" '
                            f'dur="{rng.uniform(8, 16):.1f}s" begin="-{rng.uniform(0, 8):.1f}s" repeatCount="indefinite"/>')
                out.append(f'<rect x="{wx}" y="{wy}" width="6" height="8" fill="{c}" opacity="0.85">{anim}</rect>')
            else:
                out.append(f'<rect x="{wx}" y="{wy}" width="6" height="8" fill="#1b2147"/>')
    return "".join(out)


def rain(rng, w, h, n):
    out = []
    for _ in range(n):
        x = rng.uniform(0, w + 80)
        d = rng.uniform(0.8, 1.3)
        out.append(f'<line x1="0" y1="0" x2="-2" y2="9" stroke="#9fb4ff" stroke-width="1" opacity="0.22">'
                   f'<animateMotion path="M{x:.0f},-20 L{x - 50:.0f},{h + 10}" dur="{d:.2f}s" begin="-{rng.uniform(0, d):.2f}s" '
                   f'repeatCount="indefinite"/></line>')
    return f'<g shape-rendering="geometricPrecision">{"".join(out)}</g>'


SAKURA = ["#ffd0e6", "#ff9fcd", "#ff6fb3", "#d94a92"]


def sakura_tree(rng, bx, by, s=1.0, p=4):
    blobs = [(0, -62, 26), (-24, -52, 20), (24, -54, 21), (-10, -78, 18), (14, -76, 19), (0, -44, 18)]
    cells = {}
    for cx0, cy0, r0 in blobs:
        cx0, cy0, r0 = cx0 * s, cy0 * s, r0 * s
        for gx in range(int((cx0 - r0) // p) - 1, int((cx0 + r0) // p) + 2):
            for gy in range(int((cy0 - r0) // p) - 1, int((cy0 + r0) // p) + 2):
                cx, cy = gx * p + p / 2, gy * p + p / 2
                if ((cx - cx0) ** 2 + (cy - cy0) ** 2) ** 0.5 < r0 - rng.uniform(0, p * 1.2):
                    shade = (cx - cx0) * 0.6 + (cy - cy0)
                    lvl = 0 if shade < -r0 * 0.45 else 1 if shade < 0 else 2 if shade < r0 * 0.5 else 3
                    cells[(gx, gy)] = min(cells.get((gx, gy), 3), lvl)
    paths = [[] for _ in SAKURA]
    for (gx, gy), lvl in cells.items():
        paths[lvl].append(f"M{bx + gx * p},{by + gy * p}h{p}v{p}h-{p}z")
    canopy = "".join(f'<path d="{"".join(v)}" fill="{SAKURA[i]}"/>' for i, v in enumerate(paths) if v)
    trunk = (f'<rect x="{bx - 4}" y="{by - 40 * s:.0f}" width="8" height="{40 * s:.0f}" fill="#3b1f3d"/>'
             f'<rect x="{bx - 14}" y="{by - 6}" width="28" height="10" fill="#2a2f55"/>')
    petals = "".join(
        f'<rect width="3" height="3" fill="{SAKURA[1]}"><animateMotion path="M{bx + rng.uniform(-30, 30):.0f},{by - 70 * s:.0f} '
        f'q30,30 {rng.uniform(20, 70):.0f},{70 * s:.0f}" dur="{rng.uniform(5, 8):.1f}s" begin="-{rng.uniform(0, 6):.1f}s" '
        f'repeatCount="indefinite"/></rect>' for _ in range(5))
    return trunk + canopy + petals


# ================================================================= HEADER
def header():
    rng = random.Random(3)
    W, H, STREET = 1000, 356, 292
    b = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']

    # far skyline
    x = -10
    while x < W:
        bw = rng.randint(34, 70)
        top = rng.randint(40, 150)
        b.append(f'<rect x="{x}" y="{top}" width="{bw}" height="{STREET - top}" fill="#141a3a"/>')
        for wx in range(x + 6, x + bw - 6, 12):
            for wy in range(top + 8, STREET - 40, 14):
                if rng.random() < 0.08:
                    b.append(f'<rect x="{wx}" y="{wy}" width="4" height="6" fill="{rng.choice([AMBER, CYAN])}" opacity="0.35"/>')
        if top < 70 and rng.random() < 0.7:
            b.append(f'<rect x="{x + bw // 2}" y="{top - 18}" width="2" height="18" fill="#2a3160"/>'
                     f'<rect x="{x + bw // 2 - 1}" y="{top - 22}" width="4" height="4" fill="#ff3b5c">'
                     f'<animate attributeName="opacity" values="1;0.15;1" dur="{rng.uniform(2.5, 4):.1f}s" repeatCount="indefinite"/></rect>')
        x += bw + rng.randint(-6, 6)

    # hover car crossing the sky now and then
    car = sprite(CAR_ROWS, CAR_COL, 0, 0, 3)
    b.append(f'<g><polygon points="60,9 140,0 140,26" fill="#fff3b0" opacity="0.08" shape-rendering="geometricPrecision"/>{car}'
             f'<animateTransform attributeName="transform" type="translate" values="-160,104;-160,104;1060,92" keyTimes="0;0.55;1" '
             f'dur="16s" begin="0s" repeatCount="indefinite"/></g>')

    # rooftop name sign
    name = "MOHAN CHANDRA S S"
    p = 6
    d_main, _ = pixel_text(name[:-1], 0, 0, p)
    _, nw = pixel_text(name, 0, 0, p)
    d_last, _ = pixel_text(" " * (len(name) - 1) + name[-1], 0, 0, p)
    nx = (W - nw) / 2
    bx0, bx1, by0, by1 = nx - 22, nx + nw + 22, 22, 22 + 7 * p + 30
    b.append(f'<rect x="{bx0 + 60}" y="{by1}" width="4" height="60" fill="#2a3160"/>'
             f'<rect x="{bx1 - 64}" y="{by1}" width="4" height="60" fill="#2a3160"/>'
             f'<rect x="{bx0}" y="{by0}" width="{bx1 - bx0}" height="{by1 - by0}" fill="#0b0d1a" stroke="#2c355f" stroke-width="2"/>'
             f'<g transform="translate({nx},{by0 + 15})" filter="url(#glow)">'
             f'<path d="{d_main}" fill="#f2f6ff"/><path class="flicker" d="{d_last}" fill="#f2f6ff"/></g>')

    # mid buildings: (x0, x1, top)
    mids = [(0, 72, 150), (72, 312, 128), (312, 400, 176), (400, 470, 150), (470, 600, 204),
            (600, 732, 166), (732, 824, 140), (824, 904, 116), (904, 1000, 160)]
    for x0, x1, top in mids:
        b.append(f'<rect x="{x0}" y="{top}" width="{x1 - x0}" height="{STREET - top}" fill="#0d1029"/>'
                 f'<rect x="{x0}" y="{top}" width="{x1 - x0}" height="3" fill="#1d2350"/>')
        if (x0, x1) != (72, 312):
            b.append(windows(rng, x0, x1, top, STREET))

    # billboard with a slow marquee
    msg = "NPCS NOW 40% MORE OPINIONATED  -  "
    d_msg, mw = pixel_text(msg + msg, 0, 0, 3)
    _, one = pixel_text(msg, 0, 0, 3)
    b.append(f'<clipPath id="bb"><rect x="90" y="144" width="204" height="52"/></clipPath>'
             f'<rect x="86" y="140" width="212" height="60" fill="#06070f" stroke="{MAGENTA}" stroke-width="2" opacity="0.95"/>'
             f'<g clip-path="url(#bb)"><g filter="url(#glow)"><path d="{d_msg}" fill="{CYAN}">'
             f'<animateTransform attributeName="transform" type="translate" from="94,160" to="{94 - one - 18},160" dur="14s" '
             f'repeatCount="indefinite"/></path></g></g>'
             f'<rect x="120" y="200" width="4" height="22" fill="#2a3160"/><rect x="260" y="200" width="4" height="22" fill="#2a3160"/>'
             + windows(rng, 72, 312, 226, STREET, 0.35))

    # neon signs
    d_bar, bw_ = pixel_text("BAR", 0, 0, 3)
    b.append(f'<g class="flicker" filter="url(#glow)"><rect x="{412}" y="164" width="{bw_ + 14}" height="35" fill="#06070f" '
             f'stroke="{MAGENTA}" stroke-width="2"/><path transform="translate(419,171)" d="{d_bar}" fill="{MAGENTA}"/></g>')
    hotel = "".join(pixel_text(ch, 0, i * 26, 3)[0] for i, ch in enumerate("HOTEL"))
    b.append(f'<rect x="886" y="132" width="30" height="138" fill="#06070f" stroke="{CYAN}" stroke-width="2"/>'
             f'<path transform="translate(894,140)" d="{hotel}" fill="{CYAN}" filter="url(#glow)"/>')
    d_open, ow = pixel_text("OPEN", 0, 0, 2)
    b.append(f'<g filter="url(#glow)"><rect x="744" y="228" width="{ow + 12}" height="26" fill="#06070f" stroke="{AMBER}" stroke-width="2"/>'
             f'<path transform="translate(750,234)" d="{d_open}" fill="{AMBER}">'
             f'<animate attributeName="opacity" values="1;1;0.3;1" keyTimes="0;0.7;0.75;1" dur="4s" repeatCount="indefinite"/></path></g>')

    # neon haze over the street
    b.append(f'<rect x="0" y="200" width="{W}" height="{STREET - 200}" fill="url(#haze)"/>')

    # ramen stall
    d_ramen, rw = pixel_text("RAMEN", 0, 0, 2)
    stripes = "".join(f'<rect x="{606 + i * 12}" y="232" width="12" height="14" fill="{"#d8344f" if i % 2 == 0 else "#f3e6d0"}"/>'
                      for i in range(10))
    steam = "".join(
        f'<rect width="3" height="3" fill="#dfe6ff" opacity="0.6"><animateMotion path="M{652 + i * 8},262 q-4,-10 0,-22" '
        f'dur="2.2s" begin="-{i * 0.7:.1f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.6;0" dur="2.2s" begin="-{i * 0.7:.1f}s" repeatCount="indefinite"/></rect>'
        for i in range(3))
    vendor = sprite(VENDOR_ROWS, VENDOR_COL, 0, 0, 3)
    b.append(f'<rect x="604" y="214" width="{rw + 14}" height="18" fill="#06070f"/>'
             f'<path transform="translate(611,218)" d="{d_ramen}" fill="{AMBER}" filter="url(#glow)"/>'
             + stripes
             + f'<rect x="608" y="246" width="4" height="46" fill="#3b2a26"/><rect x="714" y="246" width="4" height="46" fill="#3b2a26"/>'
             f'<g>{vendor}<animateTransform attributeName="transform" type="translate" values="664,250;664,252" dur="0.9s" '
             f'calcMode="discrete" repeatCount="indefinite"/></g>'
             f'<rect x="604" y="268" width="118" height="24" fill="#5a3a2a"/><rect x="604" y="268" width="118" height="3" fill="#7a5238"/>'
             f'<rect x="646" y="262" width="18" height="6" fill="#e9e2d6"/>' + steam
             + f'<rect x="590" y="246" width="10" height="14" fill="#ff5a4f" filter="url(#glow)">'
             f'<animate attributeName="opacity" values="1;0.75;1" dur="2s" repeatCount="indefinite"/></rect>')

    # street
    b.append(f'<rect x="0" y="{STREET}" width="{W}" height="14" fill="#1b2040"/>'
             + "".join(f'<rect x="{i}" y="{STREET}" width="2" height="14" fill="#14183a"/>' for i in range(0, W, 40))
             + f'<rect x="0" y="{STREET + 14}" width="{W}" height="3" fill="#2a3160"/>'
             f'<rect x="0" y="{STREET + 17}" width="{W}" height="{H - STREET - 17}" fill="#090b18"/>'
             + "".join(f'<rect x="{i}" y="{STREET + 31}" width="24" height="3" fill="#1b2040"/>' for i in range(10, W, 64)))
    # reflections in the wet road
    for rx, rwid, col in [(86, 212, MAGENTA), (412, 40, MAGENTA), (604, 118, AMBER), (744, 50, AMBER), (886, 30, CYAN)]:
        b.append(f'<rect x="{rx}" y="{STREET + 19}" width="{rwid}" height="{H - STREET - 19}" fill="{col}" opacity="0.12" '
                 f'filter="url(#soft)"><animate attributeName="opacity" values="0.08;0.16;0.08" dur="3s" repeatCount="indefinite"/></rect>')

    # street life
    b.append(sakura_tree(rng, 520, STREET, 1.0))
    b.append(f'<rect x="770" y="{STREET - 20}" width="26" height="20" fill="#5a3a2a"/><rect x="770" y="{STREET - 20}" '
             f'width="26" height="3" fill="#7a5238"/>' + cat(772, STREET - 20, 3))
    b.append(sprite(PHONE_ROWS, PHONE_COL, 360, STREET - len(PHONE_ROWS) * 4, 4))
    b.append(f'<rect x="384" y="{STREET - 62}" width="14" height="16" fill="{CYAN}" opacity="0.18" filter="url(#soft)">'
             f'<animate attributeName="opacity" values="0.18;0.3;0.18" dur="2.5s" repeatCount="indefinite"/></rect>')
    b.append(f'<rect x="688" y="{STREET - 14}" width="28" height="4" fill="#3b2a26"/><rect x="700" y="{STREET - 10}" width="4" height="10" fill="#3b2a26"/>'
             + sprite(CUSTOMER_ROWS, CUSTOMER_COL, 686, STREET - 14 - len(CUSTOMER_ROWS) * 4 + 8, 4))
    b.append(walker(-60, 1060, STREET + 2, 4, 50, rng))
    b.append(delivery_robot(1040, -60, STREET + 2, 4, 32, 0))
    b.append(rain(rng, W, H, 55))

    defs = (GLOW + f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG0}"/>'
            f'<stop offset="1" stop-color="{BG1}"/></linearGradient>'
            f'<linearGradient id="haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{MAGENTA}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{MAGENTA}" stop-opacity="0.14"/></linearGradient>')
    return svg(W, H, "".join(b), defs, FLICKER)


# ================================================================= FOOTER
def footer():
    rng = random.Random(9)
    W, H, STREET = 1000, 130, 96
    b = [f'<rect width="{W}" height="{H}" fill="{BG0}"/>']
    x = 0
    for bw in [90, 140, 110, 300, 120, 100, 140]:
        b.append(f'<rect x="{x}" y="0" width="{bw}" height="{STREET}" fill="#0d1029"/>'
                 f'<rect x="{x + bw - 2}" y="0" width="2" height="{STREET}" fill="#070912"/>')
        x += bw
    b.append(windows(rng, 0, 380, 0, STREET, 0.25) + windows(rng, 680, 1000, 0, STREET, 0.25))
    d, tw = pixel_text("THANKS FOR STOPPING BY", 0, 0, 3)
    tx = (W - tw) / 2
    b.append(f'<rect x="{tx - 16}" y="22" width="{tw + 32}" height="44" fill="#06070f" stroke="{CYAN}" stroke-width="2"/>'
             f'<path transform="translate({tx},33)" d="{d}" fill="{CYAN}" filter="url(#glow)"/>')
    b.append(f'<rect x="0" y="{STREET}" width="{W}" height="12" fill="#1b2040"/><rect x="0" y="{STREET + 12}" width="{W}" '
             f'height="3" fill="#2a3160"/><rect x="0" y="{STREET + 15}" width="{W}" height="{H - STREET - 15}" fill="#090b18"/>')
    b.append(f'<rect x="880" y="{STREET - 20}" width="26" height="20" fill="#5a3a2a"/>' + cat(882, STREET - 20, 3))
    b.append(delivery_robot(-60, 1060, STREET + 2, 3, 24, 0))
    b.append(rain(rng, W, H, 25))
    return svg(W, H, "".join(b), GLOW, "")


# ================================================================= CARDS
CARD_DEFS = (GLOW + '<linearGradient id="cardbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#151a3c"/>'
             '<stop offset="1" stop-color="#211544"/></linearGradient>')


def backdrop(w, h, uid, accent, rng):
    """Subtle themed backdrop: accent glow, a low skyline, faint rain and a few drifting petals."""
    out = [f'<circle cx="{w - 60}" cy="10" r="120" fill="{accent}" opacity="0.13" filter="url(#soft)"/>']
    x = 0
    while x < w:
        bw = rng.randint(18, 46)
        bh = rng.randint(8, 22)
        out.append(f'<rect x="{x}" y="{h - bh}" width="{bw}" height="{bh}" fill="#0c0f26" opacity="0.9"/>')
        if bh > 14 and rng.random() < 0.5:
            out.append(f'<rect x="{x + bw // 2}" y="{h - bh + 5}" width="3" height="4" fill="{rng.choice([AMBER, accent])}" opacity="0.5"/>')
        x += bw + rng.randint(0, 3)
    for _ in range(max(6, w // 60)):
        xx, d = rng.uniform(0, w + 40), rng.uniform(1.0, 1.6)
        out.append(f'<line x1="0" y1="0" x2="-2" y2="8" stroke="#9fb4ff" opacity="0.13" shape-rendering="geometricPrecision">'
                   f'<animateMotion path="M{xx:.0f},-10 L{xx - 30:.0f},{h + 10}" dur="{d:.2f}s" begin="-{rng.uniform(0, d):.2f}s" '
                   f'repeatCount="indefinite"/></line>')
    for _ in range(3 if w < 500 else 5):
        xx, d = rng.uniform(0, w), rng.uniform(9, 14)
        out.append(f'<rect width="3" height="3" fill="{SAKURA[1]}" opacity="0.75"><animateMotion '
                   f'path="M{xx:.0f},-6 q40,{h * 0.4:.0f} {rng.uniform(30, 90):.0f},{h + 12}" dur="{d:.1f}s" '
                   f'begin="-{rng.uniform(0, d):.1f}s" repeatCount="indefinite"/></rect>')
    return "".join(out)


def card_body(w, h, icon, title, lines, accent, uid, rng):
    tx = 24 + 96 + 26
    ty = h / 2 - 12 - (len(lines) - 1) * 11
    text = (f'<rect x="{tx}" y="{ty - 13}" width="6" height="6" fill="{accent}"/>'
            f'<text x="{tx + 14}" y="{ty}" style="font: 600 20px {SANS}; fill: {TEXT}">{title}</text>'
            + "".join(f'<text x="{tx}" y="{h / 2 + 16 - (len(lines) - 1) * 11 + i * 22}" '
                      f'style="font: 400 14.5px {SANS}; fill: #b9c1d9">{t}</text>' for i, t in enumerate(lines)))
    shape = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14"/>'
    return (f'<clipPath id="c{uid}">{shape}</clipPath>'
            f'<g clip-path="url(#c{uid})"><rect width="{w}" height="{h}" fill="url(#cardbg)"/>{backdrop(w, h, uid, accent, rng)}</g>'
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="none" stroke="{accent}" stroke-opacity="0.45" stroke-width="1.5"/>'
            f'<rect x="24" y="{(h - 96) / 2}" width="96" height="96" rx="12" fill="{TILE}" stroke="{accent}" stroke-opacity="0.35"/>'
            f'<g transform="translate(32,{(h - 96) / 2 + 8})">{icon}</g>'
            f'<g shape-rendering="geometricPrecision">{text}</g>')


def card(spec, alt, uid, rng):
    w, h, fn, title, lines, accent = spec
    return svg(w, h, f'<title>{alt}</title>' + card_body(w, h, fn(), title, lines, accent, uid, rng), CARD_DEFS, "")


def card_row(left, right, alt, rng, gap=20):
    """Two 400px cards side by side in one 820px image, so edges line up with the wide card."""
    w, h = left[0], left[1]
    body = (f'<title>{alt}</title><g>{card_body(w, h, left[2](), left[3], left[4], left[5], "a", rng)}</g>'
            f'<g transform="translate({w + gap},0)">{card_body(w, h, right[2](), right[3], right[4], right[5], "b", rng)}</g>')
    return svg(2 * w + gap, h, body, CARD_DEFS, "")


FARMER_ROWS = ["..YYYYYY..", "YYYYYYYYYY", "...ssss...", "...sdsd...", "...ssss...", "..GGGGGG..", ".GGGGGGGG.",
               "sGGGGGGGGs", ".GGGGGGGG.", "..bb..bb..", "..bb..bb..", "..kk..kk.."]
FARMER_COL = {"Y": "#e8c35a", "s": "#d9a074", "d": "#2a2233", "G": "#4f8a4a", "b": "#6b4a2f", "k": "#2a1d14"}
ADVISER_ROWS = ["...PPPP...", "..PPPPPP..", "...ssss...", "...dsds...", "...ssss...", "..RRRRRR..", ".RRAAAARR.",
                "sRRRAARRRs", ".RRRAARRR.", ".RRRRRRRR.", ".RRRRRRRR.", "..kk..kk.."]
ADVISER_COL = {"P": "#3b2a6b", "s": "#d9a074", "d": "#2a2233", "R": "#7a4fc0", "A": AMBER, "k": "#2a1d14"}


def bubble(x, y, w, text, tail_x, begin):
    return (f'<g opacity="1"><rect x="{x}" y="{y}" width="{w}" height="30" rx="6" fill="#f2f4ff"/>'
            f'<path d="M{tail_x},{y + 30}h10l-5,8z" fill="#f2f4ff"/>'
            f'<text x="{x + w / 2}" y="{y + 20}" text-anchor="middle" style="font: 600 13px {SANS}; fill: #1a1d33" '
            f'shape-rendering="geometricPrecision">{text}</text>'
            f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{begin};{begin + 0.04};0.92;1" dur="9s" '
            f'repeatCount="indefinite"/></g>')


def anima_card():
    rng = random.Random(17)
    W, H, accent = 820, 200, CYAN
    shape = f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/>'
    left = (f'<text x="28" y="44" style="font: 700 12px {SANS}; fill: {accent}; letter-spacing: 2px">CURRENTLY BUILDING</text>'
            f'<text x="28" y="82" style="font: 700 28px {SANS}; fill: {TEXT}">Anima</text>'
            f'<text x="28" y="114" style="font: 400 14.5px {SANS}; fill: #b9c1d9">An engine that decides what each game</text>'
            f'<text x="28" y="136" style="font: 400 14.5px {SANS}; fill: #b9c1d9">character knows, how they behave and</text>'
            f'<text x="28" y="158" style="font: 400 14.5px {SANS}; fill: #b9c1d9">what they\'re allowed to say.</text>'
            f'<text x="28" y="184" style="font: 600 13px {SANS}; fill: {accent}">View on GitHub &#8594;</text>')
    s = 4
    fy = H - 30
    npcs = (f'<rect x="430" y="{fy}" width="370" height="4" fill="#2a3160"/>'
            f'<g>{sprite(FARMER_ROWS, FARMER_COL, 0, 0, s)}<animateTransform attributeName="transform" type="translate" '
            f'values="520,{fy - 48};520,{fy - 50}" dur="1.2s" calcMode="discrete" repeatCount="indefinite"/></g>'
            f'<g>{sprite(ADVISER_ROWS, ADVISER_COL, 0, 0, s)}<animateTransform attributeName="transform" type="translate" '
            f'values="690,{fy - 48};690,{fy - 50}" dur="1.5s" calcMode="discrete" repeatCount="indefinite"/></g>'
            f'<text x="615" y="40" text-anchor="middle" style="font: 500 13px {SANS}; fill: #8f98b5" '
            f'shape-rendering="geometricPrecision">You ask both: "What are the king\'s war plans?"</text>'
            + bubble(456, 64, 150, "I just grow turnips.", 532, 0.08)
            + bubble(634, 64, 150, "Not for your ears.", 702, 0.3))
    body = (f'<title>Currently building Anima: an engine that decides what each game character knows, how they behave '
            f'and what they are allowed to say.</title>'
            f'<clipPath id="ca">{shape}</clipPath><g clip-path="url(#ca)"><rect width="{W}" height="{H}" fill="url(#cardbg)"/>'
            f'{backdrop(W, H, "a", accent, rng)}</g>'
            f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="{accent}" stroke-opacity="0.45" stroke-width="1.5"/>'
            f'<g shape-rendering="geometricPrecision">{left}</g>{npcs}')
    return svg(W, H, body, CARD_DEFS, "")


S5 = 5  # icon pixel size: a 16x16 grid -> 80px


def icon_gamepad():
    rows = ["................", "................", "................", "..BBBBBBBBBBBB..", ".BLLLLLLLLLLLLB.",
            "BBBWBBBBBBBBaBBB", "BBWWWBBBBBBdBbBB", "BBBWBBBBBBBBcBBB", "BBBBBBBBBBBBBBBB", "BBBBBBB..BBBBBBB",
            ".BBBB......BBBB.", "..BB........BB.."]
    col = {"B": "#39407a", "L": "#4b549a", "W": "#c9d1f0"}
    out = sprite(rows, col, 0, 8, S5)
    for i, (ch, c) in enumerate([("a", CYAN), ("b", MAGENTA), ("c", AMBER), ("d", "#5be38a")]):
        out += (f'<g>{sprite(rows, {ch: c}, 0, 8, S5)}<animate attributeName="opacity" values="0.35;1;0.35;0.35" '
                f'keyTimes="0;0.12;0.25;1" dur="3.2s" begin="{i * 0.8}s" repeatCount="indefinite"/></g>')
    return out


def icon_gear():
    top = ["......TTTT......", "......TTTT......", "..TT.TTTTTT.TT..", "..TTTTTTTTTTTT..", "...TTTTTTTTTT...",
           "...TTTT..TTTT...", "TTTTTT....TTTTTT", "TTTTT......TTTTT"]
    rows = top + top[::-1]
    shade = [r.replace("T", "S") if i >= 8 else r for i, r in enumerate(rows)]
    return (f'<g>{sprite(shade, {"T": "#5a64b0", "S": "#454e94"}, 0, 0, S5)}'
            f'<animateTransform attributeName="transform" type="rotate" from="0 40 40" to="360 40 40" dur="10s" '
            f'repeatCount="indefinite"/></g>'
            f'<rect x="35" y="35" width="10" height="10" fill="{CYAN}"><animate attributeName="opacity" values="0.4;1;0.4" '
            f'dur="2s" repeatCount="indefinite"/></rect>')


def icon_chip():
    rows = ["................", "...p.p.p.p.p....", "...p.p.p.p.p....", ".pBBBBBBBBBBBp..", "..BLLLLLLLLLB...",
            ".pBLLLLLLLLLBp..", "..BLLLccccLLB...", ".pBLLLccccLLBp..", "..BLLLccccLLB...", ".pBLLLccccLLBp..",
            "..BLLLLLLLLLB...", ".pBLLLLLLLLLBp..", "..BBBBBBBBBBB...", "...p.p.p.p.p....", "...p.p.p.p.p....",
            "................"]
    col = {"p": "#8a8fa8", "B": "#4b549a", "L": "#262c5a"}
    return (f'<g transform="translate({S5},0)">{sprite(rows, col, 0, 0, S5)}'
            f'<g>{sprite(rows, {"c": CYAN}, 0, 0, S5)}<animate attributeName="opacity" values="0.4;1;0.4" dur="2.6s" '
            f'repeatCount="indefinite"/></g></g>')


def icon_wave():
    out = []
    heights = [[2, 6, 3, 8, 2], [4, 10, 6, 12, 4], [6, 4, 12, 6, 8], [3, 8, 5, 10, 3], [2, 5, 9, 4, 2]]
    for i, hs in enumerate(heights):
        x = 1 + i * 3
        vals_h = ";".join(str(h * S5) for h in hs + hs[:1])
        vals_y = ";".join(str((8 - h // 2) * S5) for h in hs + hs[:1])
        c = CYAN if i % 2 == 0 else MAGENTA
        out.append(f'<rect x="{x * S5}" width="{2 * S5}" fill="{c}" y="{(8 - hs[0] // 2) * S5}" height="{hs[0] * S5}">'
                   f'<animate attributeName="height" values="{vals_h}" dur="1.6s" calcMode="discrete" repeatCount="indefinite"/>'
                   f'<animate attributeName="y" values="{vals_y}" dur="1.6s" calcMode="discrete" repeatCount="indefinite"/></rect>')
    return "".join(out)


def icon_robot():
    rows = ["................", ".......a........", ".......s........", "...HHHHHHHHHH...", "..HHHHHHHHHHHH..",
            "..HDDDDDDDDDDH..", "..HDeeDDDDeeDH..", "..HDeeDDDDeeDH..", "..HDDDDDDDDDDH..", "..HDDDmmmmDDDH..",
            "..HHHHHHHHHHHH..", ".EHHHHHHHHHHHHE.", "....HHHHHHHH....", "...GGGGGGGGGG...", "...GGGGGGGGGG...",
            "................"]
    col = {"s": "#8a8fa8", "H": "#c8cfe6", "D": "#0b0d17", "m": "#3a4170", "E": "#8a8fa8", "G": "#4b549a"}
    eyes = sprite(rows, {"e": CYAN}, 0, 0, S5)
    return (sprite(rows, col, 0, 0, S5)
            + f'<g>{eyes}<animate attributeName="opacity" values="1;1;0;1" keyTimes="0;0.9;0.94;1" dur="4s" repeatCount="indefinite"/></g>'
            + f'<g>{sprite(rows, {"a": MAGENTA}, 0, 0, S5)}<animate attributeName="opacity" values="1;0.25;1" dur="1.8s" '
            f'repeatCount="indefinite"/></g>')


CARDS = {
    "games": (820, 150, icon_gamepad, "AI in Games",
              ["Game characters that remember you, react to what you do and stay in character.",
               "My favourite place to put AI."], MAGENTA),
    "automation": (400, 150, icon_gear, "Automation", ["If I've done it twice, a script", "does it the third time."], AMBER),
    "offline": (400, 150, icon_chip, "Offline AI", ["Small models that run on your", "own machine. No cloud bill."], CYAN),
    "voice": (400, 150, icon_wave, "Voice AI", ["Speech in, speech out,", "fast enough to feel natural."], MAGENTA),
    "robotics": (400, 150, icon_robot, "Robotics", ["Mapping, perception and control.", "Simulated first, then built."], CYAN),
}

if __name__ == "__main__":
    open(f"{OUT}/header.svg", "w", encoding="utf-8").write(header())
    open(f"{OUT}/footer.svg", "w", encoding="utf-8").write(footer())
    def alt(k):
        return f"{CARDS[k][3]}: {' '.join(CARDS[k][4])}"

    rng = random.Random(21)
    open(f"{OUT}/games.svg", "w", encoding="utf-8").write(card(CARDS["games"], alt("games"), "g", rng))
    for name, (a, b) in {"row1": ("automation", "offline"), "row2": ("voice", "robotics")}.items():
        open(f"{OUT}/{name}.svg", "w", encoding="utf-8").write(card_row(CARDS[a], CARDS[b], f"{alt(a)} {alt(b)}", rng))
    open(f"{OUT}/anima.svg", "w", encoding="utf-8").write(anima_card())
    print(sorted(os.listdir(OUT)))
