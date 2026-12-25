#!/bin/bash
# Whole final film, resumable (finished frames are skipped).  W=720 (enlarged to 1080x1920) or W=1080.
# PY=<python> W=720 SPP=8 ./final.sh   -> ../../output/plane_bar.mp4
cd "$(dirname "$0")"; W=${W:-720}; SPP=${SPP:-8}; F=$PWD/../out/final$W; mkdir -p $F/log
export W SPP F
one() { for try in 1 2 3; do $PY render.py $1 --w $W --spp $SPP --threads 2 --out $F/$1 >> $F/log/$1.log 2>&1 && break; done; }; export -f one
# SHOTS = what this machine renders (default all).  HELP = "branch:shot,shot branch:shot" = shots that helper machines push (worker.sh), fetched here.
SHOTS=${SHOTS-landing flight mistake fine again top jail second loop theft no bet hook}
[ -n "$SHOTS" ] && printf '%s\n' $SHOTS | xargs -P ${J:-2} -I{} bash -c 'one {}'
while pgrep -f "render.py .*final$W/" > /dev/null; do sleep 5; done
for h in $HELP; do for s in $(tr , ' ' <<< ${h#*:}); do
  [ -e $F/$s.got ] && continue
  until git fetch -q origin ${h%:*} && git cat-file -e FETCH_HEAD:plane/frames/$s.mkv 2>/dev/null; do sleep 60; done
  mkdir -p ../out/in; for x in $s.mkv $s.mist.mkv; do git show FETCH_HEAD:plane/frames/$x > ../out/in/$x 2>/dev/null || rm -f ../out/in/$x; done
  $PY pack.py unpack ../out/in $s $F && touch $F/$s.got
done; done
n=$(find $F -name '[0-9][0-9][0-9][0-9].png' | wc -l); [ $n -eq 1200 ] || { echo "STOP: $n of 1200 frames"; exit 1; }
(cd ../audio && $PY mix.py --music raw/jazz11.mp3 > ../out/mix.log 2>&1); DST=$F $PY finish.py --crf 20 --out ../../output/plane_bar.mp4 && echo FILM DONE
# keep the result even if nobody is there to collect it
cd ../.. && git add -f output/plane_bar.mp4 && git commit -qm "Plane outside a bar: final film" -- output/plane_bar.mp4 && for i in 1 2 3 4; do git push -q -u origin HEAD:claude/confident-cray-mohsy9 && break; sleep 15; done
