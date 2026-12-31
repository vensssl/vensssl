import sys; from loco import *
import time; t=time.time(); reset(); e=engine(); print('engine',time.time()-t); td=tender(); print('tender',time.time()-t); c=carriage(0); print('car',time.time()-t, sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type=='MESH'))
