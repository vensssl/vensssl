#!/bin/bash
# Fast rough version of the whole film for approval.  PY=<python> film/preview.sh
cd "$(dirname "$0")/.."; export SRC=$PWD/out/pv/frames DST=$PWD/out/pv/full; rm -rf out/pv; mkdir -p out/pv
printf "%s\n" burst pres bed yard smash smug riot court morning hall boss drunk mug feet | xargs -P 4 -I{} sh -c "$PY film/render.py {} --w 270 --spp 4 --threads 1 --out $SRC/{} > out/pv/{}.log 2>&1"
printf "%s\n" burst pres bed yard smash smug riot court morning hall boss drunk mug feet | xargs -P 4 -I{} $PY film/synth.py {}
$PY film/finish.py --out out/pv/preview.mp4
