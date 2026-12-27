#!/bin/bash
# waits for this machine's shots and for the helpers' packed shots, unpacks them into ken/out/final
cd "$(dirname "$0")"; F=../out/final; IN=../out/in; mkdir -p $IN
while :; do
  left=0
  for h in ken-render-1:wall,pry,bar ken-render-2:stroll,door,hero ken-render-3:bank,night,back,wgir,wcart,wflam,wmap; do b=claude/${h%%:*}; git fetch -q origin $b 2>/dev/null || { left=1; continue; }; H=$(git rev-parse FETCH_HEAD)
    for s in $(tr , ' ' <<< ${h#*:}); do [ -e $IN/$s.got ] && continue
      if git cat-file -e $H:ken/frames/$s.mkv 2>/dev/null; then git show $H:ken/frames/$s.mkv > $IN/$s.mkv; git show $H:ken/frames/$s.mist.mkv > $IN/$s.mist.mkv 2>/dev/null || rm -f $IN/$s.mist.mkv; ~/bl/bin/python pack.py unpack $IN $s $F && touch $IN/$s.got; else left=1; fi; done; done
  grep -q "WORKER" ../out/final.txt || left=1; [ $left = 0 ] && break; [ -n "$ONCE" ] && break; sleep 60
done; cat ../out/final.txt; ls $IN/*.got 2>/dev/null | wc -l; echo "FRAMES $(find $F -name '[0-9][0-9][0-9][0-9].png' | wc -l) of 948"
