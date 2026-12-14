"""Generate the V2 front-panel artwork (cute crystals around the headline) as HTML/SVG.

Art area = the V1 front panel below the logo:
  width 86 mm (dotted panel line x 140.7 -> 226.7 in the V1 file)
  height 119.5 mm (from just under the logo, y 148 -> 267.5)
SVG units are 0.1 mm, so the viewBox is 860 x 1195.
"""
import math
import random
import sys
from pathlib import Path

W, H = 860, 1195
INK = "#4a1410"  # outline colour
EYE = "#3a120c"
BLUSH = "#ff8f9e"


# ---------------------------------------------------------------- helpers
def face(x, y, s=1.0, mood="smile"):
    """Small kawaii face centred at x,y."""
    ex = 9 * s
    r = 3.2 * s
    out = [
        f'<ellipse cx="{x-ex:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r*1.25:.1f}" fill="{EYE}"/>',
        f'<ellipse cx="{x+ex:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r*1.25:.1f}" fill="{EYE}"/>',
        f'<circle cx="{x-ex+1.1*s:.1f}" cy="{y-1.4*s:.1f}" r="{1.1*s:.1f}" fill="#fff"/>',
        f'<circle cx="{x+ex+1.1*s:.1f}" cy="{y-1.4*s:.1f}" r="{1.1*s:.1f}" fill="#fff"/>',
        f'<ellipse cx="{x-ex-4*s:.1f}" cy="{y+6*s:.1f}" rx="{4.2*s:.1f}" ry="{2.4*s:.1f}" fill="{BLUSH}" opacity=".75"/>',
        f'<ellipse cx="{x+ex+4*s:.1f}" cy="{y+6*s:.1f}" rx="{4.2*s:.1f}" ry="{2.4*s:.1f}" fill="{BLUSH}" opacity=".75"/>',
    ]
    sw = 1.5 * s
    if mood == "smile":
        out.append(f'<path d="M{x-3.5*s:.1f},{y+4*s:.1f} q{3.5*s:.1f},{4*s:.1f} {7*s:.1f},0" fill="none" stroke="{EYE}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
    elif mood == "w":
        out.append(f'<path d="M{x-5*s:.1f},{y+4*s:.1f} q{2.5*s:.1f},{3.5*s:.1f} {5*s:.1f},0 q{2.5*s:.1f},{3.5*s:.1f} {5*s:.1f},0" fill="none" stroke="{EYE}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
    elif mood == "open":
        out.append(f'<path d="M{x-4*s:.1f},{y+3.5*s:.1f} h{8*s:.1f} q0,{6*s:.1f} -{4*s:.1f},{6*s:.1f} q-{4*s:.1f},0 -{4*s:.1f},-{6*s:.1f}z" fill="#c2304a" stroke="{EYE}" stroke-width="{sw*.7:.1f}"/>')
    return "".join(out)


def g(inner, x, y, s=1.0, rot=0):
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">{inner}</g>'


def stroke(w=2.4):
    return f'stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"'


# ---------------------------------------------------------------- crystals
# Each returns SVG drawn around (0,0), roughly 100 units across.
def crystal_point(c1, c2, c3, mood="smile"):
    """Single hexagonal point (tall)."""
    return (
        f'<path d="M-24,60 L-24,-20 L0,-62 L24,-20 L24,60 Z" fill="{c1}" {stroke()}/>'
        f'<path d="M-24,-20 L0,-62 L0,60 L-24,60Z" fill="{c2}" opacity=".9"/>'
        f'<path d="M-24,60 L-24,-20 L0,-62 L24,-20 L24,60 Z" fill="none" {stroke()}/>'
        f'<path d="M0,-62 L0,-10 M-24,-20 L0,-10 L24,-20" fill="none" {stroke(1.6)} opacity=".7"/>'
        f'<path d="M-16,-22 L-16,40" stroke="{c3}" stroke-width="5" stroke-linecap="round" opacity=".9"/>'
        + face(4, 18, 1.15, mood)
    )


def cluster(c1, c2, c3, base="#b78a5a", mood="w"):
    """Three points on a rock base (晶簇)."""
    def pt(x, y, h, w, rot):
        return g(
            f'<path d="M{-w},0 L{-w},{-h*.62} L0,{-h} L{w},{-h*.62} L{w},0Z" fill="{c1}" {stroke()}/>'
            f'<path d="M{-w},0 L{-w},{-h*.62} L0,{-h} L0,0Z" fill="{c2}" opacity=".9"/>'
            f'<path d="M{-w},0 L{-w},{-h*.62} L0,{-h} L{w},{-h*.62} L{w},0Z" fill="none" {stroke()}/>'
            f'<path d="M0,{-h} L0,{-h*.5}" {stroke(1.5)} opacity=".6"/>'
            f'<path d="M{-w*.6},{-h*.6} L{-w*.6},{-h*.15}" stroke="{c3}" stroke-width="4" stroke-linecap="round"/>',
            x, y, 1, rot)
    return (
        pt(-30, 30, 70, 15, -22) + pt(32, 30, 64, 14, 20) + pt(0, 32, 104, 20, 0)
        + f'<path d="M-58,30 q8,-18 30,-12 q20,-10 32,0 q22,-12 36,2 q14,4 16,18 q-4,22 -60,22 q-56,0 -54,-30z" fill="{base}" {stroke()}/>'
        + f'<path d="M-40,40 q10,-6 18,2 M12,38 q12,-8 24,0" fill="none" {stroke(1.5)} opacity=".5"/>'
        + face(0, -2, 1.05, mood)
    )


def dino_egg():
    """恐龙蛋: speckled shell, cracked open with amethyst inside."""
    sp = random.Random(7)
    dots = "".join(
        f'<circle cx="{sp.uniform(-34,34):.1f}" cy="{sp.uniform(4,52):.1f}" r="{sp.uniform(1.8,3.6):.1f}" fill="#8c6340" opacity=".55"/>'
        for _ in range(16)
    )
    pts = "".join(
        f'<path d="M{x-7},{y} L{x},{y-14} L{x+7},{y}Z" fill="{c}" {stroke(1.4)}/>'
        for x, y, c in [(-22, 0, "#b48be0"), (-8, -4, "#d6b8ff"), (8, -2, "#9b6fd6"), (22, 2, "#c7a3f2"), (0, 6, "#e3ccff")]
    )
    return (
        f'<defs><clipPath id="eggclip"><path d="M-42,2 C-42,40 -24,62 0,62 C24,62 42,40 42,2 Z"/></clipPath></defs>'
        f'<path d="M-42,2 C-42,40 -24,62 0,62 C24,62 42,40 42,2 Z" fill="#e8cfa2" {stroke()}/>'
        f'<g clip-path="url(#eggclip)">{dots}</g>'
        # open rim (geode interior)
        f'<ellipse cx="0" cy="2" rx="42" ry="16" fill="#f3e6cf" {stroke()}/>'
        f'<ellipse cx="0" cy="3" rx="33" ry="11" fill="#5b2a86"/>'
        + pts
        # top shell piece tilted like a hat
        + f'<path d="M-30,-20 C-30,-48 -10,-62 6,-60 C22,-58 36,-42 34,-22 L26,-28 L18,-18 L8,-27 L-2,-17 L-12,-28 L-22,-19 Z" fill="#e8cfa2" {stroke()} transform="rotate(-16)"/>'
        + f'<circle cx="-6" cy="-44" r="2.6" fill="#8c6340" opacity=".55" transform="rotate(-16)"/>'
        + f'<circle cx="12" cy="-38" r="2" fill="#8c6340" opacity=".55" transform="rotate(-16)"/>'
        + face(0, 36, 1.1, "smile")
    )


def geode():
    """晶洞: half-dome amethyst cave with grey-brown rim."""
    r = random.Random(3)
    pts = []
    for row, (yy, n, sz) in enumerate([(30, 7, 12), (14, 6, 11), (-2, 5, 10), (-16, 3, 9)]):
        for i in range(n):
            x = (i - (n - 1) / 2) * (sz * 1.55) + r.uniform(-2, 2)
            c = r.choice(["#9b6fd6", "#b48be0", "#7d4fc0", "#d6b8ff", "#6a3aa8"])
            pts.append(f'<path d="M{x-sz*.7:.1f},{yy} L{x:.1f},{yy-sz*1.5:.1f} L{x+sz*.7:.1f},{yy}Z" fill="{c}" stroke="#3d1660" stroke-width="1.1" stroke-linejoin="round"/>')
    return (
        f'<path d="M-62,44 C-66,-10 -40,-52 0,-54 C40,-52 66,-10 62,44 Z" fill="#a8927c" {stroke()}/>'
        f'<path d="M-52,44 C-55,-4 -32,-42 0,-43 C32,-42 55,-4 52,44 Z" fill="#f2ead8" {stroke(1.6)}/>'
        f'<path d="M-45,44 C-47,0 -27,-34 0,-35 C27,-34 47,0 45,44 Z" fill="#40175f"/>'
        f'<clipPath id="geoclip"><path d="M-45,44 C-47,0 -27,-34 0,-35 C27,-34 47,0 45,44 Z"/></clipPath>'
        f'<g clip-path="url(#geoclip)">{"".join(pts)}</g>'
        f'<path d="M-66,44 h132 q4,0 2,6 q-4,10 -68,10 q-64,0 -68,-10 q-2,-6 2,-6z" fill="#8a735e" {stroke()}/>'
        f'<path d="M-30,-34 q-14,6 -22,22" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".7"/>'
    )


def bracelet(colors=("#b48be0", "#ffc2cf", "#ffd36b", "#e9f4ff")):
    """手串: ring of beads with a gold bead and tassel."""
    out = [f'<circle r="38" fill="none" stroke="{INK}" stroke-width="1.4" opacity=".5"/>']
    n = 14
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2
        x, y = 38 * math.cos(a), 38 * math.sin(a)
        if i == 7:
            continue
        c = colors[i % len(colors)]
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.4" fill="{c}" {stroke(1.8)}/>')
        out.append(f'<circle cx="{x-3:.1f}" cy="{y-3:.1f}" r="2.6" fill="#fff" opacity=".85"/>')
    # gold charm bead + tassel at the bottom
    out.append('<path d="M-5,48 L-9,78 L9,78 L5,48Z" fill="#d23a3a" stroke="#4a1410" stroke-width="1.6" stroke-linejoin="round"/>')
    out.append('<path d="M-4,56 v20 M0,56 v22 M4,56 v20" stroke="#ffd36b" stroke-width="1.2"/>')
    out.append(f'<circle cx="0" cy="38" r="11.5" fill="#f5c24a" {stroke(1.8)}/>')
    out.append('<text x="0" y="42.5" text-anchor="middle" font-family="Chiron" font-weight="900" font-size="12" fill="#8a1d12">旺</text>')
    return "".join(out)


def crystal_ball():
    """水晶球 on a gold stand."""
    return (
        f'<path d="M-30,34 L-38,58 L38,58 L30,34 Z" fill="#e0a83a" {stroke()}/>'
        f'<path d="M-38,58 h76 v8 h-76z" fill="#b97f22" {stroke()}/>'
        f'<path d="M-24,42 h48" stroke="#ffe08a" stroke-width="3" stroke-linecap="round"/>'
        f'<circle cx="0" cy="-4" r="44" fill="url(#ballGrad)" {stroke()}/>'
        f'<path d="M-26,-26 a30,30 0 0 1 22,-14" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
        f'<circle cx="24" cy="-28" r="3" fill="#fff"/>'
        + sparkle(26, 14, 7, "#fff")
        + face(-2, 4, 1.15, "w")
    )


def heart_quartz():
    """粉晶 heart."""
    return (
        f'<path d="M0,44 C-56,8 -50,-40 -22,-40 C-8,-40 0,-28 0,-22 C0,-28 8,-40 22,-40 C50,-40 56,8 0,44Z" fill="#ffb3c4" {stroke()}/>'
        f'<path d="M0,44 C-30,24 -44,0 -40,-20 L0,-22 Z" fill="#ff9db3" opacity=".6"/>'
        f'<path d="M-30,-24 q-8,10 -4,22" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".9"/>'
        + face(0, -2, 1.0, "smile")
    )


def labradorite():
    """拉长石 tumbled stone with blue/teal flash."""
    return (
        f'<path d="M-48,8 C-52,-24 -20,-40 8,-38 C40,-36 56,-12 50,14 C44,38 14,46 -12,42 C-36,38 -46,28 -48,8Z" fill="#3e4a5c" {stroke()}/>'
        f'<path d="M-36,6 C-34,-18 -8,-28 14,-26 C30,-22 40,-8 36,6 C24,-6 0,-10 -36,6Z" fill="url(#labGrad)" opacity=".95"/>'
        f'<path d="M-30,20 C-8,4 18,8 36,18 C20,30 -12,32 -30,20Z" fill="#46d1c6" opacity=".45"/>'
        f'<path d="M-30,-18 q8,-10 22,-12" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" opacity=".8"/>'
        + face(0, 8, 1.05, "open")
    )


def tumble(c1, c2):
    """small polished stone."""
    return (
        f'<path d="M-26,4 C-28,-14 -10,-22 6,-21 C22,-20 30,-6 27,8 C24,20 8,24 -6,22 C-20,20 -25,14 -26,4Z" fill="{c1}" {stroke(2)}/>'
        f'<path d="M-16,-10 q6,-6 14,-7" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".85"/>'
        f'<path d="M-6,22 C8,24 24,20 27,8 C18,14 4,16 -6,22Z" fill="{c2}" opacity=".6"/>'
    )


def coin():
    """lucky gold coin (铜钱)."""
    return (
        f'<circle r="22" fill="#f5c24a" {stroke(2)}/>'
        f'<circle r="16" fill="none" stroke="#c98d1d" stroke-width="2"/>'
        f'<rect x="-6" y="-6" width="12" height="12" fill="#b0221f" {stroke(1.8)}/>'
        f'<path d="M-14,-12 a18,18 0 0 1 10,-6" fill="none" stroke="#fff6c8" stroke-width="2.6" stroke-linecap="round"/>'
    )


def sparkle(x, y, r, c="#ffe08a"):
    return (f'<path d="M{x},{y-r} Q{x+r*.18},{y-r*.18} {x+r},{y} Q{x+r*.18},{y+r*.18} {x},{y+r} '
            f'Q{x-r*.18},{y+r*.18} {x-r},{y} Q{x-r*.18},{y-r*.18} {x},{y-r}Z" fill="{c}"/>')


def confetti(x, y, c, rot):
    return g(f'<path d="M-10,0 q5,-8 10,0 t10,0" fill="none" stroke="{c}" stroke-width="4.5" stroke-linecap="round"/>', x, y, 1, rot)


# ---------------------------------------------------------------- hero by design
CLEAR = ("#eaf6ff", "#c9e3f5", "#ffffff")
AMETHYST = ("#c39cf0", "#9b6fd6", "#efe2ff")
CITRINE = ("#ffd25e", "#f2a922", "#fff3c2")
ROSE = ("#ffc6d3", "#ff9fb6", "#fff0f4")

DESIGNS = [
    {"id": "01", "lines": [["給你"], [("Ong", "en")]], "hero": "geode", "file": "01_Gei_Ni_Ong"},
    {"id": "02", "lines": [["我", ("Ong", "en"), "了，"], ["你", ("Ong", "en"), "了吗？"]], "hero": "clear", "file": "02_Wo_Ong_Le"},
    {"id": "03", "lines": [[("Ong", "en")], ["来料"]], "hero": "citrine", "file": "03_Ong_Lai_Liao"},
    {"id": "04", "lines": [["这轮还不"], [("Ong", "en"), "？"]], "hero": "rose", "file": "04_Zhe_Lun_Hai_Bu_Ong"},
    {"id": "05", "lines": [["一拿就"], [("Ong", "en")]], "hero": "labradorite", "file": "05_Yi_Na_Jiu_Ong"},
]


def headline(lines, cy):
    """Title plate centred at (W/2, cy)."""
    n = len(lines)
    has_mixed = any(len(l) > 1 for l in lines)
    fs = 100 if has_mixed else 150
    lh = fs * 1.08
    plate_h = n * lh + 70
    plate_w = 640
    top = cy - plate_h / 2
    out = [
        f'<g transform="rotate(-3 {W/2} {cy})">',
        f'<rect x="{W/2-plate_w/2+8}" y="{top+10}" width="{plate_w}" height="{plate_h}" rx="38" fill="#3a0608" opacity=".45"/>',
        f'<rect x="{W/2-plate_w/2}" y="{top}" width="{plate_w}" height="{plate_h}" rx="38" fill="#7c0e14" stroke="#f2c35b" stroke-width="7"/>',
        f'<rect x="{W/2-plate_w/2+14}" y="{top+14}" width="{plate_w-28}" height="{plate_h-28}" rx="28" fill="none" stroke="#f2c35b" stroke-width="2.2" stroke-dasharray="2 9" stroke-linecap="round"/>',
    ]
    for i, parts in enumerate(lines):
        y = top + 35 + lh * (i + 0.5) + fs * 0.36
        spans = []
        for p in parts:
            if isinstance(p, tuple):
                spans.append(f'<tspan font-family="Fredoka" font-weight="700" font-size="{fs*1.12:.0f}" fill="url(#gold)">{p[0]}</tspan>')
            else:
                spans.append(f'<tspan font-family="Chiron" font-weight="900" fill="#ffe7a8">{p}</tspan>')
        body = "".join(spans)
        common = f'x="{W/2}" y="{y:.1f}" text-anchor="middle" font-size="{fs}" letter-spacing="2"'
        out.append(f'<text {common} stroke="#3a0608" stroke-width="16" stroke-linejoin="round" fill="#3a0608">{body}</text>')
        out.append(f'<text {common}>{body}</text>')
    out.append("</g>")
    return "".join(out), top, top + plate_h


def hero_svg(kind):
    if kind == "geode":
        return geode(), 2.05
    if kind == "clear":
        return cluster(*CLEAR, base="#c9b49a"), 2.0
    if kind == "citrine":
        return cluster(*CITRINE, base="#b78a5a", mood="open"), 2.0
    if kind == "rose":
        return heart_quartz(), 2.0
    if kind == "labradorite":
        return labradorite(), 2.0
    raise ValueError(kind)


def build_svg(d):
    random.seed(int(d["id"]))
    title, t_top, t_bot = headline(d["lines"], 420)
    hero, hs = hero_svg(d["hero"])

    # supporting cast: everything the shop sells, swapped so the hero isn't repeated
    side_left_tall = crystal_point(*(AMETHYST if d["hero"] != "geode" else CITRINE), mood="smile")
    side_right = crystal_ball()
    small_top_left = bracelet()
    small_top_right = heart_quartz() if d["hero"] != "rose" else tumble("#b48be0", "#7d4fc0")
    under_left = dino_egg()
    under_right = geode() if d["hero"] != "geode" else cluster(*CLEAR, base="#c9b49a")
    extra = labradorite() if d["hero"] != "labradorite" else heart_quartz()

    items = [
        # crown above the plate
        g(crystal_point(*CITRINE, mood="w") if d["hero"] != "citrine" else crystal_point(*ROSE, mood="w"), 300, 130, 1.05, -8),
        g(coin(), 440, 70, 1.2, 10),
        g(tumble("#b48be0", "#7d4fc0"), 450, 175, 0.9, -6),
        g(coin(), 590, 120, 1.0, -14),
        g(small_top_left, 125, 165, 1.75, -12),
        g(small_top_right, 728, 160, 1.6, 12),
        # peeking out on both sides of the plate
        g(side_left_tall, 52, 440, 1.3, -14),
        g(tumble("#ffd25e", "#f2a922"), 818, 370, 1.0, 18),
        # the pile under the plate (kept inside the panel, ~5 mm from the fold)
        g(under_right, 165, 990, 1.45, 4),
        g(extra, 712, 985, 1.4, -6),
        g(hero, 432, 900, hs * 1.3, 0),
        g(under_left, 112, 690, 1.5, -10),
        g(side_right, 752, 680, 1.3, 8),
        g(tumble("#c9e3f5", "#8fc1e6"), 300, 1110, 0.9, -10),
        g(tumble("#ffc6d3", "#ff9fb6"), 560, 1112, 0.85, 8),
        g(coin(), 430, 1112, 1.0, -20),
        g(coin(), 820, 1120, 0.8, 16),
        g(coin(), 45, 1120, 0.8, -8),
        g(coin(), 320, 720, 0.8, 12),
        g(coin(), 560, 735, 0.75, -12),
    ]
    deco = [
        sparkle(215, 40, 16), sparkle(830, 220, 14, "#fff2c4"), sparkle(30, 290, 12),
        sparkle(640, 700, 15), sparkle(230, 670, 12, "#fff2c4"), sparkle(660, 40, 10, "#fff"),
        sparkle(840, 690, 11), sparkle(30, 650, 10, "#fff"), sparkle(840, 1010, 13),
        sparkle(30, 1170, 12, "#fff2c4"), sparkle(300, 900, 12, "#fff"),
        confetti(210, 250, "#5fd0a0", -30), confetti(640, 250, "#7ec8ff", 20),
        confetti(450, 660, "#ffd36b", 60), confetti(30, 380, "#ff9fb6", -10),
        confetti(570, 1180, "#7ec8ff", 25), confetti(830, 1160, "#ffd36b", 80),
        confetti(310, 1180, "#5fd0a0", 0),
    ]
    dots = "".join(
        f'<circle cx="{random.uniform(10,850):.0f}" cy="{random.uniform(10,1185):.0f}" r="{random.uniform(1.5,3.2):.1f}" fill="#ffe08a" opacity="{random.uniform(.35,.8):.2f}"/>'
        for _ in range(70)
    )

    defs = """
<defs>
  <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff3c0"/><stop offset=".55" stop-color="#ffd166"/><stop offset="1" stop-color="#e8a531"/>
  </linearGradient>
  <radialGradient id="ballGrad" cx=".38" cy=".35" r=".75">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#dff1ff"/><stop offset="1" stop-color="#9fd0f0"/>
  </radialGradient>
  <linearGradient id="labGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#4fe0d0"/><stop offset=".5" stop-color="#3a8cff"/><stop offset="1" stop-color="#8a6cff"/>
  </linearGradient>
  <pattern id="plaid" width="120" height="120" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="120" height="120" fill="none"/>
    <rect x="0" y="0" width="60" height="120" fill="#000" opacity=".07"/>
    <rect x="0" y="0" width="120" height="60" fill="#000" opacity=".07"/>
    <path d="M90,0 V120 M0,90 H120" stroke="#ffd36b" stroke-width="1.5" opacity=".14"/>
  </pattern>
  <clipPath id="panel"><rect width="860" height="1195"/></clipPath>
</defs>"""
    body = (
        dots + "".join(deco[:11]) + "".join(items) + "".join(deco[11:]) + title
    )
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="86mm" height="119.5mm">'
            f'{defs}<g clip-path="url(#panel)">{body}</g></svg>')


def html(svg, font_dir):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Chiron;src:url('file://{font_dir}/ChironGoRoundTC.ttf');font-weight:100 900}}
@font-face{{font-family:Fredoka;src:url('file://{font_dir}/Fredoka.ttf');font-weight:300 700}}
@page{{size:86mm 119.5mm;margin:0}}
html,body{{margin:0;padding:0;background:transparent}}
svg{{display:block}}
</style></head><body>{svg}</body></html>"""


if __name__ == "__main__":
    out = Path(sys.argv[1])
    font_dir = sys.argv[2]
    out.mkdir(parents=True, exist_ok=True)
    for d in DESIGNS:
        (out / f"{d['file']}_front.html").write_text(html(build_svg(d), font_dir), encoding="utf-8")
        print(d["file"])
