import time; T=time.time()
import sys; sys.path.insert(0,'.')
from sets2 import *
import cProfile,pstats
reset(); P=cProfile.Profile(); P.enable(); b=Bar(); print("bar",time.time()-T,flush=True); b.tick(0); print("tick",time.time()-T,flush=True)
P.disable(); pstats.Stats(P).sort_stats("cumtime").print_stats(22)
