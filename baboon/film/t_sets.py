import sys; sys.path.insert(0,'.')
from sets2 import *
import time
for f in (market, compartment, aquarium): t=time.time(); reset(); SWAY.clear(); LIFE.clear(); f(); print(f.__name__, round(time.time()-t,1), flush=True)
reset(); o=Octopus(); o(2.); Ox(); oxcart(empty()); coin(); halfbeer(); paywindow(empty()); thumbprint(); lady(); operaglass(); print('ok')
