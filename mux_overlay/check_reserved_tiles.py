#!/usr/bin/env python3
"""
Fail if a project is placed on a tile slot used by the Hack Club letter tiles.

The tt-multiplexer placer doesn't know about artwork in tile slots, so once the
free slots before them are taken it would put the next project right on top of
the letters. Run after `tt/configure.py --update-shuttle` (which writes
tt-multiplexer/cfg/modules_placed.yaml) with TT_CONFIG set as for the build.
"""

import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tt-multiplexer" / "py"))
os.chdir(ROOT / "tt-multiplexer" / "py")

import tt  # noqa: E402

# (column, row) slots taken by hackclub_art_tile_{ha,ck,cl,ub}, see mux_overrides.yaml
RESERVED = {(4, 19): "HA", (5, 19): "CK", (6, 19): "CL", (7, 19): "UB"}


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
                  f"'{RESERVED[site]}' Hack Club letter tile")
        print("No other slot can take it (the placer rejects the remaining free slots). "
              "To make room, remove letter tiles from mux_overrides.yaml.")
        sys.exit(1)

    # Not every free slot can take a project (e.g. ones facing a missing mux)
    print(f"Letter tile slots are clear. Other free tile slots: {free}")


if __name__ == "__main__":
    main()
