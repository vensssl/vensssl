#!/bin/bash
# ./handin.sh <branch> <dir> shot@a-b ... : on a machine where worker.sh is running: wait until these frames exist, stop the worker, pack and push just them
cd "$(dirname "$0")"; BR=$1 PD=$2; shift 2; R=$(cd ../..; pwd); mkdir -p ../$PD
ok() { for i in $(seq $2 $(($3 - 1))); do [ -s "../out/$PD/$1/$(printf %04d $i).png" ] || return 1; done; }
for u in "$@"; do s=${u%@*}; r=${u#*@}; until ok $s ${r%-*} ${r#*-}; do sleep 3; done; done; sleep 2
pkill -f "film/worker.sh"; pkill -f "render.py"; sleep 1
for u in "$@"; do s=${u%@*}; r=${u#*@}; a=${r%-*}; b=${r#*-}; k=$s.$a-$b; ffmpeg -v error -y -framerate 24 -start_number $a -i "../out/$PD/$s/%04d.png" -frames:v $((b - a)) -c:v libx264 -preset slow -crf 13 -pix_fmt yuv444p10le ../$PD/$k.mkv; git -C $R add -f hangover/$PD/$k.mkv; done
git -C $R commit -qm "Final frames: $*"; for i in 1 2 3 4 5 6 7 8 9; do git -C $R pull -q --no-rebase --no-edit origin $BR && git -C $R push -q origin HEAD:$BR && echo "HANDIN DONE $*" && break; sleep $((RANDOM % 9 + 3)); done
