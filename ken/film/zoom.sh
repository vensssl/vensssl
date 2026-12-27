#!/bin/bash
# zoom.sh name cols "shot frame x0,y0,x1,y1;..." : enlarged true renders of picture parts (contact check)
cd "$(dirname "$0")"; export Z=/tmp/claude-0/s/636795788771/scratchpad/zoom; mkdir -p $Z; rm -f $Z/$1_*
one() { read n i s f c <<< "$1"; mkdir -p $Z/$i; timeout 200 ~/bl/bin/python render.py $s --still $f --w ${W:-1300} --spp 6 --threads 2 --crop $c --out $Z/$i 2>&1 | grep -E "Error|MISS.*@"; mv $Z/$i/*[0-9].png $Z/${n}_$i.png; }; export -f one
IFS=';' read -ra L <<< "$3"; k=0; for x in "${L[@]}"; do printf '%s\n' "$1 $(printf %02d $k) $x"; k=$((k+1)); done | xargs -P 2 -d '\n' -I{} bash -c 'one "{}"'
~/bl/bin/python - $1 $2 <<P
import sys,glob,numpy as np; from PIL import Image
F=sorted(glob.glob("$Z/"+sys.argv[1]+"_*.png")); import cv2
I=[Image.fromarray((cv2.imread(f,-1)[...,::-1]/257).astype("uint8")).resize((560,560)) for f in F]; n=int(sys.argv[2]); o=Image.new("RGB",(560*n,560*-(-len(I)//n)))
for k,i in enumerate(I): o.paste(i,(k%n*560,k//n*560))
o.save("$Z/"+sys.argv[1]+".jpg",quality=92)
P
