#!/bin/bash
# Whole final film, resumable (finished frames are skipped).  W=720 (enlarged to 1080x1920) or W=1080.
# PY=<python> W=720 SPP=8 ./final.sh   -> ../../output/plane_bar.mp4
cd "$(dirname "$0")"; W=${W:-720}; SPP=${SPP:-8}; F=$PWD/../out/final$W; mkdir -p $F/log
go() { for s in "$@"; do for try in 1 2 3; do $PY render.py $s --w $W --spp $SPP --threads 2 --out $F/$s >> $F/log/$s.log 2>&1 && break; done; done; }
go hook bet no fine mistake loop flight & go landing top again jail theft second & wait
(cd ../audio && $PY mix.py --music raw/jazz11.mp3 > ../out/mix.log 2>&1); DST=$F $PY finish.py --crf 20 --out ../../output/plane_bar.mp4 && echo FILM DONE
# keep the result even if nobody is there to collect it
cd ../.. && git add -f output/plane_bar.mp4 && git commit -qm "Plane outside a bar: final film" -- output/plane_bar.mp4 && for i in 1 2 3 4; do git push -q -u origin HEAD:claude/confident-cray-mohsy9 && break; sleep 15; done
