#!/bin/bash
# whole film as a fast draft: finished frames are reused, the rest is every second frame, small.  The recording on the televisions is made first.
cd "$(dirname "$0")"; D=../out/quick; mkdir -p $D; rm -f ../out/quick.txt
for k in 0 1; do ~/bl/bin/python render.py tape --part $k/2 --w 480 --spp 5 --threads 2 --out ../out/final/tape > ../out/tape$k.log 2>&1 & done; wait; ~/bl/bin/python tapes.py > ../out/tapes.txt 2>&1
one() { s=$1; D=../out/quick; mkdir -p $D/$s; [ $s != squirt ] && [ -d ../out/final/$s ] && for f in ../out/final/$s/[0-9][0-9][0-9][0-9].png; do [ -e "$f" ] && ln -sf "$(realpath $f)" $D/$s/; done
  n=$(~/bl/bin/python -c "
import re,ast,math,os;c=dict((n,(a,b)) for n,a,b in ast.literal_eval(re.search(r'^CUT = (\[.*\])',open('shots.py').read(),re.M).group(1)));a,b=c['$s'];n=math.ceil(b*24-1e-6)-math.ceil(a*24-1e-6);print(','.join(str(i) for i in range(0,n,2) if not os.path.exists('$D/$s/%04d.png'%i)))")
  [ -n "$n" ] && ~/bl/bin/python render.py $s --still $n --w 324 --spp 3 --threads 2 --out $D/$s > ../out/quick_$s.log 2>&1; echo "Q $s"; }; export -f one
printf '%s\n' tv train show sofa sand juice rub cctv hook squirt bulb photo walk lamp note toast pola flash ink glass | xargs -P 2 -I{} bash -c 'one {}' > ../out/quick.txt 2>&1
sed -i 's/^FULL = .*/FULL = os.environ.get("DST", os.path.join(R, "out\/final"))/' finish.py; DST=../out/quick ~/bl/bin/python finish.py --h 1280 --crf 23 --out ../../output/lemon_draft.mp4 >> ../out/quick.txt 2>&1; echo QUICK DONE >> ../out/quick.txt
