import sys, time; from crew import *; from karoo import *; import rset
t0=time.time(); reset(); CARDS.clear(); S=Station(); cam=Cam(30,8); print("BUILD", round(time.time()-t0,1), flush=True)
V=dict(face=((-5.2,-1.4,1.5),(0,1.2,1.1),28), rev=((3.2,-5.2,2.3),(-2.6,1.6,1.0),26), pt=((-1.5,2.2,.9),(.1,4.6,.05),28), lev=((-3.3,-1.2,1.35),(-2.1,.7,.95),32))
for n in sys.argv[1].split(","):
    wind(0.); p,g,l=V[n]; cam.pq=None; cam.at(p,g,g,lens=l); rset.setup(400,712,8,expo=.25,threads=2 if len(sys.argv)>2 else 0); t=time.time(); rset.shoot(f"{HERE}/../out/gate/s_{n}.png"); print(n, round(time.time()-t,1), flush=True)
