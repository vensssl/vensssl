#!/bin/bash
cd "$(dirname "$0")"; go() { ./redraft.sh "$@"; }; w() { while pgrep -f "render.py $1 " >/dev/null; do sleep 3; done; }
(w theft; go flight fine second) & (w landing; go top jail) & go bet no again & (go mistake loop) & wait; echo ALLDONE > ../out/draft/log/done
