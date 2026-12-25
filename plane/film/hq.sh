#!/bin/bash
# one full-quality frame per shot -> out/hq/<shot>/
cd "$(dirname "$0")"; one() { $PY render.py $1 --still $2 --w 1080 --spp ${SPP:-8} --out ../out/hq/$1 > ../out/hq/$1.log 2>&1; }; mkdir -p ../out/hq; for x in $1; do one ${x%:*} ${x#*:}; done
