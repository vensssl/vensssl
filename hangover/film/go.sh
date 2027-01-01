#!/bin/bash
# go.sh "cmd" "cmd" ... : run python jobs side by side, print only problems and timings
for c in "$@"; do ( timeout ${TL:-115} $HOME/bl/bin/python $c 2>&1 | grep -E "Error|error:|Traceback|File|THROUGH|visible|DONE|BUILD|MISS|SETUP|FRAME|^[A-Za-z]*Error" | grep -v CUEW | tail -40 | sed "s|^|[${c:0:28}] |" ) & done; wait
