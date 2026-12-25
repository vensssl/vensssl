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
def _pair(A, B): return max(((*depth(x, y), x[0].name, y[0].name) for x in A for y in B), key=lambda q: q[0], default=(0,))
def report(own, tol=.006, quiet=False, tag=""):
    bpy.context.view_layer.update(); G = {k: geo(sum((tree_of(o) for o in v), [])) for k, v in own.items()}; K = list(G); bad = 0
    def say(a, b, r, tl):
        nonlocal bad
        if r[0] > tl: bad += 1
        if r[0] > (tl if quiet else 0): print("CLASH%s %-9s x %-10s %5.1f mm%s  %s" % (tag, a, b, r[0] * 1000, "  !!" if r[0] > tl else "  ok (touch)", "(%.2f %.2f %.2f) %s/%s" % (*r[1], r[2], r[3]) if len(r) > 2 else ""), flush=True)
    for i, a in enumerate(K):
        for b in K[i + 1:]: say(a, b, _pair(G[a], G[b]), tol)
    names = {o: k for k, v in own.items() for o in v}; gr = [o for o in bpy.data.objects if o.name.startswith(("ground", "pave"))]; gb = [g[2] for g in geo(gr)]
    for c in CHARS:  # own arms against own body, head, hat and legs; feet against the ground
        n = names.get(c.root, "char"); allp = {o.name: o for o in tree_of(c.root)}
        say(n, "own coat", (c.poke(), Vector(c.root.matrix_world.translation), "leg", "coat"), .004)
        for sd in "LR":
            up, fo, hd, S = c.arms[sd]; arm = {o.name for o in tree_of(up) + tree_of(fo)}; say(n, "own body/" + sd, _pair(geo(tree_of(fo)), geo([o for k, o in allp.items() if k not in arm])), .012)
            ft = c.legs[sd][2]; low = (0, None)
            for _, v, *_r in geo(tree_of(ft)):
                for p in v[::5]:
                    for b in gb:
                        h = b.ray_cast(Vector((p.x, p.y, p.z + 1)), Vector((0, 0, -1)))
                        if h[0] and h[0].z - p.z > low[0]: low = (h[0].z - p.z, p, "foot", "ground")
            say(n, "ground/" + sd, low, .015)
    F = [o for o in bpy.data.objects if o.name.startswith("joined") and any(o.data is m.data for k, m in MESH.items() if k.startswith("folk")) and o.location.y < 500]; W = [(o.matrix_world.translation, o.name) for o in F] + [(c.root.matrix_world.translation, names.get(c.root, "char")) for c in CHARS]
    for i, (p, a) in enumerate(W):
        for q, b in W[i + 1:]:
            if abs(p.z - q.z) < .3 and (p.xy - q.xy).length < .52: say(a, b, (.52 - (p.xy - q.xy).length, p, "crowd", "crowd"), .0)
    if not quiet or bad: print("CLASH TEST%s:" % tag, bad, "problem(s);", len(F), "in crowd", flush=True)
    return bad
def sweep(own, fn, T, n=12):
    """Same test along the whole movement."""
    b = 0
    for i in range(n): t = T * i / (n - 1); fn(t); b += report(own, quiet=i > 0, tag=" t=%.2f" % t)
    print("SWEEP %d moments: %d problem(s)" % (n, b), flush=True); return b
