#!/bin/bash
# st.sh <shot> <frames> [w] [spp]   test stills -> out/t/<shot>/
cd "$(dirname "$0")"; mkdir -p ../out/t; timeout ${TO:-115} $PY render.py $1 --still $2 --w ${3:-360} --spp ${4:-6} --fast --out ../out/t/$1 > ../out/t/$1.log 2>&1; grep -E "^BUILD|^SETUP|^FRAME|Error|line [0-9]+, in" ../out/t/$1.log | grep -v render.py | sed "s/^/$1: /"
