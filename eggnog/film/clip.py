"""Clipping check: which characters / props pass through each other or the set.  python clip.py <shot> [step]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import shots
from collections import defaultdict
name = sys.argv[1]; step = int(sys.argv[2]) if len(sys.argv) > 2 else 8
reset(); made = []
_ci = Char.__init__
def ci(s, *a, **k): _ci(s, *a, **k); made.append(s); s.root["who"] = f"char{len(made)-1}:{k.get('coat', 'cadet')}"
Char.__init__ = ci
(a, b), build = shots.SHOTS[name]; fn = build(); n = round((b - a) * 24)
def top(o):
    while o.parent and "who" not in o: o = o.parent
    return o
hit = defaultdict(list)
for f in range(0, n, step):
    fn(f / 24); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ch, st = defaultdict(list), []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or max(abs(x) for x in o.matrix_world.to_scale()) < .02 or len(o.data.vertices) < 8: continue
        t = top(o); (ch[t["who"]] if "who" in t else st).append(o)
    tr = {}
    def bvh(o):
        if o not in tr:
            e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world; tr[o] = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear()
        return tr[o]
    def bb(o): c = [o.matrix_world @ Vector(x) for x in o.bound_box]; return [min(p[i] for p in c) for i in range(3)], [max(p[i] for p in c) for i in range(3)]
    B = {o: bb(o) for o in st + sum(ch.values(), [])}
    near = lambda p, q: all(B[p][0][i] < B[q][1][i] and B[q][0][i] < B[p][1][i] for i in range(3))
    ks = list(ch)
    for i, k in enumerate(ks):
        for o in ch[k]:
            for q in st + sum((ch[j] for j in ks[i + 1:]), []):
                if near(o, q):
                    c = len(bvh(o).overlap(bvh(q)))
                    if c > 25: t = top(q); hit[(k, o.name.split(".")[0], t.get("who", (q.data.materials[0].name if q.data.materials else "?") + "/" + q.name))].append((f, c))
for k, v in sorted(hit.items(), key=lambda x: -sum(c for _, c in x[1]))[:22]: print("CLIP", name, *k, "frames", v[0][0], "-", v[-1][0], "n", len(v), "max", max(c for _, c in v))
print("CLIPDONE", name)
