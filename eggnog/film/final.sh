#!/bin/bash
# Full-quality film, resumable.  PY=<python> film/final.sh
cd "$(dirname "$0")"; mkdir -p ../out/log; O="--w 720 --spp 6 --threads 2"
one() { local st=2; case $1 in riot|smash) st=1;; esac; $PY render.py $1 $O --step $st >> ../out/log/$1.log 2>&1; }
( for x in burst riot hall mug drunk; do one $x; done ) &
( for x in pres smash bed yard smug court morning feet; do one $x; done ) &
wait; while [ ! -e ../out/boss_ok ]; do sleep 10; done
for k in 0 1; do $PY render.py boss $O --part $k/2 >> ../out/log/boss.$k.log 2>&1 & done; wait
# in-betweens that cannot be rebuilt from motion vectors get a true render
extra() { local f; for x in "$@"; do f=$($PY synth.py scan $x 2>/dev/null | tr ' ' '\n' | awk -F'[:/]' 'NF==3 && ($2>130 || $3>12) {print $1}' | paste -sd,); echo "$x $f"; [ -n "$f" ] && $PY render.py $x $O --frames $f >> ../out/log/$x.log 2>&1; done; }
extra burst hall mug drunk boss > ../out/log/extra1.txt & extra pres bed yard smug court morning feet > ../out/log/extra2.txt & wait
sed -i 's/pgrep -f "render.py .* --w 648"/pgrep -f "render.py .* --w 720"/' assemble.sh; ./assemble.sh
