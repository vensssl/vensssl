#!/bin/bash
# One shot as a finished clip.  PY=<python> film/clipshot.sh <shot> [width] [spp]
cd "$(dirname "$0")/.."; export SRC=$PWD/out/one/frames DST=$PWD/out/one/full; rm -rf out/one; mkdir -p out/one
for k in 0 1; do $PY film/render.py $1 --w ${2:-720} --spp ${3:-6} --threads 2 --part $k/2 --out $SRC/$1 > out/one/$k.log 2>&1 & done; wait
f=$($PY film/synth.py scan $1 2>/dev/null | tr ' ' '\n' | awk -F'[:/]' 'NF==3 && ($2>130 || $3>12) {print $1}' | paste -sd,); [ -n "$f" ] && $PY film/render.py $1 --w ${2:-720} --spp ${3:-6} --threads 4 --frames $f --out $SRC/$1 >> out/one/0.log 2>&1
$PY film/synth.py $1; $PY film/finish.py --only $1 --out out/one/$1.mp4; ls -la out/one/*.mp4
