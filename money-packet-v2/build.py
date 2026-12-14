"""Build Ong Ong Money Packet V2 from the V1 dieline.

Keeps from V1 (packet #1 on the sheet): dieline, flaps, gluing part, bottom part,
the whole back panel, and the front-panel logo. Replaces the V1 front headline +
crystal photo with the new cute-crystal artwork from front_art.py.

usage: python build.py <V1.pdf> <font_dir> <work_dir> <out_dir>
"""
import subprocess
import sys
from pathlib import Path

import pymupdf as fitz

import front_art

K = 72 / 25.4  # pt per mm

# all in mm, V1 sheet coordinates (top-left origin), packet #1
PACKET = (56.2, 73.4, 239.7, 281.0)          # whole packet artwork incl. flaps
FRONT_ART = (140.7, 148.0, 226.7, 267.5)     # front panel (dotted lines) under the logo
CLEAR_ZONE = (141.0, 150.0, 226.4, 267.3)    # V1 headline/wave lines removed here
V1_FRONT_PHOTO_XREF = 39                      # amethyst photo on packet #1 front
V1_HEADLINE_SHADING = b"/Sh30 sh"             # gold fill of the "給你Ong" outlines


def r(box):
    return fitz.Rect(*(v * K for v in box))



def base_packet(src):
    d = fitz.open(src)
    p = d[0]
    # The V1 headline on packet #1 is a gold shading clipped to the outlined text
    # (redaction does not touch shadings), so drop that one paint operator.
    c = p.read_contents()
    i = c.index(V1_HEADLINE_SHADING)
    assert c.count(V1_HEADLINE_SHADING) == 1
    assert len(p.get_contents()) == 1
    d.update_stream(p.get_contents()[0], c[:i] + b" " * len(V1_HEADLINE_SHADING) + c[i + len(V1_HEADLINE_SHADING):])
    p.add_redact_annot(r(CLEAR_ZONE))
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                       graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
                       text=fitz.PDF_REDACT_TEXT_REMOVE)
    p.delete_image(V1_FRONT_PHOTO_XREF)
    return d


def main(src, font_dir, work, out):
    work, out = Path(work), Path(out)
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    for d in front_art.DESIGNS:
        (work / f"{d['file']}_front.html").write_text(
            front_art.html(front_art.build_svg(d), font_dir), encoding="utf-8")
    subprocess.run(["node", str(Path(__file__).with_name("render.js")), str(work)], check=True)

    base = base_packet(src)
    pk = r(PACKET)
    fa = r(FRONT_ART)
    local_fa = fitz.Rect(fa.x0 - pk.x0, fa.y0 - pk.y0, fa.x1 - pk.x0, fa.y1 - pk.y0)

    sheet = fitz.open()
    for d in front_art.DESIGNS:
        doc = fitz.open()
        pg = doc.new_page(width=pk.width, height=pk.height)
        pg.show_pdf_page(pg.rect, base, 0, clip=pk)            # V1 packet minus old front
        art = fitz.open(work / f"{d['file']}_front.pdf")
        pg.show_pdf_page(local_fa, art, 0)                     # new artwork
        doc.save(out / f"Ong_Ong_Money_Packet_V2_{d['file']}.pdf", garbage=4, deflate=True)
        pg.get_pixmap(dpi=200).save(out / f"Ong_Ong_Money_Packet_V2_{d['file']}.png")
        # front-only preview, as it looks when folded
        pg.get_pixmap(dpi=300, clip=fitz.Rect(local_fa.x0, 98.5 * K - pk.y0, local_fa.x1, local_fa.y1)
                      ).save(out / f"preview_front_{d['file']}.png")
        sheet.insert_pdf(doc)
        print("built", d["file"])
    sheet.save(out / "Ong_Ong_Money_Packet_V2_all.pdf", garbage=4, deflate=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
