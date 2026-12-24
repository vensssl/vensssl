#!/bin/bash
# True renders for in-betweens that warp badly (picked with synth.py scan), then rebuild and finish.
cd "$(dirname "$0")"; R="$PY render.py"; O="--w 648 --spp 5 --threads 2"
while pgrep -f again.sh >/dev/null; do sleep 5; done
odd() { seq -s, $1 2 $2; }
BED=$($PY synth.py scan bed 2>/dev/null | tr ' ' '\n' | awk -F'[:/]' 'NF==3 && $2>70 {print $1}' | paste -sd,)
( $R burst $O --frames 31,33,$(odd 47 95),99,135,139; $R drunk $O --frames 7,9,19,21,25; $R court $O --frames 39,41,43; $R boss $O --frames 17; $R feet $O --frames 7,17,19,21,23,25,27; [ -n "$BED" ] && $R bed $O --frames $BED ) > ../out/log/extra1.log 2>&1 &
( $R riot $O --frames $(odd 1 67); $R pres $O --frames 79,81,87,89,93,95,103,105,107,119,125,127,147,149; $R hall $O --frames 9,13,15,21,23,25,27,33,35,37,39,51,59; $R smash $O --frames 17,43,45,47,49,51,63 ) > ../out/log/extra2.log 2>&1 &
wait; echo "bed: $BED"; ./assemble.sh
