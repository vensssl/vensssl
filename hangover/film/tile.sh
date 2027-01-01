#!/bin/bash
# tile.sh height out.png in... : pictures side by side
H=$1; OUT=$2; shift 2; A=(); F=""; n=0; for f in "$@"; do A+=(-i "$f"); F+="[$n]scale=-2:$H[v$n];"; n=$((n+1)); done; for i in $(seq 0 $((n-1))); do F+="[v$i]"; done; ffmpeg -v error -y "${A[@]}" -filter_complex "${F}hstack=$n" -frames:v 1 $OUT
