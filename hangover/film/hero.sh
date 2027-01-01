#!/bin/bash
# hero.sh spp shots... : full-size stills, two at a time -> ../out/hero
cd "$(dirname "$0")"; mkdir -p ../out/hero; S=$1; shift; export S; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c '$HOME/bl/bin/python still.py {} ../out/hero/{}.png 1080 $S 2>&1 | grep -E "Error|DONE|MISS" | grep -v CUEW | sed "s/^/{} /"'
