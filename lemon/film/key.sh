#!/bin/bash
# start, middle and end of every shot in final quality -> ../out/final (the full render then skips them)
cd "$(dirname "$0")"; one() { s=$1; n=$(~/bl/bin/python -c "
import re,ast,math;c=dict((n,(a,b)) for n,a,b in ast.literal_eval(re.search(r'^CUT = (\[.*\])',open('shots.py').read(),re.M).group(1)));a,b=c['$s'];n=math.ceil(b*24-1e-6)-math.ceil(a*24-1e-6);print(f'1,{n//2},{n-2}')"); ~/bl/bin/python render.py $s --still $n --w $([ $s = hook ] && echo 1080 || echo 720) --spp 8 --threads 2 --out ../out/final/$s 2>&1 | grep -E "rror|FRAME"; }; export -f one
printf '%s\n' $@ | xargs -P 2 -I{} bash -c 'one {}'
