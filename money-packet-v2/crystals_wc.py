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


# ---------------------------------------------------------------- the crystals
def amethyst_geode():
    """紫水晶洞 — half-dome cave: grey-brown rind, white agate band, purple points inside."""
    outer = "M-92,78 C-104,10 -78,-78 0,-86 C78,-78 104,10 92,78 C40,92 -40,92 -92,78Z"
    band = "M-76,70 C-86,12 -62,-62 0,-68 C62,-62 86,12 76,70 C30,80 -30,80 -76,70Z"
    cave = "M-64,66 C-72,14 -52,-50 0,-55 C52,-50 72,14 64,66 C26,74 -26,74 -64,66Z"
    r = random.Random(5)
    pts = []
    for yy, n, sz in [(64, 7, 17), (44, 7, 16), (22, 6, 15), (0, 5, 14), (-22, 4, 13), (-40, 2, 11)]:
        for i in range(n):
            x = (i - (n - 1) / 2) * sz * 1.3 + r.uniform(-3, 3)
            h = sz * r.uniform(1.2, 1.7)
            c = r.choice(["#7b4bb7", "#9a6ad0", "#b892e6", "#6a3aa0", "#c7a8ef"])
            pts.append(facet(poly([(x - sz * .62, yy), (x, yy - h), (x + sz * .62, yy)]), c, .85))
            pts.append(facet(poly([(x, yy - h), (x + sz * .62, yy), (x, yy)]), "#3b145e", .25))
    cid = uid("cave")
    body = (
        wc(outer, "#a7968a", "#6f5d52", "#cbbfb4")
        + wc(band, "#eee7f3", "#c9b8d8", "#ffffff", edge_w=2)
        + wc(cave, "#5a2b8c", "#2e0f50", "#8f5fc9")
        + f'<clipPath id="{cid}"><path d="{cave}"/></clipPath><g clip-path="url(#{cid})">{"".join(pts)}'
        + specks(26, (-60, -50, 60, 66), seed=3) + "</g>"
        + hl("M-58,-30 C-50,-50 -30,-62 -12,-64", 4) + star(30, -26, 9) + star(-24, 20, 6)
    )
    return sticker(outer, body)


def _point(x, y, h, w, rot, base, dark, light, lines="#6d6d8a"):
    """single hexagonal point standing on (x,y)."""
    tip = -h
    shoulder = -h * .64
    outline = poly([(-w, 0), (-w, shoulder), (0, tip), (w, shoulder), (w, 0)])
    left = poly([(-w, 0), (-w, shoulder), (0, tip), (0, -h * .5), (-w * .35, 0)])
    right = poly([(w, 0), (w, shoulder), (0, tip), (0, -h * .5), (w * .35, 0)])
    inner = (
        wc(outline, base, dark, light)
        + facet(left, light, .55) + facet(right, dark, .25)
        + line(f"M{-w},{shoulder} L0,{-h*.5} L{w},{shoulder} M0,{tip} L0,{-h*.5} M{-w*.35},0 L0,{-h*.5} M{w*.35},0 L0,{-h*.5}", lines, 1.4, .55)
        + hl(f"M{-w*.7},{shoulder*.9} L{-w*.7},{-h*.15}", 4)
    )
    return f'<g transform="translate({x},{y}) rotate({rot})">{inner}</g>', (x, y, h, w, rot)


def _cluster(base, dark, light, lines, rock=("#b7a28c", "#7a6552", "#d9ccbd"), seed=1):
    specs = [(-46, 40, 110, 20, -24), (46, 42, 100, 19, 22), (-18, 44, 150, 25, -6), (22, 46, 132, 23, 9), (0, 52, 70, 15, 0)]
    parts = []
    sil_parts = []
    for x, y, h, w, rot in specs:
        g_, _ = _point(x, y, h, w, rot, base, dark, light, lines)
        parts.append(g_)
        a = math.radians(rot)

        def tr(px, py):
            return (x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a))
        sil_parts.append(poly([tr(-w, 0), tr(-w, -h * .64), tr(0, -h), tr(w, -h * .64), tr(w, 0)]))
    rockd = "M-92,48 C-88,26 -60,24 -40,30 C-20,20 20,20 44,30 C66,22 92,30 94,52 C90,80 40,86 0,84 C-44,86 -92,78 -92,48Z"
    sil = " ".join(sil_parts) + " " + rockd
    body = "".join(parts) + wc(rockd, *rock) + specks(16, (-80, 40, 80, 76), "#5c4a3c", seed=seed, rmax=1.4)
    body += star(58, -60, 10) + star(-62, -40, 6)
    return sticker(sil, body)


def clear_quartz_cluster():
    """白水晶簇"""
    return _cluster("#eef4fb", "#9fb3cc", "#ffffff", "#7f90aa", seed=2)


def citrine_cluster():
    """黄水晶簇"""
    return _cluster("#f6c64a", "#c98a17", "#ffe8a3", "#a8711a", rock=("#c9a98a", "#8a6a4f", "#e5d2bd"), seed=4)


def rose_quartz():
    """粉水晶 — raw chunk."""
    outline = "M-80,-20 L-52,-74 L18,-88 L78,-52 L90,18 L56,76 L-20,86 L-78,50Z"
    body = (
        wc(outline, "#f6b7c1", "#d9798c", "#ffe3e8")
        + facet("M-52,-74 L18,-88 L6,-24 L-40,-16Z", "#ffffff", .45)
        + facet("M18,-88 L78,-52 L50,-4 L6,-24Z", "#e88a9c", .35)
        + facet("M6,-24 L50,-4 L56,76 L-20,86 L-8,20Z", "#e07d92", .22)
        + facet("M-80,-20 L-40,-16 L-8,20 L-20,86 L-78,50Z", "#ffd3dc", .35)
        + line("M-52,-74 L-40,-16 L6,-24 L18,-88 M6,-24 L50,-4 L78,-52 M50,-4 L90,18 M-40,-16 L-80,-20 M-40,-16 L-8,20 L-20,86 M-8,20 L50,-4", "#b4566b", 1.4, .5)
        + hl("M-44,-60 L-6,-70", 5) + star(40, -40, 9) + specks(14, (-70, -60, 70, 70), seed=8)
    )
    return sticker(outline, body)


def labradorite():
    """拉长石 — polished palm stone with blue/teal/gold flash."""
    outline = "M-96,6 C-100,-46 -46,-80 10,-78 C68,-76 104,-36 98,12 C92,62 44,86 -10,84 C-62,82 -92,52 -96,6Z"
    cid = uid("lab")
    body = (
        wc(outline, "#4b5563", "#1f2733", "#6d7787")
        + f'<clipPath id="{cid}"><path d="{outline}"/></clipPath><g clip-path="url(#{cid})" filter="url(#flash)">'
        + '<path d="M-90,-10 C-60,-50 -10,-56 40,-40 C70,-30 90,-6 96,10 C60,-10 10,-14 -30,4 C-56,14 -80,10 -90,-10Z" fill="#3fa9f5" opacity=".75"/>'
        + '<path d="M-70,10 C-30,-8 30,-12 80,10 C50,30 -20,34 -70,10Z" fill="#43d6c4" opacity=".6"/>'
        + '<path d="M-40,40 C0,28 40,30 70,44 C40,60 -10,62 -40,40Z" fill="#e8c35a" opacity=".45"/>'
        + '<path d="M-20,-64 C10,-70 40,-60 58,-46 C30,-50 0,-50 -20,-64Z" fill="#7b6cff" opacity=".5"/>'
        + "</g>"
        + hl("M-66,-36 C-50,-56 -24,-66 0,-68", 6) + specks(18, (-80, -60, 80, 70), seed=11) + star(52, -30, 8)
    )
    return sticker(outline, body)


def dinosaur_egg():
    """恐龙蛋 — egg cut in half, crystal-lined inside."""
    outer = "M0,-96 C52,-96 84,-36 84,18 C84,66 48,96 0,96 C-48,96 -84,66 -84,18 C-84,-36 -52,-96 0,-96Z"
    band = "M0,-80 C42,-80 68,-32 68,16 C68,56 40,80 0,80 C-40,80 -68,56 -68,16 C-68,-32 -42,-80 0,-80Z"
    cave = "M0,-66 C34,-66 56,-26 56,14 C56,48 32,66 0,66 C-32,66 -56,48 -56,14 C-56,-26 -34,-66 0,-66Z"
    r = random.Random(12)
    pts = []
    for ring in range(4):
        rad = 54 - ring * 13
        n = 16 - ring * 3
        for i in range(n):
            a = 2 * math.pi * i / n + r.uniform(-.1, .1)
            x, y = rad * math.cos(a) * .95, rad * math.sin(a) * 1.1 + 6
            sz = 10 - ring
            ang = math.atan2(-y, -x)
            tx, ty = x + math.cos(ang) * sz * 1.6, y + math.sin(ang) * sz * 1.6
            px, py = -math.sin(ang) * sz * .6, math.cos(ang) * sz * .6
            c = r.choice(["#c7a8ef", "#9a6ad0", "#e8dcf7", "#b892e6"])
            pts.append(facet(poly([(x + px, y + py), (tx, ty), (x - px, y - py)]), c, .85))
    cid = uid("egg")
    body = (
        wc(outer, "#b08a68", "#6e4f36", "#d2b291")
        + specks(30, (-80, -90, 80, 90), "#5a3e29", seed=6, rmax=2.2)
        + wc(band, "#f3eee9", "#cbbfb4", "#ffffff", edge_w=2)
        + wc(cave, "#7b4bb7", "#3b145e", "#b892e6")
        + f'<clipPath id="{cid}"><path d="{cave}"/></clipPath><g clip-path="url(#{cid})">{"".join(pts)}{specks(30, (-50,-60,50,60), seed=7)}</g>'
        + hl("M-58,-40 C-50,-64 -30,-80 -10,-84", 5) + star(14, -10, 9) + star(-20, 30, 6)
    )
    return sticker(outer, body)


def bracelet():
    """水晶手串 — mixed beads with a gold bead."""
    n = 14
    R = 66
    beads = []
    sil = []
    cols = [("#b892e6", "#6a3aa0", "#e6d6fa"), ("#f6b7c1", "#d9798c", "#ffe3e8"), ("#f6c64a", "#c98a17", "#ffe8a3"),
            ("#eef4fb", "#9fb3cc", "#ffffff"), ("#7fc8d6", "#3b8796", "#c8eef4")]
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2
        x, y = R * math.cos(a), R * math.sin(a)
        rr = 17
        circ = f"M{x-rr:.1f},{y:.1f} a{rr},{rr} 0 1,0 {2*rr},0 a{rr},{rr} 0 1,0 {-2*rr},0Z"
        sil.append(circ)
        if i == n // 2:
            beads.append(wc(circ, "#e9b949", "#a7741a", "#fff0b8"))
            beads.append(f'<text x="{x:.1f}" y="{y+6:.1f}" text-anchor="middle" font-family="serif" font-weight="700" font-size="17" fill="#8a4b12" opacity=".85">旺</text>')
        else:
            beads.append(wc(circ, *cols[i % len(cols)]))
        beads.append(hl(f"M{x-8:.1f},{y-6:.1f} q3,-5 8,-6", 4, .9))
    cord = f'<circle r="{R}" fill="none" stroke="#9a7b62" stroke-width="2" opacity=".5"/>'
    return sticker(" ".join(sil), cord + "".join(beads))


def crystal_ball():
    """水晶球 — clear sphere with inner sparkle, on a wooden stand."""
    ball = "M0,-92 C46,-92 80,-56 80,-14 C80,30 46,62 0,62 C-46,62 -80,30 -80,-14 C-80,-56 -46,-92 0,-92Z"
    stand = "M-50,52 C-40,44 40,44 50,52 L60,90 C20,98 -20,98 -60,90Z"
    r = random.Random(14)
    rays = "".join(
        line(f"M{8*math.cos(a):.1f},{-14+8*math.sin(a):.1f} L{(30+r.uniform(0,30))*math.cos(a):.1f},{-14+(30+r.uniform(0,30))*math.sin(a):.1f}", "#b69be6", 3, .35)
        for a in [i * math.pi / 9 for i in range(18)]
    )
    cid = uid("ball")
    body = (
        wc(stand, "#a87a4f", "#6a4528", "#cfa477")
        + line("M-46,62 C-20,58 20,58 46,62", "#5a3a20", 2, .5)
        + wc(ball, "#e9e4f7", "#a99bd0", "#ffffff")
        + f'<clipPath id="{cid}"><path d="{ball}"/></clipPath><g clip-path="url(#{cid})">{rays}{specks(24,(-60,-80,60,50),seed=15)}</g>'
        + hl("M-54,-48 C-42,-70 -20,-82 4,-84", 7) + hl("M44,10 C38,26 26,38 12,44", 4, .7)
        + star(30, -52, 10) + star(-30, 10, 6)
    )
    return sticker(ball + " " + stand, body)


def clear_quartz_point():
    """白水晶柱 — single tall point (like the 寿晶 sticker)."""
    g_, _ = _point(0, 92, 186, 44, 0, "#f1f5fb", "#a7b6cc", "#ffffff", "#8090a8")
    sil = poly([(-44, 92), (-44, 92 - 186 * .64), (0, 92 - 186), (44, 92 - 186 * .64), (44, 92)])
    blush = f'<path d="M-44,92 L-44,-20 L44,-20 L44,92Z" fill="url(#blushFade)" filter="url(#wobble)"/>'
    return sticker(sil, g_ + blush + star(24, -50, 9))


CRYSTALS = [
    ("01", "紫水晶洞", "Amethyst Geode", amethyst_geode),
    ("02", "白水晶簇", "Clear Quartz Cluster", clear_quartz_cluster),
    ("03", "黄水晶簇", "Citrine Cluster", citrine_cluster),
    ("04", "粉水晶", "Rose Quartz", rose_quartz),
    ("05", "拉长石", "Labradorite", labradorite),
    ("06", "恐龙蛋", "Dinosaur Egg (Agate Geode)", dinosaur_egg),
    ("07", "水晶手串", "Crystal Bracelet", bracelet),
    ("08", "水晶球", "Crystal Ball", crystal_ball),
    ("09", "白水晶柱", "Clear Quartz Point", clear_quartz_point),
]


def sticker_svg(fn, size=240):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-120 -120 240 240" width="{size}" height="{size}">'
            f'<defs>{DEFS}</defs>{fn()}</svg>')


def sheet_html(font_dir):
    cards = []
    for no, zh, en, fn in CRYSTALS:
        cards.append(f'<div class="card">{sticker_svg(fn, 300)}<div class="lbl"><b>{no} {zh}</b><span>{en}</span></div></div>')
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Chiron;src:url('file://{font_dir}/ChironGoRoundTC.ttf');font-weight:100 900}}
body{{margin:0;padding:40px;width:1080px;font-family:Chiron;
 background:#cfe1f5;background-image:linear-gradient(#b7cfea 1px,transparent 1px),linear-gradient(90deg,#b7cfea 1px,transparent 1px);background-size:36px 36px}}
h1{{margin:0 0 6px;color:#2d4f7c;font-size:34px;font-weight:900}} p{{margin:0 0 20px;color:#4b6a92;font-size:18px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px 20px}}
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
