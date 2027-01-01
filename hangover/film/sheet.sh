#!/bin/bash
# sheet.sh out.png shot shot ... : contact sheet of ../out/st
o=$1; shift; cd "$(dirname "$0")/../out/st"; L=$(for s in "$@"; do ls $s/*.png; done); ~/bl/bin/python - "$o" $L <<'P'
import sys; from PIL import Image, ImageDraw
F=sys.argv[2:]; I=[Image.open(f).convert("RGB") for f in F]; w,h=I[0].size; c=min(len(I),7); r=-(-len(I)//c); S=Image.new("RGB",(w*c,h*r)); d=ImageDraw.Draw(S)
for i,(f,x) in enumerate(zip(F,I)): S.paste(x.resize((w,h)),(i%c*w,i//c*h)); d.text((i%c*w+4,i//c*h+4),f[:-4],fill=(255,255,0))
S.save(sys.argv[1])
P
