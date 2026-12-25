#!/bin/bash
# Quick low-quality version of the whole film, 24 fps, resumable.  PY=<python> ./draft.sh
cd "$(dirname "$0")"; D=../out/draft; mkdir -p $D/log; W=${W:-396}; O="--w $W --spp 4 --thr .12 --fast --threads 2"
go() { for s in "$@"; do $PY render.py $s $O --out $D/$s >> $D/log/$s.log 2>&1; done; }
go hook theft flight fine & go landing top second & go bet no again & go mistake jail loop & wait; echo ALLDONE > $D/log/done
