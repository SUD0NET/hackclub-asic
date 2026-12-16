#!/usr/bin/env python3
"""
Generate the letter tiles for gf180mcuD (GDS + LEF + blackbox Verilog).

Each macro is the size of one project tile and holds two bold capitals:
  - "HACK CLUB": HA | CK | CL | UB, top-left tile slots (row 19, columns 0-3)
  - "DEEP AI":   DE | EP | AI,      top-right tile slots (row 19, columns 5-7)
See mux_overrides.yaml for the placement.

The letters are drawn on Metal1-Metal4 only: inside the tile grid the top-level
power straps run on Metal5, so artwork there would short the power grid (the
Tiny Tapeout spine logo is Metal4-only for the same reason).

Usage:
    pip install klayout pillow
    python3 gen_hackclub_tiles.py [--font /path/to/Bold.ttf] [--out ../logo/gf180mcuD]
"""

import argparse
import pathlib
import sys

import klayout.db as db
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gen_hackclub_logo import BOUNDARY_LAYER, MORPH, PIXEL, fix_diagonals, mask_to_region  # noqa: E402

# Macro name prefix -> tiles, two letters each
WORDS = {
    "hackclub_art_tile_": ["HA", "CK", "CL", "UB"],
    "deepai_art_tile_": ["DE", "EP", "AI"],
}

# One gf180mcuD project tile slot (cfg tt.block), in um
TILE_W, TILE_H = 361.2, 160.72
# um. Stroke width scales with cap height; at 103 um the widest stroke (the joint
# of the K) is ~28 um, under the 30 um slotting limit below. 104-110 um land within
# 0.5 um of the limit on the 1 um PIXEL grid, and 120 um failed precheck (~32 um).
CAP_HEIGHT = 103
MARGIN = 6  # um, minimum distance from letters to the tile edge
# um, MSLOT1.1-MSLOT4.1: metal wider than this in both directions needs slots
MAX_METAL_WIDTH = 30

METAL_LAYERS = [(34, 0), (36, 0), (42, 0), (46, 0)]  # Metal1-Metal4, no Metal5
LEF_LAYERS = ["Metal1", "Metal2", "Metal3", "Metal4"]

DEFAULT_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def tile_mask(text: str, font_path: str) -> Image.Image:
    """Two letters, each centered in its half of the tile, on a PIXEL grid."""
    w_px, h_px = int(TILE_W / PIXEL), int(TILE_H / PIXEL)

    # Pick the font size that gives the requested cap height
    probe = ImageFont.truetype(font_path, 1000)
    l, t, r, b = probe.getbbox("H")
    font = ImageFont.truetype(font_path, round(1000 * CAP_HEIGHT / PIXEL / (b - t)))

    mask = Image.new("L", (w_px, h_px), 0)
    draw = ImageDraw.Draw(mask)
    half = w_px / 2
    for i, ch in enumerate(text):
        l, t, r, b = font.getbbox(ch)
        if (r - l) > half - 2 * MARGIN / PIXEL:
            raise ValueError(f"'{ch}' is too wide for half a tile at this cap height")
        x = half * i + (half - (r - l)) / 2 - l
        y = (h_px - (b - t)) / 2 - t
        draw.text((x, y), ch, font=font, fill=255)

    mask = mask.point(lambda v: 255 if v >= 128 else 0)
    mask = mask.filter(ImageFilter.MaxFilter(MORPH)).filter(ImageFilter.MinFilter(MORPH))
    mask = mask.filter(ImageFilter.MinFilter(MORPH)).filter(ImageFilter.MaxFilter(MORPH))
    return fix_diagonals(mask)


def too_wide(region: db.Region, dbu: float) -> db.Region:
    """Parts of `region` wider than MAX_METAL_WIDTH in both x and y.

    Same derivation as the MSLOT.1 rule in the gf180mcuD KLayout deck
    (libs.tech/klayout/tech/drc/rule_decks/mslot.drc): an opening by a
    MAX_METAL_WIDTH square, one axis at a time.
    """
    h = int(round(MAX_METAL_WIDTH / 2 / dbu))
    return region.sized(0, -h, 2).sized(-h, 0, 2).sized(0, h, 2).sized(h, 0, 2)


def write_tile(prefix: str, text: str, font_path: str, out_base: pathlib.Path):
    name = prefix + text.lower()

    layout = db.Layout()
    layout.dbu = 0.001
    cell = layout.create_cell(name)

    region = mask_to_region(tile_mask(text, font_path), layout.dbu)
    # The PIXEL grid is TILE_H rounded down: anchor it at the top of the tile
    region.move(0, int(round((TILE_H - int(TILE_H / PIXEL) * PIXEL) / layout.dbu)))
    inner = db.Box(*(int(round(v / layout.dbu)) for v in (MARGIN, MARGIN, TILE_W - MARGIN, TILE_H - MARGIN)))
    assert (region - db.Region(inner)).is_empty(), f"{name}: letters closer than {MARGIN} um to the edge"
    wide = too_wide(region, layout.dbu)
    if not wide.is_empty():
        boxes = ", ".join(str(p.bbox().to_dtype(layout.dbu)) for p in wide.each())
        sys.exit(f"{name}: strokes wider than {MAX_METAL_WIDTH} um would need metal slots "
                 f"(MSLOT.1), lower CAP_HEIGHT: {boxes}")

    pieces = region.decompose_convex_to_region(db.Polygon.PO_horizontal)
    assert all(p.holes() == 0 for p in pieces.each())
    for layer, dt in METAL_LAYERS:
        cell.shapes(layout.layer(layer, dt)).insert(pieces)
    cell.shapes(layout.layer(*BOUNDARY_LAYER)).insert(db.DBox(0, 0, TILE_W, TILE_H))

    out = out_base / name
    for sub in ("gds", "lef", "src"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    opts = db.SaveLayoutOptions()
    opts.write_context_info = False
    layout.write(str(out / "gds" / f"{name}.gds"), opts)

    lef = [
        "VERSION 5.7 ;",
        "  NOWIREEXTENSIONATPIN ON ;",
        '  DIVIDERCHAR "/" ;',
        '  BUSBITCHARS "[]" ;',
        f"MACRO {name}",
        "  CLASS BLOCK ;",
        f"  FOREIGN {name} ;",
        "  ORIGIN 0.000 0.000 ;",
        f"  SIZE {TILE_W:.3f} BY {TILE_H:.3f} ;",
        "  OBS",
    ]
    for lname in LEF_LAYERS:
        lef += [f"      LAYER {lname} ;", f"        RECT 0.000 0.000 {TILE_W:.3f} {TILE_H:.3f} ;"]
    lef += ["  END", f"END {name}", "END LIBRARY", ""]
    (out / "lef" / f"{name}.lef").write_text("\n".join(lef))

    (out / "src" / f"{name}.v").write_text(f"(* blackbox *)\nmodule {name} ();\nendmodule\n")

    print(f"{name}: {TILE_W:g} x {TILE_H:g} um, {pieces.count()} shapes/layer -> {out}")


def main():
    here = pathlib.Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--font", default=DEFAULT_FONT, help="bold TrueType font")
    ap.add_argument("--out", type=pathlib.Path, default=here.parent / "logo" / "gf180mcuD")
    args = ap.parse_args()
    for prefix, tiles in WORDS.items():
        for text in tiles:
            write_tile(prefix, text, args.font, args.out)


if __name__ == "__main__":
    main()
