#!/bin/bash
# Front and side views of everybody -> out/characters.png
cd "$(dirname "$0")"; M=pilot,doubter1,doubter2,bartender,guest,judge,guard,cellmate; C=taxi,lady,jazzman,newsboy,granny,cook
$PY lineup.py ../out/s1.png $M --w 2000 --h 720 --spp 24; $PY lineup.py ../out/s2.png $M --rot 62 --w 2000 --h 720 --spp 24
$PY lineup.py ../out/s3.png $C --w 2000 --h 720 --spp 24; $PY lineup.py ../out/s4.png $C --rot 62 --w 2000 --h 720 --spp 24
$PY - <<'P'
from PIL import Image
I=[Image.open(f"../out/s{i}.png").convert("RGB") for i in (1,2,3,4)]; W=I[0].width; o=Image.new("RGB",(W,sum(i.height for i in I))); y=0
for i in I: o.paste(i,(0,y)); y+=i.height
o.save("../out/characters.png"); print("SHEET DONE")
P
