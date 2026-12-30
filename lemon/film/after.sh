#!/bin/bash
# when this machine has finished its own shots: the cover
cd "$(dirname "$0")"; until grep -qE "WORKER (DONE|PROBLEM)" ../out/worker.txt; do sleep 5; done; ~/bl/bin/python render.py cover --still 0 --w 1080 --spp 36 --thr .015 --threads 4 --out ../out/cover > ../out/cover.log 2>&1; ~/bl/bin/python cover.py > ../out/cover.txt 2>&1; echo COVER DONE >> ../out/cover.txt
