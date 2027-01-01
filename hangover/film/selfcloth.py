"""python selfcloth.py : for every person, how far the base cloth shows through a garment lying on it (front and back views, by ray)."""
from crew import *
for n, mk in CREW.items():
    if n == "jack": continue
    reset(); c = mk(); b = c.body; me = b.data; mats = [m.name if m else "" for m in me.materials]; V = [v.co.copy() for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; M = [p.material_index for p in me.polygons]; base = 0; f0 = [f for f, m in zip(F, M) if m == 0][:72 * 55]; T0 = BVHTree.FromPolygons(V, F[:72 * 55]); T1 = BVHTree.FromPolygons(V, F[72 * 55:]) if len(F) > 72 * 55 + 10 else None; bad = 0; tot = 0; wh = {}
    if not T1: continue
    for bk in (-1, 1):
        for x in np.linspace(-.42, .42, 85):
            for z in np.linspace(c.z0, c.z1, 90):
                o, d = Vector((x, 2 * bk, z)), Vector((0, -bk, 0)); h0, h1 = T0.ray_cast(o, d), T1.ray_cast(o, d)
                if h0[0] is None or h1[0] is None: continue
                g = h1[3] - h0[3]; tot += 1
                if 0 < g < .012: bad += 1; k = mats[M[72 * 55 + h1[2]]][:22]; wh[k] = wh.get(k, 0) + 1
    print(f"{n:10s} covered {tot:5d}  shows through {bad:4d}  {dict(sorted(wh.items(), key=lambda x: -x[1])[:4])}", flush=True)
