"""dry.py shot ... : runs the staging of every frame without rendering; reports hands that do not reach their prop and meshes that cut into each other."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots as Q; from shots import *
SKIPM = ("soft", "leaf", "mote", "bush", "sky", "glass", "drop")
def run(name, step=4):
    reset(); SWAY.clear(); LIFE.clear(); made = []; _i = Toon.__init__
    def ini(s, nm, *a, **k): _i(s, nm, *a, **k); made.append(s)
    Toon.__init__ = ini; (a, b), build = SHOTS[name]; fn = build(); Toon.__init__ = _i; n = round((b - a) * FPS); W = {}; hits = {}; oh = Q.hold
    log = []
    def hold(c, H, **k): r = oh(c, H, **k); log.append((c.name, {q: (wm(c.arms[q][2]) @ ((h[4] if len(h) > 4 else gc(c, 1 if q == "L" else -1, h[3])) * 1.15 * c.hs) - Vector(h[0])).length for q, h in H.items()}, {q: h[3] for q, h in H.items()})); return r
    Q.hold = hold; own = {}
    for c in made:
        for q in [c.root] + list(c.root.children_recursive): own[q] = c
    ob = [o for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.polygons) > 1 and o.visible_shadow and o.location.z > -800 and not (o.data.materials and o.data.materials[0] and any(x in o.data.materials[0].name for x in SKIPM))]; geo = {}
    def tree(o):
        m = o.matrix_world; key = (o.data.name, tuple(round(x, 4) for r in m for x in r))
        if geo.get(o, (0,))[0] != key: v = [m @ x.co for x in o.data.vertices]; A_ = np.array([tuple(x) for x in v]); geo[o] = (key, BVHTree.FromPolygons(v, [tuple(p.vertices) for p in o.data.polygons]), A_.min(0), A_.max(0))
        return geo[o]
    for f in range(0, n, 1):
        log.clear(); fn(f / FPS)
        for nm, e, g in log:
            for q, v in e.items():
                if v > .012: W.setdefault((nm, q, g[q]), []).append((f, round(v, 3)))
        if f % step: continue
        bpy.context.view_layer.update(); hid = {o for o, on in VIS.items() if not on}
        def shown(o):
            q = o
            while q:
                if q in hid: return False
                q = q.parent
            return max(o.matrix_world.to_scale()) > .02
        vis = [o for o in ob if shown(o)]; mv = [o for o in vis if o in own]
        for i, o in enumerate(mv):
            to = tree(o)
            for q in vis:
                if q is o or (q in own and (own[q] is own[o] or mv.index(q) < i)): continue
                tq = tree(q)
                if (to[2] > tq[3]).any() or (tq[2] > to[3]).any(): continue
                r = to[1].overlap(tq[1])
                if len(r) > 10: hits.setdefault((own[o].name, o.data.materials[0].name[:16], own[q].name if q in own else "set", q.data.materials[0].name[:18] if q.data.materials else "?"), []).append((f, len(r)))
    Q.hold = oh
    for k, v in W.items(): m = max(v, key=lambda x: x[1]); print("REACH", name, *k, "frames", v[0][0], "-", v[-1][0], "worst", m, flush=True)
    for k, v in sorted(hits.items(), key=lambda x: -max(c for _, c in x[1]))[:12]: print("CLIP", name, " | ".join(k), "frames", v[0][0], "-", v[-1][0], "n", len(v), "max", max(c for _, c in v), flush=True)
    print("DONE", name, flush=True)
for s_ in sys.argv[1:]: run(s_, 8)
