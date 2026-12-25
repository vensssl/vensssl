#!/bin/bash
# collision check on every frame of every shot -> out/clip/full/   One queue for all cores; long shots go in interleaved parts.
cd "$(dirname "$0")"; export L=../out/clip/full; rm -rf $L; mkdir -p $L
one() { s=${1%:*}; p=${1#*:}; OMP_NUM_THREADS=1 $PY clip.py $s 1 $p > $L/$s.${p/\//of}.txt 2>&1; }; export -f one
printf '%s\n' hook:{0,1}/2 bet:{0,1}/2 flight:{0,1}/2 mistake:{0,1}/2 landing:{0,1}/2 fine:{0,1}/2 again:{0,1}/2 jail:0/1 second:0/1 top:0/1 loop:0/1 theft:0/1 no:0/1 | xargs -P ${J:-$(nproc)} -I{} bash -c 'one {}'
grep -h -E "^CLIP |Error" $L/*.txt; echo "parts done: $(grep -l CLIPDONE $L/*.txt | wc -l) of 20"
