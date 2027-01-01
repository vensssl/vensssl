#!/bin/bash
# helper machine: ./worker.sh <branch> <dir> <w> <spp> shot@a-b ...   renders the frame ranges in pieces of 24 (two at a time, resumable), packs each piece into hangover/<dir>/<shot>.<a>-<b>.mkv and pushes it to <branch>
cd "$(dirname "$0")"; bash setup.sh || exit 1; BR=$1 PD=$2 WW=$3 SP=$4; shift 4; PY=$HOME/bl/bin/python; R=$(cd ../..; pwd); mkdir -p ../$PD
have() { local n=0; for i in $(seq $2 $(($3 - 1))); do [ -s "$1/$(printf %04d $i).png" ] && n=$((n+1)); done; echo $n; }
for u in "$@"; do s=${u%@*}; r=${u#*@}; A=${r%-*}; Z=${r#*-}; O=../out/$PD/$s; mkdir -p $O; M=$(((A + Z) / 2))
  for t in 1 2 3; do
    $PY render.py $s --range $A-$M --w $WW --spp $SP --threads 2 --out $O > $O.$A.a.log 2>&1 & p1=$!; $PY render.py $s --range $M-$Z --w $WW --spp $SP --threads 2 --out $O > $O.$A.b.log 2>&1 & p2=$!
    for h in "$A $M" "$M $Z"; do set -- $h; a=$1; while [ $a -lt $2 ]; do b=$((a + 24)); [ $b -gt $2 ] && b=$2; k=$s.$a-$b; if [ ! -e ../$PD/$k.mkv ]; then while [ $(have $O $a $b) -lt $((b - a)) ]; do kill -0 $p1 2>/dev/null || kill -0 $p2 2>/dev/null || break; sleep 5; done
      if [ $(have $O $a $b) -eq $((b - a)) ]; then ffmpeg -v error -y -framerate 24 -start_number $a -i "$O/%04d.png" -frames:v $((b - a)) -c:v libx264 -preset slow -crf 13 -pix_fmt yuv444p10le ../$PD/$k.mkv; git -C $R add -f hangover/$PD/$k.mkv; git -C $R commit -qm "Final frames: $k"; for i in 1 2 3 4 5 6 7 8 9; do git -C $R pull -q --no-rebase --no-edit origin $BR && git -C $R push -q origin HEAD:$BR && echo "PUSHED $k $(date +%T)" && break; sleep $((RANDOM % 9 + 3)); done; fi; fi; a=$b; done; done
    wait $p1 $p2; [ $(have $O $A $Z) -eq $((Z - A)) ] && break; done
  echo "$u: $(have $O $A $Z) of $((Z - A)) frames"; [ $(have $O $A $Z) -eq $((Z - A)) ] || { echo "PROBLEM $u"; tail -5 $O.$A.*.log; }; done; echo WORKER DONE
