"""python clip.py shot [step] : stages the shot without rendering and reports every place where a character cuts into the set, a prop, somebody else or himself, with the depth in cm.  Fur is tested too (tips inside solid things)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots as Q; from shots import *
SKIP = ("soft", "leaf", "mote", "card", "glass", "drop", "ballm", "mesa", "wire", "acac", "pip", "sweat", "bushcore")
def run(name, step=4):
    reset(); SWAY.clear(); LIFE.clear(); CARDS.clear(); made = []; ini_ = Toon.__init__
    def ini(s, nm, *a, **k): ini_(s, nm, *a, **k); made.append(s)
    Toon.__init__ = ini; (a, b), build = SHOTS[name]; fn = build(); Toon.__init__ = ini_; n = round((b - a) * FPS); own = {}; part = {}
    for i, c in enumerate(made):
        for q in [c.root] + list(c.root.children_recursive): own[q] = i
        for k in "LR":
            for g, o in c.hands[k].items(): part[o] = "hand" + k
            part[c.arms[k][0]] = "upper" + k; part[c.arms[k][1]] = "fore" + k; part[c.legs[k][0]] = "thigh" + k; part[c.legs[k][1]] = "shin" + k
        for o in list(c.head.children_recursive): part[o] = "head"
        part[c.body] = "torso"
    lab = lambda o: (made[own[o]].name + "." + part.get(o, "dress") if o in own else "set") + ":" + (o.data.materials[0].name[:20] if o.data.materials and o.data.materials[0] else "?")
    ob = [o for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.polygons) > 3 and o.visible_shadow and o.location.z > -800 and not o.hide_render and not (o.data.materials and o.data.materials[0] and any(x in o.data.materials[0].name for x in SKIP))]; geo, base = {}, {}
    def tree(o):
        m = np.array(wm(o)); key = tuple(np.round(m, 4).ravel())
        if geo.get(o, (0,))[0] != key:
            if o not in base: v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); base[o] = (v.reshape(-1, 3), [tuple(p.vertices) for p in o.data.polygons])
            v, f = base[o]; w = v @ m[:3, :3].T + m[:3, 3]; geo[o] = (key, BVHTree.FromPolygons(w.tolist(), f), w, w.min(0), w.max(0))
        return geo[o]
    def depth(w, t):
        """deepest point of w under the surface of t"""
        lo, hi = t[3], t[4]; s = w[((w > lo) & (w < hi)).all(1)]; s = s[:: max(1, len(s) // 250)]; d = 0; at = None
        for p in s:
            h = t[1].find_nearest(p.tolist())
            if h[0] is None: continue
            v = Vector(p.tolist()) - h[0]
            if v.dot(h[1]) < 0 and v.length > d and v.length < .25:
                r = t[1].ray_cast(Vector(p.tolist()), Vector((.31, .22, .93))); k = 0; o_ = Vector(p.tolist())  # inside only if the ray leaves an odd number of times
                while r[0] is not None and k < 12: k += 1; o_ = r[0] + Vector((.31, .22, .93)) * 1e-4; r = t[1].ray_cast(o_, Vector((.31, .22, .93)))
                if k % 2: d, at = v.length, tuple(round(float(x), 2) for x in p)
        return d, at
    hits = {}
    for f in range(0, n, step):
        fn(f / FPS); bpy.context.view_layer.update(); hid = {o for o, on in VIS.items() if not on}
        def shown(o):
            q = o
            if o.hide_render: return False
            while q:
                if q in hid or max(q.scale) < .02: return False
                q = q.parent
            return True
        V = [o for o in ob if shown(o)]; mv = [o for o in V if o in own]; T = {o: tree(o) for o in V}
        for i, o in enumerate(mv):
            to = T[o]
            for q in V:
                if q is o or q in own and own[q] == own[o]:
                    if q is o or not (part.get(o, "").startswith("hand") and part.get(q, "dress") in ("torso", "head", "dress", "thighL", "thighR")): continue
                elif q in own and mv.index(q) < i: continue
                tq = T[q]
                if (to[3] > tq[4]).any() or (tq[3] > to[4]).any(): continue
                if not to[1].overlap(tq[1]): continue
                d, at = max(depth(to[2], tq), depth(tq[2], to), key=lambda x: x[0])
                if d > .006 and at:
                    cm = bpy.context.scene.camera; m = Matrix.LocRotScale(cm.location, cm.rotation_quaternion, None).inverted() @ Vector(at); kz = -m.z; fy = 18 / cm.data.lens; seen = kz > .05 and abs(m.y / kz) < fy * 1.06 and abs(m.x / kz) < fy * .5625 * 1.10
                    if not seen: continue
                if d > .006: k = (lab(o), lab(q)); h = hits.setdefault(k, [f, f, 0, 0, None]); h[1] = f; h[2] += 1; (h.__setitem__(3, d), h.__setitem__(4, (f, at))) if d > h[3] else None
    print(name, "MISS", *("%s.%s:%.3f" % (*k, v) for k, v in MISS.items() if v > .006))
    for k, h in sorted(hits.items(), key=lambda x: -x[1][3])[:26]: print(f"CLIP {name:8s} {h[3] * 100:5.1f}cm  {k[0]:44s} x {k[1]:44s} f{h[0]}-{h[1]} ({h[2]}) worst {h[4]}")
    print("DONE", name, flush=True)
run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4)
