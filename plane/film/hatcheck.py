import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import *
reset(); bad = 0
for n, f in {**CAST, **CROWD}.items():
    c = f(); bpy.context.view_layer.update(); h = getattr(c, "hat", None)
    if not h: continue
    mw = h.matrix_world; t = BVHTree.FromPolygons([mw @ v.co for v in h.data.vertices], [tuple(p.vertices) for p in h.data.polygons]); hw = c.face.matrix_world
    k = len(t.overlap(BVHTree.FromPolygons([hw @ v.co for v in c.face.data.vertices], [tuple(p.vertices) for p in c.face.data.polygons]))); print("HAT", n, "overlapping faces:", k); bad += k
print("TOTAL", bad)
