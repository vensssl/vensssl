"""Places: the zoo in the sun, the nursery at night, the bank.  Everything that lives (leaves, crowns, flags) is listed in SWAY."""
from folk import *
SWAY = []   # (object, base rotation, amplitude, speed, phase)
def sway(o, amp=.05, sp=1.1, ph=None): SWAY.append((anim(o), tuple(o.rotation_euler), amp, sp, ph if ph is not None else len(SWAY) * 1.7)); return o
LIFE = []   # far-away life: called every frame with the time
def wind(t):
    for q in LIFE: q(t)
    for o, b, a, sp, ph in SWAY: g = .6 + .4 * math.sin(t * .7 + ph * .3); o.rotation_euler = (b[0] + a * g * math.sin(t * sp * 2 + ph), b[1] + a * .8 * g * math.sin(t * sp * 1.6 + ph * 1.3 + 1), b[2] + a * .3 * math.sin(t * sp + ph))
# ---------------------------------------------------------------- surfaces
@cached
def rock(key, col=(.46, .315, .20), moss=.55):
    """Weathered sandstone: strata, deep cracks, lichen, moss on everything that faces up."""
    g = NG(key, .88); big = g.noise(.9, 6); c = g.mix(g.r(big, .32, .68), col, tuple(x * .52 for x in col)); st = g.noise(1, 5, (.7, .7, 7), .6); c = g.mix(g.r(st, .45, .62, 0, .55), c, (col[0] * 1.35, col[1] * 1.3, col[2] * 1.2)); vb = g.n("TexVoronoi", {"Vector": g.map((1, .3, 1.5)), "Scale": 1.9}); c = g.mix(.34, c, g.mix(g.n("SeparateColor", {0: vb.outputs["Color"]}).outputs[0], (.30, .20, .14), (.62, .47, .32))); c = g.mul(g.r(g.noise(1, 4, (9, 9, .7)), .52, .72, 0, .55), c, .55); v = g.n("TexVoronoi", {"Vector": g.n("VectorMath", {0: g.map((1, 1, .75)), 1: g.n("VectorMath", {0: g.n("TexNoise", {"Vector": g.co, "Scale": 1.8, "Detail": 4}).outputs[1], 1: (.7, .7, .7)}, operation="MULTIPLY").outputs[0]}, operation="ADD").outputs[0], "Scale": 1.5}, feature="DISTANCE_TO_EDGE").outputs[0]; cr = g.r(v, .035, .0); v2 = g.n("TexVoronoi", {"Vector": g.n("VectorMath", {0: g.co, 1: g.n("TexNoise", {"Vector": g.co, "Scale": 2.2}).outputs[1]}, operation="ADD").outputs[0], "Scale": 3.4}, feature="DISTANCE_TO_EDGE").outputs[0]; cr2 = g.r(v2, .022, 0)
    c = g.mul(g.ma("MULTIPLY", cr, .92), c, .13); c = g.mul(g.ma("MULTIPLY", cr2, .14), c, .5); c = g.mix(g.r(g.noise(17, 5), .64, .70, 0, .5), c, (.56, .52, .36)); nz_ = g.n("SeparateXYZ", {0: g.n("NewGeometry").outputs["Normal"]}).outputs[2]; m = g.ma("MULTIPLY", g.r(g.ma("ADD", nz_, g.ma("MULTIPLY", g.ma("SUBTRACT", g.noise(3.2, 6), .5), 1.7)), .42, .78), moss * 1.6); m = g.ma("MINIMUM", 1., g.ma("ADD", m, g.ma("MULTIPLY", g.ma("MULTIPLY", cr, moss), g.r(g.noise(1.3, 3), .45, .6)))); mc = g.mix(g.r(g.noise(40, 4), .3, .7), (.13, .21, .045), (.055, .105, .022)); c = g.mix(m, c, mc)
    h = g.ma("ADD", g.ma("SUBTRACT", g.ma("ADD", g.ma("MULTIPLY", g.noise(9, 8), 1.2), g.ma("MULTIPLY", st, .8)), g.ma("ADD", g.ma("MULTIPLY", cr, 1.4), g.ma("MULTIPLY", cr2, .12))), g.ma("MULTIPLY", g.ma("MULTIPLY", m, g.noise(120, 2)), 1.6)); g.bump(h, .8, .035); return g.done(c)
@cached
def pathm(key, col=(.50, .385, .265)):
    """Sun-baked zoo path: exposed gravel, worn track, damp patches, hairline cracks."""
    g = NG(key, .85); c = g.mix(g.r(g.noise(.8, 6), .35, .68), col, tuple(x * .66 for x in col)); v = g.n("TexVoronoi", {"Vector": g.co, "Scale": 46}); c = g.mix(g.r(v.outputs["Distance"], .42, .16, 0, .55), c, g.mix(g.n("SeparateColor", {0: v.outputs["Color"]}).outputs[0], (.62, .53, .42), (.26, .20, .15))); e = g.n("TexVoronoi", {"Vector": g.n("VectorMath", {0: g.co, 1: g.n("TexNoise", {"Vector": g.co, "Scale": 1.4, "Detail": 4}).outputs[1]}, operation="ADD").outputs[0], "Scale": .7}, feature="DISTANCE_TO_EDGE").outputs[0]; cr = g.r(e, .008, 0); c = g.mul(g.ma("MULTIPLY", cr, .8), c, .3); c = g.mul(g.r(g.noise(2.7, 5), .56, .74, 0, .5), c, .55); g.bump(g.ma("SUBTRACT", g.ma("ADD", g.ma("MULTIPLY", g.r(v.outputs["Distance"], .5, 0), .8), g.noise(120, 3)), g.ma("MULTIPLY", cr, 2.)), .5, .010); return g.done(c)
@cached
def soil(key, col=(.17, .20, .06)):
    g = NG(key, .95); c = g.mix(g.r(g.noise(2.2, 6), .36, .62), col, (.22, .145, .080)); c = g.mul(g.r(g.noise(50, 4), .4, .7, 0, .8), c, .5); g.bump(g.noise(38, 6), .9, .03); return g.done(c)
@cached
def leafm(key, col=(.075, .20, .035), shine=.38, vein=0.):
    """Sunlit leaf: light glows through it."""
    g = NG(key, shine, spec=.45); r_ = g.n("ObjectInfo").outputs["Random"]; isl = g.n("NewGeometry").outputs["Random Per Island"]; c = g.mix(g.r(isl, 0, 1), tuple(x * .62 for x in col), (min(1, col[0] * 1.9), col[1] * 1.45, col[2] * 1.1)); c = g.mix(g.r(g.noise(5, 3), .66, .75, 0, .5), c, (.42, .30, .08))
    if vein: c = g.mix(g.r(g.ma("ABSOLUTE", g.x(0)), .010 * vein, 0, 0, .7), c, (.42, .52, .20)); g.bump(g.ma("SINE", g.ma("ADD", g.ma("MULTIPLY", g.x(1), 95 / vein), g.ma("MULTIPLY", g.ma("ABSOLUTE", g.x(0)), -70 / vein))), .35, .006)
    m = g.done(c); nt = m.node_tree; N = nt.nodes.new; t = N("ShaderNodeBsdfTranslucent"); x = N("ShaderNodeMixShader"); x.inputs[0].default_value = .35; g.put(c, t.inputs[0]); o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); nt.links.new(g.b.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m
def once(key, fn):
    if key not in MESH: o = fn(); o.location = (0, 0, -900); o.hide_render = True; MESH[key] = o
    return MESH[key]
def dup(key, fn, loc=(0, 0, 0), rot=(0, 0, 0), scale=1., parent=None): return inst(once(key, fn), parent, loc, rot, scale)
# ---------------------------------------------------------------- plants
def blade(m, L, w, bend=.4, n=9, parent=None, notch=0, fold=.25):
    """A single big leaf growing along +Y, folded along its rib."""
    def f(u, v): x = (u - .5) * 2; k = math.sin(clamp(v * .94 + .05) * pi) ** .75 * w * (1 - notch * .5 * (math.sin(v * 40) > .2) * abs(x)); return Vector((x * k, L * v * (1 - .12 * bend * v), abs(x) * k * fold - bend * L * v * v * .55 + L * .20 * v))
    return patch(m, f, 9, n * 2, parent)
def frond(seed=0):
    r = random.Random(seed); m = leafm((.11, .22, .035), .42); L = 2.3; P = [Vector((0, L * t * .92, .62 * t - 1.35 * t ** 2.3)) for t in np.linspace(0, 1, 26)]; A = [tube(leafm((.22, .25, .06), .5), P, .020, n=6, taper=lambda t: 1 - .8 * t)]; V, F = [], []
    for i in range(1, 78):
        t = .10 + .89 * i / 78; k = t * 25; j = min(int(k), 24); p = P[j].lerp(P[j + 1], k - j); d = (P[j + 1] - P[j]).normalized(); l = .52 * math.sin(clamp(t * .88 + .12) * pi) ** .6 * r.uniform(.85, 1.1)
        for sd in (-1, 1):
            o = (Vector((sd * .82, 0, .05)) + d * .62).normalized(); q = p + o * l * .55 + Vector((0, 0, -.05 * l)); e = p + o * l + Vector((0, 0, -.42 * l * r.uniform(.7, 1.3))); w = d * .019; b = len(V); V += [p - w * .6, p + w * .6, q + w + Vector((0, 0, .008)), q - w, e]; F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 4)]
    A.append(mesh("leaflets", V, F, m)); return join(A)
def palm(x, y, h=6., seed=0, k=1., n=17, z=0., lean=.5):
    r = random.Random(seed); a = r.uniform(0, 6.28); tip = Vector((math.cos(a) * lean, math.sin(a) * lean, h)); P = [Vector((tip.x * t * t, tip.y * t * t, h * t)) for t in np.linspace(0, 1, 40)]
    g = "palmbark"
    if g not in MATS: q = NG(g, .9); w = q.ma("SINE", q.ma("MULTIPLY", q.x(2), 38)); c = q.mix(q.r(w, -.2, .9), (.34, .25, .165), (.13, .092, .06)); c = q.mul(q.r(q.noise(1, 4, (30, 30, 3)), .4, .7, 0, .7), c, .5); q.bump(q.ma("ADD", w, q.noise(1, 4, (40, 40, 4))), .8, .03); q.done(c)
    tr = tube(MATS[g], P, .135 * k, None, (x, y, z), n=18, taper=lambda t: 1.35 - .55 * t + .5 * math.exp(-t * 14)); cr = empty(None, (x + tip.x, y + tip.y, z + h)); sway(cr, .022, .55)
    for i in range(n): b = i * 2.39996; up = lerp(.75, -.75, (i / n) ** .9); f = dup("frond%d" % (i % 3), lambda i=i: frond(i % 3), (0, 0, 0), (0, 0, 0), k * r.uniform(.85, 1.1), cr); f.rotation_mode = "XYZ"; f.rotation_euler = (up, r.uniform(-.2, .2), b)
    for i in range(9): b = i * .7; ball(mat("coco", (.17, .10, .045), .7, bump=(60, .5)), .085 * k, cr, (math.cos(b) * .17 * k, math.sin(b) * .17 * k, -.16 * k), n=12)
    return cr
def leafball(key, n=2400, size=.055, col=(.065, .175, .035), flower=None):
    """Dense bush: thousands of real leaves on a lumpy crown."""
    def mk():
        rs = np.random.RandomState(abs(hash(key)) % 999 if 0 else sum(map(ord, key))); V, F, Q = [], [], []; m = leafm(col, .4)
        for i in range(n):
            u = Vector(rs.normal(0, 1, 3)).normalized(); u.z = abs(u.z) * 1.05 - .12; r = (1 + .20 * noise.noise(u * 2.6)) * rs.uniform(.72, 1.02) ** .5; p = u * r; d = (u + Vector(rs.normal(0, .65, 3))).normalized(); s_ = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < .97 else Vector((1, 0, 0)); nn = s_.cross(d); l = size * rs.uniform(.7, 1.4); b = len(V); V += [p, p + d * l * .5 + s_ * l * .30 + nn * l * .06, p + d * l - nn * l * .15, p + d * l * .5 - s_ * l * .30 + nn * l * .06]; F += [(b, b + 1, b + 2, b + 3)]
        L = [mesh("lv", V, F, m), ball(mat("bushcore", (.018, .040, .012), .95), .80, n=18, fn=lambda p: p * (1 + .20 * noise.noise(p.normalized() * 2.6)))]
        if flower:
            fm = mat("fl%s" % (flower,), flower, .55, sheen=.3)
            for i in range(90):
                u = Vector(rs.normal(0, 1, 3)).normalized(); u.z = abs(u.z); p = u * (1.0 + .20 * noise.noise(u * 2.6)); a = u.orthogonal().normalized(); b_ = u.cross(a)
                for j in range(5): q = j * 1.2566; c = p + (a * math.cos(q) + b_ * math.sin(q)) * .028; L.append(ball(fm, 1, None, c, None, (.024, .024, .012), n=7))
        return join(L)
    return mk
def bush(x, y, k=.6, kz=.55, kind=0, z=0., rz=0.):
    c = [("bushA", 2600, .10, (.070, .185, .030), None), ("bushB", 2400, .13, (.055, .15, .045), (.80, .07, .22)), ("bushC", 3000, .08, (.12, .22, .035), (.95, .50, .06))][kind]; return sway(dup(c[0], leafball(*c), (x, y, z), (0, 0, rz), (k, k, kz)), .018, .9)
def bigplant(x, y, z=0., k=1., seed=0, n=9, sw=.05, col=(.055, .185, .035)):
    """Broad glossy leaves in a rosette (bird-of-paradise / philodendron)."""
    r = random.Random(seed); g = empty(None, (x, y, z))
    for i in range(n):
        s_ = i % 3; f = dup("blade%d%s" % (s_, col), lambda s_=s_: blade(leafm(col, .28, 1.), 1., (.17, .13, .21)[s_], (.55, .35, .8)[s_]), (0, 0, 0), None, k * r.uniform(.75, 1.15), g); f.rotation_euler = (r.uniform(.35, 1.15), r.uniform(-.2, .2), i * 2.4 + r.uniform(-.3, .3)); sway(f, sw, .8)
    return g
def grass(x0, x1, y0, y1, n, h=.10, seed=0, z=0., avoid=None, col=(.10, .22, .035)):
    rs = np.random.RandomState(seed); P = np.zeros((n, 5, 3)); X = rs.uniform((x0, y0), (x1, y1), (n, 2)); a = rs.uniform(0, 6.28, n); l = h * rs.uniform(.45, 1.3, n); b = l * rs.uniform(.15, .8, n)
    for j in range(5): k = j / 4; P[:, j, 0] = X[:, 0] + np.cos(a) * b * k * k; P[:, j, 1] = X[:, 1] + np.sin(a) * b * k * k; P[:, j, 2] = z + l * k * (1 - .25 * k)
    if avoid: P = P[[not avoid(x, y) for x, y in X]]
    return strands(P, .0045 * (h / .10) ** .5, furm(col, 1.6))
def litter(x0, x1, y0, y1, n=60, seed=0, z=0., lane=None):
    """Pebbles and dry leaves lying about."""
    r = random.Random(seed); pm = mat("pebble", (.46, .38, .29), .85, vary=.7, vscale=30, bump=(60, .5)); lf = leafm((.34, .22, .06), .6); L = []
    for i in range(n):
        q = r.uniform(.006, .020); X, Y = r.uniform(x0, x1), r.uniform(y0, y1)
        if lane and lane[0] < X < lane[1] and lane[2] < Y < lane[3]: continue  # people walk here
        L.append(ball(pm, 1, None, (X, Y, z + q * .35), (0, 0, r.uniform(0, 3)), (q, q * r.uniform(.6, 1), q * .6), n=9))
    for i in range(n // 3): o = blade(lf, r.uniform(.05, .10), .017, .3, 4); o.location = (r.uniform(x0, x1), r.uniform(y0, y1), z + .010); o.rotation_euler = (r.uniform(-.1, .1), r.uniform(-.25, .25), r.uniform(0, 6.3)); L.append(o)
    return join(L)
# ---------------------------------------------------------------- built things
def rockwall(x0, x1, z1, y=0., depth=.5, seed=0, bulge=.34, z0=-.1, nx=None):
    """Rough rock face looking to -Y; its surface stays behind plane y (max bulge) so hands and feet in front never touch it."""
    nx = nx or int((x1 - x0) * 20); nz_ = int((z1 - z0) * 20); v = []
    for j in range(nz_ + 1):
        for i in range(nx + 1):
            x = lerp(x0, x1, i / nx); z = lerp(z0, z1, j / nz_); p = Vector((x * .8 + seed, z * 1.1, seed)); n = noise.noise(p) * .55 + noise.noise(p * 2.3) * .28 + abs(noise.noise(p * 5.1)) * .16; led = .10 * (((z * 1.7 + .5 * noise.noise(Vector((x * .5, seed, 0)))) % 1) - .5); vd = noise.voronoi(Vector((x * 1.9, seed, z * 2.85)))[0]; bl = clamp((vd[1] - vd[0]) * 2.6); v.append((x, y + bulge * clamp(.72 + n + led - .55 * bl ** .6, 0, 1.2), z))
    v += [(lerp(x0, x1, i / nx), y + depth, z1) for i in range(nx + 1)]; f = grid_faces(nx + 1, nz_ + 2, False); return mesh("rockw", v, f, rock())
def boulder(x, y, z, k, seed=0, sq=.75, m=None): o = ball(m or rock(), 1, None, (x, y, z), (0, 0, seed * 1.3), (k, k * .9, k * sq), n=44, fn=lambda p: p * (1 + .30 * noise.noise(p * 1.3 + Vector((seed, 0, 0))) + .10 * noise.noise(p * 4 + Vector((seed, 3, 0))))); return o
def coping(x0, x1, z, y0, y1, h=.16):
    """Cast stone ledge along the top of a wall: exact, rounded edge that hands can hold."""
    m = concrete((.47, .42, .335), 0); L = []; x = x0; i = 0
    while x < x1 - .01: w = min(1.15, x1 - x); L.append(box(m, w - .012, y1 - y0, h, None, (x + w / 2, (y0 + y1) / 2, z - h / 2), None, .022, 4)); x += w
    return join(L)
def rope(pts, r=.024, sag=.0, key="rope"):
    if key not in MATS: g = NG(key, .95); tw = g.ma("SINE", g.ma("ADD", g.ma("MULTIPLY", g.ma("ADD", g.ma("ADD", g.x(0), g.x(1)), g.x(2)), 210), g.ma("MULTIPLY", g.ma("ARCTAN2", g.x(0), g.x(1)), 3))); c = g.mix(g.r(tw, -1, 1), (.26, .17, .085), (.56, .41, .235)); g.bump(g.ma("ADD", tw, g.noise(160, 2)), .8, .008); g.done(c)
    P = []
    for a, b in zip(pts, pts[1:]): P += [Vector(a).lerp(Vector(b), t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, 24)[:-1]]
    return tube(MATS[key], P + [Vector(pts[-1])], r, n=10)
def post(x, y, h, r=.09, z=0.): return lathe([(r * 1.05, 0), (r, .1), (r * .96, h * .5), (r * 1.0, h - .03), (r * .8, h)], woodm((.30, .175, .085), 2, .75, .6), 20, loc=(x, y, z), fn=lambda p, a: p * 1 + Vector((.006 * math.sin(a * 5 + p.z * 3), .006 * math.cos(a * 4), 0)))
def ropes(x, y, w=3., h=3.2, seed=0):
    """Climbing frame for the apes: poles, slack ropes, a tyre and a platform."""
    A = [post(x - w / 2, y, h), post(x + w / 2, y + .3, h * .95), post(x, y + 1.3, h * 1.12)]; a, b, c = Vector((x - w / 2, y, h - .12)), Vector((x + w / 2, y + .3, h * .95 - .12)), Vector((x, y + 1.3, h * 1.12 - .12)); rope([a, b], .028, .38); rope([b, c], .026, .25); rope([a, c], .026, .3); rope([a - Vector((0, 0, .9)), b - Vector((0, 0, 1.1))], .028, .28)
    mid = a.lerp(b, .42) - Vector((0, 0, .37)); s_ = empty(None, tuple(mid)); q = tube(MATS["rope"], [(0, 0, 0), (0, 0, -.55)], .018, s_, n=8); lathe(smoothprof([(.17, -.07), (.27, -.085), (.32, -.04), (.32, .04), (.27, .085), (.17, .07)], 4), mat("rubber", (.022, .021, .021), .75, bump=(60, .6)), 40, parent=s_, loc=(0, 0, -.86), rot=(pi / 2, 0, .3), cap=False); sway(s_, .10, .5); wd = woodm((.36, .22, .11), 0, .7)
    for i in range(6): box(wd, .95, .14, .05, None, (x + .1, y + 1.0 + i * .15, h * .55), None, .008)
def sign(lines, x, y, z, w=.9, h=.5, rz=0., posts=True, col=(.93, .87, .68), size=.13, arrow=0):
    wd = woodm((.33, .18, .080), 0, .65); L = [box(wd, w + .02 * (i % 2), .045, h / 3 - .008, None, (.01 * (i % 2), 0, (i - 1) * h / 3), (0, .008 * (i - 1), 0), .010) for i in range(3)] + [box(wd, .06, .03, h * .96, None, (sd * w * .36, .036, 0), None, .006) for sd in (-1, 1)]; st = mat("steel", (.5, .5, .5), .3, 1); L += [ball(st, .012, None, (sd * w * .40, -.024, zz), n=8) for sd in (-1, 1) for zz in (-h * .33, 0, h * .33)]
    m = mat("signpaint%s" % (col,), col, .7, vary=.3, vscale=30)
    for i, ln in enumerate(lines): o = tomesh(text(ln, m, size, font="caption.ttf", ext=.004)); o.rotation_euler = (pi / 2, 0, 0); o.location = (0, -.028, (len(lines) - 1) * size * .55 - i * size * 1.1); L.append(o)
    e = empty(None, (x, y, z), (0, 0, rz)); j = join(L); j.parent = e
    if posts: [setattr(p, "parent", e) or setattr(p, "location", (sd * w * .36, .085, -z)) for sd in (-1, 1) for p in [post(0, 0, z + h * .5, .045)]]
    return e
def railing(x0, x1, y, h=.95, col=(.10, .22, .12), mesh_=False, step=1.2, z=0.):
    m = metal(col, .45, .25); L = [tube(m, [(x0, y, z + h), (x1, y, z + h)], .026, n=12), tube(m, [(x0, y, z + h * .55), (x1, y, z + h * .55)], .016, n=8), tube(m, [(x0, y, z + .12), (x1, y, z + .12)], .016, n=8)]; n = int((x1 - x0) / step)
    for i in range(n + 1): x = lerp(x0, x1, i / n); L += [cyl(m, .030, h, None, (x, y, z)), ball(m, .040, None, (x, y, z + h + .012), n=12), cyl(m, .055, .02, None, (x, y, z))]
    for i in range(int((x1 - x0) / .13)): x = x0 + .065 + i * .13; L.append(tube(m, [(x, y, z + .12), (x, y, z + h * .55)], .007, n=6))
    return join(L)
def giraffe(x, y, rz=0., k=1.):
    """Tall, blotched, faintly surprised.  parts: root, neck (empty at the shoulders), head, ears."""
    key = "gir"
    if key not in MATS:
        g = NG(key, .75, sheen=.25); v = g.n("TexVoronoi", {"Vector": g.n("VectorMath", {0: g.co, 1: g.n("VectorMath", {0: g.n("TexNoise", {"Vector": g.co, "Scale": 4.}).outputs[1], 1: (.16, .16, .16)}, operation="MULTIPLY").outputs[0]}, operation="ADD").outputs[0], "Scale": 4.6}, feature="DISTANCE_TO_EDGE").outputs[0]; c = g.mix(g.r(v, .045, .075), (.72, .56, .33), g.mix(g.r(g.noise(14, 4), .3, .7), (.36, .155, .045), (.23, .092, .028))); g.bump(g.noise(1, 3, (150, 150, 30)), .3, .006); g.done(c)
    m = MATS[key]; pale = mat("girp", (.70, .56, .36), .75, vary=.3, vscale=8, bump=(90, .3)); dk = mat("hoof", (.06, .045, .035), .5); R = anim(empty(None, (x, y, 0), (0, 0, rz))); R.scale = (k,) * 3; R["who"] = "giraffe"
    A = [ball(m, 1, R, (0, .15, 2.05), (.16, 0, 0), (.36, .78, .46), n=40, fn=lambda p: p * (1 + .12 * max(0, -p.y) * max(0, p.z))), ball(m, 1, R, (0, -.35, 2.22), None, (.30, .36, .42), n=28)]
    for sx in (-1, 1):
        for yy in (-.40, .68): A += [tube(m, [(sx * .17, yy, 1.95), (sx * .18, yy + .02, 1.15), (sx * .18, yy - .02, .62), (sx * .18, yy, .16)], .125, R, n=14, taper=lambda t: 1.05 - .62 * t + .12 * math.exp(-((t - .6) / .08) ** 2)), lathe([(.075, 0), (.080, .02), (.060, .15), (.05, .17)], dk, 16, parent=R, loc=(sx * .18, yy, 0))]
    A.append(tube(m, [(0, .88, 2.2), (0, 1.02, 1.9), (0, 1.02, 1.45)], .028, R, n=8)); A.append(ball(dk, 1, R, (0, 1.02, 1.32), None, (.05, .05, .17), n=12)); join(A); N_ = anim(empty(R, (0, -.52, 2.35))); nk = tube(m, [(0, .10, -.25), (0, -.10, .25), (0, -.36, .85), (0, -.58, 1.45), (0, -.72, 1.82)], .25, N_, n=22, taper=lambda t: 1.15 - .62 * t); mn = furm((.24, .10, .03)); rs = np.random.RandomState(1); n = 2200; t = rs.uniform(0, 1, n); P = np.stack([rs.normal(0, .012, n), .10 - .82 * t ** 1.05 + .245 * (1.15 - .62 * t), -.25 + 2.07 * t + .06], 1); fur(P, np.tile((0, .8, .55), (n, 1)), .10, mn, N_, 1, .003)
    H = anim(empty(N_, (0, -.74, 1.90))); B = [ball(m, 1, H, (0, -.02, .02), None, (.135, .17, .15), n=26), ball(pale, 1, H, (0, -.27, -.09), (.35, 0, 0), (.095, .23, .098), n=26), ball(pale, 1, H, (0, -.43, -.15), None, (.090, .085, .075), n=20), tube(mat("girlip", (.20, .12, .08), .6), [(x_, -.505 + abs(x_) * .5, -.180 - .02 * math.cos(x_ * 18)) for x_ in np.linspace(-.065, .065, 11)], .006, H, n=6)]
    for sx in (-1, 1): B += [tube(m, [(sx * .055, .02, .13), (sx * .068, .035, .27)], .024, H, n=10), ball(dk, .034, H, (sx * .070, .037, .28), n=12), ball(mat("nostril", (.05, .03, .025), .7), 1, H, (sx * .040, -.500, -.115), (0, 0, sx * .5), (.012, .010, .016), n=10)]
    join(B); e = {}
    for k_, sx in (("L", 1), ("R", -1)):
        q = anim(empty(H, (sx * .135, .03, .085))); ear = blade(pale, .22, .055, .25, 6, q); ear.rotation_euler = (.15, 0, -sx * 1.25); e[k_] = q; E = anim(ball(eye_mat2((.10, .05, .02)), .042, H, (sx * .112, -.075, .055), (0, 0, sx * .85), n=24)); lm = mat("lash", (.02, .012, .01), .6); lid = anim(mesh("glid", *(lambda v, f: (v, [q_ for q_ in f if all(v[i].z > -.002 for i in q_)]))(*sph(.0465, 24, 16)), pale, True, H, (sx * .112, -.075, .055))); lid.rotation_euler = (0, 0, sx * .85); [tube(lm, [(.047 * math.sin(a), -.047 * math.cos(a), 0), (.066 * math.sin(a), -.066 * math.cos(a), .006), (.078 * math.sin(a), -.078 * math.cos(a), .022)], .0028, lid, n=5) for a in np.linspace(-1, 1, 8)]; e["eye" + k_] = E; e["lid" + k_] = lid
    return dict(root=R, neck=N_, head=H, **e)
def snackcart(x, y, rz=0.):
    """Popcorn and ice cream on wheels under a striped awning."""
    e = empty(None, (x, y, 0), (0, 0, rz)); rd, cr = paint((.62, .045, .035), .3, .4), paint((.86, .80, .66), .3, .4); st = metal((.62, .61, .58), .25); L = [box(rd, 1.5, .75, .62, None, (0, 0, .72), None, .03, 3), box(cr, 1.56, .81, .05, None, (0, 0, 1.05), None, .015), box(cr, 1.35, .02, .34, None, (0, -.385, .72), None, .01), box(st, 1.5, .77, .03, None, (0, 0, .42), None, .006)]
    for sx in (-1, 1):
        for sy in (-1, 1): L += [cyl(st, .020, 1.15, None, (sx * .70, sy * .33, 1.06))]
        q = [tube(mat("rubber", (.022, .021, .021), .75, bump=(60, .6)), [(sx * .5, -.42, .30 + .28 * math.sin(a)) if 0 else (sx * .48 + .28 * math.cos(a), -.42, .30 + .28 * math.sin(a)) for a in np.linspace(0, 6.28, 33)[:-1]], .022, closed=True, n=8)] + [tube(st, [(sx * .48, -.42, .30), (sx * .48 + .27 * math.cos(a), -.42, .30 + .27 * math.sin(a))], .007, n=5) for a in np.linspace(0, 6.28, 13)[:-1]] + [ball(cr, .05, None, (sx * .48, -.43, .30), n=14)]; L += q
    a, b = cloth("awr", (.70, .05, .04), "cotton"), cloth("aww", (.90, .86, .76), "cotton"); n = 11; w = 1.9 / n
    for i in range(n):
        c = (a, b)[i % 2]; xx = -.95 + w * (i + .5); L += [patch(c, lambda u, v: Vector((xx + (u - .5) * w, lerp(-.62, .0, v), 2.18 + .24 * math.sin(v * pi / 2))), 4, 8, None, .008), patch(c, lambda u, v: Vector((xx + (u - .5) * w, lerp(0, .55, v), 2.42 - .24 * (1 - math.cos(v * pi / 2)))), 4, 8, None, .008), patch(c, lambda u, v: Vector((xx + (u - .5) * w, -.62 - .01 * v, 2.18 - v * (.10 + .05 * math.sin(u * pi)))), 7, 4, None, .006)]
    gl = glassm((.9, .95, .97), .06); pc = mat("popcorn", (.92, .80, .48), .8, vary=.6, vscale=40, col2=(.95, .90, .75), bump=(40, 1.)); r = random.Random(2); L += [ball(pc, r.uniform(.022, .034), None, (-.38 + r.uniform(-.26, .26), r.uniform(-.22, .22), 1.10 + r.uniform(0, .20)), n=7) for _ in range(150)]; L += [box(st, .64, .56, .02, None, (-.38, 0, 1.60), None, .004)] + [box(st, .018, .018, .52, None, (-.38 + sx * .31, sy * .27, 1.34), None, .003) for sx in (-1, 1) for sy in (-1, 1)]
    for i, c in enumerate(((.95, .55, .62), (.93, .86, .66), (.30, .15, .08), (.55, .80, .55))): L += [lathe([(.001, 0), (.042, .15)], cloth("waffle", (.66, .40, .16), "knit"), 16, loc=(.18 + i * .13, -.10, 1.12)), ball(mat("ice%d" % i, c, .5, sss=.1, bump=(30, .4)), .052, None, (.18 + i * .13, -.10, 1.30), n=18)]
    j = join(L); j.parent = e
    for t_, col, sz, p in (("SNACKS", (.70, .05, .04), .20, (0, -.402, .70)), ("ICE CREAM", (.10, .20, .40), .085, (.36, -.405, .925))): o = tomesh(text(t_, mat("sn%s" % (col,), col, .5), sz, font="caption.ttf", ext=.004)); o.parent = e; o.rotation_euler = (pi / 2, 0, 0); o.location = p
    box(gl, .60, .003, .50, e, (-.38, -.275, 1.34), None, 0); return e
def bin_(x, y): m = metal((.09, .20, .12), .45, .4); return join([lathe(smoothprof([(.20, 0), (.21, .03), (.225, .62), (.235, .66), (.225, .69)], 3), m, 32, loc=(x, y, 0)), lathe(smoothprof([(.235, .69), (.22, .78), (.12, .86), (.001, .875)], 4), m, 32, loc=(x, y, 0))] + [box(m, .012, .012, .55, None, (x + .222 * math.cos(a), y + .222 * math.sin(a), .33), (0, 0, a), .002) for a in np.linspace(0, 6.28, 25)[:-1]])
def bunting(a, b, sag=.35, n=12):
    a, b = Vector(a), Vector(b); P = [a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, 30)]; tube(mat("string", (.85, .82, .74), .8), P, .006, n=5); C = [(.80, .07, .06), (.95, .72, .12), (.08, .32, .60), (.10, .48, .25)]
    for i in range(n): t = (i + .5) / n; p = a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); o = mesh("flag", [(-.09, 0, 0), (.09, 0, 0), (0, 0, -.22)], [(0, 1, 2)], cloth("bu%d" % (i % 4), C[i % 4], "cotton"), False, None, p, (0, 0, math.atan2(b.y - a.y, b.x - a.x))); sway(o, .22, 1.3)
# ---------------------------------------------------------------- far away
def hills(y, h=9., w=150, seed=0, col=(.20, .22, .10), z=0.):
    v = [(lerp(-w, w, i / 110), y + 40 * j / 8, z - 2 + (h + 2) * (.55 + .5 * noise.noise(Vector((i * .07 + seed, seed, 0))) + .10 * noise.noise(Vector((i * .4, j * .5, seed)))) * math.sin(j / 8 * pi / 2) ** .8) for j in range(9) for i in range(111)]; g = NG("hill%d" % seed, .95); c = g.mix(g.r(g.noise(.16, 6), .4, .6), col, (.40, .32, .17)); c = g.mix(g.r(g.n("TexVoronoi", {"Vector": g.co, "Scale": .45}).outputs[0], .42, .30), c, (.07, .10, .04)); return mesh("hill", v, grid_faces(111, 9, False), g.done(c))
def tower(x, y, k=1.):
    """Spanish tower with a tiled dome, the landmark over the park."""
    st, tl = plasterwall((.74, .62, .45), (.60, .47, .31)), mat("tiles", (.10, .28, .42), .3, coat=.6, vary=.8, vscale=2.5, col2=(.72, .50, .12)); dk = mat("arch", (.05, .04, .04), .9); L = [box(st, 5, 5, 16, None, (0, 0, 8), None, .1), box(st, 5.8, 5.8, .6, None, (0, 0, 16), None, .1), box(st, 4.2, 4.2, 5, None, (0, 0, 18.6), None, .1), box(st, 4.8, 4.8, .4, None, (0, 0, 21.2), None, .1), cyl(st, 1.7, 3, None, (0, 0, 21.3), n=24), ball(tl, 1, None, (0, 0, 24.3), None, (1.9, 1.9, 2.0), n=28), cyl(st, .35, 1.6, None, (0, 0, 26.1), n=12), ball(tl, .45, None, (0, 0, 27.9), n=14)]
    for sx, sy, rz in ((0, -1, 0), (1, 0, 1), (-1, 0, 1)): L += [box(dk, 1.6 if not rz else .1, .1 if not rz else 1.6, 3.0, None, (sx * 2.12, sy * 2.12, 18.6), None, 0), box(dk, .7 if not rz else .1, .1 if not rz else .7, 1.6, None, (sx * 2.52, sy * 2.52, 11), None, 0)]
    for a in range(8): L.append(cyl(st, .16, 1.0, None, (2.5 * math.cos(a * pi / 4 + .39), 2.5 * math.sin(a * pi / 4 + .39), 16.3), n=8))
    j = join(L); j.location = (x, y, 0); j.scale = (k,) * 3; return j
def lowhouse(x, y, w=9, h=4, seed=0):
    r = random.Random(seed); st = plasterwall(((.80, .66, .47), (.78, .72, .60), (.74, .50, .36))[seed % 3], None); rf = mat("roof", (.45, .15, .07), .8, vary=.6, vscale=1.5, bump=(9, .8)); dk = mat("arch", (.05, .04, .04), .9); L = [box(st, w, 5, h, None, (x, y, h / 2), None, .05), loft([[(x - w / 2 - .4, y - 2.9, h), (x + w / 2 + .4, y - 2.9, h), (x + w / 2 + .4, y + 2.9, h), (x - w / 2 - .4, y + 2.9, h)], [(x - w / 2 + .8, y - .2, h + 1.3), (x + w / 2 - .8, y - .2, h + 1.3), (x + w / 2 - .8, y + .2, h + 1.3), (x - w / 2 + .8, y + .2, h + 1.3)]], rf)]
    for i in range(int(w / 1.8)): xx = x - w / 2 + 1 + i * 1.8; L += [box(dk, .9, .1, 1.7, None, (xx, y - 2.5, 1.2), None, 0), cyl(dk, .45, .1, None, (xx, y - 2.45, 2.05), (pi / 2, 0, 0), n=20)]
    return join(L)
def softm(col, a=.42, power=1.7):
    k = "soft%s%s" % (col, a)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); w = N("ShaderNodeLayerWeight"); w.inputs[0].default_value = .5; i = N("ShaderNodeMath"); i.operation = "SUBTRACT"; i.inputs[0].default_value = 1; L(w.outputs["Facing"], i.inputs[1]); q = N("ShaderNodeMath"); q.operation = "POWER"; q.inputs[1].default_value = power; L(i.outputs[0], q.inputs[0]); b = N("ShaderNodeMath"); b.operation = "MULTIPLY"; b.inputs[1].default_value = a; L(q.outputs[0], b.inputs[0]); x = N("ShaderNodeMixShader"); L(b.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); MATS[k] = m; return m
def daysky(sun=(.62, -.55, 1.0), power=4.6, amb=.95):
    """Blue Californian sky with fair-weather clouds; sun = direction towards the sun."""
    w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputWorld"); b = N("ShaderNodeBackground"); b.inputs[1].default_value = amb; L(b.outputs[0], o.inputs[0]); c = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); L(c.outputs["Generated"], s.inputs[0]); r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.46, .42, .34, 1); e[1].position = 1; e[1].color = (.035, .14, .46, 1)
    for p, q in ((.02, (.72, .80, .84)), (.16, (.34, .56, .80)), (.45, (.10, .29, .66))): x = e.new(p); x.color = (*q, 1)
    L(s.outputs[2], r.inputs[0]); m = N("ShaderNodeMapping"); m.inputs["Scale"].default_value = (1.6, 1.6, 4.6); L(c.outputs["Generated"], m.inputs[0]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.7; n.inputs["Detail"].default_value = 8; n.inputs["Roughness"].default_value = .56; L(m.outputs[0], n.inputs["Vector"]); k = N("ShaderNodeMapRange"); k.interpolation_type = "SMOOTHSTEP"; k.inputs[1].default_value = .53; k.inputs[2].default_value = .70; k.inputs[4].default_value = .92; L(n.outputs[0], k.inputs[0]); z = N("ShaderNodeMapRange"); z.inputs[1].default_value = .01; z.inputs[2].default_value = .10; L(s.outputs[2], z.inputs[0]); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(k.outputs[0], mu.inputs[0]); L(z.outputs[0], mu.inputs[1]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[7].default_value = (1.05, 1.0, .94, 1); L(mu.outputs[0], x.inputs[0]); L(r.outputs[0], x.inputs[6]); L(x.outputs[2], b.inputs[0]); w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 256
    return light("SUN", (0, 0, 30), power, (1, .86, .66), .016, target=tuple(Vector((0, 0, 30)) - Vector(sun)))
class Motes:
    """Dust drifting through the light."""
    def __init__(s, n, lo, hi, r=.0017, col=(1, .92, .75), es=.7, seed=0): rs = np.random.RandomState(seed); m = mat("mote%s" % (col,), col, .9, emit=es); s.p = [(anim(ghost(ball(m, r * rs.uniform(.5, 1.5), None, (0, 0, 0), n=6))), rs.uniform(lo, hi), rs.uniform(-1, 1, 3), rs.uniform(0, 6.28)) for _ in range(n)]
    def __call__(s, t):
        for o, b, v, p in s.p: o.location = (b[0] + .10 * v[0] * t + .05 * math.sin(t * .9 + p), b[1] + .08 * v[1] * t, b[2] + .05 * math.sin(t * .6 + p) - .02 * t)
class Puffs:
    """Soft dust kicked up from the ground."""
    def __init__(s, n=10, seed=0, col=(.66, .54, .40), a=.20): rs = np.random.RandomState(seed); m = softm(col, a, 2.6); s.p = [(anim(ghost(ball(m, 1, None, (0, 0, -9), n=18))), rs.uniform(-1, 1, 3), rs.uniform(.6, 1.2)) for _ in range(6)]
    def __call__(s, t, t0, src, size=.3, life=.9, spread=.4):
        k = (t - t0) / life
        for o, v, z in s.p:
            if not 0 < k < 1: o.scale = (0, 0, 0); o.location = (0, 0, -9); continue
            e = 1 - (1 - k) ** 2; o.location = Vector(src) + Vector((v[0] * spread * e, v[1] * spread * .5 * e, .06 + abs(v[2]) * .22 * e)); f = size * z * (.3 + e) * (1 - ss(.45, 1, k)); o.scale = (f, f, f * .7)
def backdrop(y=16, order=0, z=0., tw=(-9, 60)):
    """Everything beyond the action: hedges, palms, Spanish roofs, the tower, hills."""
    r = random.Random(order); mesh("gnd", [(-160, -30, z - .012), (160, -30, z - .012), (160, 260, z - .012), (-160, 260, z - .012)], [(0, 1, 2, 3)], soil(), False); hills(110, 17, 190, order); hills(75, 7, 160, order + 5, (.13, .19, .07)); tower(tw[0], tw[1], 1.); [lowhouse(-26 + i * 12.5 + r.uniform(-2, 2), 44 + r.uniform(0, 10), r.uniform(8, 11), r.uniform(3.5, 5.5), i + order) for i in range(5)]
    for i in range(9): palm(-17 + i * 4.3 + r.uniform(-1.2, 1.2), y + 6 + r.uniform(0, 14), r.uniform(6, 10.5), i + order * 10, r.uniform(1., 1.4), 15)
    for i in range(16): bush(-13 + i * 1.75 + r.uniform(-.4, .4), y + r.uniform(-.3, 1.5), r.uniform(.9, 1.5), r.uniform(.8, 1.5), i % 3, 0, r.uniform(0, 6))

# ================================================================= the nursery at night
@cached
def tilem(key, a, b, size=.30, grout=(.16, .15, .15), gloss=.12, axes=(0, 1), checker=True):
    g = NG(key, .2, coat=.4); u, v = g.ma("DIVIDE", g.ma("ADD", g.x(axes[0]), 60.), size), g.ma("DIVIDE", g.ma("ADD", g.x(axes[1]), 60.), size); fu, fv = g.ma("FRACT", u), g.ma("FRACT", v); e = lambda f: g.ma("MINIMUM", f, g.ma("SUBTRACT", 1, f)); d = g.ma("MINIMUM", e(fu), e(fv)); gr = g.r(d, .022, .012); ck = g.ma("MODULO", g.ma("ADD", g.ma("FLOOR", u), g.ma("FLOOR", v)), 2) if checker else 0.; w = g.n("TexWhiteNoise", {0: g.n("CombineXYZ", {0: g.ma("FLOOR", u), 1: g.ma("FLOOR", v)}).outputs[0]}).outputs[0]; c = g.mix(ck, a, b); c = g.mul(g.r(w, 0, 1, 0, .5), c, .72); c = g.mul(g.r(g.noise(7, 5), .5, .75, 0, .5), c, .6); c = g.mix(gr, c, grout); g.bump(g.ma("ADD", g.r(d, .0, .05), g.ma("MULTIPLY", g.noise(3, 2), .25)), .35, .010); return g.done(c, g.ma("ADD", g.r(g.noise(4, 4), .3, .7, gloss, gloss + .22), g.ma("MULTIPLY", gr, .5)))
@cached
def wallpaper(key, a=(.20, .30, .34), b=(.30, .40, .40)):
    """Stripes and little stars, slightly yellowed."""
    g = NG(key, .85); s_ = g.r(g.ma("SINE", g.ma("MULTIPLY", g.x(0), 21)), -.08, .08); c = g.mix(s_, a, b); uv = g.n("CombineXYZ", {0: g.x(0), 1: g.x(2)}).outputs[0]; v = g.n("TexVoronoi", {"Vector": uv, "Scale": 5.2, "Randomness": .25}, voronoi_dimensions="2D"); c = g.mix(g.r(v.outputs["Distance"], .13, .11), c, (.70, .56, .26)); c = g.mul(g.r(g.noise(1.2, 5), .45, .75, 0, .6), c, .6); g.bump(g.noise(60, 3), .15, .006); return g.done(c)
def toys(x, y, z, seed=0, n=6, w=1.2):
    """A row of nursery toys standing on a shelf."""
    r = random.Random(seed); C = [(.72, .08, .06), (.92, .62, .10), (.08, .32, .58), (.14, .48, .22), (.85, .40, .55), (.90, .84, .70)]; P = lambda i: mat("toy%d" % (i % 6), C[i % 6], .35, coat=.5, vary=.25, vscale=9); L = []; fu = cloth("plushA", (.50, .30, .14), "wool"); 
    for i in range(n):
        xx = x - w / 2 + w * (i + .5) / n; k = (i + seed) % 6
        if k == 0:  # letter blocks
            for j, (dx, dz, ch) in enumerate(((-.045, 0, "A"), (.045, 0, "K"), (0, .083, "Z"))): L.append(box(P(j + i), .080, .080, .080, None, (xx + dx, y, z + .041 + dz), (0, 0, r.uniform(-.2, .2)), .008)); q = tomesh(text(ch, P(5), .06, font="caption.ttf", ext=.002)); q.rotation_euler = (pi / 2, 0, 0); q.location = (xx + dx, y - .044, z + .041 + dz); L.append(q)
        elif k == 1: L += [ball(P(1), .085, None, (xx, y, z + .085), n=28), tube(P(0), [(xx + .086 * math.cos(a), y + .086 * math.sin(a), z + .085) for a in np.linspace(0, 6.28, 33)[:-1]], .010, closed=True, n=6)]
        elif k == 2: L += [lathe([(rr, 0), (rr + .012, .012), (rr + .012, .026), (rr, .038)], P(j), 28, loc=(xx, y, z + j * .038)) for j, rr in enumerate((.075, .062, .050, .038, .026))] + [ball(P(1), .024, None, (xx, y, z + .21), n=14)]
        elif k == 3:  # teddy
            L += [ball(fu, 1, None, (xx, y, z + .085), None, (.068, .058, .085), n=20), ball(fu, .062, None, (xx, y - .005, z + .205), n=20), ball(cloth("plushB", (.74, .55, .34), "wool"), 1, None, (xx, y - .058, z + .192), None, (.030, .022, .024), n=14)] + [ball(fu, .024, None, (xx + q * .048, y, z + .255), n=12) for q in (-1, 1)] + [ball(fu, 1, None, (xx + q * .066, y - .03, z + .11), (0, q * .5, 0), (.024, .026, .052), n=12) for q in (-1, 1)] + [ball(fu, 1, None, (xx + q * .045, y - .060, z + .030), None, (.030, .052, .030), n=12) for q in (-1, 1)] + [ball(mat("bead", (.01, .01, .012), .1, coat=1), .008, None, (xx + q * .024, y - .060, z + .220), n=8) for q in (-1, 1)]
        elif k == 4:  # wooden giraffe-striped truck
            L += [box(P(2), .17, .08, .05, None, (xx, y, z + .055), None, .010), box(P(0), .06, .075, .07, None, (xx + .05, y, z + .11), None, .012)] + [cyl(P(5), .026, .02, None, (xx + dx, y - .040, z + .026), (pi / 2, 0, 0), n=18) for dx in (-.05, .05)]
        else: L += [box(P(j), .022 + .006 * (j % 3), .11, .16 + .02 * (j % 2), None, (xx - .07 + j * .032, y, z + .08 + .01 * (j % 2)), None, .003) for j in range(5)]
    return join(L)
def stars(x, y, z, w, h, n=26, seed=1): r = random.Random(seed); return join([ball(mat("star", (.9, .95, 1.), .6, emit=2.6), r.uniform(.0025, .006), None, (x + r.uniform(-w, w), y, z + r.uniform(-h, h)), n=6) for _ in range(n)])
def tablelamp(x, y, z, e=26):
    """Warm lamp with a cloth shade."""
    sh = mat("shade", (1., .62, .30), .9, emit=1.35, bump=(160, .2)); br = metal((.72, .46, .15), .25); join([lathe(smoothprof([(.075, 0), (.08, .012), (.03, .03), (.042, .09), (.03, .15), (.012, .19), (.012, .24)], 5), br, 28, loc=(x, y, z)), lathe([(.135, .20), (.085, .37)], sh, 40, loc=(x, y, z), cap=False), tube(br, [(x + .135 * math.cos(a), y + .135 * math.sin(a), z + .20) for a in np.linspace(0, 6.28, 41)[:-1]], .004, closed=True, n=5)]); return light("POINT", (x, y, z + .27), e, (1, .56, .24), .07)
