#!/bin/bash
# helper machine: ./worker.sh shot shot ...   renders two shots at a time (resumable) and pushes each, packed, to the current branch as ken/frames/<shot>.mkv
cd "$(dirname "$0")"; bash setup.sh || exit 1; export PY=$HOME/bl/bin/python F=$PWD/../out/final W=${W:-720} SPP=${SPP:-7} BR=$(git rev-parse --abbrev-ref HEAD); mkdir -p $F/log ../frames
one() {
  want=$($PY -c "
import math,ast,re
c=dict((n,(a,b)) for n,a,b in ast.literal_eval(re.search(r'^CUT = (\[.*\])',open('shots.py').read(),re.M).group(1))); a,b=c['$1']; print(math.ceil(b*24-1e-6)-math.ceil(a*24-1e-6))")
  for try in 1 2 3; do $PY render.py $1 --w $W --spp $SPP --threads 2 --out $F/$1 >> $F/log/$1.log 2>&1 && break; done
  n=$(ls $F/$1 | grep -c '^[0-9]*\.png$'); [ "$n" = "$want" ] || { echo "FAILED $1: $n of $want frames"; tail -n 5 $F/log/$1.log; return 1; }
  [ -n "$LOCAL" ] && { echo "READY $1 $n"; return 0; }
  for c in 4 7 10 14; do CRF=$c $PY pack.py pack $F $1 ../frames || { echo "FAILED pack $1"; return 1; }; [ $(stat -c %s ../frames/$1.mkv) -lt 95000000 ] && break; done
  ( flock 9; cd ../..; git add -f ken/frames/$1.*; git commit -qm "Rendered frames: $1" -- ken/frames; for i in 1 2 3 4 5; do git push -q -u origin HEAD:$BR && echo "PUSHED $1" && break; sleep 20; done ) 9> ../out/push.lock
}; export -f one
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}' && echo WORKER DONE || echo WORKER PROBLEM
