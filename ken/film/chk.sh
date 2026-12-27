#!/bin/bash
# chk.sh name "shot:f,f shot:f" cols [w] [spp]: stills + contact sheet in the scratchpad
cd "$(dirname "$0")"; ./st.sh "$2" ${4:-405} ${5:-5} | grep -v CUEW; L=""; for x in $2; do for f in $(tr , ' ' <<< ${x#*:}); do L="$L ../out/st/${x%%:*}/$(printf %04d $f).png"; done; done; ~/bl/bin/python sheet.py ${OUT:-/tmp/claude-0/s/636795788771/scratchpad/look}/$1.jpg $L $3
