"""python check.py shot [t,t,...] : finds limbs that pass through things, and hands the camera cannot see."""
import sys, shots as Q; from shots import *
s = sys.argv[1]; (T0, T1), b = SHOTS[s]; ts = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [STILL[s]]; WHO = []
import romans; _i = Toon.__init__
def init(c, *a, **k): _i(c, *a, **k); WHO.append(c)
Toon.__init__ = init; reset(); SWAY.clear(); LIFE.clear(); f = b(); sc = bpy.context.scene; WHO = [c for c in WHO if c.name in ("guy", "pliny")]
def tree(o, M): v = [M @ x.co for x in o.data.vertices]; return BVHTree.FromPolygons(v, [tuple(p.vertices) for p in o.data.polygons]), v
def inside(t, p):
    n = 0; d = Vector((.137, .271, .953)).normalized(); q = p.copy()
    for _ in range(24):
        h = t.ray_cast(q, d)
        if h[0] is None: break
        n += 1; q = h[0] + d * 1e-4
    return n % 2
SKIP = ("leaves", "conf", "tinsel", "mi", "te", "to", "ul", "ll", "rugb", "glass", "ceil", "side", "wall", "joint", "gnd", "plain", "far", "stub", "phb", "uvp", "drape", "feathers", "hair")
for t in ts:
    f(max(0, t - .04)); f(t); bpy.context.view_layer.update(); R = []; cam = sc.camera; ALL = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and not o.name.startswith(SKIP) and len(o.data.polygons) > 5 and not (o.data.materials and o.data.materials[0] and 'beam' in o.data.materials[0].name) and o.matrix_world.to_scale().length > .01]; mine = {c.name: set(c.root.children_recursive) for c in WHO}; dg = bpy.context.evaluated_depsgraph_get()
    for c in WHO:
        P = {}
        for q in "LR":
            h = next(o for n, o in c.hands[q].items() if o.scale.length > .1); P["hand " + q] = h; fx = getattr(c, "flexA", {}).get(q)
            if fx: P["arm " + q] = fx.o
            fl = getattr(c, "flexL", {}).get(q)
            if fl: P["leg " + q] = fl.o
        P["head"] = c.face
        for n, o in P.items():
            M = o.matrix_world.copy(); vs = [M @ v.co for v in o.data.vertices][:: max(1, len(o.data.vertices) // 500)]; lo = [min(v[i] for v in vs) for i in range(3)]; hi = [max(v[i] for v in vs) for i in range(3)]; own = {"hand": ("flex",), "arm": ("flex", "lathe", "joined"), "leg": ("flex", "joined", "skirt", "lathe"), "head": ("joined",)}[n.split()[0]]
            for z in ALL:
                if z is o or (z in mine[c.name] and n[:4] in ("arm ", "leg ", "head")) or any(z in set(x.children_recursive) for x in (o,)): continue
                if z in mine[c.name] and (z.parent in (c.head, c.arms["L"][2], c.arms["R"][2], c.arms["L"][1], c.arms["R"][1], c.arms["L"][0], c.arms["R"][0]) or (z.name.startswith("flex") and z in (c.flexA["L"].o, c.flexA["R"].o) if hasattr(c, "flexA") else False)): continue
                bb = [z.matrix_world @ Vector(x) for x in z.bound_box]
                if any(max(b_[i] for b_ in bb) < lo[i] or min(b_[i] for b_ in bb) > hi[i] for i in range(3)): continue
                tr, _ = tree(z, z.matrix_world); k = 0; dp = 0.
                for v in vs:
                    if inside(tr, v): e = tr.find_nearest(v)[3] or 0; k += e > .006; dp = max(dp, e)
                if k > 3: R.append(f"  {c.name} {n} THROUGH {z.name}[{z.data.materials[0].name[:20] if z.data.materials and z.data.materials[0] else ''}] {k}/{len(vs)} pts, {dp * 100:.1f} cm")
            if n.startswith("hand"):
                from bpy_extras.object_utils import world_to_camera_view as wc; Cc = sc.camera; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; see = 0; o0 = Cc.matrix_world.translation
                for v in vs[::4]:
                    p = wc(sc, Cc, v)
                    if not (0 < p.x < 1 and 0 < p.y < 1 and p.z > 0): continue
                    d = v - o0; h = sc.ray_cast(dg, o0, d.normalized(), distance=d.length - .012); see += (not h[0]) or h[4] is o or h[4].name.startswith(("glass", "flex") if False else ("glass",))
                R.append(f"  {c.name} {n}: visible {100 * see // max(1, len(vs[::4]))}%")
    print("DONE CHECK", s, t, *R, sep="\n", flush=True)
