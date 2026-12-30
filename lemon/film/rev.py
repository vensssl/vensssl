import sys,cv2,numpy as np,glob
o=[]
for s in sys.argv[2].split():
    for f in sorted(glob.glob(f"../out/review/{s}/[0-9]*[0-9].png")): a=(cv2.imread(f,-1)/257).astype("uint8"); a=cv2.resize(a,(480,853)); cv2.putText(a,s+" "+f[-8:-4],(6,22),0,.7,(0,255,255),2); o.append(a)
cv2.imwrite(sys.argv[1],np.hstack(o),[1,88])
