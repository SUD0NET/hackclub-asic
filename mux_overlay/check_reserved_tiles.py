#!/usr/bin/env python3
"""
Check the letter tiles (HACK CLUB, DEEP AI) against the tile grid. Fails if:

- a project is placed on a letter tile slot: the tt-multiplexer placer doesn't
  know about artwork in tile slots, so once the free slots before them are
  taken it would put the next project right on top of the letters
- a letter tile is not exactly on its slot: one that sticks out of its slot
  overlaps the top-level routing next to it, and the build only finds out in
  Magic's illegal overlap check, ~25 minutes into hardening tt_top

Run after `tt/configure.py --update-shuttle` (which writes
tt-multiplexer/cfg/modules_placed.yaml) with TT_CONFIG set as for the build.
"""

import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tt-multiplexer" / "py"))
os.chdir(ROOT / "tt-multiplexer" / "py")

import tt  # noqa: E402

# (column, row) slot -> letter tile macro placed on it, see mux_overrides.yaml
RESERVED = {
    (0, 19): "hackclub_art_tile_ha",
    (1, 19): "hackclub_art_tile_ck",
    (2, 19): "hackclub_art_tile_cl",
    (3, 19): "hackclub_art_tile_ub",
    (5, 19): "deepai_art_tile_de",
    (6, 19): "deepai_art_tile_ep",
    (7, 19): "deepai_art_tile_ai",
}


def nm(v):
    return round(v.um * 1000)


def slot_box(tti, muxes, col, row):
    """Lower-left corner and size (nm) of a tile slot: power switch + project.

    Same arithmetic as tt.elements.Branch: the slots of a mux row start at the
    mux's x, one block pitch apart, with odd blocks above the mux and even ones
    below it.
    """
    glb = tti.layout.glb
    mux_id, blk_id = tti.placer.p2l(col, row)
    mux = muxes[mux_id]
    half = tti.cfg.tt.grid.x // 2
    x = nm(mux.pos.x) + (col % half) * glb.block.pitch
    if blk_id & 1:
        y = nm(mux.pos.y) + mux.elem.height + glb.margin.y
    else:
        y = nm(mux.pos.y) - glb.margin.y - glb.block.height
    return x, y, glb.block.width, glb.block.height


def check_positions(tti):
    macros = tti.die.get_sub_macros()
    muxes = {}
    for m in macros:
        hit = re.search(r"branch\[(\d+)\]", m.inst_name)
        if m.mod_name == "tt_mux" and hit:
            muxes[int(hit.group(1))] = m
    placed = {m.mod_name: m for m in macros}

    errors = []
    for site, name in RESERVED.items():
        want = slot_box(tti, muxes, *site)
        m = placed.get(name)
        if m is None:
            errors.append(f"letter tile '{name}' for slot {site} is not in the layout")
            continue
        got = (nm(m.pos.x), nm(m.pos.y), m.elem.width, m.elem.height)
        if got != want:
            errors.append(f"letter tile '{name}' is at x={got[0]} y={got[1]} ({got[2]} x {got[3]}), "
                          f"slot {site} is x={want[0]} y={want[1]} ({want[2]} x {want[3]}), in nm")
    return errors


def main():
    tti = tt.TinyTapeout()
    placer = tti.placer

    clashes = []
    for mod in placer.modules:
        for site in placer._sites_for_module(mod, mod.pos_x, mod.pos_y):
            if site in RESERVED:
                clashes.append((mod.name, site))

    free = sorted(set(placer.pgrid_free) - set(RESERVED), key=lambda xy: (-xy[1], xy[0]))
    if clashes:
        for name, site in clashes:
            print(f"ERROR: project '{name}' is placed on tile {site}, which holds the "
                  f"'{RESERVED[site]}' letter tile")
        print("No other slot can take it (the placer rejects the remaining free slots). "
              "To make room, remove letter tiles from mux_overrides.yaml.")
        sys.exit(1)

    errors = check_positions(tti)
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        print("Fix the x/y offsets in mux_overrides.yaml.")
        sys.exit(1)

    # Not every free slot can take a project (e.g. ones facing a missing mux)
    print("Letter tiles are on their slots and no project covers them. "
          f"Other free tile slots: {free}")


if __name__ == "__main__":
    main()
