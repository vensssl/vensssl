#!/bin/bash
# start, middle and end of every shot, clear enough to judge hands, feet and faces -> ../out/review
cd "$(dirname "$0")"; one() { s=$1; n=$(~/bl/bin/python -c "
import re,ast,math;c=dict((n,(a,b)) for n,a,b in ast.literal_eval(re.search(r'^CUT = (\[.*\])',open('shots.py').read(),re.M).group(1)));a,b=c['$s'];n=math.ceil(b*24-1e-6)-math.ceil(a*24-1e-6);print(f'0,{n//3},{2*n//3},{n-1}')"); ~/bl/bin/python render.py $s --still $n --w 600 --spp 6 --threads 2 --out ../out/review/$s > ../out/review_$s.log 2>&1; echo "R $s"; }; export -f one
printf '%s\n' $@ | xargs -P 2 -I{} bash -c 'one {}'; echo REVIEW DONE
