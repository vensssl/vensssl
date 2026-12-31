#!/bin/bash
# stills.sh W SPP shot:f,f ... -> ../out/st/<shot>/  three at a time
cd "$(dirname "$0")"; export W=$1 SP=$2; shift 2; mkdir -p ../out/st; one() { s=${1%%:*}; f=${1#*:}; rm -rf ../out/st/$s; timeout 200 $HOME/bl/bin/python render.py $s --still $f --w $W --spp $SP --threads 2 --out ../out/st/$s > ../out/st/$s.log 2>&1 || { echo "FAIL $s"; grep -vE "cycles|\^\^" ../out/st/$s.log | tail -3 | cut -c1-400; }; grep -E "^MISS .*:" ../out/st/$s.log; }; export -f one; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'one {}'; echo STILLS DONE
