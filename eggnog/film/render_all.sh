#!/bin/bash
# Final frames: two resumable workers.  PY=<python with bpy> film/render_all.sh "<shots>" 
cd "$(dirname "$0")"; mkdir -p ../out/log
for x in $1; do $PY render.py $x --w 648 --spp 5 --threads 2 >> ../out/log/$x.log 2>&1; done
