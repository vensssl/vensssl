#!/bin/bash
# queue.sh <branch> <machine name> : takes the next unclaimed run of film/units.txt, renders it at 1080x1920, packs and pushes it, until nothing is left
cd "$(dirname "$0")"; bash setup.sh || exit 1; BR=$1; ME=$2; PY=$HOME/bl/bin/python; R=$(cd ../..; pwd); mkdir -p ../out/final/log ../finalpack
sync_() { for i in 1 2 3 4 5 6 7 8 9; do git -C $R pull -q --no-rebase --no-edit origin $BR && git -C $R push -q origin HEAD:$BR && return 0; sleep $((RANDOM % 7 + 2)); done; return 1; }
main() { while true; do sync_; u=""; for x in $(cat units.txt); do k=${x/@/.}; [ -e ../finalpack/$k.mkv ] || [ -e ../finalpack/$k.claim ] || { u=$x; break; }; done; [ -z "$u" ] && break
  k=${u/@/.}; echo $ME > ../finalpack/$k.claim; git -C $R add -f baboon/finalpack/$k.claim; git -C $R commit -qm "Claim $u: $ME"; if ! git -C $R push -q origin HEAD:$BR 2>/dev/null; then git -C $R fetch -q origin $BR; if git -C $R cat-file -e FETCH_HEAD:baboon/finalpack/$k.claim 2>/dev/null; then git -C $R rm -qf --cached baboon/finalpack/$k.claim; rm -f ../finalpack/$k.claim; git -C $R commit -qm "Release $u: $ME"; git -C $R pull -q --no-rebase --no-edit origin $BR; continue; fi; sync_ || continue; fi
  s=${u%@*}; r=${u#*@}; for t in 1 2 3; do $PY render.py $s --range $r --w 1080 --spp 8 --out ../out/final/$s >> ../out/final/log/$u.log 2>&1 && break; done; if $PY unit.py pack $u; then git -C $R add -f baboon/finalpack/$k.mkv; git -C $R commit -qm "Final frames: $u"; sync_ && echo "PUSHED $u $(date +%T)"; else echo "PROBLEM $u"; tail -3 ../out/final/log/$u.log; fi
done; echo QUEUE DONE; }; main; exit
