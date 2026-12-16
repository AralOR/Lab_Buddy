#!/bin/sh
# usage: render.sh <scad> <png> <camera> [width height]
W=${4:-1400}; H=${5:-1050}
xvfb-run -a -s '-screen 0 1600x1200x24' openscad --colorscheme=Tomorrow --imgsize=$W,$H --projection=p --camera=$3 -o "$2" "$1" > "$2.log" 2>&1
