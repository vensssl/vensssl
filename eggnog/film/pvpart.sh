#!/bin/bash
# Redo some shots of the preview.  PY=<python> film/pvpart.sh shot shot ...
cd "$(dirname "$0")/.."; export SRC=$PWD/out/pv/frames DST=$PWD/out/pv/full; for x in "$@"; do rm -rf $SRC/$x $DST/$x; done
for k in 0 1; do for x in "$@"; do echo "$x $k"; done; done | xargs -P 4 -L1 sh -c "$PY film/render.py \$0 --w 270 --spp 4 --threads 1 --part \$1/2 --out $SRC/\$0 > out/pv/\$0.\$1.log 2>&1"
printf "%s\n" "$@" | xargs -P 4 -I{} $PY film/synth.py {}
