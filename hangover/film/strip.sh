#!/bin/bash
# strip.sh shot f,f,f... : tiny stills at the given frames -> $O/st_<shot>.png
O=/tmp/claude-0/s/281352478432/scratchpad/o; cd "$(dirname "$0")"; rm -rf $O/st/$1; $HOME/bl/bin/python render.py $1 --still $2 --w 200 --spp 4 --threads 2 --out $O/st/$1 2>&1 | grep -E "Error|Trace|File|MISS|SETUP" | grep -v CUEW | cut -c1-220; ffmpeg -v error -y -pattern_type glob -i "$O/st/$1/*.png" -vf "tile=8x1" -frames:v 1 $O/st_$1.png
