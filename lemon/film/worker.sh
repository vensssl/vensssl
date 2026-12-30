#!/bin/bash
# helper machine: ./worker.sh <branch> shot@k/n shot@k/n ...   renders two units at a time (resumable), packs each one and pushes it to <branch> as lemon/frames/<shot>.<k>.<n>.mkv
cd "$(dirname "$0")"; bash setup.sh || exit 1; export BR=$1 PY=$HOME/bl/bin/python F=$PWD/../out/final; shift; mkdir -p $F/log ../frames
one() { u=$1; s=${u%@*}; q=${u#*@}; w=$([ $s = hook ] && echo 1080 || echo 720)
  for try in 1 2 3; do $PY render.py $s --part $q --w $w --spp 7 --threads 2 --out $F/$s >> $F/log/${u/\//-}.log 2>&1 && break; done
  $PY unit.py pack $u $F ../frames || { echo "FAILED $u"; tail -n 4 $F/log/${u/\//-}.log; return 1; }
  [ -n "$LOCAL" ] && { echo "READY $u"; return 0; }
  ( flock 9; cd ../..; git add -f lemon/frames; git commit -qm "Rendered frames: $u"; for i in 1 2 3 4 5; do git push -q origin HEAD:$BR && echo "PUSHED $u" && break; sleep 15; done ) 9> ../out/push.lock; }; export -f one
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}' && echo WORKER DONE || echo WORKER PROBLEM
