#!/bin/bash
# Re-render one shot with two workers.  PY=<python> film/again.sh <shot>
cd "$(dirname "$0")"; for k in 0 1; do $PY render.py $1 --w 648 --spp 5 --threads 2 --part $k/2 > ../out/log/$1.$k.log 2>&1 & done; wait
