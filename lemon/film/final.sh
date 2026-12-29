#!/bin/bash
# final.sh shot ... : every frame, two shots at a time, resumable -> ../out/final/<shot>
cd "$(dirname "$0")"; one() { s=$1; for try in 1 2 3; do ~/bl/bin/python render.py $s --w $([ $s = hook ] && echo 1080 || echo 720) --spp 7 --threads 2 --out ../out/final/$s >> ../out/final_$s.log 2>&1 && break; done; echo "READY $s $(ls ../out/final/$s | grep -c '^[0-9]*\.png$') $(date +%H:%M)"; }; export -f one
printf '%s\n' $@ | xargs -P 2 -I{} bash -c 'one {}'
