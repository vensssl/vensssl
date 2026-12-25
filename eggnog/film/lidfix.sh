#!/bin/bash
# True renders for the blink frames listed by lids.py, then rebuild those shots.  PY=<python> film/lidfix.sh
cd "$(dirname "$0")"; O="--w 720 --spp 6 --threads 2"; L=../out/log/lids.txt
go() { for x in "$@"; do f=$(awk -v s=$x '$1==s{print $2}' $L); [ -n "$f" ] && $PY render.py $x $O --frames $f >> ../out/log/lid.$x.log 2>&1; done; }
go burst hall drunk boss & go pres bed smug court & wait
printf "burst\npres\nbed\nsmug\ncourt hall\nboss drunk\n" | xargs -P 4 -I{} sh -c "$PY synth.py {}"
$PY finish.py --out ../out/eggnog-riot-final.mp4; echo FINISHED
