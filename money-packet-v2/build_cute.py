"""V2 'cute' colourways: light background + watercolour crystal stickers on the front.

Uses V1 packet #2 (「我Ong了，你Ong了吗？」) for the dieline, back panel, logo and the
original headline lettering. The dark-red paper is removed, the gold artwork is
recoloured for a light background, and the front gets the sticker illustrations.

usage: python build_cute.py <V1.pdf> <font_dir> <work_dir> <out_dir>
"""
import base64
import colorsys
import io
import subprocess
import sys
from pathlib import Path

import numpy as np
import pymupdf as fitz
from PIL import Image

import crystals_wc as cw

K = 72 / 25.4
DPI = 600
# V1 packet #2 on the sheet (mm)
PACKET = fitz.Rect(256.9, 73.4, 440.4, 281.0)
FRONT = fitz.Rect(341.4, 98.5, 427.4, 267.5)        # dotted front panel
FRONT_CLEAR = fitz.Rect(341.7, 203.0, 427.1, 267.3)  # V1 wave lines under the headline
BG_DO, FRONT_PHOTO_DO, BACK_PHOTO_DO = b"/Im33 Do", b"/Im34 Do", b"/Im57 Do"
QR = fitz.Rect(293.3, 188.4, 307.1, 201.7)              # "SCAN ME!" placeholder
BACK_PHOTO_XREF, BACK_PHOTO_BOX = 57, fitz.Rect(259.0, 208.9, 341.4, 249.6)

COLOURWAYS = {
    "A_peach_pink": dict(
        name="蜜桃粉", bg_top="#ffe6df", bg_bottom="#ffc9c2", check="#ffffff", check_op=.38,
        line="#f7a9a2", ink_dark="#9b1023", ink_light="#e2384a", spark="#f4b63f"),
    "B_butter_yellow": dict(
        name="奶油黄", bg_top="#fff4d1", bg_bottom="#ffe08f", check="#ffffff", check_op=.45,
        line="#f6c860", ink_dark="#a3101f", ink_light="#e0333f", spark="#ff8f6b"),
}


def mm(r):
    return fitz.Rect(r.x0 * K, r.y0 * K, r.x1 * K, r.y1 * K)


def v1_artwork(src):
    """V1 sheet without the red paper and the crystal photos (vector, transparent)."""
    d = fitz.open(src)
    p = d[0]
    c = p.read_contents()
    first_fill = c.index(b"h\r\nf*\r\n")
    c = c[:first_fill] + b"h\r\nn \r\n" + c[first_fill + 7:]
    for op in (BG_DO, FRONT_PHOTO_DO, BACK_PHOTO_DO):
        assert c.count(op) == 1, op
        c = c.replace(op, b" " * len(op))
    assert len(p.get_contents()) == 1
    d.update_stream(p.get_contents()[0], c)
    p.add_redact_annot(mm(FRONT_CLEAR))
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                       graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
                       text=fitz.PDF_REDACT_TEXT_NONE)
    return d


def recolour(img, ink_dark, ink_light):
    """gold / white artwork -> red ink ramp; other colours (guides, notes) unchanged."""
    a = np.asarray(img).astype(np.float32) / 255
    rgb, alpha = a[..., :3], a[..., 3:]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    goldish = (r >= g) & (g >= b * .9) & (r - b > .12)
    whiteish = (sat < .12) & (mx > .8)
    m = (goldish | whiteish) & (alpha[..., 0] > 0)
    lum = .3 * r + .59 * g + .11 * b
    t = np.clip((lum - .35) / .6, 0, 1)[..., None]
    d = np.array([int(ink_dark[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    l = np.array([int(ink_light[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    ramp = d * (1 - t) + l * t
    out = np.where(m[..., None], ramp, rgb)
    return Image.fromarray((np.concatenate([out, alpha], -1) * 255).astype(np.uint8), "RGBA")


def back_photo(src):
    d = fitz.open(src)
    pm = fitz.Pixmap(d, BACK_PHOTO_XREF)
    sm = fitz.Pixmap(d, int(d.xref_get_key(BACK_PHOTO_XREF, "SMask")[1].split()[0]))
    pm = fitz.Pixmap(pm, sm)
    if pm.n - pm.alpha != 3:
        pm = fitz.Pixmap(fitz.csRGB, pm)
    return Image.open(io.BytesIO(pm.tobytes("png")))


def data_uri(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def rel(r):
    """sheet mm -> packet-local mm"""
    return (r.x0 - PACKET.x0, r.y0 - PACKET.y0, r.width, r.height)


# --- front layout: (crystal fn, centre x, centre y, width) in front-panel mm (86 x 169)
FRONT_LAYOUT = [
    # around the headline (headline sits at ~ x 9-69, y 57-93)
    (cw.citrine_bracelet, 11, 51, 18, -10),
    (cw.amethyst_sphere, 77, 52, 15, 0),
    (cw.rose_bracelet, 78, 97, 13, 8),
    (cw.clear_quartz_point, 6, 99, 11, -12),
    # the pile under the headline
    (cw.super_seven_bracelet, 9, 132, 13, 0),
    (cw.green_phantom_bracelet, 79, 133, 13, 0),
    (cw.amethyst_egg, 29, 104, 17, -10),
    (cw.citrine_sphere, 58, 103, 15, 0),
    (cw.ammolite, 12, 114, 19, -16),
    (cw.citrine_egg, 73, 116, 25, 8),
    (cw.amethyst_heart, 21, 149, 26, -6),
    (cw.labradorite, 67, 150, 22, 10),
    (cw.amethyst_cathedral, 43, 128, 34, 0),
    (cw.aquamarine_bracelet, 44, 158, 20, 4),
]


def sparkle_svg(x, y, r, c):
    return (f'<path d="M{x},{y-r} Q{x+r*.15},{y-r*.15} {x+r},{y} Q{x+r*.15},{y+r*.15} {x},{y+r} '
            f'Q{x-r*.15},{y+r*.15} {x-r},{y} Q{x-r*.15},{y-r*.15} {x},{y-r}Z" fill="{c}"/>')


def page_html(cfg, art_uri, photo_uri, font_dir):
    W, H = PACKET.width, PACKET.height
    fx, fy, fw, fh = rel(FRONT)
    px, py, pw, ph = rel(BACK_PHOTO_BOX)
    stickers = []
    for fn, x, y, w, rot in FRONT_LAYOUT:
        svg = cw.sticker_svg(fn, 100).replace('width="100" height="100"', 'width="100%" height="100%"')
        stickers.append(
            f'<div class="st" style="left:{fx + x - w/2:.2f}mm;top:{fy + y - w/2:.2f}mm;width:{w}mm;height:{w}mm;'
            f'transform:rotate({rot}deg)">{svg}</div>')
    sparks = "".join(
        sparkle_svg(x, y, r, c) for x, y, r, c in [
            (fx + 6, fy + 52, 1.6, cfg["spark"]), (fx + 82, fy + 75, 1.3, "#fff"), (fx + 60, fy + 92, 1.2, cfg["spark"]),
            (fx + 24, fy + 96, 1.0, "#fff"), (fx + 82, fy + 116, 1.5, cfg["spark"]), (fx + 4, fy + 113, 1.2, "#fff"),
            (fx + 58, fy + 142, 1.1, "#fff"), (fx + 31, fy + 166, 1.2, cfg["spark"]), (fx + 82, fy + 165, 1.3, "#fff"),
        ])
    dots = "".join(f'<circle cx="{fx + x}" cy="{fy + y}" r=".45" fill="{c}"/>' for x, y, c in [
        (16, 76, cfg["spark"]), (70, 72, "#fff"), (40, 100, cfg["spark"]), (86 - 6, 104, "#fff"), (22, 168, "#fff"),
        (64, 168, cfg["spark"]), (3, 80, "#fff"), (52, 120, "#fff")])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Chiron;src:url('file://{font_dir}/ChironGoRoundTC.ttf');font-weight:100 900}}
html,body{{margin:0;padding:0}}
#p{{position:relative;width:{W}mm;height:{H}mm;overflow:hidden;
  background:linear-gradient(180deg,{cfg['bg_top']},{cfg['bg_bottom']})}}
#check{{position:absolute;inset:0;opacity:{cfg['check_op']};
  background-image:linear-gradient(90deg,{cfg['check']} 50%,transparent 50%),linear-gradient(0deg,{cfg['check']} 50%,transparent 50%);
  background-size:9mm 9mm;mix-blend-mode:soft-light}}
#lines{{position:absolute;inset:0;opacity:.32;
  background-image:linear-gradient(90deg,transparent calc(9mm - .35mm),{cfg['line']} calc(9mm - .35mm)),linear-gradient(0deg,transparent calc(9mm - .35mm),{cfg['line']} calc(9mm - .35mm));
  background-size:9mm 9mm}}
img,svg.ov,.st{{position:absolute}}
.st svg{{display:block;overflow:visible}}
</style></head><body><div id="p">
<div id="lines"></div><div id="check"></div>
<img src="{photo_uri}" style="left:{px}mm;top:{py}mm;width:{pw}mm;height:{ph}mm">
<img src="{art_uri}" style="left:0;top:0;width:{W}mm;height:{H}mm">
<div style="position:absolute;left:{QR.x0-PACKET.x0}mm;top:{QR.y0-PACKET.y0}mm;width:{QR.width}mm;height:{QR.height}mm;background:#fff;border:.35mm solid {cfg['ink_light']};border-radius:1mm;box-sizing:border-box"></div>
<svg class="ov" viewBox="0 0 {W} {H}" style="left:0;top:0;width:{W}mm;height:{H}mm">{dots}{sparks}</svg>
{''.join(stickers)}
</div></body></html>"""


RENDER_JS = """
const { chromium } = require('playwright');
(async () => {
  const [html, png, w, h, scale] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: Math.ceil(+w), height: Math.ceil(+h) }, deviceScaleFactor: +scale });
  await p.goto('file://' + html);
  await p.evaluate(() => document.fonts.ready);
  await p.locator('#p').screenshot({ path: png });
  await b.close();
})();
"""


def main(src, font_dir, work, out):
    work, out = Path(work), Path(out)
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    art_doc = v1_artwork(src)
    pix = art_doc[0].get_pixmap(dpi=DPI, clip=mm(PACKET), alpha=True)
    art = Image.frombytes("RGBA", (pix.width, pix.height), pix.samples)
    photo = back_photo(src)
    (work / "render.js").write_text(RENDER_JS)
    css_w, css_h = PACKET.width / 25.4 * 96, PACKET.height / 25.4 * 96
    for key, cfg in COLOURWAYS.items():
        html = work / f"{key}.html"
        html.write_text(page_html(cfg, data_uri(recolour(art, cfg["ink_dark"], cfg["ink_light"])),
                                  data_uri(photo), font_dir), encoding="utf-8")
        png = work / f"{key}.png"
        subprocess.run(["node", str(work / "render.js"), str(html), str(png),
                        str(css_w), str(css_h), str(DPI / 96)], check=True)
        im = Image.open(png).convert("RGB")
        name = f"Ong_Ong_Money_Packet_V2_{key}_02_Wo_Ong_Le"
        doc = fitz.open()
        pg = doc.new_page(width=PACKET.width * K, height=PACKET.height * K)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=95, dpi=(DPI, DPI))
        pg.insert_image(pg.rect, stream=buf.getvalue())
        doc.save(out / f"{name}.pdf", deflate=True)
        im.resize((im.width // 4, im.height // 4), Image.LANCZOS).save(out / f"{name}_preview.png")
        fr = rel(FRONT)
        s = DPI / 25.4
        im.crop((int(fr[0] * s), int(fr[1] * s), int((fr[0] + fr[2]) * s), int((fr[1] + fr[3]) * s))
                ).resize((int(fr[2] * s / 2.5), int(fr[3] * s / 2.5)), Image.LANCZOS).save(out / f"{name}_front.png")
        print("built", name)


if __name__ == "__main__":
    main(*sys.argv[1:5])
