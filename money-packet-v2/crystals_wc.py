"""Watercolour sticker-style crystal illustrations (style ref: hand-painted crystal sticker sheet).

Every sticker is drawn in a 240 x 240 box centred on (0,0): a white die-cut
sticker border, a watercolour body (wobbly edges, mottled pigment, darker
pooled edges, paper grain), lighter/darker facets and white highlights.
"""
import math
import random
import sys
from pathlib import Path

# ---------------------------------------------------------------- shared defs
DEFS = """
<filter id="wobble" x="-10%" y="-10%" width="120%" height="120%">
  <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="2" seed="4"/>
  <feDisplacementMap in="SourceGraphic" scale="5"/>
</filter>
<filter id="edge" x="-10%" y="-10%" width="120%" height="120%">
  <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="2" seed="4" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="5" result="d"/>
  <feGaussianBlur in="d" stdDeviation="1.3"/>
</filter>
<filter id="blotch" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.028" numOctaves="3" seed="9" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.6 1.55" result="a"/>
  <feComposite in="SourceGraphic" in2="a" operator="in"/>
</filter>
<filter id="blotch2" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="21" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -3 1.75" result="a"/>
  <feComposite in="SourceGraphic" in2="a" operator="in"/>
</filter>
<filter id="grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="2" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.3  0 0 0 0 0.3  0 0 0 -1.2 0.75" result="g"/>
  <feComposite in="g" in2="SourceGraphic" operator="in"/>
</filter>
<filter id="flash" x="-20%" y="-20%" width="140%" height="140%">
  <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="3" seed="7"/>
  <feDisplacementMap in="SourceGraphic" scale="22" result="d"/>
  <feGaussianBlur in="d" stdDeviation="5"/>
</filter>
<linearGradient id="blushFade" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#f6c3cf" stop-opacity="0"/><stop offset="1" stop-color="#f4a9bb" stop-opacity=".8"/>
</linearGradient>
<filter id="soft"><feGaussianBlur stdDeviation="2.2"/></filter>
<filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
  <feDropShadow dx="0" dy="3" stdDeviation="3.5" flood-color="#5a2a2a" flood-opacity=".28"/>
</filter>
"""

_uid = [0]


def uid(p="c"):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


def wc(d, base, dark, light=None, grain=True, edge_w=3.5):
    """One watercolour wash in the shape of path d."""
    cid = uid("clip")
    light = light or base
    return (
        f'<clipPath id="{cid}"><path d="{d}"/></clipPath>'
        f'<g filter="url(#wobble)">'
        f'<path d="{d}" fill="{base}"/>'
        f'<g clip-path="url(#{cid})">'
        f'<rect x="-130" y="-130" width="260" height="260" fill="{dark}" opacity=".55" filter="url(#blotch)"/>'
        f'<rect x="-130" y="-130" width="260" height="260" fill="{light}" opacity=".6" filter="url(#blotch2)"/>'
        + (f'<rect x="-130" y="-130" width="260" height="260" fill="#000" opacity=".18" filter="url(#grain)"/>' if grain else "")
        + f'</g></g>'
        f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="{edge_w}" opacity=".7" filter="url(#edge)" stroke-linejoin="round"/>'
    )


def facet(d, color, op=.35):
    return f'<path d="{d}" fill="{color}" opacity="{op}" filter="url(#wobble)"/>'


def line(d, color, w=1.6, op=.6):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" opacity="{op}" stroke-linecap="round" stroke-linejoin="round" filter="url(#wobble)"/>'


def hl(d, w=5, op=.85):
    return f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w}" opacity="{op}" stroke-linecap="round" filter="url(#soft)"/>'


def star(x, y, r, c="#fff", op=.95):
    return (f'<path d="M{x},{y-r} Q{x+r*.15},{y-r*.15} {x+r},{y} Q{x+r*.15},{y+r*.15} {x},{y+r} '
            f'Q{x-r*.15},{y+r*.15} {x-r},{y} Q{x-r*.15},{y-r*.15} {x},{y-r}Z" fill="{c}" opacity="{op}"/>')


def specks(n, box, c="#fff", seed=1, rmax=1.6):
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    return "".join(f'<circle cx="{r.uniform(x0,x1):.1f}" cy="{r.uniform(y0,y1):.1f}" r="{r.uniform(.5,rmax):.1f}" fill="{c}" opacity="{r.uniform(.5,1):.2f}"/>' for _ in range(n))


def sticker(silhouette, body, border=13):
    """White die-cut border + body."""
    return (
        f'<g filter="url(#shadow)"><path d="{silhouette}" fill="#fff" stroke="#fff" stroke-width="{border*2}" stroke-linejoin="round"/></g>'
        + body
    )


def poly(pts):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"


# ---------------------------------------------------------------- the crystals (drawn from Ong Ong's own product photos)
def radial(stops, cx=.38, cy=.35, r=.75):
    gid = uid("rg")
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return gid, f'<defs><radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient></defs>'


def egg_path(rx, ry, cy=0):
    """egg, pointy end up."""
    return (f"M0,{cy-ry} C{rx*.62},{cy-ry} {rx},{cy-ry*.25} {rx},{cy+ry*.2} C{rx},{cy+ry*.72} {rx*.55},{cy+ry} 0,{cy+ry} "
            f"C{-rx*.55},{cy+ry} {-rx},{cy+ry*.72} {-rx},{cy+ry*.2} C{-rx},{cy-ry*.25} {-rx*.62},{cy-ry} 0,{cy-ry}Z")


def crystal_texture(clip_d, box, cols, n, seed, size=(7, 14), dark="#000", dark_op=.22):
    """lots of small rounded crystal faces (druzy) inside a shape."""
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    faces = []
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        s = r.uniform(*size)
        k = r.randint(5, 6)
        rot = r.uniform(0, math.pi)
        pts = [(x + s * math.cos(rot + 2 * math.pi * i / k) * r.uniform(.8, 1.1),
                y + s * math.sin(rot + 2 * math.pi * i / k) * r.uniform(.8, 1.1)) for i in range(k)]
        faces.append(f'<path d="{poly(pts)}" fill="{r.choice(cols)}" opacity="{r.uniform(.55,.95):.2f}"/>')
        faces.append(f'<path d="{poly([pts[0], pts[1], (x, y)])}" fill="#fff" opacity="{r.uniform(.15,.45):.2f}"/>')
        faces.append(f'<path d="{poly([pts[k//2], pts[k//2+1], (x, y)])}" fill="{dark}" opacity="{dark_op}"/>')
    cid = uid("tx")
    return f'<clipPath id="{cid}"><path d="{clip_d}"/></clipPath><g clip-path="url(#{cid})" filter="url(#wobble)">{"".join(faces)}</g>'


def glints(pts, r=7):
    return "".join(star(x, y, r * s) for x, y, s in pts)


# 1 黄水晶恐龙蛋 ---------------------------------------------------------
def citrine_egg():
    outer = egg_path(78, 100, 0)
    rim = egg_path(70, 92, 2)
    cave = egg_path(50, 70, 8)
    body = (
        wc(outer, "#d9d2c4", "#9d9384", "#f1ece2")
        + wc(rim, "#fbf3e2", "#e6cfa6", "#ffffff", edge_w=2)
        + crystal_texture(rim, (-72, -92, 72, 96), ["#fff8ea", "#f6e7c8", "#ffffff"], 90, 31, (5, 9), "#b08a52", .15)
        + wc(cave, "#e8901c", "#a8520c", "#f7c25a")
        + crystal_texture(cave, (-52, -64, 52, 80), ["#f2a12c", "#e07f12", "#f8c76a", "#fbe0b0", "#c9650c"], 120, 32, (6, 12), "#7a3606", .25)
        + hl("M-62,-40 C-54,-66 -34,-86 -12,-92", 5) + glints([(14, 0, 1.3), (-20, 34, .9), (24, 50, .7)])
    )
    return sticker(outer, body)


# 2 紫水晶恐龙蛋 ---------------------------------------------------------
def amethyst_egg():
    outer = egg_path(78, 100, 0)
    band = egg_path(68, 90, 3)
    rim = egg_path(60, 82, 5)
    cave = egg_path(42, 64, 10)
    body = (
        wc(outer, "#4d4f55", "#25262b", "#7b7e86")
        + wc(band, "#e9e8ef", "#b9b6c8", "#ffffff", edge_w=2)
        + wc(rim, "#7a48b8", "#3e1a6e", "#a983e0")
        + crystal_texture(rim, (-62, -80, 62, 88), ["#8a58c8", "#6a36a6", "#b48ee8", "#d7c3f5"], 110, 41, (6, 11), "#1e0838", .3)
        + wc(cave, "#2c0d4e", "#14042a", "#4b2380")
        + crystal_texture(cave, (-44, -54, 44, 74), ["#3b1466", "#542a8c", "#2a0b4a", "#6e44a8"], 60, 42, (6, 10), "#000", .3)
        + f'<path d="M-14,52 C-4,40 14,42 20,56 C10,66 -8,64 -14,52Z" fill="#c9cbd6" opacity=".55" filter="url(#wobble)"/>'
        + hl("M-62,-40 C-54,-66 -34,-86 -12,-92", 5) + glints([(-18, -20, 1.2), (20, 10, .9), (-26, 40, .7)])
    )
    return sticker(outer, body)


# 3 紫水晶心 -------------------------------------------------------------
def amethyst_heart():
    heart = "M0,86 C-40,60 -96,22 -96,-24 C-96,-62 -66,-84 -40,-84 C-20,-84 -6,-72 0,-58 C6,-72 20,-84 40,-84 C66,-84 96,-62 96,-24 C96,22 40,60 0,86Z"
    inner = "M0,74 C-36,50 -84,16 -84,-24 C-84,-54 -62,-72 -40,-72 C-20,-72 -6,-60 0,-46 C6,-60 20,-72 40,-72 C62,-72 84,-54 84,-24 C84,16 36,50 0,74Z"
    body = (
        wc(heart, "#cbbde6", "#8f78bb", "#eee6fa")
        + wc(inner, "#6c3aa8", "#3a1470", "#9c72d6")
        + crystal_texture(inner, (-86, -74, 86, 76), ["#7b48ba", "#5b2a96", "#9f78d8", "#c5aaf0", "#4a1e82"], 120, 51, (8, 15), "#1e0840", .3)
        + specks(26, (-70, -60, 70, 50), "#2a1030", seed=52, rmax=1.3)
        + hl("M-78,-36 C-76,-58 -60,-72 -40,-74", 5) + glints([(-40, -30, 1.1), (34, -20, 1.2), (10, 30, .8), (-10, -50, .6)])
    )
    return sticker(heart, body)


# 4 紫水晶洞 (cathedral on wooden base) ----------------------------------
def amethyst_cathedral():
    shell = "M-58,58 C-62,0 -58,-60 -40,-96 C-30,-108 -12,-104 6,-96 C34,-80 52,-40 58,0 L60,58Z"
    agate = "M-50,54 C-54,0 -50,-56 -34,-88 C-26,-98 -12,-96 4,-88 C28,-74 44,-38 50,0 L52,54Z"
    cave = "M-42,46 C-46,0 -42,-50 -28,-78 C-22,-86 -10,-84 2,-78 C22,-64 36,-32 42,2 L44,40 C10,34 -14,44 -42,46Z"
    cement = "M-60,40 C-20,30 20,36 62,32 L62,74 L-60,74Z"
    base = "M-74,74 L74,74 L78,84 L82,84 L82,96 L-82,96 L-82,84 L-78,84Z"
    body = (
        wc(shell, "#5e6670", "#353b43", "#8a929c")
        + wc(agate, "#b7c3d6", "#7c8aa3", "#e3e9f2", edge_w=2)
        + wc(cave, "#2a1238", "#12061c", "#4a2462")
        + crystal_texture(cave, (-46, -88, 46, 46), ["#3b1a52", "#4f2a6c", "#2a0f3c", "#6b4488"], 140, 61, (4, 8), "#000", .3)
        + f'<path d="{cave}" fill="none" stroke="#c9b8e6" stroke-width="5" opacity=".55" filter="url(#edge)"/>'
        + specks(40, (-40, -80, 40, 40), seed=62, rmax=1.5)
        + wc(cement, "#5b6168", "#3a3f45", "#7b828a")
        + specks(30, (-58, 40, 58, 72), "#2f3439", seed=63, rmax=1.6)
        + wc(base, "#2a2a2e", "#0e0e10", "#4a4a52")
        + line("M-80,86 L80,86 M-78,91 L78,91", "#6b6b74", 1.4, .7)
        + hl("M-70,78 L60,78", 2.5, .6)
        + glints([(-14, -40, 1.1), (16, -10, .8), (-8, 20, .7)])
    )
    return sticker(shell + " " + base + " " + cement, body)


# bracelets -------------------------------------------------------------
def _bracelet(bead, n=16, rx=70, ry=78, seed=1, string="#7fb2e5"):
    r = random.Random(seed)
    sil, out = [], [f'<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{string}" stroke-width="2.4" opacity=".7"/>']
    rr = 2 * math.pi * min(rx, ry) / n * .56
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2
        x, y = rx * math.cos(a), ry * math.sin(a)
        sil.append(f"M{x-rr:.1f},{y:.1f} a{rr:.1f},{rr:.1f} 0 1,0 {2*rr:.1f},0 a{rr:.1f},{rr:.1f} 0 1,0 {-2*rr:.1f},0Z")
        tang = math.degrees(a) + 90
        out.append(f'<g transform="translate({x:.1f},{y:.1f})">{bead(i, rr, tang, r)}</g>')
    return sticker(" ".join(sil), "".join(out))


def _bead(rr, base, dark, light, string, tang, extra=""):
    circ = f"M{-rr:.1f},0 a{rr:.1f},{rr:.1f} 0 1,0 {2*rr:.1f},0 a{rr:.1f},{rr:.1f} 0 1,0 {-2*rr:.1f},0Z"
    gid, gdef = radial([(0, light, 1), (.65, base, 1), (1, dark, 1)], .4, .38, .7)
    ca, sa = math.cos(math.radians(tang)), math.sin(math.radians(tang))
    return (
        gdef + f'<path d="{circ}" fill="url(#{gid})" filter="url(#wobble)"/>'
        + f'<path d="M{-rr*.92*ca:.1f},{-rr*.92*sa:.1f} L{rr*.92*ca:.1f},{rr*.92*sa:.1f}" stroke="{string}" stroke-width="2.6" opacity=".75" stroke-linecap="round"/>'
        + extra
        + f'<path d="{circ}" fill="none" stroke="{dark}" stroke-width="1.6" opacity=".6" filter="url(#edge)"/>'
        + f'<ellipse cx="{-rr*.38:.1f}" cy="{-rr*.4:.1f}" rx="{rr*.26:.1f}" ry="{rr*.16:.1f}" fill="#fff" opacity=".9" transform="rotate(-35 {-rr*.38:.1f} {-rr*.4:.1f})"/>'
    )


def aquamarine_bracelet():
    def bead(i, rr, t, r):
        return _bead(rr, "#bcd6e6", "#7fa3bd", "#f2f8fc", "#2f86e0", t)
    return _bracelet(bead, seed=71, string="#2f86e0")


def citrine_bracelet():
    def bead(i, rr, t, r):
        if r.random() < .25:
            return _bead(rr, "#c9b03a", "#7d6a12", "#f2e08a", "#e0420e", t)
        return _bead(rr, "#f2a43a", "#b8620e", "#ffdca0", "#e0420e", t)
    return _bracelet(bead, n=15, seed=72, string="#e0420e")


def rose_bracelet():
    def bead(i, rr, t, r):
        return _bead(rr, "#f4cdd3", "#d79aa6", "#fff4f6", "#ffffff", t)
    return _bracelet(bead, n=15, seed=73, string="#e9b5c0")


def super_seven_bracelet():
    def bead(i, rr, t, r):
        if i % 4 == 1:
            return _bead(rr, "#6a2a9a", "#33104e", "#b07ae0", "#c0306a", t)
        base = r.choice([("#8e6a80", "#4a3040", "#d6bcc8"), ("#7a6676", "#3a2c36", "#c8b8c4"), ("#a06872", "#5a2e36", "#e6c0c4")])
        hairs = "".join(
            f'<path d="M{x:.1f},{-rr*.75:.1f} q{r.uniform(-2,2):.1f},{rr*.75:.1f} 0,{rr*1.5:.1f}" stroke="#2a1a22" stroke-width=".9" opacity=".55"/>'
            for x in [rr * k / 5 for k in range(-4, 5)]
        )
        return _bead(rr, *base, "#c0306a", t, f'<g opacity=".9">{hairs}</g>')
    return _bracelet(bead, n=16, seed=74, string="#c0306a")


def green_phantom_bracelet():
    def bead(i, rr, t, r):
        pink = r.random() < .3
        base = ("#f1d6cf", "#b59088", "#ffffff") if pink else ("#e6ece8", "#8e9c94", "#ffffff")
        cy = r.uniform(-.1, .4) * rr
        moss = (f'<path d="M{-rr*.9:.1f},{cy:.1f} C{-rr*.4:.1f},{cy-rr*.35:.1f} {rr*.3:.1f},{cy-rr*.2:.1f} {rr*.9:.1f},{cy-rr*.1:.1f} '
                f'C{rr*.8:.1f},{rr*.7:.1f} {-rr*.6:.1f},{rr*.8:.1f} {-rr*.9:.1f},{cy:.1f}Z" fill="#203828" opacity=".85" filter="url(#blotch2)"/>'
                + f'<path d="M{-rr*.9:.1f},{cy:.1f} C{-rr*.4:.1f},{cy-rr*.35:.1f} {rr*.3:.1f},{cy-rr*.2:.1f} {rr*.9:.1f},{cy-rr*.1:.1f} '
                f'C{rr*.8:.1f},{rr*.7:.1f} {-rr*.6:.1f},{rr*.8:.1f} {-rr*.9:.1f},{cy:.1f}Z" fill="#2c4a34" opacity=".75" filter="url(#wobble)"/>')
        cid = uid("bd")
        clip = f'<clipPath id="{cid}"><circle r="{rr*.95:.1f}"/></clipPath><g clip-path="url(#{cid})">{moss}</g>'
        return _bead(rr, *base, "#7a8a80", t, clip)
    return _bracelet(bead, n=15, seed=75, string="#7a8a80")


# 10 白水晶柱 ------------------------------------------------------------
def _point(x, y, h, w, rot, base, dark, light, lines="#6d6d8a"):
    tip, shoulder = -h, -h * .64
    outline = poly([(-w, 0), (-w, shoulder), (0, tip), (w, shoulder), (w, 0)])
    left = poly([(-w, 0), (-w, shoulder), (0, tip), (0, -h * .5), (-w * .35, 0)])
    right = poly([(w, 0), (w, shoulder), (0, tip), (0, -h * .5), (w * .35, 0)])
    inner = (
        wc(outline, base, dark, light)
        + facet(left, light, .55) + facet(right, dark, .25)
        + line(f"M{-w},{shoulder} L0,{-h*.5} L{w},{shoulder} M0,{tip} L0,{-h*.5} M{-w*.35},0 L0,{-h*.5} M{w*.35},0 L0,{-h*.5}", lines, 1.4, .55)
        + hl(f"M{-w*.7},{shoulder*.9} L{-w*.7},{-h*.15}", 4)
    )
    return f'<g transform="translate({x},{y}) rotate({rot})">{inner}</g>'


def clear_quartz_point():
    g_ = _point(0, 96, 192, 46, 0, "#eef2f6", "#a4b0c0", "#ffffff", "#8090a8")
    sil = poly([(-46, 96), (-46, 96 - 192 * .64), (0, -96), (46, 96 - 192 * .64), (46, 96)])
    wisps = ('<path d="M-30,0 C-14,-14 8,-4 26,-20 M-26,24 C-6,10 14,22 30,8" fill="none" stroke="#fff" stroke-width="6" opacity=".8" filter="url(#soft)"/>'
             '<ellipse cx="2" cy="46" rx="40" ry="16" fill="#f6c9c0" opacity=".35" filter="url(#soft)"/>')
    rainbow = '<path d="M14,-70 L26,-50" stroke="#c7b6ff" stroke-width="4" opacity=".5" stroke-linecap="round"/>'
    return sticker(sil, g_ + wisps + rainbow + star(24, -52, 9) + star(-20, 60, 6))


# 11 黄水晶球 / 12 紫水晶球 ----------------------------------------------
def _sphere(base, dark, light, swirl, swirl_op, seed):
    ball = "M0,-90 C50,-90 90,-50 90,0 C90,50 50,90 0,90 C-50,90 -90,50 -90,0 C-90,-50 -50,-90 0,-90Z"
    r = random.Random(seed)
    sw = "".join(
        f'<path d="M{r.uniform(-80,-20):.0f},{r.uniform(-60,60):.0f} C{r.uniform(-30,10):.0f},{r.uniform(-80,80):.0f} {r.uniform(0,40):.0f},{r.uniform(-80,80):.0f} {r.uniform(30,80):.0f},{r.uniform(-60,60):.0f}" '
        f'fill="none" stroke="{swirl}" stroke-width="{r.uniform(4,12):.0f}" opacity="{swirl_op}" stroke-linecap="round" filter="url(#soft)"/>'
        for _ in range(6)
    )
    cid = uid("sp")
    return sticker(ball,
        wc(ball, base, dark, light)
        + f'<clipPath id="{cid}"><path d="{ball}"/></clipPath><g clip-path="url(#{cid})">{sw}</g>'
        + f'<path d="M-60,-46 C-48,-68 -26,-80 -4,-84" fill="none" stroke="#fff" stroke-width="7" opacity=".9" stroke-linecap="round" filter="url(#soft)"/>'
        + f'<path d="M58,40 C46,62 26,76 4,82" fill="none" stroke="#fff" stroke-width="3.5" opacity=".55" stroke-linecap="round" filter="url(#soft)"/>'
        + star(-10, -40, 9) + star(30, -10, 6))


def citrine_sphere():
    return _sphere("#e6c35a", "#a27a1a", "#fbeeb8", "#fff6d6", .3, 111)


def amethyst_sphere():
    return _sphere("#4a2378", "#1e0a3a", "#7a54b0", "#b9a2e8", .45, 112)


# 13 斑彩石 -------------------------------------------------------------
def ammolite():
    leaf = "M-62,92 C-90,40 -82,-40 -30,-90 C-14,-104 8,-104 22,-90 C78,-36 84,40 52,92 C30,110 -40,110 -62,92Z"
    leaf = "M6,-104 C50,-70 70,-20 66,20 C62,60 34,90 -6,104 C-50,70 -70,20 -66,-20 C-62,-60 -34,-90 6,-104Z"
    r = random.Random(131)
    cracks = []
    for _ in range(16):
        x, y = r.uniform(-56, 56), r.uniform(-86, 96)
        pts = [(x, y)]
        for _ in range(4):
            x += r.uniform(-18, 22)
            y += r.uniform(-14, 6)
            pts.append((x, y))
        cracks.append("M" + " ".join(f"{'L' if i else ''}{a:.0f},{b:.0f}" for i, (a, b) in enumerate(pts)).replace("ML", "M"))
    cid = uid("am")
    body = (
        wc(leaf, "#3fc23a", "#156a1a", "#9cf06a")
        + f'<clipPath id="{cid}"><path d="{leaf}"/></clipPath><g clip-path="url(#{cid})">'
        + '<path d="M-40,-80 C-10,-70 10,-40 4,-10 C-20,-20 -50,-40 -40,-80Z" fill="#f2a224" opacity=".85" filter="url(#flash)"/>'
        + '<path d="M-20,-90 C0,-84 8,-70 2,-56 C-10,-62 -22,-74 -20,-90Z" fill="#e0441c" opacity=".7" filter="url(#flash)"/>'
        + '<path d="M10,-30 C40,-20 54,10 40,40 C20,20 6,0 10,-30Z" fill="#d8ff6a" opacity=".55" filter="url(#flash)"/>'
        + '<path d="M-60,30 C-30,40 20,60 40,90 C0,96 -40,80 -60,30Z" fill="#1d8a2a" opacity=".6" filter="url(#flash)"/>'
        + "".join(f'<path d="{c}" fill="none" stroke="#2a3018" stroke-width="{r.uniform(.8,1.8):.1f}" opacity=".45" filter="url(#wobble)"/>' for c in cracks)
        + "</g>"
        + hl("M-30,-74 C-10,-86 10,-80 26,-66", 5) + star(20, -20, 9) + star(-24, 40, 6)
    )
    return sticker(leaf, body)


# 14 拉长石 -------------------------------------------------------------
def labradorite():
    shape = "M-54,-92 C-30,-98 22,-96 40,-86 C66,-30 80,30 84,74 C86,92 72,98 50,98 L-52,98 C-66,98 -72,90 -72,76 C-72,20 -70,-50 -64,-80 C-62,-88 -60,-90 -54,-92Z"
    cid = uid("lab")
    body = (
        wc(shape, "#4b5148", "#22261f", "#6f766a")
        + f'<clipPath id="{cid}"><path d="{shape}"/></clipPath><g clip-path="url(#{cid})">'
        + '<path d="M-50,-90 C-10,-92 30,-90 44,-80 C60,-30 70,10 74,40 C30,30 -10,-10 -50,-90Z" fill="#e8d84a" opacity=".9" filter="url(#flash)"/>'
        + '<path d="M-56,-84 C-40,-40 -20,-10 20,20 C-6,24 -40,0 -60,-40Z" fill="#2f8cf5" opacity=".95" filter="url(#flash)"/>'
        + '<path d="M-30,-86 C-10,-60 20,-40 50,-30 C30,-20 0,-30 -30,-86Z" fill="#2a6cf0" opacity=".8" filter="url(#flash)"/>'
        + '<path d="M20,0 C40,10 60,30 72,50 C50,50 30,30 20,0Z" fill="#f0a43a" opacity=".8" filter="url(#flash)"/>'
        + '<path d="M-52,-70 C-30,-30 -6,-4 26,16" fill="none" stroke="#1a2230" stroke-width="7" opacity=".7" filter="url(#flash)"/>'
        + '<path d="M-60,60 C-20,40 30,60 80,80 L80,110 L-80,110Z" fill="#2a2e28" opacity=".75" filter="url(#flash)"/>'
        + "</g>"
        + specks(18, (-60, -80, 70, 60), "#1a1e18", seed=141, rmax=1.6)
        + hl("M-60,-70 C-60,-40 -62,-10 -62,20", 5, .7) + star(30, -50, 9) + star(-10, -10, 6)
    )
    return sticker(shape, body)


CRYSTALS = [
    ("01", "黄水晶恐龙蛋", "Citrine Geode Egg", citrine_egg),
    ("02", "紫水晶恐龙蛋", "Amethyst Geode Egg", amethyst_egg),
    ("03", "紫水晶心", "Amethyst Heart", amethyst_heart),
    ("04", "紫水晶洞", "Amethyst Cathedral Geode", amethyst_cathedral),
    ("05", "海蓝宝手串", "Aquamarine Bracelet", aquamarine_bracelet),
    ("06", "黄水晶手串", "Citrine Bracelet", citrine_bracelet),
    ("07", "粉水晶手串", "Rose Quartz Bracelet", rose_bracelet),
    ("08", "超七手串", "Super Seven Bracelet", super_seven_bracelet),
    ("09", "绿幽灵手串", "Green Phantom Bracelet", green_phantom_bracelet),
    ("10", "白水晶柱", "Clear Quartz Point", clear_quartz_point),
    ("11", "黄水晶球", "Citrine Sphere", citrine_sphere),
    ("12", "紫水晶球", "Amethyst Sphere", amethyst_sphere),
    ("13", "斑彩石", "Ammolite", ammolite),
    ("14", "拉长石", "Labradorite", labradorite),
]


def sticker_svg(fn, size=240):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-120 -120 240 240" width="{size}" height="{size}">'
            f'<defs>{DEFS}</defs>{fn()}</svg>')


def sheet_html(font_dir):
    cards = []
    for no, zh, en, fn in CRYSTALS:
        cards.append(f'<div class="card">{sticker_svg(fn, 240)}<div class="lbl"><b>{no} {zh}</b><span>{en}</span></div></div>')
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Chiron;src:url('file://{font_dir}/ChironGoRoundTC.ttf');font-weight:100 900}}
body{{margin:0;padding:40px;width:1100px;font-family:Chiron;
 background:#cfe1f5;background-image:linear-gradient(#b7cfea 1px,transparent 1px),linear-gradient(90deg,#b7cfea 1px,transparent 1px);background-size:36px 36px}}
h1{{margin:0 0 6px;color:#2d4f7c;font-size:34px;font-weight:900}} p{{margin:0 0 20px;color:#4b6a92;font-size:18px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px 20px}}
.card{{display:flex;flex-direction:column;align-items:center}}
.lbl{{text-align:center;color:#2d4f7c}} .lbl b{{display:block;font-size:24px;font-weight:900}} .lbl span{{font-size:15px;opacity:.75}}
</style></head><body><h1>Ong Ong Crystal 红包 V2 · 水晶插画预览</h1>
<p>水彩贴纸风格，确认后才放进红包封</p><div class="grid">{''.join(cards)}</div></body></html>"""


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    (out / "crystal_sheet.html").write_text(sheet_html(sys.argv[2]), encoding="utf-8")
    for no, zh, en, fn in CRYSTALS:
        (out / f"crystal_{no}.svg").write_text(sticker_svg(fn, 1200), encoding="utf-8")
