#!/bin/bash
cd "$(dirname "$0")"; for x in hook:104 bet:55; do $PY render.py ${x%:*} --still ${x#*:} --w 720 --spp 8 --out ../out/p720/${x%:*} > ../out/p720_${x%:*}.log 2>&1; grep -h ^FRAME ../out/p720_${x%:*}.log; done
