#!/bin/bash
# draft.sh shot ... : every second frame, small, two shots at a time, resumable -> ../out/draft/<shot>
cd "$(dirname "$0")"; mkdir -p ../out/draft; one() { $HOME/bl/bin/python render.py $1 --step 2 --w ${W:-432} --spp ${SP:-6} --threads 2 --out ../out/draft/$1 > ../out/draft/$1.log 2>&1 && echo "READY $1 $(date +%T)" || echo "FAIL $1"; }; export -f one; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'; echo ALLDONE
