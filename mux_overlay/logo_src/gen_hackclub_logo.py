#!/usr/bin/env python3
"""
Generate the Hack Club flag logo macro for gf180mcuD (GDS + LEF + blackbox Verilog).

The artwork is rasterized onto a 1 um grid and drawn as solid metal on Metal1-5,
the same way as the Tiny Tapeout corner logos. The red flag and the pole become
metal, the white "HACK CLUB" lettering is left open.

Usage:
    pip install klayout pillow
    python3 gen_hackclub_logo.py [--width 250] [--out ../logo/gf180mcuD]
"""

import argparse
import pathlib

import klayout.db as db
from PIL import Image, ImageFilter

NAME = "hackclub_logo_corner_tl"

# gf180mcuD GDS layers: Metal1, Metal2, Metal3, Metal4, Metal5
METAL_LAYERS = [(34, 0), (36, 0), (42, 0), (46, 0), (81, 0)]
LEF_LAYERS = ["Metal1", "Metal2", "Metal3", "Metal4", "Metal5"]
BOUNDARY_LAYER = (0, 0)

PIXEL = 1.0  # um, well above min width/spacing of every metal layer
MORPH = 3  # px, open/close kernel: removes features and gaps < 3 um
OBS_GRID = 4  # um, granularity of the LEF obstruction


def build_mask(png: pathlib.Path, width_px: int, height_px: int) -> Image.Image:
    """Return an 'L' image, 255 = metal, sized width_px x height_px."""
    src = Image.open(png).convert("RGBA")
    mask = Image.new("L", src.size, 0)
    px_src, px_dst = src.load(), mask.load()
    for y in range(src.size[1]):
        for x in range(src.size[0]):
            r, g, b, a = px_src[x, y]
            # Opaque and not white-ish: red flag body or orange pole
            if a >= 128 and min(g, b) < 150:
                px_dst[x, y] = 255
    mask = mask.resize((width_px, height_px), Image.Resampling.BOX)
    mask = mask.point(lambda v: 255 if v >= 128 else 0)
    # Close then open: drop slivers and pinholes narrower than MORPH pixels
    mask = mask.filter(ImageFilter.MaxFilter(MORPH)).filter(ImageFilter.MinFilter(MORPH))
    mask = mask.filter(ImageFilter.MinFilter(MORPH)).filter(ImageFilter.MaxFilter(MORPH))
    return fix_diagonals(mask)


def fix_diagonals(mask: Image.Image) -> Image.Image:
    """Fill pixels so that no two metal pixels touch only at a corner."""
    w, h = mask.size
    px = mask.load()
    changed = True
    while changed:
        changed = False
        for y in range(h - 1):
            for x in range(w - 1):
                a, b = px[x, y], px[x + 1, y]
                c, d = px[x, y + 1], px[x + 1, y + 1]
                if a and d and not b and not c:
                    px[x + 1, y] = 255
                    changed = True
                elif b and c and not a and not d:
                    px[x, y] = 255
                    changed = True
    return mask


def mask_to_region(mask: Image.Image, dbu: float) -> db.Region:
    """Pixel runs -> merged region. Image row 0 is the top of the logo."""
    w, h = mask.size
    px = mask.load()
    step = int(round(PIXEL / dbu))
    region = db.Region()
    for y in range(h):
        gy = (h - 1 - y) * step
        x = 0
        while x < w:
            if px[x, y]:
                x0 = x
                while x < w and px[x, y]:
                    x += 1
                region.insert(db.Box(x0 * step, gy, x * step, gy + step))
            else:
                x += 1
    return region.merged()


def obs_rects(region: db.Region, dbu: float, w_um: int, h_um: int):
    """Coarse covering rectangles for the LEF OBS, one band per OBS_GRID rows."""
    rects = []
    g = int(round(OBS_GRID / dbu))
    for y in range(0, int(round(h_um / dbu)), g):
        band = region & db.Region(db.Box(0, y, int(round(w_um / dbu)), y + g))
        runs = []
        for poly in band.merged().each():
            bb = poly.bbox()
            runs.append([bb.left, bb.right])
        runs.sort()
        merged = []
        for l, r in runs:
            if merged and l <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], r)
            else:
                merged.append([l, r])
        top = min(y + g, int(round(h_um / dbu)))
        rects += [(l * dbu, y * dbu, r * dbu, top * dbu) for l, r in merged]
    return rects


def main():
    here = pathlib.Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--png", type=pathlib.Path, default=here / "hackclub_flag.png")
    ap.add_argument("--width", type=int, default=250, help="logo width in um")
    ap.add_argument("--out", type=pathlib.Path, default=here.parent / "logo" / "gf180mcuD")
    args = ap.parse_args()

    src_w, src_h = Image.open(args.png).size
    w_px = int(round(args.width / PIXEL))
    h_px = int(round(w_px * src_h / src_w))
    w_um, h_um = w_px * PIXEL, h_px * PIXEL

    layout = db.Layout()
    layout.dbu = 0.001
    cell = layout.create_cell(NAME)

    region = mask_to_region(build_mask(args.png, w_px, h_px), layout.dbu)
    # The lettering makes holes in the flag. GDS has no holes, so KLayout would
    # write keyhole polygons with zero-width cut lines; split into hole-free
    # rectangles instead (abutting shapes are merged again by DRC).
    pieces = region.decompose_convex_to_region(db.Polygon.PO_horizontal)
    assert all(p.holes() == 0 for p in pieces.each())
    for layer, dt in METAL_LAYERS:
        cell.shapes(layout.layer(layer, dt)).insert(pieces)
    cell.shapes(layout.layer(*BOUNDARY_LAYER)).insert(db.DBox(0, 0, w_um, h_um))

    out = args.out / NAME
    for sub in ("gds", "lef", "src"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    opts = db.SaveLayoutOptions()
    opts.write_context_info = False
    layout.write(str(out / "gds" / f"{NAME}.gds"), opts)

    rects = obs_rects(region, layout.dbu, w_um, h_um)
    lef = [
        "VERSION 5.7 ;",
        "  NOWIREEXTENSIONATPIN ON ;",
        '  DIVIDERCHAR "/" ;',
        '  BUSBITCHARS "[]" ;',
        f"MACRO {NAME}",
        "  CLASS BLOCK ;",
        f"  FOREIGN {NAME} ;",
        "  ORIGIN 0.000 0.000 ;",
        f"  SIZE {w_um:.3f} BY {h_um:.3f} ;",
        "  OBS",
    ]
    for lname in LEF_LAYERS:
        lef.append(f"      LAYER {lname} ;")
        lef += [f"        RECT {l:.3f} {b:.3f} {r:.3f} {t:.3f} ;" for l, b, r, t in rects]
    lef += ["  END", f"END {NAME}", "END LIBRARY", ""]
    (out / "lef" / f"{NAME}.lef").write_text("\n".join(lef))

    (out / "src" / f"{NAME}.v").write_text(f"(* blackbox *)\nmodule {NAME} ();\nendmodule\n")

    print(f"{NAME}: {w_um:g} x {h_um:g} um, {pieces.count()} shapes/layer, {len(rects)} OBS rects/layer -> {out}")


if __name__ == "__main__":
    main()
