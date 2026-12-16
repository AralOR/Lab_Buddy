#!/bin/sh
# Slices the single plate and the individual parts with PrusaSlicer 2.7; prints any stability warnings to the screen.
cd "$(dirname "$0")/.."
O="--bed-shape 0x0,420x0,420x420,0x420 --max-print-height 400 --nozzle-diameter 0.4 --layer-height 0.2 --first-layer-height 0.2 --perimeters 2 --top-solid-layers 4 --bottom-solid-layers 4 --fill-density 10% --fill-pattern gyroid --skirts 0 --brim-width 3 --filament-diameter 1.75 --filament-density 1.27 --temperature 240 --bed-temperature 80"
prusa-slicer --export-gcode $O --dont-arrange -o /tmp/single_plate.gcode single_plate_420x420.3mf
for f in stl_parts/*.stl; do echo "== $f"; prusa-slicer --export-gcode $O --center 210,210 -o /tmp/part.gcode "$f"; done
