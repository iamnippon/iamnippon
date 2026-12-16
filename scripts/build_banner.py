#!/usr/bin/env python3
"""
Builds assets/header-animation.svg: an animated, futuristic GitHub profile banner.

Pure Python 3, no dependencies:
    python3 scripts/build_banner.py            # writes assets/header-animation.svg

Only plain SVG + CSS/SMIL animation is used, so the banner keeps animating
inside GitHub's <img> sandbox (no scripts, no external fonts or images).
The name is drawn as geometric neon strokes rather than set in a font, so it
looks the same on every OS.
"""
import math
import random
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/header-animation.svg"

W, H, CARD_R = 1200, 340, 22

# ── palette ────────────────────────────────────────────────────────────────
BG_TOP, BG_BOT = "#0a1226", "#03050d"
CYAN, CYAN_L, ICE = "#22d3ee", "#67e8f9", "#e8fcff"
BLUE = "#60a5fa"
VIOLET, VIOLET_L = "#8b5cf6", "#a78bfa"
PINK = "#f472b6"
GREEN = "#34d399"
MUTED = "#7d8fb0"
TEXT = "#dbe6f5"
MONO = ("ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,"
        "'Liberation Mono','DejaVu Sans Mono',monospace")

rnd = random.Random(1216)


def n(v, p=2):
    """Compact number formatting."""
    s = f"{v:.{p}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def poly(points, closed=False):
    d = "M" + " L".join(f"{n(x)} {n(y)}" for x, y in points)
    return d + (" Z" if closed else "")


# ── layout ─────────────────────────────────────────────────────────────────
TX = 72.0                 # left text column x
Y_STATUS = 66.0           # status line baseline
HC = 58.0                 # name cap height
SW = 9.4                  # name stroke width
CH = 0.24 * HC            # chamfer on bowls
CB = 0.19 * HC            # chamfer on P/R bowls
TRACK = 0.20 * HC         # letter spacing
NY1 = 90.0                # top of line 1 ("NIPPON")
NY2 = NY1 + HC + 18       # top of line 2 ("CHOWDHURY")
Y_TYPE = NY2 + HC + 42    # typewriter baseline
Y_CHIPS = Y_TYPE + 20     # chips top

OX, OY, R = 935.0, 150.0, 74.0     # AI-core sphere
TILT = math.radians(21)            # viewer elevation above the sphere
T_ROT = 28.0                       # seconds per sphere revolution

# floor perspective: y = HOR + K / z ; x = OX + u * F / z
HOR, Z0 = 180.0, 395.0
K = (300.0 - HOR) * Z0             # phone centre (z = Z0) lands on y = 300
F = Z0


def proj(u, z):
    return OX + u * F / z, HOR + K / z


# ── name glyphs (geometric, chamfered, stroke based) ───────────────────────
WID = {"I": SW, "N": .80 * HC, "P": .74 * HC, "O": .86 * HC, "C": .76 * HC,
       "H": .80 * HC, "W": 1.16 * HC, "D": .82 * HC, "U": .80 * HC,
       "R": .78 * HC, "Y": .84 * HC}


def glyph(ch, x0, y0):
    """Centre-line strokes for one letter; returns a list of (points, closed)."""
    a = SW / 2
    w = WID[ch]
    L, R_ = x0 + a, x0 + w - a
    T, B = y0 + a, y0 + HC - a
    top, bot = y0, y0 + HC
    M = y0 + HC / 2
    Mp = y0 + HC * 0.56
    c, cb = CH, CB
    s = []
    if ch == "I":
        s.append(([(L, top), (L, bot)], False))
    elif ch == "N":
        s += [([(L, bot), (L, top)], False), ([(L, T), (R_, B)], False),
              ([(R_, top), (R_, bot)], False)]
    elif ch == "P":
        s += [([(L, bot), (L, top)], False),
              ([(L, T), (R_, T), (R_, Mp - cb), (R_ - cb, Mp), (L, Mp)], False)]
    elif ch == "R":
        s += [([(L, bot), (L, top)], False),
              ([(L, T), (R_, T), (R_, Mp - cb), (R_ - cb, Mp), (L, Mp)], False),
              ([(R_ - cb, Mp), (R_, Mp + cb), (R_, bot)], False)]
    elif ch == "O":
        s.append(([((L + c + R_) / 2, T), (R_, T), (R_, B - c), (R_ - c, B), (L, B), (L, T + c), (L + c, T)], True))
    elif ch == "C":
        s.append(([(x0 + w, T), (L + c, T), (L, T + c), (L, B), (x0 + w, B)], False))
    elif ch == "D":
        s += [([(L, bot), (L, top)], False),
              ([(L, T), (R_, T), (R_, B - c), (R_ - c, B), (L, B)], False)]
    elif ch == "H":
        s += [([(L, top), (L, bot)], False), ([(R_, top), (R_, bot)], False),
              ([(L, M), (R_, M)], False)]
    elif ch == "U":
        s.append(([(L, top), (L, B), (R_ - c, B), (R_, B - c), (R_, top)], False))
    elif ch == "W":
        xm = x0 + w / 2
        s += [([(L, top), (L, B), (R_ - c, B), (R_, B - c), (R_, top)], False),
              ([(xm, B), (xm, y0 + HC * .34)], False)]
    elif ch == "Y":
        xm = x0 + w / 2
        my = y0 + HC * .50
        cy = c * .8
        s += [([(L, top), (L, my - cy), (L + cy, my), (R_ - cy, my), (R_, my - cy), (R_, top)], False),
              ([(xm, my), (xm, bot)], False)]
    return s


def layout(word, x, y):
    out = []
    for ch in word:
        out.append((ch, x, y))
        x += WID[ch] + TRACK
    return out, x - TRACK


line1, end1 = layout("NIPPON", TX, NY1)
line2, end2 = layout("CHOWDHURY", TX, NY2)
LETTERS = line1 + line2
NAME_RIGHT = max(end1, end2)


# ── assemble ───────────────────────────────────────────────────────────────
defs, css, body = [], [], []

EASE_SINE = "cubic-bezier(.37,0,.63,1)"

css.append(f"""
text{{font-family:{MONO}}}
.draw{{animation:draw 1.25s cubic-bezier(.65,0,.25,1) both}}
@keyframes draw{{from{{stroke-dasharray:1 2;stroke-dashoffset:1.02}}99.9%{{stroke-dasharray:1 2;stroke-dashoffset:0}}to{{stroke-dasharray:none;stroke-dashoffset:0}}}}
.rise{{animation:rise 3.4s linear infinite}}
@keyframes rise{{0%{{transform:translateY(0);opacity:0}}12%{{opacity:.95}}80%{{opacity:.55}}100%{{transform:translateY(-150px);opacity:0}}}}
.fadein{{animation:fadein 1.4s ease-out both}}
@keyframes fadein{{from{{opacity:0}}}}
.breathe{{animation:breathe 5s ease-in-out infinite}}
@keyframes breathe{{50%{{opacity:.5}}}}
.flicker{{animation:flicker 9s linear infinite}}
@keyframes flicker{{0%,61%,63.5%,66%,100%{{opacity:1}}62%,65%{{opacity:.6}}}}
.spin{{transform-box:fill-box;transform-origin:center;animation:spin 40s linear infinite}}
.rev{{animation-direction:reverse}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.bob{{animation:bob 7s ease-in-out infinite}}
@keyframes bob{{50%{{transform:translateY(-6px)}}}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 3.2s ease-in-out infinite}}
@keyframes pulse{{50%{{transform:scale(1.18);opacity:.75}}}}
.ping{{transform-box:fill-box;transform-origin:center;animation:ping 2.4s cubic-bezier(.2,.6,.3,1) infinite}}
@keyframes ping{{from{{transform:scale(.6);opacity:.9}}to{{transform:scale(2.6);opacity:0}}}}
.ripple{{transform-box:fill-box;transform-origin:center;animation:ripple 4.5s cubic-bezier(.25,.6,.35,1) infinite}}
@keyframes ripple{{from{{transform:scale(.45);opacity:.85}}to{{transform:scale(3.6);opacity:0}}}}
.beam{{animation:beam 2.6s ease-in-out infinite}}
@keyframes beam{{0%,100%{{opacity:.15}}50%{{opacity:.6}}}}
.tw{{animation:tw 4s ease-in-out infinite}}
@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:.9}}}}
.scanband{{animation:scanband 9s linear infinite}}
@keyframes scanband{{from{{transform:translateY(-140px)}}to{{transform:translateY({H + 20}px)}}}}
.chip{{animation:chip 6s ease-in-out infinite}}
@keyframes chip{{0%,22%,100%{{stroke-opacity:.35}}9%{{stroke-opacity:1}}}}
.border-run{{animation:border-run 12s linear infinite}}
.tw-static{{display:none}}
""")

# ── defs: gradients, patterns, masks, clips ────────────────────────────────
defs.append(f"""
<clipPath id="card"><rect width="{W}" height="{H}" rx="{CARD_R}"/></clipPath>
<linearGradient id="gBg" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{BG_TOP}"/><stop offset="1" stop-color="{BG_BOT}"/>
</linearGradient>
<radialGradient id="gOrbGlow">
  <stop offset="0" stop-color="{CYAN}" stop-opacity=".22"/>
  <stop offset=".35" stop-color="{BLUE}" stop-opacity=".10"/>
  <stop offset=".7" stop-color="{VIOLET}" stop-opacity=".05"/>
  <stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="gLeftGlow">
  <stop offset="0" stop-color="{VIOLET}" stop-opacity=".16"/>
  <stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
</radialGradient>
<linearGradient id="gName" gradientUnits="userSpaceOnUse" x1="{n(TX)}" y1="{n(NY1)}" x2="{n(NAME_RIGHT)}" y2="{n(NY2 + HC)}">
  <stop offset="0" stop-color="#a5f3fc"/>
  <stop offset=".35" stop-color="{CYAN_L}"/>
  <stop offset=".68" stop-color="{VIOLET_L}"/>
  <stop offset="1" stop-color="{PINK}"/>
</linearGradient>
<linearGradient id="gRing" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{CYAN_L}"/><stop offset="1" stop-color="{VIOLET_L}"/>
</linearGradient>
<radialGradient id="gSphere" cx=".5" cy=".5" r=".5">
  <stop offset="0" stop-color="#06101f" stop-opacity=".25"/>
  <stop offset=".72" stop-color="#071428" stop-opacity=".55"/>
  <stop offset=".93" stop-color="{CYAN}" stop-opacity=".10"/>
  <stop offset="1" stop-color="{CYAN_L}" stop-opacity=".35"/>
</radialGradient>
<radialGradient id="gCore">
  <stop offset="0" stop-color="#ffffff" stop-opacity=".95"/>
  <stop offset=".22" stop-color="{CYAN_L}" stop-opacity=".75"/>
  <stop offset=".55" stop-color="{VIOLET}" stop-opacity=".22"/>
  <stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="gSpec" cx=".5" cy=".5" r=".5">
  <stop offset="0" stop-color="#ffffff" stop-opacity=".22"/>
  <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
</radialGradient>
<linearGradient id="gCone" gradientUnits="userSpaceOnUse" x1="0" y1="298" x2="0" y2="96">
  <stop offset="0" stop-color="{CYAN}" stop-opacity=".32"/>
  <stop offset=".55" stop-color="{CYAN}" stop-opacity=".08"/>
  <stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
</linearGradient>
<linearGradient id="gScreen" gradientUnits="userSpaceOnUse" x1="{n(OX - 90)}" y1="0" x2="{n(OX + 90)}" y2="0">
  <stop offset="0" stop-color="#0b2a3a"/>
  <stop offset=".5" stop-color="#1b6f86"/>
  <stop offset="1" stop-color="#0b2a3a"/>
</linearGradient>
<linearGradient id="gScan" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>
  <stop offset=".5" stop-color="{CYAN}" stop-opacity=".06"/>
  <stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
</linearGradient>
<linearGradient id="gBorder" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{CYAN_L}" stop-opacity=".55"/>
  <stop offset=".5" stop-color="{VIOLET_L}" stop-opacity=".25"/>
  <stop offset="1" stop-color="{PINK}" stop-opacity=".55"/>
</linearGradient>
<radialGradient id="gVignette" cx=".5" cy=".5" r=".75">
  <stop offset=".6" stop-color="#000" stop-opacity="0"/>
  <stop offset="1" stop-color="#000" stop-opacity=".55"/>
</radialGradient>
<pattern id="pGrid" width="30" height="30" patternUnits="userSpaceOnUse">
  <path d="M30 0H0V30" fill="none" stroke="#9fb4d8" stroke-opacity=".07" stroke-width="1"/>
</pattern>
<pattern id="pScan" width="4" height="4" patternUnits="userSpaceOnUse">
  <rect width="4" height="1" fill="#ffffff" fill-opacity=".022"/>
</pattern>
<radialGradient id="gGridFade" cx=".32" cy=".45" r=".7">
  <stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/>
</radialGradient>
<mask id="mGrid"><rect width="{W}" height="{H}" fill="url(#gGridFade)"/></mask>
<linearGradient id="gFloorV" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#000"/><stop offset=".45" stop-color="#555"/><stop offset="1" stop-color="#fff"/>
</linearGradient>
<linearGradient id="gFloorH" x1="0" y1="0" x2="1" y2="0">
  <stop offset=".36" stop-color="#000"/><stop offset=".62" stop-color="#fff"/>
</linearGradient>
<mask id="mFloorH"><rect width="{W}" height="{H}" fill="url(#gFloorH)"/></mask>
<mask id="mFloor"><rect y="{n(HOR + 30)}" width="{W}" height="{n(H - HOR - 30)}" fill="url(#gFloorV)" mask="url(#mFloorH)"/></mask>
""")

# ── background ─────────────────────────────────────────────────────────────
body.append(f'<rect width="{W}" height="{H}" fill="url(#gBg)"/>')
body.append(f'<ellipse cx="230" cy="120" rx="460" ry="240" fill="url(#gLeftGlow)"/>')
body.append(f'<circle cx="{n(OX)}" cy="{n(OY + 10)}" r="340" fill="url(#gOrbGlow)"/>')
body.append(f'<rect width="{W}" height="{H}" fill="url(#pGrid)" mask="url(#mGrid)"/>')

# stars
stars = ['<g fill="#cfe9ff">']
placed = 0
while placed < 34:
    x, y = rnd.uniform(20, W - 20), rnd.uniform(14, 250)
    if (x < 660 and y > Y_STATUS - 24) or (1040 < x and 40 < y < 112) or (720 < x < 840 and 170 < y < 240):
        continue  # keep text, callouts and the name area clean
    placed += 1
    r = rnd.choice([.6, .7, .8, 1.0, 1.2])
    stars.append(f'<circle class="tw" cx="{n(x)}" cy="{n(y)}" r="{r}" '
                 f'style="animation-duration:{n(rnd.uniform(2.5, 6.5))}s;animation-delay:-{n(rnd.uniform(0, 6))}s"/>')
stars.append("</g>")
body.append("".join(stars))

# ── perspective floor ──────────────────────────────────────────────────────
floor = [f'<g mask="url(#mFloor)" stroke="{CYAN}" stroke-width="1" fill="none">']
z_near, z_far = 300.0, 2600.0
lines = []
for i in range(-22, 23):
    u = i * 70.0
    x1, y1 = proj(u, z_near)
    x2, y2 = proj(u, z_far)
    lines.append(f"M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}")
floor.append(f'<path stroke-opacity=".30" d="{"".join(lines)}"/>')
hl = []
z = z_near
while z < z_far:
    _, y = proj(0, z)
    hl.append(f"M0 {n(y)}H{W}")
    z += 70.0 * (1 + (z - z_near) / 900)
floor.append(f'<path stroke-opacity=".30" d="{"".join(hl)}"/>')
floor.append("</g>")
body.append("".join(floor))

# ripples on the floor around the phone
for i in range(3):
    body.append(f'<ellipse class="ripple" cx="{n(OX)}" cy="301" rx="62" ry="17" fill="none" '
                f'stroke="{CYAN_L}" stroke-width="1.4" vector-effect="non-scaling-stroke" '
                f'style="animation-delay:-{n(i * 1.5)}s"/>')

# ── hologram light cone ────────────────────────────────────────────────────
cone_b, cone_t = 66.0, 118.0
body.append(f'<path d="M{n(OX - cone_b)} 297 L{n(OX + cone_b)} 297 L{n(OX + cone_t)} 96 L{n(OX - cone_t)} 96Z" '
            f'fill="url(#gCone)"/>')
beams = [f'<g stroke="{CYAN_L}" stroke-width="1">']
for i, k in enumerate(range(-3, 4)):
    xb, xt = OX + k * 19, OX + k * 31
    beams.append(f'<path class="beam" d="M{n(xb)} 295L{n(xt)} 104" stroke-opacity=".5" '
                 f'style="animation-delay:-{n(i * .37 % 2.6)}s"/>')
beams.append("</g>")
body.append("".join(beams))

# data particles rising from the phone into the core
parts = ['<g>']
for i in range(14):
    px = OX + rnd.uniform(-52, 52)
    py = rnd.uniform(276, 292)
    col = rnd.choice([CYAN_L, CYAN_L, ICE, VIOLET_L])
    parts.append(f'<circle class="rise" cx="{n(px)}" cy="{n(py)}" r="{n(rnd.uniform(1.1, 1.9))}" fill="{col}" '
                 f'style="animation-duration:{n(rnd.uniform(2.6, 4.2))}s;animation-delay:-{n(rnd.uniform(0, 4))}s"/>')
parts.append('</g>')
body.append("".join(parts))


# ── the phone (lying flat, projecting the hologram) ────────────────────────
def rounded_rect_plane(hw, hd, r, steps=6):
    """Rounded rectangle in floor-plane coords (u, depth), centred at z = Z0."""
    pts = []
    corners = [(hw - r, -hd + r, -90), (hw - r, hd - r, 0), (-hw + r, hd - r, 90), (-hw + r, -hd + r, 180)]
    for cx, cz, a0 in corners:
        for s in range(steps + 1):
            a = math.radians(a0 + 90 * s / steps)
            pts.append(proj(cx + r * math.cos(a), Z0 + cz + r * math.sin(a)))
    return pts


phone_top = rounded_rect_plane(98, 48, 16)
phone_side = [(x, y + 7) for x, y in phone_top]
screen = rounded_rect_plane(88, 39, 9)
body.append(f'<path d="{poly(phone_side, True)}" fill="#05080f" stroke="#1c2840" stroke-width="1"/>')
body.append(f'<path d="{poly(phone_top, True)}" fill="#0b1324" stroke="#33507a" stroke-width="1.2"/>')
body.append(f'<path d="{poly(screen, True)}" fill="url(#gScreen)" stroke="{CYAN_L}" stroke-opacity=".55" stroke-width="1" class="breathe"/>')
cam = proj(-93, Z0)
body.append(f'<circle cx="{n(cam[0])}" cy="{n(cam[1])}" r="1.8" fill="#1f2d45"/>')
# glowing emitter on the screen
body.append(f'<ellipse class="pulse" cx="{n(OX)}" cy="{n(proj(0, Z0)[1])}" rx="34" ry="9" fill="url(#gCore)" opacity=".9"/>')

# ── AI core: tilted orbit (back half), sphere, dots, core, orbit (front) ──
orb = ['<g class="bob">']

ORBIT_RX, ORBIT_RY, ORBIT_ROT = 136.0, 30.0, -15.0
defs.append('<clipPath id="cBack"><rect x="-220" y="-220" width="440" height="220"/></clipPath>'
            '<clipPath id="cFront"><rect x="-220" y="0" width="440" height="220"/></clipPath>')
orbit_path = (f"M{n(ORBIT_RX)} 0A{n(ORBIT_RX)} {n(ORBIT_RY)} 0 1 0 {n(-ORBIT_RX)} 0"
              f"A{n(ORBIT_RX)} {n(ORBIT_RY)} 0 1 0 {n(ORBIT_RX)} 0")


def orbit_layer(clip):
    g = [f'<g transform="translate({n(OX)} {n(OY)}) rotate({n(ORBIT_ROT)})"><g clip-path="url(#{clip})">']
    g.append(f'<ellipse rx="{n(ORBIT_RX)}" ry="{n(ORBIT_RY)}" fill="none" stroke="{VIOLET_L}" '
             f'stroke-opacity="{".28" if clip == "cBack" else ".6"}" stroke-width="1.2"/>')
    for kp, col in (("0;1", PINK), (".5;1;0;.5", CYAN_L)):
        kt = "0;1" if kp == "0;1" else "0;.5;.5;1"
        g.append(f'<g><circle r="7" fill="{col}" opacity=".25"/><circle r="2.8" fill="{col}"/>'
                 f'<animateMotion dur="11s" repeatCount="indefinite" path="{orbit_path}" '
                 f'keyPoints="{kp}" keyTimes="{kt}" calcMode="linear"/></g>')
    g.append("</g></g>")
    return "".join(g)


orb.append(orbit_layer("cBack"))

# sphere body + specular
orb.append(f'<circle cx="{n(OX)}" cy="{n(OY)}" r="{n(R)}" fill="url(#gSphere)"/>')
orb.append(f'<circle cx="{n(OX)}" cy="{n(OY)}" r="{n(R)}" fill="none" stroke="{CYAN_L}" stroke-opacity=".35" stroke-width="1"/>')

# latitude rings + rotating point cloud
LATS = [-72, -54, -36, -18, 0, 18, 36, 54, 72]
lat_rings = [f'<g fill="none" stroke="{CYAN_L}" stroke-opacity=".13" stroke-width=".8">']
dots = ['<g class="dots fadein" style="animation-delay:.3s">']
for k, latd in enumerate(LATS):
    phi = math.radians(latd)
    r = R * math.cos(phi)
    h = R * math.sin(phi)
    yc = OY - h * math.cos(TILT)
    ry = r * math.sin(TILT)
    lat_rings.append(f'<ellipse cx="{n(OX)}" cy="{n(yc)}" rx="{n(r)}" ry="{n(ry)}"/>')
    dmin = (-r * math.cos(TILT) + h * math.sin(TILT)) / R
    dmax = (r * math.cos(TILT) + h * math.sin(TILT)) / R

    def op(d):
        return .14 + .86 * (d + 1) / 2

    def sc(d):
        return .5 + .75 * (d + 1) / 2

    half = n(T_ROT / 2)
    css.append(
        f"@keyframes x{k}{{from{{transform:translateX({n(-r)}px)}}to{{transform:translateX({n(r)}px)}}}}"
        f"@keyframes y{k}{{from{{transform:translateY({n(-ry)}px)}}to{{transform:translateY({n(ry)}px)}}}}"
        f"@keyframes z{k}{{from{{opacity:{n(op(dmin))};transform:scale({n(sc(dmin))})}}"
        f"to{{opacity:{n(op(dmax))};transform:scale({n(sc(dmax))})}}}}"
        f".x{k}{{animation:x{k} {half}s {EASE_SINE} infinite alternate}}"
        f".y{k}{{animation:y{k} {half}s {EASE_SINE} infinite alternate}}"
        f".z{k}{{animation:z{k} {half}s {EASE_SINE} infinite alternate}}")
    m = max(1, round(16 * math.cos(phi)))
    off = (k % 2) * math.pi / m
    dots.append(f'<g transform="translate({n(OX)} {n(yc)})">')
    for j in range(m):
        th = 2 * math.pi * j / m + off
        dx = ((-th - math.pi) / (2 * math.pi) * T_ROT) % T_ROT
        dy = ((-th - math.pi / 2) / (2 * math.pi) * T_ROT) % T_ROT
        col = PINK if (k + j) % 9 == 0 else (VIOLET_L if (2 * k + j) % 5 == 0 else CYAN_L)
        dots.append(f'<g class="x{k}" style="animation-delay:-{n(dx)}s"><g class="y{k}" style="animation-delay:-{n(dy)}s">'
                    f'<circle class="z{k}" r="1.9" fill="{col}" style="animation-delay:-{n(dy)}s"/></g></g>')
    dots.append("</g>")
lat_rings.append("</g>")
dots.append("</g>")
orb.append("".join(lat_rings))
orb.append("".join(dots))

# specular highlight + core
orb.append(f'<ellipse cx="{n(OX - 30)}" cy="{n(OY - 38)}" rx="22" ry="10" transform="rotate(-28 {n(OX - 30)} {n(OY - 38)})" fill="url(#gSpec)"/>')
orb.append(f'<circle class="pulse" cx="{n(OX)}" cy="{n(OY)}" r="30" fill="url(#gCore)"/>')
hexpts = [(OX + 12 * math.cos(math.radians(60 * i + 30)), OY + 12 * math.sin(math.radians(60 * i + 30))) for i in range(6)]
orb.append(f'<path class="spin" style="animation-duration:14s" d="{poly(hexpts, True)}" fill="none" stroke="{ICE}" stroke-width="1.2" stroke-opacity=".8"/>')
orb.append(f'<circle cx="{n(OX)}" cy="{n(OY)}" r="3.2" fill="#ffffff"/>')

orb.append(orbit_layer("cFront"))

# HUD rings (flat overlay)
rings = ['<g class="fadein" style="animation-delay:.15s">']
r1 = R + 14
rings.append(f'<circle class="spin" style="animation-duration:60s" cx="{n(OX)}" cy="{n(OY)}" r="{n(r1)}" fill="none" '
             f'stroke="{CYAN_L}" stroke-opacity=".45" stroke-width="1" stroke-dasharray="1.6 5.3"/>')
r2 = R + 27
C2 = 2 * math.pi * r2
rings.append(f'<circle class="spin rev" style="animation-duration:18s" cx="{n(OX)}" cy="{n(OY)}" r="{n(r2)}" fill="none" '
             f'stroke="url(#gRing)" stroke-width="2.2" stroke-linecap="round" '
             f'stroke-dasharray="{n(C2 * .20)} {n(C2 * .06)} {n(C2 * .32)} {n(C2 * .42)}"/>')
r3 = R + 41
ticks = []
for i in range(72):
    a = math.radians(i * 5)
    r_in = r3 - (5 if i % 6 == 0 else 2.5)
    ticks.append(f"M{n(OX + r_in * math.cos(a))} {n(OY + r_in * math.sin(a))}"
                 f"L{n(OX + r3 * math.cos(a))} {n(OY + r3 * math.sin(a))}")
rings.append(f'<g class="spin" style="animation-duration:90s"><circle cx="{n(OX)}" cy="{n(OY)}" r="{n(r3)}" fill="none" '
             f'stroke="{CYAN}" stroke-opacity=".18"/><path d="{"".join(ticks)}" stroke="{CYAN_L}" stroke-opacity=".4" stroke-width="1"/></g>')
r4 = R + 51
C4 = 2 * math.pi * r4
rings.append(f'<circle class="spin" style="animation-duration:7s" cx="{n(OX)}" cy="{n(OY)}" r="{n(r4)}" fill="none" '
             f'stroke="{PINK}" stroke-opacity=".85" stroke-width="2" stroke-linecap="round" '
             f'stroke-dasharray="{n(C4 * .05)} {n(C4 * .95)}"/>')
rings.append('</g>')
orb.append("".join(rings))


# callouts
def callout(angle_deg, dx, dy, x_end, title, value, value_col, anchor):
    """Leader line from the sphere surface to a two-line HUD label."""
    a = math.radians(angle_deg)
    ax, ay = OX + R * math.cos(a), OY + R * math.sin(a)
    ex, ey = ax + dx, ay + dy
    g = ['<g class="fadein" style="animation-delay:1.2s">']
    g.append(f'<path d="M{n(ax)} {n(ay)}L{n(ex)} {n(ey)}H{n(x_end)}" fill="none" stroke="{CYAN_L}" stroke-opacity=".55" stroke-width="1"/>')
    g.append(f'<circle cx="{n(ax)}" cy="{n(ay)}" r="2.6" fill="{CYAN_L}"/>')
    g.append(f'<circle class="ping" cx="{n(ax)}" cy="{n(ay)}" r="5" fill="none" stroke="{CYAN_L}" stroke-width="1"/>')
    g.append(f'<rect x="{n(x_end - 2)}" y="{n(ey - 2)}" width="4" height="4" fill="{CYAN_L}"/>')
    g.append(f'<text x="{n(x_end)}" y="{n(ey - 9)}" text-anchor="{anchor}" font-size="12.5" letter-spacing="1.8" fill="{MUTED}">{esc(title)}</text>')
    g.append(f'<text x="{n(x_end)}" y="{n(ey + 25)}" text-anchor="{anchor}" font-size="21" font-weight="700" fill="{value_col}">{esc(value)}</text>')
    g.append('</g>')
    return "".join(g)


orb.append(callout(145, -22, 22, 738, "INFERENCE", "< 20 ms", CYAN_L, "start"))
orb.append(callout(-40, 22, -22, 1168, "CLOUD UPLINK", "0 KB", PINK, "end"))
orb.append("</g>")
body.append("".join(orb))

# ── left column: status line ───────────────────────────────────────────────
body.append(f'<g class="fadein" font-size="14.5" letter-spacing="3">'
            f'<circle cx="{n(TX + 5)}" cy="{n(Y_STATUS - 4.5)}" r="3.6" fill="{GREEN}"/>'
            f'<circle class="ping" cx="{n(TX + 5)}" cy="{n(Y_STATUS - 4.5)}" r="3.6" fill="none" stroke="{GREEN}" stroke-width="1.2"/>'
            f'<text x="{n(TX + 18)}" y="{n(Y_STATUS)}" fill="{GREEN}">ONLINE'
            f'<tspan fill="{MUTED}">  //  </tspan><tspan fill="{CYAN_L}">CTO @ MINDSET</tspan>'
            f'<tspan fill="{MUTED}">  //  CHATTOGRAM, BD</tspan></text></g>')

# ── the name (neon) ────────────────────────────────────────────────────────
for i, (ch, x, y) in enumerate(LETTERS):
    d = "".join(poly(pts, closed) for pts, closed in glyph(ch, x, y))
    defs.append(f'<path id="n{i}" pathLength="1" d="{d}"/>')


def name_layer(attrs, cls, delay_base=0.0):
    """One stroke layer of the name; animation delays sweep left to right."""
    g = [f'<g fill="none" {attrs}>']
    for i, (ch, x, y) in enumerate(LETTERS):
        delay = delay_base + (x - TX) / (NAME_RIGHT - TX) * 0.9 + (0.12 if y > NY1 else 0)
        g.append(f'<use xlink:href="#n{i}" class="{cls}" style="animation-delay:{n(delay)}s"/>')
    g.append("</g>")
    return "".join(g)


body.append(f'<g class="breathe">' +
            name_layer(f'stroke="url(#gName)" stroke-width="{n(SW + 18)}" stroke-opacity=".07" stroke-linejoin="round" stroke-linecap="round"', "draw") +
            name_layer(f'stroke="url(#gName)" stroke-width="{n(SW + 8)}" stroke-opacity=".16" stroke-linejoin="round" stroke-linecap="round"', "draw") +
            '</g>')
body.append('<g class="flicker">' +
            name_layer(f'stroke="url(#gName)" stroke-width="{n(SW)}" stroke-linejoin="miter"', "draw") +
            name_layer(f'stroke="#ffffff" stroke-opacity=".42" stroke-width="{n(SW * .22)}" stroke-linejoin="miter"', "draw") +
            '</g>')
# light pulse that runs through the letters every few seconds: a comet whose
# layers share one head position (offset = dash - head) so the tail fades out
HEAD_END = 1.25
for i, (dash, width, col, op_) in enumerate([
        (.13, SW + 6, "#a5f3fc", .20),     # halo
        (.24, SW * .42, "#ffffff", .20),   # long faint tail
        (.12, SW * .5, "#ffffff", .5),     # mid tail
        (.035, SW * .66, "#ffffff", 1)]):  # bright head
    css.append(f".run{i}{{stroke-dasharray:{n(dash, 3)} 3;stroke-dashoffset:{n(dash, 3)};animation:run{i} 7s linear infinite}}"
               f"@keyframes run{i}{{0%{{stroke-dashoffset:{n(dash, 3)}}}22%,100%{{stroke-dashoffset:{n(dash - HEAD_END, 3)}}}}}")
    body.append(name_layer(f'stroke="{col}" stroke-opacity="{op_}" stroke-width="{n(width)}" stroke-linecap="butt"',
                           f"run{i}", delay_base=2.4))

# ── typewriter line ────────────────────────────────────────────────────────
PHRASES = [
    "Android & AI Systems Engineer",
    "Building on-device AI for Android",
    "Privacy-first. Offline. Fast.",
    "Free & open-source dev tools",
]
FS = 20.0
CW = FS * 0.6
X_TYPE = TX + 26
TYPE_DT, DEL_DT, HOLD, GAP = 0.055, 0.026, 2.4, 0.45
events, windows = [], []
t = 0.0
for p in PHRASES:
    start = t
    for k in range(len(p) + 1):
        events.append((t + k * TYPE_DT, k * CW))
    t += len(p) * TYPE_DT + HOLD
    for k in range(len(p) - 1, -1, -1):
        t += DEL_DT
        events.append((t, k * CW))
    t += GAP
    windows.append((start, t))
LOOP = t
kt = ";".join(n(e[0] / LOOP, 5) for e in events)
vals_w = ";".join(n(e[1]) for e in events)
vals_x = ";".join(n(X_TYPE + e[1] + 1) for e in events)

defs.append(f'<clipPath id="cType"><rect x="{n(X_TYPE)}" y="{n(Y_TYPE - 26)}" height="36" width="0">'
            f'<animate attributeName="width" dur="{n(LOOP, 3)}s" begin=".8s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{kt}" values="{vals_w}"/></rect></clipPath>')
chev = f'M{n(TX + 2)} {n(Y_TYPE - 13)}L{n(TX + 10)} {n(Y_TYPE - 6.5)}L{n(TX + 2)} {n(Y_TYPE)}'
tw = [f'<g font-size="{n(FS)}">']
tw.append(f'<path d="{chev}" fill="none" stroke="{PINK}" stroke-width="2.4" stroke-linecap="square"/>')
tw.append(f'<g class="tw-live" clip-path="url(#cType)" fill="{TEXT}">')
for i, p in enumerate(PHRASES):
    s, e = windows[i]
    if i == 0:
        anim = (f'<animate attributeName="opacity" dur="{n(LOOP, 3)}s" begin=".8s" repeatCount="indefinite" '
                f'calcMode="discrete" keyTimes="0;{n(e / LOOP, 5)}" values="1;0"/>')
    else:
        anim = (f'<animate attributeName="opacity" dur="{n(LOOP, 3)}s" begin=".8s" repeatCount="indefinite" '
                f'calcMode="discrete" keyTimes="0;{n(s / LOOP, 5)};{n(e / LOOP, 5)}" values="0;1;0"/>')
    tw.append(f'<text x="{n(X_TYPE)}" y="{n(Y_TYPE)}" textLength="{n(len(p) * CW)}" lengthAdjust="spacing" '
              f'opacity="{1 if i == 0 else 0}">{esc(p)}{anim}</text>')
tw.append('</g>')
tw.append(f'<text class="tw-static" x="{n(X_TYPE)}" y="{n(Y_TYPE)}" fill="{TEXT}" textLength="{n(len(PHRASES[0]) * CW)}" '
          f'lengthAdjust="spacing">{esc(PHRASES[0])}</text>')
tw.append(f'<rect class="tw-live" x="{n(X_TYPE + 1)}" y="{n(Y_TYPE - 16)}" width="10" height="20" fill="{CYAN_L}">'
          f'<animate attributeName="x" dur="{n(LOOP, 3)}s" begin=".8s" repeatCount="indefinite" calcMode="discrete" '
          f'keyTimes="{kt}" values="{vals_x}"/>'
          f'<animate attributeName="opacity" dur="1s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;.5" values="1;.15"/></rect>')
tw.append('</g>')
body.append("".join(tw))

# ── tech chips ─────────────────────────────────────────────────────────────
CHIPS = ["KOTLIN", "COMPOSE", "ONNX", "LLAMA 3", "WHISPER", "LITELLM"]
cfs, cls_ = 12.6, 1.5
x = TX
chips = [f'<g font-size="{n(cfs)}" class="fadein" style="animation-delay:1.6s">']
for i, label in enumerate(CHIPS):
    tl = len(label) * (cfs * .6 + cls_)
    w = tl + 20
    h = 24
    c = 6
    y0 = Y_CHIPS
    pts = [(x + c, y0), (x + w, y0), (x + w, y0 + h - c), (x + w - c, y0 + h), (x, y0 + h), (x, y0 + c)]
    chips.append(f'<path class="chip" style="animation-delay:{n(2.2 + i * .22)}s" d="{poly(pts, True)}" '
                 f'fill="{CYAN}" fill-opacity=".06" stroke="{CYAN_L}" stroke-opacity=".35" stroke-width="1"/>')
    chips.append(f'<text x="{n(x + 10)}" y="{n(y0 + 16.6)}" textLength="{n(tl - cls_)}" lengthAdjust="spacing" '
                 f'fill="{TEXT}" fill-opacity=".85">{esc(label)}</text>')
    x += w + 8
chips.append("</g>")
body.append("".join(chips))

# ── overlays: scan band, scanlines, vignette ───────────────────────────────
body.append(f'<rect class="scanband" y="0" width="{W}" height="140" fill="url(#gScan)"/>')
body.append(f'<rect width="{W}" height="{H}" fill="url(#pScan)"/>')
body.append(f'<rect width="{W}" height="{H}" fill="url(#gVignette)"/>')

# coordinates label
body.append(f'<text x="{W - 30}" y="{H - 16}" text-anchor="end" font-size="11" letter-spacing="1.6" fill="{MUTED}" fill-opacity=".8">'
            f'22.36°N · 91.78°E</text>')


# ── frame: border, running lights, corner brackets ─────────────────────────
def rrect_path(x, y, w, h, r):
    return (f"M{n(x + r)} {n(y)}H{n(x + w - r)}A{r} {r} 0 0 1 {n(x + w)} {n(y + r)}"
            f"V{n(y + h - r)}A{r} {r} 0 0 1 {n(x + w - r)} {n(y + h)}"
            f"H{n(x + r)}A{r} {r} 0 0 1 {n(x)} {n(y + h - r)}V{n(y + r)}A{r} {r} 0 0 1 {n(x + r)} {n(y)}Z")


bx, by, bw, bh, br = .75, .75, W - 1.5, H - 1.5, CARD_R - .75
perim = 2 * (bw - 2 * br) + 2 * (bh - 2 * br) + 2 * math.pi * br
bp = rrect_path(bx, by, bw, bh, br)
css.append(f"@keyframes border-run{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:-{n(perim)}}}}}")
frame = [f'<path d="{bp}" fill="none" stroke="url(#gBorder)" stroke-width="1.5"/>']
for col, off in ((CYAN_L, 0), (PINK, perim / 2)):
    for sw, op_ in ((7, .18), (2, .95)):
        frame.append(f'<path class="border-run" d="{bp}" fill="none" stroke="{col}" stroke-opacity="{op_}" stroke-width="{sw}" '
                     f'stroke-linecap="round" stroke-dasharray="{n(perim * .06)} {n(perim * .94)}" '
                     f'style="animation-delay:-{n(off / perim * 12)}s"/>')
m_ = 12
L_ = 20
bk = [f"M{m_} {m_ + L_}V{m_ + 6}Q{m_} {m_} {m_ + 6} {m_}H{m_ + L_}",
      f"M{W - m_ - L_} {m_}H{W - m_ - 6}Q{W - m_} {m_} {W - m_} {m_ + 6}V{m_ + L_}",
      f"M{W - m_} {H - m_ - L_}V{H - m_ - 6}Q{W - m_} {H - m_} {W - m_ - 6} {H - m_}H{W - m_ - L_}",
      f"M{m_ + L_} {H - m_}H{m_ + 6}Q{m_} {H - m_} {m_} {H - m_ - 6}V{H - m_ - L_}"]
frame.append(f'<path d="{"".join(bk)}" fill="none" stroke="{CYAN_L}" stroke-opacity=".75" stroke-width="2" stroke-linecap="round"/>')

css.append("""
@media (prefers-reduced-motion:reduce){
  *{animation:none!important}
  .dots,.tw-live{display:none}
  .tw-static{display:inline}
}""")

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">Nippon Chowdhury — CTO at Mindset · Android &amp; AI Systems Engineer</title>
<desc id="desc">Animated banner: the name Nippon Chowdhury in neon lettering beside a holographic on-device AI core that rotates above a phone.</desc>
<defs>
<style>{"".join(css)}</style>
{"".join(defs)}
</defs>
<g clip-path="url(#card)">
{chr(10).join(body)}
</g>
{"".join(frame)}
</svg>
"""

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(f"wrote {OUT}: {len(svg.encode('utf-8')) / 1024:.1f} KiB, loop {LOOP:.2f}s typewriter, name right edge {NAME_RIGHT:.0f}")
