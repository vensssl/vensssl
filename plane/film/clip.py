"""Does anything pass through anything?  python clip.py <shot> [step] [k/n].  Prints every pair of meshes that cut into each other, with frames and size."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import *
from collections import defaultdict
name = sys.argv[1]; step = int(sys.argv[2]) if len(sys.argv) > 2 else 6; k0, n0 = map(int, (sys.argv[3] if len(sys.argv) > 3 else "0/1").split("/")); reset(); made = []
_ci = Toon.__init__
def ci(s, nm, *a, **k): _ci(s, nm, *a, **k); s.uid = f"{nm}#{len(made)}"; s.root["who"] = s.uid; made.append(s); [o.__setitem__("part", p) for p, L in (("torso", [s.body]), ("face", [s.face])) for o in L]; [[o.__setitem__("part", f"{q}_{k}") for q, o in zip(("upperarm", "forearm"), s.arms[k][:2])] + [o.__setitem__("part", f"hand_{k}") for o in s.hands[k].values()] + [o.__setitem__("part", f"{q}_{k}") for q, o in zip(("thigh", "shin"), s.legs[k][:2])] for k in "LR"]
Toon.__init__ = ci; (a, b), build = SHOTS[name]; fn = build(); n = round((b - a) * FPS)
def top(o):
    r = None; q = o
    while q:
        if "who" in q: r = q["who"]; break
        q = q.parent
    return r
SOFT = ("soft", "smoke", "beam", "propdisc", "glow")
def solid(o): m = o.data.materials[0] if o.data.materials else None; return o.type == "MESH" and len(o.data.polygons) > 1 and not (m and any(x in m.name for x in SOFT)) and o.visible_shadow
OB = [o for o in bpy.data.scenes["Scene"].objects if o.type == "MESH" and solid(o)] if "Scene" in bpy.data.scenes else [o for o in bpy.context.scene.objects if o.type == "MESH" and solid(o)]
OB = [o for o in OB if o.location.z > -800]; T = {o: top(o) for o in OB}; ST = [o for o in OB if T[o] is None]; MV = [o for o in OB if T[o]]; LC = {}
def data(o):
    if o.data not in LC: v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); LC[o.data] = (v.reshape(-1, 3), [tuple(p.vertices) for p in o.data.polygons])
    return LC[o.data]
hit = defaultdict(list); nm = lambda o: o.get("part") or (o.data.materials[0].name[:22] if o.data.materials else o.name)
stat = {}
def world(o, cache):
    if o in cache: return cache[o]
    v, f = data(o); M = np.array(o.matrix_world); w = v @ M[:3, :3].T + M[:3, 3]; cache[o] = [w.min(0), w.max(0), w, f, None]; return cache[o]
def tree(e):
    if e[4] is None: e[4] = BVHTree.FromPolygons(e[2].tolist(), e[3])
    return e[4]
OK = {("upperarm", "torso"), ("forearm", "upperarm"), ("hand", "forearm"), ("shin", "thigh"), ("thigh", "torso")}
for f in range(k0 * step, n, step * n0):
    print("AT", f, n, flush=True); fn(f / FPS); bpy.context.view_layer.update(); C = {}; hid = {o for o, on in VIS.items() if not on}
    def shown(o):
        q = o
        while q:
            if q in hid: return False
            q = q.parent
        return max(abs(x) for x in o.matrix_world.to_scale()) > .02
    mv = [o for o in MV if shown(o)]; cam = bpy.context.scene.camera.matrix_world.translation; st = [o for o in ST if shown(o)]
    for i, o in enumerate(mv):
        e = world(o, C); po = str(o.get("part", ""))
        for q in mv[i + 1:] + st:
            same = T[q] == T[o]; pq = str(q.get("part", ""))
            if same:  # inside one person only hands and forearms against body, head and each other matter
                s_ = {po.split("_")[0], pq.split("_")[0]}
                if not (s_ & {"hand", "forearm"} and s_ & {"torso", "face"} or (po[:4] == pq[:4] == "hand" and po != pq)): continue
            g = world(q, C if T[q] or q in ANIM or q.parent else stat)
            if (e[0] > g[1]).any() or (g[0] > e[1]).any(): continue
            r = tree(e).overlap(tree(g))
            if len(r) > 12:
                ov = np.minimum(e[1], g[1]) - np.maximum(e[0], g[0]); hit[(T[o], nm(o), T[q] or "set", nm(q))].append((f, len(r)))
    # camera inside something?
for k, v in sorted(hit.items(), key=lambda x: -sum(c for _, c in x[1]))[:26]: print("CLIP", name, " / ".join(k[:2]), "<>", " / ".join(k[2:]), "| frames", v[0][0], "-", v[-1][0], "count", len(v), "max", max(c for _, c in v), flush=True)
print("CLIPDONE", name, len(hit))
