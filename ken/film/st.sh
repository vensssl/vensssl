#!/bin/bash
# st.sh "shot:f,f shot:f" [w] [spp]  quick stills, two at a time -> ../out/st/<shot>/
cd "$(dirname "$0")"; export W=${2:-405} SPP=${3:-5}
one() { s=${1%%:*}; timeout 230 $HOME/bl/bin/python render.py $s --still ${1#*:} --w $W --spp $SPP --threads 2 --out ../out/st/$s 2>&1 | grep -E "FRAME|SETUP|Error|line [0-9]+, in [sf]" ; }; export -f one
printf '%s\n' $1 | xargs -P 2 -I{} bash -c 'one {}'
