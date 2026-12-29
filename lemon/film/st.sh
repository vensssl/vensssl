#!/bin/bash
# st.sh out.jpg cols "shot:f,f shot:f" [w] [spp]  quick stills, two at a time, plus one contact sheet
cd "$(dirname "$0")"; export W=${4:-405} SPP=${5:-5}; O=../out/st
one() { s=${1%%:*}; timeout 280 $HOME/bl/bin/python render.py $s --still ${1#*:} --w $W --spp $SPP --threads 2 --out ../out/st/$s 2>&1 | grep -v CUEW | grep -E "MISS [a-z]+ .|Error|line [0-9]+, in [sfchdit]" | cut -c1-300; }; export -f one
printf '%s\n' $3 | xargs -P 2 -I{} bash -c 'one {}'; L=""; for x in $3; do for f in $(tr , ' ' <<< ${x#*:}); do L="$L $O/${x%%:*}/$(printf %04d $f).png"; done; done; ~/bl/bin/python sheet.py $1 $L $2
