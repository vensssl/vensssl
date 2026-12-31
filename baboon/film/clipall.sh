#!/bin/bash
# clipall.sh [step] shot ... -> ../out/clip/<shot>.txt
cd "$(dirname "$0")"; export ST=$1; shift; mkdir -p ../out/clip; printf '%s\n' "$@" | xargs -P 4 -I{} bash -c '$HOME/bl/bin/python clip.py {} $ST > ../out/clip/{}.txt 2>&1 || echo "FAIL {}"'; echo CLIP DONE
