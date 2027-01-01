#!/bin/bash
# stills.sh w spp shots... : stills side by side -> $O/r.png
O=/tmp/claude-0/s/281352478432/scratchpad/o; cd "$(dirname "$0")"; W=$1; S=$2; shift 2; C=(); I=(); for s in "$@"; do rm -f $O/$s.png; C+=("still.py $s $O/$s.png $W $S"); I+=($O/$s.png); done; ./go.sh "${C[@]}"; ./tile.sh 760 $O/r_$1.png ${I[@]}
