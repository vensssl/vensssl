#!/bin/bash
# helper machine: ./worker.sh shot shot ...  renders the shots like final.sh and pushes each one as ken/frames/<shot>.tar to the current branch
cd "$(dirname "$0")"; bash setup.sh || exit 1; mkdir -p ../frames; BR=$(git rev-parse --abbrev-ref HEAD)
for s in "$@"; do ./final.sh $s | head -1; tar cf ../frames/$s.tar -C ../out/final $s && ( cd ../..; git add -f ken/frames/$s.tar; git commit -qm "Rendered frames: $s"; for i in 1 2 3 4; do git push -q -u origin HEAD:$BR && echo "PUSHED $s" && break; sleep 15; done ); done; echo WORKER DONE
