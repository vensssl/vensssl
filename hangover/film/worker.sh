#!/bin/bash
# helper machine: ./worker.sh <branch> <dir> shot ...   renders draft frames of the shots (resumable), packs each one into baboon/<dir>/ and pushes it to <branch>
cd "$(dirname "$0")"; bash setup.sh || exit 1; export BR=$1 PD=$2; shift 2
one() { s=$1; for t in 1 2 3; do ./draft.sh $s | grep -q READY && break; done; ( flock 9; $HOME/bl/bin/python pack.py pack ../out/draft ../$PD $s || { echo "PROBLEM $s"; exit 1; }; cd ../..; git add -f baboon/$PD; git commit -qm "Draft frames: $s"; for i in 1 2 3 4 5; do git pull -q --rebase origin $BR && git push -q origin HEAD:$BR && echo "PUSHED $s" && break; sleep 6; done ) 9> /tmp/push.lock; }; export -f one
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'; echo WORKER DONE
