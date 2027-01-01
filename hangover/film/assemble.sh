#!/bin/bash
# ./assemble.sh out.mp4 : waits for every frame in finalpack on the branch, unpacks, grades, captions, sound
cd "$(dirname "$0")"; OUT=$1; BR=claude/affectionate-rubin-fuyf7m; cov() { python3 /tmp/claude-0/s/281352478432/scratchpad/cov.py; }
until cov | grep -q "1058 of 1058"; do sleep 8; done; echo "FRAMES $(date +%T)"
until git pull -q --no-rebase --no-edit origin $BR 2>/dev/null; do sleep 3; done; rm -rf ../out/last; ~/bl/bin/python unpack.py ../finalpack ../out/last | wc -l
n=$(ls ../out/last/*/*.png | wc -l); echo "UNPACKED $n $(date +%T)"; [ $n -eq 1058 ] || { echo "PROBLEM count $n"; exit 1; }
DST=$PWD/../out/last ~/bl/bin/python finish.py --out "$OUT" --crf 17; echo "ASSEMBLED $(date +%T)"
