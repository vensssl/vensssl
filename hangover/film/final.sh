#!/bin/bash
# final.sh <branch> shot@a-b ... : true 1080x1920 frames, resumable; every finished run is packed into baboon/finalpack and pushed to <branch>
cd "$(dirname "$0")"; bash setup.sh || exit 1; BR=$1; shift; PY=$HOME/bl/bin/python; mkdir -p ../out/final/log
for u in "$@"; do s=${u%@*}; r=${u#*@}; for t in 1 2 3; do $PY render.py $s --range $r --w 1080 --spp 8 --out ../out/final/$s >> ../out/final/log/$u.log 2>&1 && break; done; $PY unit.py pack $u || { echo "PROBLEM $u"; tail -3 ../out/final/log/$u.log; continue; }
( cd ../..; git add -f baboon/finalpack; git commit -qm "Final frames: $u"; for i in 1 2 3 4 5 6 7 8; do git pull -q --no-rebase --no-edit origin $BR && git push -q origin HEAD:$BR && echo "PUSHED $u" && break; sleep $((RANDOM % 9 + 3)); done ); done; echo FINAL DONE
