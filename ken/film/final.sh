#!/bin/bash
# whole film, resumable: finished frames are skipped.  ./final.sh [shots]
cd "$(dirname "$0")"; export W=${W:-720} SPP=${SPP:-6} F=$PWD/../out/final; mkdir -p $F/log
one() { for try in 1 2 3; do ~/bl/bin/python render.py $1 --w $W --spp $SPP --threads 2 --out $F/$1 >> $F/log/$1.log 2>&1 && break; done; echo "$1: $(ls $F/$1 | grep -c '^[0-9]*\.png$') frames"; }; export -f one
printf '%s\n' ${@:-hook fooled wall night back wgir wcart wflam wmap stroll door bar toss pry hero club bank} | xargs -P 2 -I{} bash -c 'one {}'; echo FINAL FRAMES $(find $F -name '[0-9][0-9][0-9][0-9].png' | wc -l) of 948
