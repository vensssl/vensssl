"""Second layer of world detail: architecture, trees, zoo furniture, wall plants, birds, cable cars, room dressing."""
from sets import *
C_ = lambda n, c, **k: mat("dt_" + n, c, k.pop("rough", .6), **k)
# ---------------------------------------------------------------- plants
def tree(x, y, h=5., k=1.6, kind=0, z=0., seed=0):
    """Broad park tree: forked trunk and several crowns of real leaves (0 fig, 1 jacaranda in bloom, 2 olive)."""
    r = random.Random(seed); bk = woodm((.22, .155, .105), 2, .85, .7); L = [tube(bk, [(0, 0, 0), (.05, .02, h * .25), (-.04, .03, h * .5)], .17 * k / 1.6, n=14, taper=lambda t: 1.5 - .6 * t)]; key, n, sz, col, fl = [("treeA", 3200, .13, (.060, .150, .030), None), ("treeB", 3000, .12, (.23, .13, .46), (.36, .22, .66)), ("treeC", 3000, .11, (.13, .19, .09), None)][kind]; P = [(math.cos(i * 1.7 + seed) * k * .62, math.sin(i * 1.7 + seed) * k * .5, h * .72 + (i % 3) * k * .30) for i in range(5)]
    for p in P: L.append(tube(bk, [(-.04, .03, h * .48), (p[0] * .5, p[1] * .5, lerp(h * .48, p[2], .6)), p], .075 * k / 1.6, n=8, taper=lambda t: 1.1 - .6 * t))
    j = join(L); j.location = (x, y, z); [sway(dup(key, leafball(key, n, sz, col, fl), (x + p[0], y + p[1], z + p[2]), (0, 0, i * 1.3), (k * r.uniform(.62, .85),) * 3), .012, .6) for i, p in enumerate(P)]
def agave(x, y, k=.5, z=0., seed=0):
    r = random.Random(seed); m = leafm((.16, .27, .20), .45); g = "agv"
    def mk():
        L = []
        for i in range(26): o = patch(m, lambda u, v: Vector(((u - .5) * .20 * (1 - v) ** .7 * (1 + .5 * math.sin(v * 3)), v, .10 * abs(u - .5) * 2 * (1 - v) - .10 * v * v)), 5, 9); o.rotation_euler = (lerp(1.35, .30, i / 26), 0, i * 2.4); o.scale = (1, lerp(.7, 1, i / 26),) + (1,); L.append(o)
        return join(L)
    return dup(g, mk, (x, y, z), (0, 0, r.uniform(0, 6)), k)
def fern(x, y, z, k=.3, rz=0., tilt=0.):
    def mk():
        m = leafm((.10, .25, .05), .5); V, F, L = [], [], []
        for i in range(9):
            a = i * .70; up = .55 + .25 * (i % 3); P = [Vector((math.cos(a) * t * .9, math.sin(a) * t * .9, up * t - 1.0 * t * t)) for t in np.linspace(0, 1, 16)]; L.append(tube(m, P, .008, n=4))
            for j in range(1, 15):
                d = (P[j + 1] - P[j - 1]).normalized() if j < 15 else Vector((1, 0, 0)); sd = d.cross(Vector((0, 0, 1))).normalized(); l = .20 * math.sin(j / 15 * pi) ** .7
                for q in (-1, 1): b = len(V); p = P[j]; V += [p - d * .02, p + d * .02, p + sd * q * l + d * .05 - Vector((0, 0, .03))]; F.append((b, b + 1, b + 2))
        return join(L + [mesh("fl", V, F, m)])
    return sway(dup("fern", mk, (x, y, z), (tilt, 0, rz), k), .03, .9)
def ivy(x, y, z, w=.6, h=1.2, seed=0, n=260):
    """Creeper hanging down a wall that faces -Y."""
    r = random.Random(seed); m = leafm((.065, .17, .035), .42); L = []; V, F = [], []
    for s_ in range(6):
        x0 = r.uniform(-w / 2, w / 2); l = h * r.uniform(.45, 1); P = [Vector((x0 + .07 * math.sin(t * 7 + s_), -.012, -l * t)) for t in np.linspace(0, 1, 14)]; L.append(tube(C_("stem", (.12, .09, .05)), P, .006, n=4))
        for i in range(n // 6): t = r.uniform(0, 1); p = P[min(13, int(t * 13))]; a = r.uniform(0, 6.28); c = p + Vector((r.uniform(-.06, .06), -.012 - r.uniform(0, .03), r.uniform(-.04, .04))); q = r.uniform(.022, .042); b = len(V); u, v = Vector((math.cos(a), -.25, math.sin(a))) * q, Vector((-math.sin(a), -.15, math.cos(a))) * q; V += [c - v, c + u * .8, c + v * 1.2, c - u * .8]; F += [(b, b + 1, b + 2, b + 3)]
    o = join(L + [mesh("iv", V, F, m)]); o.location = (x, y, z); return o
def flowerbed(x0, x1, y, seed=0, z=0.):
    """Edged bed with rows of blooms."""
    r = random.Random(seed); st = concrete((.44, .38, .30), 0); n = int((x1 - x0) / .30); L = [box(st, (x1 - x0) / n - .012, .12, .13, None, (x0 + (i + .5) * (x1 - x0) / n, y - .30, z + .055), (0, 0, r.uniform(-.03, .03)), .02) for i in range(n)]; join(L); box(soil((.10, .062, .036)), x1 - x0, .55, .10, None, ((x0 + x1) / 2, y, z + .035), None, .02); C = [(.88, .10, .12), (.95, .62, .08), (.92, .86, .80), (.62, .14, .55)]
    def mk(c):
        def f():
            pm, lf = mat("bl%s" % (c,), c, .55, sheen=.4), leafm((.08, .22, .04)); L = []
            for k in range(7):
                a = k * 2.4; q = .055 * math.sqrt(k); p = Vector((math.cos(a) * q, math.sin(a) * q, .13 + .03 * math.sin(k * 3))); L.append(tube(lf, [(p.x * .5, p.y * .5, 0), tuple(p)], .003, n=4)); L += [ball(pm, 1, None, p + Vector((math.cos(b) * .019, math.sin(b) * .019, 0)), None, (.018, .018, .008), n=7) for b in np.linspace(0, 6.28, 7)[:-1]] + [ball(C_("poll", (.9, .7, .1)), .008, None, p + Vector((0, 0, .006)), n=6)]
            for k in range(8): b_ = blade(lf, .12, .018, .5, 3); b_.rotation_euler = (.7, 0, k * .8); L.append(b_)
            return join(L)
        return f
    for i in range(int((x1 - x0) / .105)):
        for j in range(3): c = C[(i // 5 + j + seed) % 4]; dup("bloom%s" % (c,), mk(c), (x0 + .08 + i * .105 + r.uniform(-.02, .02), y - .16 + j * .15, z + .08), (0, 0, r.uniform(0, 6)), r.uniform(.85, 1.25))
# ---------------------------------------------------------------- zoo furniture
def lampost(x, y, h=3.1, lit=0., z=0.):
    ir = metal((.055, .10, .075), .45, .3); g = mat("lampglass%s" % (lit > 0), (1, .66, .30) if lit else (.90, .88, .80), .3, emit=2.2 if lit else 0, coat=.6)
    j = join([lathe(smoothprof([(.13, 0), (.14, .05), (.075, .16), (.052, .35), (.042, h * .6), (.036, h - .25), (.06, h - .2), (.03, h - .12)], 4), ir, 20)] + [tube(ir, [(0, 0, h - .30), (q * .22, 0, h - .16), (q * .34, 0, h - .30)], .016, n=8) for q in (-1, 1)] + [ball(g, .115, None, (q * .34, 0, h - .43), n=20) for q in (-1, 1)] + [lathe([(.13, 0), (.05, .07), (.001, .10)], ir, 18, loc=(q * .34, 0, h - .355)) for q in (-1, 1)]); j.location = (x, y, z)
    if lit: light("POINT", (x, y - .1, z + h - .45), lit, (1, .62, .28), .12)
def banner(x, y, z, txt="1985", col=(.70, .07, .05), rz=0., h=4.2):
    """Pole with a hanging cloth banner."""
    e = empty(None, (x, y, z), (0, 0, rz)); ir = metal((.60, .58, .54), .35, .1); join([cyl(ir, .035, h, e, (0, 0, 0), n=14), ball(metal((.72, .46, .15), .25), .055, e, (0, 0, h + .03), n=14), cyl(ir, .014, .72, e, (0, 0, h - .22), (0, pi / 2, 0), n=8)]); f = anim(empty(e, (.38, 0, h - .24))); c = cloth("ban%s" % (col,), col, "cotton"); patch(c, lambda u, v: Vector(((u - .5) * .60, .03 * math.sin(v * 7 + u * 3), -1.55 * v + .16 * abs(u - .5) * 2 * (v > .99))), 12, 20, f, .008); wt = C_("banw", (.93, .88, .76)); [(lambda o: (setattr(o, "parent", f), setattr(o, "rotation_euler", (pi / 2, 0, 0)), setattr(o, "location", (0, -.050, zz))))(tomesh(text(s_, wt, sz, font="caption.ttf", ext=.004))) for s_, sz, zz in (("ZOO", .19, -.40), (txt, .15, -1.18))]; ball(wt, 1, f, (0, -.045, -.78), None, (.13, .010, .13), n=20); ball(c, 1, f, (.05, -.050, -.75), None, (.10, .012, .10), n=18); sway(f, .035, .8); return e
def bench(x, y, rz=0., z=0.):
    wd, ir = woodm((.34, .19, .09), 0, .6), metal((.055, .10, .075), .45, .3); e = empty(None, (x, y, z), (0, 0, rz)); L = [box(wd, 1.4, .085, .030, e, (0, -.05 + i * .105, .45), None, .006) for i in range(4)] + [box(wd, 1.4, .030, .085, e, (0, .33 + i * .022, .58 + i * .11), (-.2, 0, 0), .006) for i in range(3)]
    for q in (-1, 1): L += [tube(ir, [(q * .58, -.08, 0), (q * .58, -.05, .43), (q * .58, .30, .43), (q * .58, .40, .90)], .020, e, n=8), tube(ir, [(q * .58, .30, .43), (q * .58, .38, 0)], .020, e, n=8), tube(ir, [(q * .58, -.09, .43), (q * .58, -.10, .62), (q * .58, .30, .66)], .016, e, n=8)]
    return join(L)
def topiary(x, y, k=1., z=0., rz=0.):
    """An elephant clipped out of a hedge."""
    e = empty(None, (x, y, z), (0, 0, rz)); f = leafball("topi", 3400, .085, (.075, .20, .035)); P = [((0, 0, 1.05), (.62, .85, .55)), ((0, -.95, 1.32), (.42, .42, .44)), ((-.45, -.85, 1.35), (.16, .34, .42)), ((.45, -.85, 1.35), (.16, .34, .42)), ((0, -1.42, .98), (.15, .17, .36)), ((0, -1.52, .56), (.12, .14, .28))] + [((q * .34, w, .36), (.22, .22, .42)) for q in (-1, 1) for w in (-.5, .5)]; [dup("topi", f, p, (0, 0, i), tuple(a * k for a in s_), e) for i, (p, s_) in enumerate(P)]; e.scale = (k,) * 3; [ball(C_("tusk", (.88, .82, .70)), 1, e, (q * .20, -1.38, 1.02), (.9, 0, 0), (.04, .04, .20), n=10) for q in (-1, 1)]
def pawtrail(pts, z=.004, col=(.86, .62, .16)):
    """Painted footprints that lead visitors through the zoo, half worn away."""
    g = NG("pawp", .8); m = g.done(g.mix(g.r(g.noise(14, 5), .52, .60), col, (.50, .385, .265))); L = []
    for i, (x, y, a) in enumerate(pts):
        c, s_ = math.cos(a), math.sin(a); sd = .10 if i % 2 else -.10; T = lambda u, v: (x + c * (u + sd) - s_ * v, y + s_ * (u + sd) + c * v, z); L.append(mesh("pw", [T(.075 * math.cos(q), .065 * math.sin(q)) for q in np.linspace(0, 6.28, 19)[:-1]], [tuple(range(18))], m, False)); L += [mesh("pt", [T(u + .025 * math.cos(q), v + .033 * math.sin(q)) for q in np.linspace(0, 6.28, 13)[:-1]], [tuple(range(12))], m, False) for u, v in ((-.075, .085), (-.027, .115), (.027, .115), (.075, .085))]
    return join(L)
def curb(x0, x1, y, z=0., seed=0):
    r = random.Random(seed); br = [bricks((.42, .17, .09), (.30, .11, .06), scale=9), concrete((.45, .39, .31), 0)][seed % 2]; n = int((x1 - x0) / .24); return join([box(br, (x1 - x0) / n - .010, .13, .10, None, (x0 + (i + .5) * (x1 - x0) / n, y + r.uniform(-.006, .006), z + .025 + r.uniform(-.005, .008)), (0, 0, r.uniform(-.03, .03)), .014) for i in range(n)])
def grate(x, y, w=.55, d=.34): ir = metal((.13, .12, .11), .55, .5); return join([box(ir, w, .035, .012, None, (x, y + q * d / 2, .003), None, .003) for q in (-1, 1)] + [box(ir, .035, d, .012, None, (x + q * w / 2, y, .003), None, .003) for q in (-1, 1)] + [box(ir, .020, d, .010, None, (x - w / 2 + (i + .5) * w / 11, y, .002), None, .002) for i in range(11)] + [box(C_("hole", (.006, .006, .006), rough=.95), w, d, .002, None, (x, y, .0005), None, 0)])
def mapboard(x, y, rz=0., k=1.):
    """YOU ARE HERE: painted map of the park."""
    e = empty(None, (x, y, 0), (0, 0, rz)); wd = woodm((.33, .18, .080), 0, .65); P = [box(wd, 1.50, .06, 1.10, e, (0, .03, 1.25), None, .012)] + [box(wd, 1.62, .09, .07, e, (0, .01, z), None, .01) for z in (.70, 1.80)] + [box(wd, .07, .09, 1.18, e, (q * .77, .01, 1.25), None, .01) for q in (-1, 1)] + [box(wd, .10, .10, 2.0, e, (q * .66, .09, 1.0), None, .012) for q in (-1, 1)] + [loft([[(-.95, -.30, 1.90), (.95, -.30, 1.90), (.95, -.26, 1.88), (-.95, -.26, 1.88)], [(-.95, .06, 2.12), (.95, .06, 2.12), (.95, .06, 2.08), (-.95, .06, 2.08)]], C_("shingle", (.30, .13, .07), vary=.6, vscale=12, bump=(30, 1.)), parent=e)]; join([p for p in P])
    y0 = -.004; pl = lambda pts, m, yy=y0: mesh("mp", [(u, yy, v) for u, v in pts], [tuple(range(len(pts)))[::-1]], m, False, e); blob = lambda cx, cz, rx, rz_, m, s_, yy: pl([(cx + rx * math.cos(a) * (1 + .15 * math.sin(a * 3 + s_)), cz + rz_ * math.sin(a) * (1 + .12 * math.cos(a * 4 + s_))) for a in np.linspace(0, 6.28, 33)[:-1]], m, yy)
    pl([(-.73, .76), (.73, .76), (.73, 1.74), (-.73, 1.74)], C_("mapbg", (.74, .66, .44), vary=.2, vscale=6), -.003); [blob(a, b, c, d, C_("map%d" % i, q), i, -.005 - i * .0006) for i, (a, b, c, d, q) in enumerate(((-.42, 1.42, .24, .17, (.30, .52, .20)), (.10, 1.50, .22, .13, (.62, .52, .18)), (.50, 1.36, .17, .20, (.24, .46, .22)), (-.44, 1.00, .22, .15, (.20, .46, .62)), (.02, 1.08, .19, .16, (.66, .34, .16)), (.48, .96, .20, .13, (.34, .55, .24))))]; tube(C_("mpath", (.92, .88, .76)), [(-.70, .0 - .010, 1.20), (-.30, -.010, 1.24), (.0, -.010, 1.30), (.26, -.010, 1.18), (.30, -.010, .92), (.12, -.010, .80)], .013, e, n=6); ink = C_("mink", (.10, .07, .05))
    for s_, sz, u, v, m in (("ZOO MAP", .085, 0, 1.675, ink), ("APES", .045, .02, 1.08, C_("banw", (.93, .88, .76))), ("GIRAFFES", .040, -.42, 1.42, C_("banw", (.93, .88, .76))), ("FLAMINGOS", .036, -.44, 1.0, C_("banw", (.93, .88, .76))), ("SNACKS", .042, .48, .96, C_("banw", (.93, .88, .76))), ("YOU ARE HERE", .036, .30, 1.255, C_("here", (.75, .05, .04)))): o = tomesh(text(s_, m, sz, font="caption.ttf", ext=.001)); o.parent = e; o.rotation_euler = (pi / 2, 0, 0); o.location = (u, -.014, v)
    ball(C_("here", (.75, .05, .04)), 1, e, (.28, -.012, 1.185), None, (.022, .010, .022), n=16); return e
def gondolas(y=34, z=10.5, n=7, x0=-30, x1=30):
    """The aerial tramway over the park; returns the cabins for animation."""
    st = metal((.62, .64, .66), .4, .1); [join([box(st, .45, .45, z + .6, None, (x, y, (z + .6) / 2), None, .02), box(st, .30, 2.4, .30, None, (x, y, z + .55), None, .02)] + [box(st, .16, .16, 2.3, None, (x + q * .45, y, 1.1), (0, -q * .35, 0), .01) for q in (-1, 1)]) for x in (x0 * .55, x1 * .42)]; [tube(C_("cable", (.10, .10, .11)), [(x0, y + q, z + .5), (0, y + q, z + .15), (x1, y + q, z + .5)], .022, n=5) for q in (-1, 1)]; G = []
    for i in range(n):
        c = ((.80, .08, .06), (.95, .66, .08), (.08, .36, .66), (.12, .50, .26))[i % 4]; e = anim(empty()); k = "gond%d" % (i % 4)
        dup(k, lambda c=c: join([box(paint(c, .3, .3), 1.35, 1.0, .75, None, (0, 0, -1.65), None, .16, 4), box(paint(c, .3, .3), 1.35, 1.0, .10, None, (0, 0, -.72), None, .04), box(C_("gwin", (.05, .09, .12), rough=.1), 1.22, .9, .62, None, (0, 0, -1.02), None, .05)] + [box(paint(c, .3, .3), .06, .06, .7, None, (a * .62, b * .45, -1.05), None, .01) for a in (-1, 1) for b in (-1, 1)] + [tube(st, [(0, 0, -.7), (.10, 0, -.4), (0, 0, 0)], .035, n=6)]), (0, 0, 0), (0, 0, 0), 1., e); G.append((e, i / n, -1 if i % 2 else 1))
    def f(t):
        for e, p, d in G: u = (p + d * t * .012) % 1; X = lerp(x0, x1, u); e.location = (X, y + d, z + .15 + .35 * (2 * u - 1) ** 2 - .02); e.rotation_euler = (0, .03 * math.sin(t * 1.3 + p * 9), 0)
    return f
def flock(n=7, y=30, z=11., x=-6, v=1.6, col=(.92, .92, .90), k=.34, seed=0):
    """Gulls crossing the sky, wings beating."""
    r = random.Random(seed); m, d = C_("gull%s" % (col,), col), C_("gulld", (.20, .20, .22)); B = []
    for i in range(n):
        e = anim(empty()); e.scale = (k,) * 3; ball(m, 1, e, (0, 0, 0), None, (.42, .11, .11), n=12); ball(m, .10, e, (.42, 0, .05), n=10); W = []
        for q in (-1, 1): w = anim(empty(e, (0, q * .06, .04))); mesh("wg", [(.16, 0, 0), (-.14, 0, 0), (-.10, q * .55, .03), (.12, q * .55, .03), (-.12, q * 1.05, 0), (-.02, q * 1.12, 0)], [(0, 1, 2, 3), (3, 2, 4, 5)], m, False, w); W.append((w, q))
        B.append((e, W, r.uniform(-3, 3), r.uniform(-2, 2), r.uniform(-1.2, 1.2), r.uniform(0, 6)))
    def f(t):
        for e, W, a, b, c, p in B:
            e.location = (x + a + v * t, y + b, z + c + .15 * math.sin(t + p)); [setattr(w, "rotation_euler", (q * (.15 + .55 * math.sin(t * 9 + p)), 0, 0)) for w, q in W]
    return f
def villa(x, y, w=9, h=4.2, seed=0):
    """Spanish-colonial zoo building: tiled roof in rows, arcade with depth, balcony, shutters, lamps."""
    r = random.Random(seed); st = plasterwall(((.80, .66, .47), (.80, .74, .62), (.74, .50, .36))[seed % 3], None); tr = concrete((.62, .54, .43), 0); dk = mat("arch", (.05, .04, .04), .9); wd = woodm(((.10, .24, .22), (.30, .14, .07), (.12, .20, .34))[seed % 3], 2, .6, .5); rf = C_("tile%d" % (seed % 2), ((.46, .15, .07), (.40, .19, .10))[seed % 2], rough=.8, vary=.7, vscale=2.2, bump=(12, .6)); L = [box(st, w, 5, h, None, (0, 0, h / 2), None, .05), box(tr, w + .3, 5.3, .22, None, (0, 0, h - .05), None, .05), box(tr, w + .1, 5.1, .40, None, (0, 0, .2), None, .04)]
    n = int((w + 1) / .36)
    for i in range(n): X = -w / 2 - .4 + (i + .5) * (w + .8) / n; k = clamp(1 - max(0, abs(X) - (w / 2 - 1.2)) / 1.6); L.append(tube(rf, [(X, -2.95, h + .10), (X * .97, -2.95 + 2.75 * k, h + .10 + 1.35 * k)], .20, n=8)); 
    L.append(tube(rf, [(-w / 2 + 1., -.2, h + 1.48), (w / 2 - 1., -.2, h + 1.48)], .17, n=10)); m = max(2, int(w / 2.1))
    for i in range(m):
        X = -w / 2 + (i + .5) * w / m; L += [box(dk, 1.05, .10, 1.55, None, (X, -2.47, .95), None, 0), cyl(dk, .525, .10, None, (X, -2.42, 1.72), (pi / 2, 0, 0), n=24), tube(tr, [(X - .60, -2.52, .40)] + [(X - .60 * math.cos(a), -2.52, 1.72 + .60 * math.sin(a)) for a in np.linspace(0, pi, 13)] + [(X + .60, -2.52, .40)], .075, n=8)]
        if h > 4: L += [box(dk, .62, .08, .82, None, (X, -2.49, h - 1.05), None, 0)] + [box(wd, .30, .05, .86, None, (X + q * .48, -2.53, h - 1.05), None, .01) for q in (-1, 1)] + [box(tr, .95, .14, .08, None, (X, -2.55, h - 1.52), None, .02)]
        if i % 2 == 0: L += [box(C_("lampb", (.08, .07, .06)), .10, .14, .22, None, (X + w / m / 2, -2.58, 2.0), None, .02)]
    j = join(L); j.location = (x, y, 0); return j
class Alive:
    """All the far-away life of a daytime set, animated with one call."""
    def __init__(s, *f): s.f = [x for x in f if x]
    def __call__(s, t): [x(t) for x in s.f]
def backdrop2(y=16, order=0, tw=(-9, 60), tram=True, birds=True, lawn=True):
    """Dense park: beds, hedges, benches, lamps, banners, trees of several kinds, villas, tower, tramway, two ranges of hills."""
    r = random.Random(order); mesh("gnd", [(-160, -30, -.012), (160, -30, -.012), (160, 260, -.012), (-160, 260, -.012)], [(0, 1, 2, 3)], soil(), False); hills(150, 26, 200, order + 9, (.24, .27, .20)); hills(105, 16, 190, order); hills(72, 7, 160, order + 5, (.13, .19, .07)); tower(tw[0], tw[1], 1.); fl = C_("flagr", (.75, .06, .05), rough=.8); q = anim(empty(None, (tw[0], tw[1], 30.4))); cyl(metal((.6, .6, .6), .3), .05, 2.6, None, (tw[0], tw[1], 28), n=8); patch(fl, lambda u, v: Vector((u * 1.7, .12 * math.sin(u * 7), v * 1.0)), 10, 4, q, .02); sway(q, .15, 1.6)
    [villa(-27 + i * 13 + r.uniform(-1.5, 1.5), 42 + r.uniform(0, 7), r.uniform(9, 11.5), (4.6, 3.8, 5.2)[(i + order) % 3], i + order) for i in range(5)]
    for i in range(9): palm(-17 + i * 4.3 + r.uniform(-1.2, 1.2), y + 7 + r.uniform(0, 14), r.uniform(6, 10.5), i + order * 10, r.uniform(1., 1.4), 15)
    for i in range(7): tree(-16 + i * 5.2 + r.uniform(-1, 1), y + 9 + r.uniform(0, 9), r.uniform(4.2, 6.), r.uniform(1.5, 2.2), (i + order) % 3, 0, i)
    for i in range(16): bush(-13 + i * 1.75 + r.uniform(-.4, .4), y + r.uniform(-.3, 1.5), r.uniform(.8, 1.3), r.uniform(.7, 1.25), i % 3, 0, r.uniform(0, 6))
    [agave(-10 + i * 2.9 + r.uniform(-.5, .5), y - 1.1, r.uniform(.6, .9), 0, i) for i in range(8)]
    if lawn: grass(-13, 13, y - 1.9, y - .4, 15000, .20, order)
    [lampost(-8 + i * 5.4, y + 3.2, 3.9) for i in range(4)]; [banner(-5.3 + i * 5.4, y + 3.0, 0, ("1985", "SUMMER", "1985")[i % 3], ((.70, .07, .05), (.08, .30, .55), (.10, .42, .24))[i % 3], 0, 4.8) for i in range(3)]; topiary(6.4 if order % 2 else -6.2, y + 1.6, 1.15, 0, .6 if order % 2 else -.6)
    return Alive(gondolas(38, 11.5) if tram else None, flock(7, 34, 13.5, -7, 1.5, seed=order) if birds else None)
def backdrop(y=16, order=0, z=0., tw=(-9, 60), **k): LIFE.append(backdrop2(y, order, tw, **k))
def dresswall(x0, x1, z1, y, seed=0, keep=None):
    """Plants, stones and stains that make a rock wall look old.  keep=(a,b): stretch left free."""
    r = random.Random(seed); ok = lambda x: not (keep and keep[0] < x < keep[1]); [ivy(x, y - .02, z1 - .02, r.uniform(.5, .9), r.uniform(.7, 1.6), i + seed) for i, x in enumerate(np.arange(x0 + .5, x1, 1.35)) if ok(x) and r.random() < .75]; [fern(x + r.uniform(-.2, .2), y - .05 + r.uniform(0, .04), r.uniform(.25, z1 * .8), r.uniform(.16, .30), r.uniform(0, 6), .5) for x in np.arange(x0 + .3, x1, .85) if ok(x)]; [fern(x + r.uniform(-.2, .2), y - .16, 0, r.uniform(.28, .45), r.uniform(0, 6)) for x in np.arange(x0, x1, .7) if ok(x)]; [boulder(x + r.uniform(-.2, .2), y - .10, .02, r.uniform(.07, .19), i + seed) for i, x in enumerate(np.arange(x0, x1, .48)) if ok(x)]
# ---------------------------------------------------------------- inside the enclosure
def fruit(x, y, z=0., k=1.):
    """Lunch left lying about: bananas, orange halves, melon."""
    ye, br = C_("banana", (.90, .66, .06), rough=.45, vary=.3, vscale=20), C_("bantip", (.12, .08, .04)); L = []
    for i in range(4): a = -.5 + i * .3; P = [Vector((math.cos(a) * .16 * math.sin(t) , math.sin(a) * .16 * math.sin(t) + i * .012, .035 + .10 * (1 - math.cos(t)) * .35)) for t in np.linspace(.2, 1.5, 9)]; L += [tube(ye, P, .019, n=7, taper=lambda t: .55 + .5 * math.sin(clamp(t * .9 + .08) * pi)), ball(br, .010, None, P[-1], n=6)]
    L += [ball(C_("orangep", (.92, .36, .03), rough=.5, bump=(120, .4)), .045, None, (-.16, .10, .044), n=18), ball(C_("orangep", (.92, .36, .03)), .043, None, (-.24, .03, .042), n=18), ball(C_("melon", (.10, .30, .08), rough=.4, vary=.7, vscale=9), 1, None, (.30, .16, .10), None, (.13, .10, .10), n=22)]; j = join(L); j.location = (x, y, z); j.scale = (k,) * 3; return j
def pool(x, y, rx=.9, ry=.55):
    g = NG("water", .04, spec=.9, coat=1); g.bump(g.noise(7, 3), .12, .01); w = g.done((.045, .13, .13), .04); mesh("wat", [(x + rx * math.cos(a) * (1 + .1 * math.sin(3 * a)), y + ry * math.sin(a), .022) for a in np.linspace(0, 6.28, 41)[:-1]], [tuple(range(40))], w, False); r = random.Random(3); [boulder(x + (rx + .06) * math.cos(a) * (1 + .1 * math.sin(3 * a)), y + (ry + .06) * math.sin(a), .03, r.uniform(.08, .16), i) for i, a in enumerate(np.linspace(0, 6.28, 19)[:-1])]
def logpile(x, y, rz=0.):
    bk = woodm((.27, .17, .10), 0, .85, .7); en = C_("logend", (.62, .44, .25), vary=.5, vscale=30); e = empty(None, (x, y, 0), (0, 0, rz)); L = []
    for i, (yy, z, r_) in enumerate(((-.19, .16, .16), (.17, .17, .17), (0, .44, .15))): L += [cyl(bk, r_, 1.3 - i * .1, e, (-.65 + i * .05, yy, z), (0, pi / 2, 0), n=18), cyl(en, r_ * .9, 1.32 - i * .1, e, (-.66 + i * .05, yy, z), (0, pi / 2, 0), n=18)]
    return join(L)
def yardlife(seed=0): fruit(-1.35, -.35, .005); fruit(1.65, .7, .005, 1.1); pool(-1.9, 2.0, .7, .45); logpile(2.1, 2.2, .5); m = C_("bball", (.80, .10, .07), rough=.35, coat=.6); ball(m, .17, None, (-1.05, 1.55, .17), n=26); tube(C_("bstripe", (.93, .88, .76)), [(-1.05 + .172 * math.cos(a), 1.55 + .172 * math.sin(a), .17) for a in np.linspace(0, 6.28, 33)[:-1]], .012, closed=True, n=6); [fern(x, y, 0, .35, x) for x, y in ((-2.6, 2.7), (2.7, 1.6), (-.6, 4.6), (1.3, 4.8))]; agave(-2.9, 1.4, .55); agave(2.8, 3.9, .7, 0, 2)
# ---------------------------------------------------------------- rooms
def nurserylife(BY):
    """Drawings, alphabet frieze, growth chart, cabinet, bottles, scale, mobile, chair, slippers."""
    wh = C_("paperw", (.86, .82, .72), rough=.85, bump=(90, .15)); C = [(.80, .12, .08), (.92, .62, .10), (.10, .34, .62), (.14, .46, .22)]; fr = woodm((.46, .28, .15), 0, .4, .4)
    [(lambda o: (setattr(o, "rotation_euler", (pi / 2, 0, 0)), setattr(o, "location", (-3.0 + i * .31, BY - .012, 2.86))))(tomesh(text(ch, C_("abc%d" % (i % 4), C[i % 4]), .19, font="caption.ttf", ext=.004))) for i, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVW")]; box(fr, 12, .03, .03, None, (2, BY - .015, 3.02), None, .004); box(fr, 12, .03, .03, None, (2, BY - .015, 2.70), None, .004)
    for i, (x, z, a) in enumerate(((-1.12, 1.28, .06), (-.98, 1.72, -.05), (1.42, 1.12, .04), (2.52, 1.32, -.06), (4.2, 1.45, .05))):  # crayon pictures
        e = empty(None, (x, BY - .012, z), (0, a, 0)); box(wh, .27, .004, .21, e, (0, 0, 0), None, 0); c = C_("cray%d" % (i % 4), C[i % 4]); tube(c, [(.05 * math.cos(q) - .03, -.005, .045 * math.sin(q) + .015) for q in np.linspace(0, 6.28, 17)[:-1]], .004, e, closed=True, n=4); tube(C_("cray%d" % ((i + 1) % 4), C[(i + 1) % 4]), [(-.10 + .02 * k, -.005, -.065 + .012 * (k % 2)) for k in range(11)], .004, e, n=4); [tube(c, [(-.03 + .018 * q, -.005, -.03), (-.03 + .03 * q, -.005, -.065)], .004, e, n=4) for q in (-1, 1)]; ball(C_("pin", (.75, .08, .06), rough=.3), .008, e, (0, -.008, .092), n=8)
    box(C_("chart", (.90, .80, .55), rough=.8), .17, .008, 1.1, None, (-1.62, BY - .045, 1.52), None, .002); [box(C_("mink", (.10, .07, .05)), .05 if i % 5 else .10, .003, .005, None, (-1.68 + (.0 if i % 5 else .025), BY - .051, 1.0 + i * .05), None, 0) for i in range(21)]
    # white medicine cabinet with bottles
    cb, st = paint((.76, .78, .74), .3, .3), metal((.6, .6, .6), .25); X = 4.35; join([box(cb, .80, .36, 1.35, None, (X, BY - .22, .72), None, .012), box(cb, .74, .02, .60, None, (X, BY - .41, .40), None, .006), box(st, .02, .03, .12, None, (X + .28, BY - .43, .50), None, .004), box(C_("mred", (.72, .05, .04)), .16, .008, .05, None, (X, BY - .424, .46), None, 0), box(C_("mred", (.72, .05, .04)), .05, .008, .16, None, (X, BY - .424, .46), None, 0)]); bo = glassm((.88, .93, .95), .15); mi = C_("milk", (.90, .87, .78), rough=.4)
    for i in range(5): x = 2.62 + i * .085; lathe(smoothprof([(.024, 0), (.028, .008), (.028, .085), (.018, .10), (.018, .112)], 3), mi, 16, loc=(x, 1.33, .765)); lathe([(.021, .112), (.021, .125), (.010, .135), (.007, .155), (.001, .160)], C_("teat", (.72, .42, .22), rough=.4), 14, loc=(x, 1.33, .765))
    # hanging mobile, rocking chair, slippers, bucket
    mo = anim(empty(None, (.05, .75, 2.18))); tube(C_("string2", (.80, .76, .66)), [(0, 0, 0), (0, 0, 1.2)], .0025, mo, n=4); [tube(fr, [(-.24, 0, 0), (.24, 0, 0)], .006, mo, rot=(0, 0, a), n=6) for a in (0, pi / 2)]; 
    for i in range(4): a = i * pi / 2; p = (.23 * math.cos(a), .23 * math.sin(a)); l_ = .20 + .05 * (i % 2); tube(C_("string2", (.80, .76, .66)), [(*p, 0), (*p, -l_)], .0018, mo, n=4); c = C_("cray%d" % i, C[i]); ball(c, 1, mo, (*p, -l_ - .04), None, (.045, .02, .032), n=14) if i % 2 else ball(C_("star2", (.95, .78, .25), rough=.4), 1, mo, (*p, -l_ - .04), None, (.042, .012, .042), n=20, fn=lambda q: q * (1 + .35 * math.cos(math.atan2(q.x, q.z) * 5)))
    sway(mo, .05, .5); ch = empty(None, (-2.1, .9, 0), (0, 0, .7)); L = [box(fr, .46, .44, .03, ch, (0, 0, .42), None, .01)] + [box(fr, .035, .035, .42, ch, (a * .19, b * .18, .21), None, .006) for a in (-1, 1) for b in (-1, 1)] + [box(fr, .025, .025, .60, ch, (a * .095, .20, .72), (-.12, 0, 0), .005) for a in (-2, -1, 0, 1, 2)] + [box(fr, .46, .03, .10, ch, (0, .235, 1.02), (-.12, 0, 0), .01)]; join(L); pk = cloth("plaidb", (.55, .12, .10), "wool", check=((.85, .76, .55), .07)); patch(pk, lambda u, v: ch.location * 0 + Vector(((u - .5) * .40, .20 - .02 * math.sin(u * 9), .95 - v * .42)), 14, 14, ch, .012)
    sl = cloth("slip", (.30, .45, .62), "wool"); [ball(sl, 1, None, (3.55 + q * .11, .35, .04), (0, 0, .3), (.055, .12, .045), n=18, fn=lambda p: Vector((p.x, p.y, max(p.z, -.8)))) for q in (0, 1)]; bk = metal((.55, .57, .58), .3, .2); lathe(smoothprof([(.10, 0), (.105, .01), (.145, .26), (.155, .27), (.145, .265), (.10, .02), (.001, .015)], 3), bk, 28, loc=(5.0, .9, 0)); r = random.Random(4); [tube(C_("crayon%d" % (i % 4), C[i % 4], rough=.4), [(0, 0, 0), (.07, 0, 0)], .0055, loc=(1.75 + r.uniform(-.25, .25), -.72 + r.uniform(-.14, .14), .006), rot=(0, 0, r.uniform(0, 6)), n=8) for i in range(8)]; o = box(wh, .30, .22, .002, None, (1.78, -.72, .002), (0, 0, .3), 0)
def banklife(BY, CT):
    """Coffered ceiling, chandelier, teller desks, posters, guard, radiator, pens on chains, stamps."""
    br = metal((.78, .52, .18), .2); wd = woodm((.22, .11, .055), 0, .35, .3); dk = C_("dkg", (.05, .12, .09), rough=.5); wh = plasterwall((.74, .69, .58), (.64, .58, .47)); box(wh, 14, 9, .1, None, (0, 3, 4.75), None, 0); [box(wh, 14, .22, .22, None, (0, y, 4.60), None, .03) for y in (1.2, 2.8, 4.4)]; [box(wh, .22, 9, .20, None, (x, 3, 4.60), None, .03) for x in (-4.2, -2.1, 0, 2.1, 4.2)]
    gl = mat("bulbw", (1, .90, .70), .3, emit=6.); j = [cyl(br, .02, .8, None, (0, 3.6, 3.85), n=10), ball(br, .10, None, (0, 3.6, 3.80), n=18)]; 
    for i in range(8): a = i * pi / 4; j += [tube(br, [(.05 * math.cos(a), 3.6 + .05 * math.sin(a), 3.80), (.30 * math.cos(a), 3.6 + .30 * math.sin(a), 3.66), (.46 * math.cos(a), 3.6 + .46 * math.sin(a), 3.80)], .012, n=7), ball(gl, .045, None, (.46 * math.cos(a), 3.6 + .46 * math.sin(a), 3.86), n=12)]
    join(j)
    for x, h_, s_, c in ((-1.42, 2.15, ("SAVE", "MORE"), (.10, .28, .46)), (1.42, 2.15, ("ASK FOR", "A LOAN"), (.55, .12, .08))): P = [box(wd, .78, .05, 1.02, None, (x, BY - .05, h_), None, .012), box(mat("post%s" % (c,), c, .6), .68, .02, .92, None, (x, BY - .075, h_), None, 0), ball(C_("coin", (.88, .66, .20), rough=.3), 1, None, (x, BY - .088, h_ + .16), None, (.17, .01, .17), n=26)]; q = [tomesh(text(t_, C_("banw", (.93, .88, .76)), .125, font="caption.ttf", ext=.003)) for t_ in s_]; [setattr(o, "rotation_euler", (pi / 2, 0, 0)) or setattr(o, "location", (x, BY - .09, h_ - .14 - i * .145)) for i, o in enumerate(q)]; join(P)
    for x in (-3.0, 3.0): join([box(wd, 1.3, .62, .05, None, (x, 5.3, .76), None, .01), box(wd, 1.2, .55, .70, None, (x, 5.3, .38), None, .01), box(dk, .42, .30, .02, None, (x, 5.25, .795), None, .003), box(C_("typew", (.12, .13, .14), rough=.4), .36, .30, .14, None, (x + .36, 5.25, .86), None, .03)])
    [join([box(br, .018, .018, .52, None, (x, .17, CT + .26), None, .003) for x in np.arange(a, b, .075)] + [box(br, b - a + .06, .035, .035, None, ((a + b) / 2, .17, CT + z), None, .006) for z in (.02, .53)]) for a, b in ((-2.3, -1.28), (1.42, 2.4))]
    pn = C_("pen", (.02, .02, .025), rough=.25); [(tube(pn, [(x, -.05, CT + .02), (x + .03, -.05, CT + .15)], .006, n=8), cyl(br, .03, .02, None, (x, -.05, CT), n=16), tube(br, [(x + .02, -.06, CT + .012), (x + .08, -.09, CT + .006), (x + .15, -.07, CT + .006), (x + .2, -.10, CT + .006)], .003, n=5)) for x in (-1.0, .98)]; r = random.Random(2); [box(C_("slipp", (.84, .84, .76), rough=.85), .14, .08, .0015, None, (.98 + r.uniform(-.1, .1), -.30 + r.uniform(-.05, .05), CT + .001 + i * .0016), (0, 0, r.uniform(-.5, .5)), 0) for i in range(7)]; join([cyl(wd, .016, .07, None, (-1.05, -.33, CT + .03), n=12), cyl(C_("rubst", (.10, .02, .02)), .026, .03, None, (-1.05, -.33, CT), n=16)])
def ibis(x, y, rz, k=1., t0=0., leg=1):
    """Flamingo asleep on one leg."""
    e = anim(empty(None, (x, y, 0), (0, 0, rz))); e.scale = (k,) * 3; pk, dk, lg = C_("flam", (.92, .32, .30), rough=.7, vary=.4, vscale=14, bump=(60, .7)), C_("flamt", (.05, .04, .045)), C_("flaml", (.80, .30, .28)); L = [ball(pk, 1, e, (0, 0, .88), (.15, 0, 0), (.13, .25, .15), n=24), ball(pk, 1, e, (0, .22, .90), (-.3, 0, 0), (.07, .15, .06), n=14), tube(pk, [(0, -.18, .94), (0, -.34, 1.02), (0, -.36, 1.20), (0, -.24, 1.32), (0, -.12, 1.27), (0, -.06, 1.12)], .038, e, n=10, taper=lambda t: 1.2 - .45 * t), ball(pk, 1, e, (0, -.05, 1.09), (.5, 0, 0), (.045, .06, .05), n=14), tube(dk, [(0, -.04, 1.06), (0, -.03, 1.01), (0, .02, .98)], .016, e, n=8, taper=lambda t: 1 - .5 * t), tube(lg, [(.03, .02, .78), (.02, .04, .42), (.02, .01, .015)], .0105, e, n=7), ball(lg, .018, e, (.02, .04, .42), n=8), tube(lg, [(-.03, .02, .78), (-.03, -.10, .60), (-.02, .04, .56)], .0105, e, n=7)] + [tube(lg, [(.02, .01, .012), (.02 + a * .04, -.075, .006)], .007, e, n=5) for a in (-1, 0, 1)]
    for i in range(16): a = i / 16 * 2 - 1; L.append(ball(pk, 1, e, (a * .125, .05 + .16 * abs(a) * .3 + .02 * (i % 3), .90 - .02 * (i % 2)), (0, a * .7, 0), (.02, .13, .06), n=8))
    join(L); return e

def nightsky(moon=(-14, 60, 26), r=2.6, strength=1.):
    """Deep blue night with stars, a big moon, moonlight from behind."""
    w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputWorld"); b = N("ShaderNodeBackground"); b.inputs[1].default_value = strength; L(b.outputs[0], o.inputs[0]); c = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); L(c.outputs["Generated"], s.inputs[0]); q = N("ShaderNodeValToRGB"); e = q.color_ramp.elements; e[0].position = 0; e[0].color = (.050, .075, .15, 1); e[1].position = .7; e[1].color = (.006, .014, .055, 1); x = e.new(.2); x.color = (.022, .045, .13, 1); L(s.outputs[2], q.inputs[0])
    v = N("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 85; L(c.outputs["Generated"], v.inputs["Vector"]); m = N("ShaderNodeMapRange"); m.inputs[1].default_value = .10; m.inputs[2].default_value = .03; m.inputs[4].default_value = 1.; L(v.outputs["Distance"], m.inputs[0]); rn = N("ShaderNodeSeparateColor"); L(v.outputs["Color"], rn.inputs[0]); p = N("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 5; L(rn.outputs[0], p.inputs[0]); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(m.outputs[0], mu.inputs[0]); L(p.outputs[0], mu.inputs[1]); a = N("ShaderNodeMix"); a.data_type = "RGBA"; a.blend_type = "ADD"; a.inputs[0].default_value = 1; L(q.outputs[0], a.inputs[6]); L(mu.outputs[0], a.inputs[7]); L(a.outputs[2], b.inputs[0]); w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 256
    mm = NG("bigmoon", .9); k = mm.r(mm.noise(1.1, 5), .42, .62); cc = mm.mix(k, (1., .95, .80), (.72, .70, .64)); ghost(ball(mm.done((0, 0, 0), None, cc, 1.05), r, None, moon, n=40)); return light("SUN", (0, 0, 30), 1.5, (.50, .66, 1.), .03, target=tuple(Vector((0, 0, 30)) - Vector((-.55, .55, .85))))
def nightpark(order=0, y=9, tw=(6, 48)):
    """The same park after closing time: lit windows, lamps, dark palms."""
    r = random.Random(order); mesh("gnd", [(-90, -30, -.012), (90, -30, -.012), (90, 160, -.012), (-90, 160, -.012)], [(0, 1, 2, 3)], soil(), False); hills(70, 9, 160, order + 5, (.05, .08, .06)); tower(tw[0], tw[1], 1.); gl = glow((1, .52, .17), 1.15)
    for i in range(4): X = -20 + i * 13 + order; villa(X, 34 + i % 2 * 4, 10, 4.4, i + order); [box(gl, .9, .06, 1.3, None, (X - 3.7 + j * 2.5, 34 + i % 2 * 4 - 2.54, .95), None, 0) for j in range(4) if (i + j) % 3]
    [box(gl, 1.5, .08, 2.8, None, (tw[0], tw[1] - 2.18, 18.6), None, 0)]; [palm(-9 + i * 3.6 + r.uniform(-1, 1), y + 4 + r.uniform(0, 8), r.uniform(5, 8), i + order, 1.1, 15) for i in range(6)]; [tree(-8 + i * 5.5, y + 5, 5, 1.7, (i + order) % 3, 0, i) for i in range(4)]; [bush(-7 + i * 1.5, y + r.uniform(-.3, .8), r.uniform(.6, 1.), r.uniform(.6, .9), i % 3, 0, i) for i in range(10)]
def fireflies(n=14, lo=(-1.6, -.6, .2), hi=(1.6, 3, 1.7), seed=0):
    m = Motes(n, lo, hi, .0045, (.80, 1., .22), 5., seed); return m
