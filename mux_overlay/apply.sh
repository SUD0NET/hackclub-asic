#!/usr/bin/env bash
#
# Apply the Hack Club overlay on top of the tt-multiplexer submodule:
#   - patches/*.patch : upstream fixes not yet in the pinned submodule commit
#   - logo/<pdk>/*    : extra logo macros (picked up by ol2/tt_top/build.py)
#
# Run once after `git submodule update`, before building. Safe to re-run.
# Undo with: git -C tt-multiplexer checkout -- . && git -C tt-multiplexer clean -fd logo

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MUX="$ROOT/tt-multiplexer"

for patch in "$ROOT"/mux_overlay/patches/*.patch; do
	name="$(basename "$patch")"
	if git -C "$MUX" apply --reverse --check "$patch" 2>/dev/null; then
		echo "mux_overlay: already applied: $name"
	else
		git -C "$MUX" apply "$patch"
		echo "mux_overlay: applied: $name"
	fi
done

cp -r "$ROOT"/mux_overlay/logo/. "$MUX/logo/"
echo "mux_overlay: copied logos: $(ls "$ROOT"/mux_overlay/logo/*/ | tr '\n' ' ')"
