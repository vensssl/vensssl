"""Clash test: how deep does one owner's surface go inside another's (and hands/props into their own body)."""
from kit import *
SKIP = ("hair",)
def tree_of(o):
    r = [o]
    for c in o.children: r += tree_of(c)
    return r
def geo(objs):
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in objs:
        if o.type not in ("MESH", "FONT") or o.name.startswith("puff") or min(abs(x) for x in o.matrix_world.to_scale()) < 1e-4: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); v = [o.matrix_world @ q.co for q in me.vertices]; f = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear()
        if f: out.append((o, v, BVHTree.FromPolygons(v, f), Vector(map(min, zip(*v))), Vector(map(max, zip(*v)))))
    return out
def inside(b, p):
    n = 0
    for d in (Vector((.31, .52, .795)), Vector((-.7, .1, .7)), Vector((.2, -.9, .38))):
        q, k = p.copy(), 0
        for _ in range(40):
            h = b.ray_cast(q, d)
            if h[0] is None: break
            k += 1; q = h[0] + d * 1e-4
        n += k % 2
    return n >= 2
def depth(A, B):
    (oa, va, ba, la, ha), (ob, vb, bb, lb, hb) = A, B
    if any(la[i] > hb[i] or lb[i] > ha[i] for i in range(3)) or not ba.overlap(bb): return 0, None
    best = (0, None)
    for V, T, lo, hi in ((va, bb, lb, hb), (vb, ba, la, ha)):
        c = [p for p in V if all(lo[i] <= p[i] <= hi[i] for i in range(3))]
        for p in c[::max(1, len(c) // 700)]:
            n = T.find_nearest(p)
            if n[0] is not None and n[3] > best[0] and inside(T, p): best = (n[3], p)
    return best
def report(own, tol=.006):
    G = {k: geo(sum((tree_of(o) for o in v), [])) for k, v in own.items()}; K = list(G); bad = 0
    for i, a in enumerate(K):
        for b in K[i + 1:]:
            r = max(((*depth(x, y), x[0].name, y[0].name) for x in G[a] for y in G[b]), key=lambda q: q[0], default=(0,))
            if r[0] > 0: bad += r[0] > tol; print("CLASH %-9s x %-9s %5.1f mm%s  %s" % (a, b, r[0] * 1000, "  !!" if r[0] > tol else "  ok (touch)", "(%.2f %.2f %.2f) %s/%s" % (*r[1], r[2], r[3])), flush=True)
    print("CLASH TEST:", bad, "problem(s)", flush=True)
