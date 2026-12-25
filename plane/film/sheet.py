import sys,glob,os
from PIL import Image
o=sys.argv[1]; fs=[]
for a in sys.argv[2:]: fs+=sorted(glob.glob(a))
I=[Image.open(f).convert("RGB") for f in fs]; h=720; I=[i.resize((h*i.width//i.height,h)) for i in I]; n=min(6,len(I)); r=-(-len(I)//n); W=max(i.width for i in I); s=Image.new("RGB",(W*n,h*r))
for k,i in enumerate(I): s.paste(i,(k%n*W,k//n*h))
s.save(o); print(o,s.size,[os.path.basename(f) for f in fs])
