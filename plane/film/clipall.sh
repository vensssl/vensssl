#!/bin/bash
# collision check on every frame of every shot -> out/clip/full/
cd "$(dirname "$0")"; L=../out/clip/full; mkdir -p $L; go() { for s in "$@"; do $PY clip.py $s 1 > $L/$s.txt 2>&1; done; }
go hook flight & go landing second & go bet theft fine jail & go again mistake no top loop & wait; grep -h -E "^CLIP |CLIPDONE|Error:" $L/*.txt
