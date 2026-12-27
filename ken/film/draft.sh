#!/bin/bash
# every second frame, small: motion check
cd "$(dirname "$0")"; one() { s=$1; n=$(~/bl/bin/python -c "
import re,ast,math;c=dict((n,(a,b)) for n,a,b in ast.literal_eval(re.search(r'^CUT = (\[.*\])',open('shots.py').read(),re.M).group(1)));a,b=c['$s'];n=math.ceil(b*24-1e-6)-math.ceil(a*24-1e-6);print(','.join(map(str,range(0,n,2))))"); ~/bl/bin/python render.py $s --still $n --w 360 --spp 4 --threads 2 --out ../out/draft/$s > ../out/draft_$s.log 2>&1; echo "$s done"; }; export -f one
printf '%s\n' ${@:-night back wgir wcart wflam wmap wall bank stroll hook door hero bar club toss fooled pry} | xargs -P 2 -I{} bash -c 'one {}'
