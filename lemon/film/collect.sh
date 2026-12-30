#!/bin/bash
# gathers the helpers' packed units from claude/lemon-render-1..5 into ../out/final until every frame of the film is there
cd "$(dirname "$0")"; F=../out/final; I=../out/in; mkdir -p $I $F; NEED=$(~/bl/bin/python -c "import unit; print(sum(unit.C.values()))")
while :; do
  for i in 1 2 3 4 5; do b=claude/lemon-render-$i; git fetch -q origin $b 2>/dev/null || continue; h=$(git rev-parse FETCH_HEAD)
    for f in $(git ls-tree --full-tree --name-only $h:lemon/frames 2>/dev/null | grep mkv); do [ -e $I/$f.ok ] || { git show $h:lemon/frames/$f > $I/$f && ~/bl/bin/python unit.py unpack $I/$f $F && touch $I/$f.ok; }; done; done
  n=$(find $F -name '[0-9][0-9][0-9][0-9].png' | grep -vE "/(tape|plain|cover)/" | wc -l); echo "$(date +%H:%M) $n of $NEED"; [ $n -ge $NEED ] && break; sleep 60; done; echo COLLECTED
