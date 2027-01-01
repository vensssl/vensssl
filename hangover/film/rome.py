"""Places of the hangover film: the morning-after living room, the Forum, the owl's tree, the tavern; and the props."""
from romans import *
from kit import _patch
V3_ = lambda *a: Vector(a)
TEX = os.path.join(HERE, "../tex/")
def imgmat(name, f, rough=.8, emit=0., bump=0., coat=0., under=None):
    """Picture on a surface through its UV map, with a little relief so it never looks printed on glass."""
    if name in MATS: return MATS[name]
    g = NG(name, rough, coat=coat); uv = g.n("TexCoord").outputs["UV"]; t = g.n("TexImage", {"Vector": uv}); t.image = bpy.data.images.load(TEX + f, check_existing=True); c = t.outputs[0]
    if bump: g.bump(g.ma("ADD", g.noise(40, 4), g.ma("MULTIPLY", g.noise(7, 3), 1.5)), bump, .01)
    if emit: return g.done((.01, .01, .01), None, c, emit)
    return g.done(c)
def uvpatch(m, fn, nu=12, nv=12, parent=None, thick=0., flip=False, back=None):
    o = mesh("uvp", *_patch(fn, nu, nv), m, True, parent); uv = o.data.uv_layers.new(name="uv"); co = np.zeros((len(o.data.loops), 2), np.float32)
    for l in o.data.loops: i, j = l.vertex_index % nu, l.vertex_index // nu; co[l.index] = ((1 - i / (nu - 1)) if flip else i / (nu - 1), j / (nv - 1))
    uv.data.foreach_set("uv", co.ravel())
    if thick:
        q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = thick
        if back: o.data.materials.append(back); q.material_offset = 1; q.material_offset_rim = 1
    return o
def carrier(j, e): j.parent = e; return e
# ================================================================= props
def sofa2(x=0, y=0, rz=0., pillows=(1, 1)):
    """Deep emerald velvet three-seater: piped cushions, buttoned back, oak legs."""
    e = empty(None, (x, y, 0), (0, 0, rz)); g = NG("velvet", .74, sheen=.32); n = g.noise(5, 4); c = g.mix(g.r(n, .35, .68), (.016, .135, .090), (.008, .075, .055)); c = g.mix(g.r(g.noise(2.1, 3, (1, 1, 3)), .55, .72, 0, .5), c, (.045, .23, .155)); g.bump(g.ma("ADD", g.noise(420, 2), g.ma("MULTIPLY", g.noise(9, 3), 2.2)), .35, .008); m = g.done(c); pip = cloth("piping", (.010, .060, .045), "satin"); wd = woodm((.34, .19, .085), 2, .35, .3); q_ = lambda a, k: math.copysign(abs(a) ** k, a)
    def cu(sx, sy, sz, sg, bt=(), k=.36):
        def f(p):
            x_, y_, z_ = sx / 2 * q_(p.x, k), sy / 2 * q_(p.y, k), sz / 2 * q_(p.z, .55); z_ -= sg * math.exp(-(x_ ** 2 + y_ ** 2) / .07) if p.z > 0 else 0
            for bx, bz in bt: y_ += .038 * math.exp(-((x_ - bx) ** 2 + (z_ - bz) ** 2) / .0022) if p.y < 0 else 0
            w = .004 * noise.noise(Vector((x_ * 9 + sx, y_ * 9, z_ * 9))); return Vector((x_ + w, y_ + w, z_ + w))
        return f
    A = []
    for i in (-1, 0, 1):
        A.append(ball(m, 1, e, (i * .655, -.10, .375), None, None, n=56, fn=cu(.665, .80, .20, .030))); bt = [(-.16, .10), (.16, .10), (0, -.08)]; A.append(ball(m, 1, e, (i * .655, .31, .725), (-.20, 0, 0), None, n=64, fn=cu(.665, .24, .60, 0, bt))); M_ = Euler((-.20, 0, 0)).to_matrix(); A += [ball(pip, 1, e, Vector((i * .655, .31, .725)) + M_ @ Vector((bx, -.083, bz)), None, (.017, .010, .017), n=12) for bx, bz in bt]
    A += [ball(m, 1, e, (q * 1.12, -.02, .40), None, None, n=52, fn=cu(.25, .98, .56, 0, (), .30)) for q in (-1, 1)] + [box(m, 2.14, .84, .20, e, (0, .0, .205), None, .04), box(m, 2.3, .20, .80, e, (0, .44, .58), (-.14, 0, 0), .07, 4)] + [tube(wd, [(a * .98, b * .36, .12), (a * 1.03, b * .40, 0)], .026, e, n=12, taper=lambda t: 1 - .4 * t) for a in (-1, 1) for b in (-1, 1)]
    e_sofa = join(A); SOFA[:] = [e_sofa, np.array([tuple(v.co) for v in e_sofa.data.vertices])]; pl = [((.86, .50, .12), -.80, -.12, .2), ((.80, .74, .62), .83, -.14, -.25)]
    for (c_, px, py, r), on_ in zip(pl, pillows): on_ and ball(cloth("pil%s" % (c_,), c_, "knit"), 1, e, (px, py + .14, .665), (-.42, .0, r), None, n=40, fn=lambda p: Vector((.21 * q_(p.x, .5), .075 * p.y * (1 - .5 * abs(p.x * p.z)), .21 * q_(p.z, .5))))
    return e
SEAT = .475
SOFA = []
def press(P):
    """The cushions give way: P = (x, y, half width x, half depth y, depth) in the sofa's own space; the cloth around each dent is drawn up a little."""
    o, V0 = SOFA; V = V0.copy(); top = np.clip((V0[:, 2] - .30) / .12, 0, 1) * (V0[:, 2] < .56) * (np.abs(V0[:, 0]) < .99) * (V0[:, 1] > -.56)
    for x, y, a, b, d in P: q = ((V0[:, 0] - x) / a) ** 2 + ((V0[:, 1] - y) / b) ** 2; V[:, 2] -= top * d * np.exp(-q ** 1.5); V[:, 2] += top * d * .22 * np.exp(-((np.sqrt(q) - 1.45) / .35) ** 2)
    o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); o.data.update()
def tinsel(P, r=.035, col=(.95, .62, .16), n=None, seed=0):
    """Shredded foil garland along a path."""
    Q = np.array(smoothprof([tuple(p) for p in P], 10)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = n or int(d[-1] * 1500); rs = np.random.RandomState(seed); u = rs.uniform(0, d[-1], n); C = np.stack([np.interp(u, d, Q[:, i]) for i in range(3)], 1); a = rs.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, rs.normal(0, 1, (n, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; L = r * rs.uniform(.6, 1.25, (n, 1)); w = .0022; V = np.stack([C - b * w, C + b * w, C + a * L * .6 + b * w - [0, 0, .004], C + a * L * .6 - b * w - [0, 0, .004], C + a * L + b * w * .3 - np.array([0, 0, 1]) * L * .35, C + a * L - b * w * .3 - np.array([0, 0, 1]) * L * .35], 1).reshape(-1, 3); F = [f for i in range(n) for f in ((i * 6, i * 6 + 1, i * 6 + 2, i * 6 + 3), (i * 6 + 3, i * 6 + 2, i * 6 + 4, i * 6 + 5))]; return mesh("tinsel", V, F, foil(col, .22), False)
def confetti(x0, x1, y0, y1, zf, n=260, seed=0):
    rs = np.random.RandomState(seed); cs = ((.85, .12, .08), (.95, .66, .12), (.06, .34, .62), (.80, .78, .72), (.10, .52, .34)); B = [([], []) for _ in cs]
    for i in range(n):
        x, y = rs.uniform(x0, x1), rs.uniform(y0, y1); z = zf(x, y) if callable(zf) else zf; k = i % len(cs); V, F = B[k]; a = rs.uniform(0, 6.28); s_ = rs.uniform(.006, .011); u = Vector((math.cos(a), math.sin(a), rs.normal(0, .25))) * s_; v = Vector((-math.sin(a), math.cos(a), rs.normal(0, .25))) * s_ * rs.uniform(.5, 1.); c = Vector((x, y, z + .004)); b = len(V); V += [c - u - v, c + u - v, c + u + v, c - u + v]; F.append((b, b + 1, b + 2, b + 3))
    [mesh("conf", V, F, mat("conf%d" % i, c, .45, coat=.3), False) for i, ((V, F), c) in enumerate(zip(B, cs))]
def pizzabox(x, y, z, rz=0., opened=True, slices=3):
    e = empty(None, (x, y, z), (0, 0, rz)); g = NG("cardb", .85); c = g.mix(g.r(g.noise(9, 4), .35, .7), (.56, .36, .19), (.44, .27, .135)); c = g.mix(g.r(g.noise(5, 3), .60, .72, 0, .6), c, (.25, .13, .05)); g.bump(g.noise(1, 2, (4, 190, 4)), .18, .004); cb = g.done(c); s = .42; L = [box(cb, s, s, .006, None, (0, 0, .004), None, 0)] + [box(cb, *d, .045, None, p, None, .001) for d, p in (((s, .005), (0, s / 2, .024)), ((s, .005), (0, -s / 2, .024)), ((.005, s), (s / 2, 0, .024)), ((.005, s), (-s / 2, 0, .024)))]
    th = -1.95 if opened else 0.; L.append(box(cb, s, s, .005, None, (0, s / 2 + math.cos(th) * -s / 2, .049 - math.sin(th) * s / 2), (th, 0, 0), 0)); cru = NG("crust", .8); cr = cru.done(cru.mix(cru.r(cru.noise(16, 4), .35, .65), (.58, .30, .10), (.28, .11, .03))); cru.bump(cru.noise(40, 4), .6, .01); ch = NG("cheese", .32, coat=.25, sss=.1); c2 = ch.mix(ch.r(ch.noise(13, 4), .42, .6), (.84, .50, .12), (.62, .13, .035)); ch.bump(ch.noise(22, 3), .6, .012); cm = ch.done(c2); pp = mat("pepperoni", (.42, .045, .025), .35, coat=.4, vary=.5, vscale=50, bump=(90, .4))
    for i in range(slices):
        a0 = .4 + i * .80; a1 = a0 + .74; R_ = .185; A_ = np.linspace(a0, a1, 12); V = [(0, 0, .010), (0, 0, .024)] + [(R_ * math.cos(a), R_ * math.sin(a), h) for a in A_ for h in (.010, .026)]; F = [(1, 3 + 2 * j, 5 + 2 * j) for j in range(11)] + [(0, 4 + 2 * j, 2 + 2 * j) for j in range(11)] + [(0, 2, 3, 1), (0, 1, 25, 24)]; L.append(mesh("slice", V, F, cm, False)); L.append(tube(cr, [(R_ * math.cos(a), R_ * math.sin(a), .024) for a in A_], .017, n=12)); L += [ball(pp, 1, None, (r_ * math.cos(a0 + q), r_ * math.sin(a0 + q), .028), (.1, .1, 0), (.021, .021, .005), n=14) for r_, q in ((.13, .18), (.14, .54), (.08, .38))]
    return carrier(join(L), e)
def waterglass(x=0, y=0, z=0, fill=.72):
    e = anim(empty(None, (x, y, z))); gl = mat("tumbler", (.86, .94, .97), .03, coat=1., alpha=.16); lathe([(.030, .002), (.034, .006), (.0395, .118), (.0378, .118), (.0322, .012), (.001, .010)], gl, 44, parent=e, cap=False); tube(glassm((.97, .99, 1.), .9, .0), [(.0387 * math.cos(a), .0387 * math.sin(a), .118) for a in np.linspace(0, 6.283, 49)[:-1]], .0016, e, closed=True, n=8); tube(glassm((.97, .99, 1.), .9, .0), [(.031 * math.cos(a), .031 * math.sin(a), .006) for a in np.linspace(0, 6.283, 49)[:-1]], .0030, e, closed=True, n=8); lathe([(.0315, .013), (lerp(.0322, .0372, fill), .012 + .10 * fill), (.001, .012 + .10 * fill + .0005)], mat("water_", (.34, .66, .86), .03, coat=1., alpha=.20), 44, parent=e, cap=False); return e
def phone_(x=0, y=0, z=0, rz=0.):
    e = anim(empty(None, (x, y, z), (0, 0, rz))); w, h, t = .098, .200, .012; cs = cloth("phcase", (.72, .10, .07), "leather"); f = lambda k, zz: [(w * k / 2 * math.copysign(abs(math.cos(a)) ** .28, math.cos(a)), h * k / 2 * math.copysign(abs(math.sin(a)) ** .16, math.sin(a)), zz) for a in np.linspace(0, 6.283, 61)[:-1]]; loft([f(.94, 0), f(1., .002), f(1., t), f(.97, t + .001)], cs, parent=e); loft([f(.965, t), f(.955, t + .0024)], mat("phblack", (.006, .006, .008), .12, coat=1), parent=e); uvpatch(imgmat("phscreen", "phone.png", .2, 2.6), lambda u, v: Vector(((u - .5) * w * .88, (v - .5) * h * .93, t + .0032)), 2, 2, e); return e
def xmastree(x, y, h=2.1, seed=0):
    """Spruce with drooping boughs, glass baubles and warm lights."""
    rs = np.random.RandomState(seed); S_, T_ = [], []; bk = woodm((.20, .12, .07), 2, .85, .6); L = [tube(bk, [(x, y, .18), (x, y, h * .96)], .030, n=10, taper=lambda t: 1.1 - t)]; tips = []
    for k in range(17):
        z = lerp(.42, h * .95, (k / 16) ** .9); R_ = lerp(.66, .07, (k / 16) ** .85); nb = max(4, int(13 * (1 - k / 20)))
        for i in range(nb):
            a = i / nb * 2 * pi + k * .7 + rs.normal(0, .12); r_ = R_ * rs.uniform(.85, 1.1); P = [Vector((x + math.cos(a) * r_ * t, y + math.sin(a) * r_ * t, z - .20 * r_ * t + .10 * r_ * t * t * 2)) for t in np.linspace(0, 1, 9)]; L.append(tube(bk, P, .007, n=5, taper=lambda t: 1.1 - t)); tips.append(P[-1])
            for _ in range(int(560 * r_) + 50): t = rs.uniform(.06, 1.); q = P[0].lerp(P[-1], t) + Vector((0, 0, -.2 * r_ * t + .2 * r_ * t * t + .2 * r_ * t)) * .0; i0 = min(7, int(t * 8)); q = P[i0].lerp(P[i0 + 1], t * 8 - i0); d = (P[i0 + 1] - P[i0]).normalized() * .8 + Vector(rs.normal(0, .62, 3)); d.normalize(); l = .046 * rs.uniform(.7, 1.2); S_.append([q, q + d * l * .5, q + d * l - Vector((0, 0, .004))])
    join(L); strands(np.array([[tuple(p) for p in s_] for s_ in S_]), .0016, furm((.020, .085, .035), 1.6)); cs = [foil((.90, .55, .14), .1), foil((.72, .06, .05), .12), foil((.75, .74, .72), .1)]; [ball(cs[i % 3], .032 + .008 * (i % 2), None, tips[j] - Vector((0, 0, .038)), n=20) for i, j in enumerate(range(3, len(tips), 5))]; gl = glow((1., .62, .25), 9.); dots(gl, [tips[j] + Vector((0, 0, .012)) for j in range(0, len(tips), 2)], .0085); lathe([(.15, 0), (.18, .22), (.17, .22), (.13, .20), (.001, .20)], cloth("trbasket", (.45, .28, .13), "knit"), 30, loc=(x, y, 0), cap=False)
def balloon(x, y, z, col, r=.15, seed=0):
    m = mat("ball%s" % (col,), col, .18, coat=.9, sss=.1); o = ball(m, 1, None, (x, y, z), None, (r, r, r * 1.16), n=36, fn=lambda p: p * (1 - .10 * max(0, -p.z) ** 2)); cyl(m, .010, .018, None, (x, y, z - r * 1.17), r2=.004, n=10); rn = random.Random(seed); tube(mat("ribb", (.8, .76, .66), .5), [(x + .03 * math.sin(i * .9 + seed), y + .02 * math.cos(i * .8), z - r * 1.17 - i * .10) for i in range(int((z - r) / .1))], .0017, n=4); return o
def living(mess=True):
    """Modern flat, half past far too early: low sun through the big window, last night all over the floor."""
    BY = 1.95; w = bpy.context.scene.world; greysky((.42, .58, .80), (.95, .86, .72), 1.15); g = NG("wallp", .9); c = g.mix(g.r(g.noise(1.2, 4), .35, .7), (.56, .315, .215), (.47, .255, .175)); g.bump(g.ma("ADD", g.noise(70, 4), g.ma("MULTIPLY", g.noise(6, 3), .7)), .35, .008); wl = g.done(c); H = (-1.62, -.10, .92, 2.42); wallhole(wl, -3.6, 3.6, 0, 3.0, H, BY); wt = paint((.72, .69, .62), .12, .1, .5); ok = woodm((.44, .27, .135), 0, .38, .35)
    join([box(wt, 7.2, .035, .15, None, (0, BY - .02, .075), None, .008), box(wt, 7.2, .03, .035, None, (0, BY - .02, .84), None, .008), box(wt, 7.2, .10, .09, None, (0, BY - .05, 2.96), None, .03)] + [box(wt, a, .022, .025, None, (x, BY - .015, z), None, .006) for x, a in ((-2.55, 1.3), (.95, 1.5), (2.6, 1.3)) for z in (.24, .74)] + [box(wt, .025, .022, .52, None, (x + q * a / 2, BY - .015, .49), None, .006) for x, a in ((-2.55, 1.3), (.95, 1.5), (2.6, 1.3)) for q in (-1, 1)])
    xc, x0, x1, z0, z1 = (H[0] + H[1]) / 2, *H; join([box(wt, .075, .15, z1 - z0 + .15, None, (x, BY + .02, (z0 + z1) / 2), None, .012) for x in (x0, x1)] + [box(wt, x1 - x0 + .22, .15, .075, None, (xc, BY + .02, z), None, .012) for z in (z0, z1)] + [box(wt, .045, .06, z1 - z0, None, (xc, BY + .05, (z0 + z1) / 2), None, .008), box(wt, x1 - x0, .06, .035, None, (xc, BY + .05, lerp(z0, z1, .68)), None, .008), box(wt, x1 - x0 + .30, .26, .04, None, (xc, BY - .08, z0 - .05), None, .010)]); quad(glassm((.96, .98, 1.), .0, .0), (x0, BY + .055, z0), (x1, BY + .055, z0), (x1, BY + .055, z1), (x0, BY + .055, z1))
    lin = cloth("linen", (.74, .66, .54), "cotton")
    for q in (-1, 1): sway(patch(lin, lambda u, v: Vector((xc + q * ((x1 - x0) / 2 + .20 - u * .36 * lerp(1, .8, math.sin(v * pi))), BY - .11 - .035 * math.sin(u * 30) * (.6 + .4 * v), lerp(z1 + .16, .05, v))), 60, 14, None, .004), .004, .5)
    tube(BR(), [(x0 - .36, BY - .11, z1 + .18), (x1 + .36, BY - .11, z1 + .18)], .013, n=10)
    quad(paint((.74, .69, .61), .1, .1, .7), (-3.6, -5, 3.0), (3.6, -5, 3.0), (3.6, BY + .3, 3.0), (-3.6, BY + .3, 3.0), "ceil"); [quad(wl, (q * 3.6, -5, 0), (q * 3.6, BY, 0), (q * 3.6, BY, 3.0), (q * 3.6, -5, 3.0), "side") for q in (-1, 1)]
    for qx in (-.36, .36): cone((xc + qx, BY - .02, 1.72), .30, .46, 3.0, (1., .80, .52), .20, V3_(.36, -1.50, -1.12).to_track_quat("-Z", "Y").to_euler())
    # the street outside: pale winter houses, bare trees
    was = set(bpy.context.scene.objects)
    for i, (x, y, hh) in enumerate(((-9, 17, 9), (-3.5, 20, 12), (2.5, 18, 8), (8.5, 21, 11))): brickhouse(x, y, 5.6, hh, i + 3, False, False)
    [baretree(x, y, 5.5, i) for i, (x, y) in enumerate(((-4.6, 9.5), (-1.2, 11), (2.4, 10)))]; mesh("snowy", [(-40, 5, -1.4), (40, 5, -1.4), (40, 60, -1.4), (-40, 60, -1.4)], [(0, 1, 2, 3)], snowm(), False)
    for o in bpy.context.scene.objects:
        if o not in was: o.visible_shadow = False  # the low sun reaches the room over the roofs
    # floor: oak boards, a shaggy rug
    rs = np.random.RandomState(5); P = []; ms = [woodm((.36 * k, .205 * k, .10 * k), 0, .34, .45) for k in (1., .82, 1.16)]
    for i in range(44):
        y = -4.4 + i * .145; x = -3.6 - rs.uniform(0, 1.1)
        while x < 3.6: l = rs.uniform(.9, 1.5); P.append(box(ms[rs.randint(3)], l - .003, .1425, .03, None, (x + l / 2, y, -.015), None, .003, 1)); x += l
    join(P); n = 52000; X = rs.uniform((-1.35, -2.15), (1.35, -.28), (n, 2)); S_ = np.zeros((n, 4, 3)); a = rs.uniform(0, 6.28, n); bl = .016 * rs.uniform(.3, 1.3, n); pat = (np.abs(np.abs(X[:, 0]) * .8 + np.abs(X[:, 1] + 1.2) * 1.2 - .75) < .055) | (np.abs(np.abs(X[:, 0]) * .8 + np.abs(X[:, 1] + 1.2) * 1.2 - .42) < .035)
    for j in range(4): t = j / 3; S_[:, j] = np.stack([X[:, 0] + np.cos(a) * bl * t * t, X[:, 1] + np.sin(a) * bl * t * t, .004 + .026 * t * rs.uniform(.97, 1.03, n)], 1)
    strands(S_[~pat], .0021, furm((.66, .58, .45), 1.2)); strands(S_[pat], .0021, furm((.55, .13, .06), 1.3)); box(mat("rugb", (.50, .43, .33), .95), 2.7, 1.87, .008, None, (0, -1.215, .004), None, 0)
    # right: shelves, left: tree
    X0 = 1.42; sh = [box(ok, 1.15, .28, .032, None, (X0, BY - .17, z), None, .006) for z in (1.06, 1.46, 1.86)]; join(sh); r = random.Random(8); bc = [cloth("bk%d" % i, c, "leather") for i, c in enumerate(((.42, .09, .06), (.06, .18, .24), (.55, .36, .12), (.10, .22, .12), (.60, .54, .44), (.16, .09, .16)))]
    B_ = []
    for z in (1.076, 1.476, 1.876):
        x = X0 - .55 + r.uniform(0, .2)
        while x < X0 + .30:
            w_, h_ = r.uniform(.022, .048), r.uniform(.20, .30); t = r.choice((0, 0, 0, .10)); B_.append(box(bc[r.randrange(6)], w_, .18, h_, None, (x + w_ / 2, BY - .17, z + h_ / 2), (0, t, 0), .004)); B_.append(box(mat("gilt", (.80, .58, .22), .35, .8), w_ * .7, .182, .006, None, (x + w_ / 2, BY - .171, z + h_ * .78), (0, t, 0), 0)); x += w_ + .003
            if r.random() < .10: x += .09
    join(B_); [lathe(smoothprof([(.001, 0), (.05, 0), (.075, .05), (.055, .12), (.030, .16), (.036, .18)], 4), m_, 30, loc=(X0 + .43, BY - .17, z)) for z, m_ in ((1.076, mat("vz1", (.10, .30, .32), .2, coat=.7)), (1.876, mat("vz2", (.72, .62, .48), .5)))]; bigplant(X0 + .42, BY - .18, 1.48, .30, 4, 8, .03)
    for i, (x, z, w_) in enumerate(((.42, 1.60, .44), (.42, 2.24, .40))): h_ = w_ * 1.3; join([box(woodm((.10, .06, .035), 2, .4), w_ + .05, .028, h_ + .05, None, (x, BY - .018, z), None, .006)]); uvpatch(imgmat("post%d" % i, f"poster{i}.png", .5, coat=.3), lambda u, v: Vector((x + (u - .5) * w_, BY - .034, z + (v - .5) * h_)), 2, 2)
    xmastree(-2.15, 1.05, 2.25); bigplant(2.35, 1.35, .42, .85, 2, 11, .03); lathe(smoothprof([(.001, 0), (.15, 0), (.21, .2), (.19, .42), (.17, .42), (.16, .38), (.001, .38)], 4), mat("pott", (.70, .66, .58), .55, bump=(30, .3)), 36, loc=(2.35, 1.35, 0))
    arc = BR(); tube(arc, smoothprof([(1.75, .95, 0), (1.78, .95, 1.5), (1.55, .80, 2.08), (1.12, .58, 2.10), (.98, .50, 1.98)], 8), .014, n=10); cyl(arc, .15, .03, None, (1.75, .95, 0), n=36); lathe(smoothprof([(.035, .16), (.10, .13), (.165, .0), (.160, 0), (.09, .12), (.03, .15)], 4), paint((.10, .22, .22), .1, .1, .3), 40, loc=(.98, .50, 1.82), cap=False)
    # the party that was: garlands, bunting, balloons
    tinsel([(-3.2, BY - .07, 2.62), (-2.3, BY - .10, 2.42), (-1.6, BY - .10, 2.72), (-.85, BY - .14, 2.55), (-.05, BY - .10, 2.74), (.9, BY - .10, 2.50), (1.9, BY - .10, 2.74), (3.0, BY - .08, 2.5)], .050); fl = [cloth("fl%d" % i, c, "satin") for i, c in enumerate(((.75, .08, .06), (.90, .60, .14), (.07, .30, .42)))]; gold = mat("letter", (.96, .90, .74), .5)
    T_ = "HAPPY NEW YEAR"; A_, B2 = Vector((-.20, BY - .22, 2.46)), Vector((2.5, BY - .22, 2.50)); nn = len(T_)
    for i, ch in enumerate(T_):
        t = (i + .5) / nn; p = A_.lerp(B2, t) - Vector((0, 0, .26 * math.sin(t * pi) + (.02 if i % 2 else 0)))
        if ch == " ": continue
        e = anim(empty(None, p, (0, .10 * math.sin(i * 2.3), 0))); patch(fl[i % 3], lambda u, v: Vector(((u - .5) * .165 * (1 - .0 * v), 0, -.20 * v - (.045 * (1 - abs(2 * u - 1)) * v))), 9, 5, e, .003); text(ch, gold, .125, e, (0, -.007, -.105), (pi / 2, 0, 0), "caption.ttf", .002); sway(e, .03, .8)
    tube(mat("string", (.8, .74, .6), .8), [A_.lerp(B2, t) - Vector((0, 0, .26 * math.sin(t * pi) - .005)) for t in np.linspace(0, 1, 30)], .003, n=5); [balloon(*b, seed=i) for i, b in enumerate(((1.02, 1.55, 2.66, (.80, .09, .06), .15), (-2.55, 1.3, 2.62, (.90, .60, .14), .16), (1.62, 1.48, 2.60, (.08, .32, .44), .14)))]
    if mess:
        confetti(-2.6, 2.6, -2.6, 1.2, lambda x, y: .032 if abs(x) < 1.35 and -2.15 < y < -.28 else .002, 620, 1); pizzabox(-1.16, -1.20, .034, .45, False); pizzabox(-1.14, -1.18, .086, .22, True, 4); tinsel([(.55, -1.75, .05), (.85, -1.50, .07), (1.15, -1.72, .05), (1.5, -1.42, .07)], .040, (.72, .06, .05), seed=3); cu = mat("papcup", (.75, .08, .06), .5); cw = mat("papcupw", (.86, .84, .78), .5)
        for x, y, z, rx, rz in ((1.28, -1.35, .068, pi / 2, .5), (1.18, -.52, .03, 0, 0), (-1.52, -.72, .068, pi / 2, 2.2)): o = join([lathe([(.030, 0), (.032, .004), (.046, .115), (.043, .115), (.030, .008), (.001, .008)], cu, 30, cap=False), tube(cw, [(.046 * math.cos(a), .046 * math.sin(a), .115) for a in np.linspace(0, 6.28, 30)[:-1]], .003, closed=True, n=6), lathe([(.0400, .055), (.0422, .075)], cw, 30, cap=False)]); o.location = (x, y, z); o.rotation_euler = (rx, 0, rz)
        for i, (x, y, rz) in enumerate(((1.30, -.55, .7), (-.2, -2.0, 2.2))): c_ = [(.10, .34, .62), (.84, .56, .12)][i]; o = join([tube(foil(c_, .3), [(0, 0, 0), (.11, 0, 0)], .010, n=12)] + [tube(foil(c_, .3), [(.11 + .020 * math.cos(a) * (a / 9) + .0 + .05 - .05 * 1, .024 * math.sin(a) * (1 - a / 14), .0) for a in np.linspace(0, 8, 30)], .006, n=8)]); o.location = (x, y, .045); o.rotation_euler = (0, 0, rz)
    light("SUN", (0, 0, 20), 30., (1., .74, .44), .010, target=tuple(Vector((0, 0, 20)) + Vector((.36, -1.50, -1.12)))); (lambda l: setattr(l, "visible_glossy", False))(light("AREA", (xc, BY - .15, 1.7), 30, (.66, .80, 1.), 1.5, target=(xc + .4, -1, .6))); [setattr(light("AREA", p_, e_, c_, s_, target=(0, 0, .8)), "visible_glossy", False) for p_, e_, c_, s_ in (((-2.3, -2.8, 2.2), 36, (1., .80, .60), 1.3), ((2.6, -2.4, 1.6), 16, (.62, .76, 1.), 1.6))]; return Motes(46, (-1.6, -1.6, .5), (1.4, 1.3, 2.3), .0013, (1., .86, .62), 1.2)
def sidetable(x, y, h=.44): wd = woodm((.40, .24, .115), 0, .32, .3); return join([cyl(wd, .20, .028, None, (x, y, h - .028), n=48), cyl(wd, .028, h - .03, None, (x, y, 0), n=18), cyl(wd, .13, .022, None, (x, y, 0), n=36)])
# ================================================================= Rome
@cached
def trav(key, col=(.60, .50, .375), pit=1.):
    """Travertine: soft beds, pits, rain stains."""
    g = NG(key, .72); bed = g.noise(1, 5, (1.4, 1.4, 9), .5); c = g.mix(g.r(bed, .35, .68), col, tuple(x * k for x, k in zip(col, (.80, .76, .70)))); pt = g.r(g.noise(1, 3, (26, 26, 70)), .66, .72, 0, pit); c = g.mix(g.ma("MULTIPLY", pt, .75), c, tuple(x * .32 for x in col)); c = g.mul(g.r(g.noise(1, 4, (5, 5, .5)), .55, .78, 0, .55), c, (.62, .56, .50)); g.bump(g.ma("SUBTRACT", g.ma("ADD", g.noise(34, 4), g.ma("MULTIPLY", bed, .6)), g.ma("MULTIPLY", pt, 1.4)), .6, .012); return g.done(c)
@cached
def rooft(key): g = NG(key, .85); c = g.mix(g.r(g.noise(1.9, 5), .32, .7), (.50, .17, .065), (.30, .105, .05)); c = g.mix(g.r(g.noise(9, 3), .6, .72, 0, .6), c, (.58, .36, .20)); g.bump(g.noise(20, 4), .5, .02); return g.done(c)
def column(h=3.4, r=.20, mt=None, capit=True):
    def mk():
        m = mt or trav(); L = [lathe(smoothprof([(r * 1.34, .0), (r * 1.38, .05), (r * 1.30, .09), (r * 1.14, .11), (r * 1.20, .15), (r * 1.10, .19), (r * 1.0, .21)], 4), m, 48), box(m, r * 2.9, r * 2.9, .09, None, (0, 0, -.04), None, .012)]; zc = h - r * 2.0 if capit else h - r * .8; zs = np.linspace(.21, zc, 9); L.append(lathe([(r * (1 - .15 * ((z - .21) / h) ** 1.5), z) for z in zs], m, 96, fn=lambda p, a: Vector((p.x, p.y, 0)) * (1 - .075 * abs(math.cos(a * 10)) ** .6 * 1.) + Vector((0, 0, p.z))))
        if capit:
            k = r * .86; L.append(lathe(smoothprof([(k, 0), (k * 1.04, .1 * r), (k * 1.02, r * .8), (k * 1.28, r * 1.62)], 5), m, 40, loc=(0, 0, zc)))
            for row, (n, z, l, off) in enumerate(((8, .05, .95, 0), (8, .50, 1.05, .39))):
                for i in range(n):
                    a = i / n * 2 * pi + off; d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-math.sin(a), math.cos(a), 0)); L.append(patch(m, lambda u, v: d * (k * 1.05 + r * .42 * v ** 2.6) + s_ * (u - .5) * r * .74 * math.sin(clamp(v * .8 + .22) * pi) ** .6 * (1 + .16 * math.cos(v * 26)) + Vector((0, 0, zc + r * (z + l * (v - .32 * max(0, v - .72) ** 1.2 * 3)) - r * .1 * abs(u - .5))), 7, 14, None, r * .05))
            for i in range(4): a = i * pi / 2 + pi / 4; c = Vector((math.cos(a), math.sin(a), 0)) * r * 1.52; L.append(tube(m, [c + Vector((math.cos(a) * r * .28 * (1 - q / 9) * math.cos(q), math.sin(a) * r * .28 * (1 - q / 9) * math.cos(q), zc + r * 1.52 + r * .28 * (1 - q / 9) * math.sin(q))) for q in np.linspace(0, 8, 26)], r * .075, n=7))
            L.append(box(m, r * 2.75, r * 2.75, r * .22, None, (0, 0, h - r * .11), None, r * .04))
        else: L += [lathe(smoothprof([(r * .86, 0), (r * .98, r * .1), (r * 1.25, r * .42)], 4), m, 40, loc=(0, 0, zc)), box(m, r * 2.6, r * 2.6, r * .34, None, (0, 0, h - r * .17), None, .01)]
        return join(L)
    return "col%s%s%s" % (h, r, capit), mk
def putcol(x, y, z=0., h=3.4, r=.20, capit=True, mt=None): k, mk = column(h, r, mt, capit); return dup(k, mk, (x, y, z))
def archwall(m, w, h, aw, ah, d, parent=None, n=22):
    """One bay: a wall w x h and d deep with a round-headed opening (aw wide, ah to the crown), centred on x, front face at y=0."""
    r = aw / 2; zs = ah - r; A = [(-r, 0)] + [(-r, zs * t) for t in (.33, .66, 1)] + [(-r * math.cos(a), zs + r * math.sin(a)) for a in np.linspace(0, pi, n)[1:-1]] + [(r, zs * t) for t in (1, .66, .33)] + [(r, 0)]; O = []
    for x, z in A:
        if z <= zs: O.append((math.copysign(w / 2, x), z))
        else:
            dx, dz = x, z - zs; k = min((w / 2) / abs(dx) if abs(dx) > 1e-6 else 9e9, (h - zs) / dz); O.append((dx * k, zs + dz * k))
    ins = []; Aa, Oo = [A[0]], [O[0]]
    for i in range(1, len(A)):  # keep the outer corners
        if abs(abs(O[i - 1][0]) - w / 2) < 1e-6 and abs(O[i][1] - h) < 1e-6 and abs(O[i][0]) < w / 2 - 1e-6 and O[i - 1][1] < h - 1e-6: Aa.append(A[i]); Oo.append((math.copysign(w / 2, O[i - 1][0]), h))
        elif abs(O[i - 1][1] - h) < 1e-6 and abs(O[i][1] - h) > 1e-6: Aa.append(A[i - 1]); Oo.append((math.copysign(w / 2, O[i][0]), h))
        Aa.append(A[i]); Oo.append(O[i])
    V, F = [], []; k = len(Aa)
    for y in (0, d): V += [(x, y, z) for x, z in Aa] + [(x, y, z) for x, z in Oo]
    for i in range(k - 1): F += [(i, i + 1, k + i + 1, k + i), (2 * k + i + 1, 2 * k + i, 3 * k + i, 3 * k + i + 1), (i + 1, i, 2 * k + i, 2 * k + i + 1), (k + i, k + i + 1, 3 * k + i + 1, 3 * k + i)]
    o = mesh("arch", V, F, m, False, parent); b = [o]; b.append(tube(m, [(x * 1.04, -.012, zs + (z - zs) * 1.04 if z > zs else z) for x, z in A], .035, parent, n=8)); ks = .16 * aw; b.append(box(m, ks * .62, .10, ks * 1.25, parent, (0, -.03, ah + ks * .28), None, .012)); return b
def arcade(n=5, w=2.3, floors=2):
    """Basilica front: bays of arches with half columns, two storeys, cornices, shadow behind."""
    def mk():
        m, L = trav((.58, .47, .345)), []; z = 0.
        for f in range(floors):
            h = (3.5, 2.9)[f]; L += [q for q in archwall(m, w, h, w * .58, h * .80, .75)]
            for o in L[-3:]: o.location.z = z
            k, mk2 = column(h - .12, .15, m, False); c = mk2(); c.location = (-w / 2, -.10, z + .06); L.append(c); L += [box(m, w, .18, .16, None, (0, -.07, z + h + .08), None, .02), box(m, w, .34, .10, None, (0, -.14, z + h + .21), None, .02)] + [box(m, .08, .12, .09, None, ((i + .5) * w / 10 - w / 2, -.19, z + h + .12), None, .008) for i in range(10)]
            z += h + .26
        L += [box(m, w, .16, .55, None, (0, .05, z + .27), None, .02), box(m, w, .24, .09, None, (0, .03, z + .58), None, .02)]; L.append(box(mat("archdark", (.075, .050, .035), .95), w, .05, z, None, (0, 1.9, z / 2), None, 0)); L.append(box(m, w, 2., .10, None, (0, 1.0, 3.56), None, 0)); return join(L)
    return mk
def temple(x, y, k=1., rz=0., cols=6):
    def mk():
        m, L = trav((.66, .565, .435)), []; W_, D = 8.4, 9.; sx = np.linspace(-W_ / 2 + .55, W_ / 2 - .55, cols); ph = 1.7; L += [box(m, W_ + .3, D, ph, None, (0, D / 2, ph / 2), None, .03)] + [box(m, W_ - 1.0, .34, ph * (1 - i / 9), None, (0, -.17 - i * .33, ph * (1 - i / 9) / 2), None, .015) for i in range(9)] + [box(m, .55, 3.1, ph * .86, None, (q * (W_ / 2 - .22), -1.5, ph * .43), None, .03) for q in (-1, 1)]; H_ = 5.0; k_, mk2 = column(H_, .33, m, True); once(k_, mk2)
        C0 = once(k_, mk2); me = C0.data if hasattr(C0, "data") else None
        for xx, yy in [(a, .62) for a in sx] + [(q * (W_ / 2 - .55), .62 + 1.55 * j) for q in (-1, 1) for j in (1, 2, 3, 4)]: o = bpy.data.objects.new("c", me); bpy.context.scene.collection.objects.link(o); o.location = (xx, yy, ph + .04); L.append(o)
        L += [box(plasterwall((.62, .47, .30)), W_ - 2.1, D - 3.4, H_, None, (0, D / 2 + 1.3, ph + H_ / 2), None, .02), box(woodm((.16, .09, .045), 2, .5), 1.7, .12, 3.4, None, (0, 2.94, ph + 1.7), None, .01)] + [ball(BR(), .05, None, (qx, 2.86, ph + .5 + .55 * j), n=10) for qx in (-.6, -.2, .2, .6) for j in range(5)]; z = ph + H_ + .04; L += [box(m, W_ + .1, D, .42, None, (0, D / 2 + .05, z + .21), None, .02), box(m, W_ + .5, D + .4, .16, None, (0, D / 2 + .05, z + .62), None, .02), box(cloth("frieze", (.42, .09, .06), "cotton"), W_ + .12, D, .14, None, (0, D / 2 + .04, z + .48), None, 0)] + [box(m, .15, .20, .11, None, (-W_ / 2 - .1 + i * .292, -.10, z + .49), None, .008) for i in range(30)]; z += .70; pk = 1.75; hw = W_ / 2 + .25
        L.append(mesh("ped", [(-hw, .25, z), (hw, .25, z), (0, .25, z + pk), (-hw, D, z), (hw, D, z), (0, D, z + pk)], [(0, 1, 2), (4, 3, 5)], m, False)); L += [tube(m, [(q * (hw + .1), -.02, z + .05), (0, -.02, z + pk + .09)], .13, n=4) for q in (-1, 1)]; rt = rooft()
        for q in (-1, 1): L.append(patch(rt, lambda u, v: Vector((q * lerp(0, hw + .22, u), lerp(-.15, D + .2, v), z + pk + .10 - (pk + .02) * u + .05 * abs(math.sin(v * 34 * pi)))), 9, 240, None, .05))
        L += [ball(m, 1, None, (xx, .16, z + zz), None, (.20 * s_, .12, .40 * s_), n=14) for xx, zz, s_ in ((0, .75, 1.35), (-.75, .58, 1.1), (.75, .58, 1.1), (-1.5, .42, .8), (1.5, .42, .8), (-2.2, .28, .55), (2.2, .28, .55))] + [ball(m, 1, None, (xx, .14, z + zz), None, (.11 * s_, .11, .12 * s_), n=12) for xx, zz, s_ in ((0, 1.36, 1.35), (-.75, 1.08, 1.1), (.75, 1.08, 1.1), (-1.5, .80, .8), (1.5, .80, .8))]; L += [lathe(smoothprof([(.02, 0), (.16, .05), (.10, .3), (.24, .55), (.02, .8)], 4), BR(), 16, loc=(xx, .1, zz)) for xx, zz in ((0, z + pk + .15), (-hw, z + .15), (hw, z + .15))]; return join(L)
    return dup("temple", mk, (x, y, 0), (0, 0, rz), k)
def cypress(x, y, h=5., seed=0): r = random.Random(seed); [sway(dup("cypr", leafball("cypr", 3400, .10, (.030, .085, .028)), (x, y, h * (.24 + .25 * i)), (0, 0, r.uniform(0, 6)), (h * (.115, .12, .095, .055)[i],) * 2 + (h * .20,)), .008, .5) for i in range(4)]; cyl(woodm((.22, .155, .105), 2, .85, .7), .09, h * .2, None, (x, y, 0))
def pine(x, y, h=7., seed=0):
    """Umbrella pine of the Roman hills."""
    bk = woodm((.27, .165, .10), 2, .85, .7); r = random.Random(seed); tube(bk, [(x, y, 0), (x + .15, y, h * .4), (x - .05, y, h * .78)], .17, n=12, taper=lambda t: 1.3 - .6 * t); [tube(bk, [(x - .05, y, h * .70), (x + math.cos(a) * h * .12, y + math.sin(a) * h * .12, h * .82)], .07, n=7) for a in (0, 1.6, 3.1, 4.7)]; [sway(dup("pinec", leafball("pinec", 3200, .11, (.045, .120, .030)), (x + math.cos(a) * h * .15 * q, y + math.sin(a) * h * .15 * q, h * .86 + .1 * r.uniform(-1, 1)), (0, 0, a), (h * .18, h * .18, h * .085)), .006, .5) for a, q in ((0, 1), (1.3, 1), (2.6, 1), (3.9, 1), (5.2, 1), (0, 0))]
def statue(x, y, rz=0., k=1.):
    """Marble orator on a plinth, one arm raised."""
    m = trav((.72, .66, .565), .4); e = empty(None, (x, y, 0), (0, 0, rz)); L = [box(m, .86, .86, .16, e, (0, 0, .08), None, .02), box(m, .70, .70, 1.15, e, (0, 0, .72), None, .015), box(m, .84, .84, .12, e, (0, 0, 1.34), None, .02)]; z = 1.40; fo = lambda p, a: Vector((p.x * (1 + .07 * math.sin(a * 9 + p.z * 2)), p.y * (1 + .07 * math.sin(a * 9 + p.z * 2)), p.z)); L += [lathe(smoothprof([(.24, 0), (.22, .35), (.19, .75), (.21, .95), (.23, 1.15), (.15, 1.30), (.065, 1.36), (.06, 1.44)], 5), m, 60, 1, .78, e, (0, 0, z), fn=fo), ball(m, 1, e, (0, -.01, z + 1.56), None, (.105, .125, .145), n=26), ball(m, 1, e, (0, .01, z + 1.62), None, (.118, .135, .11), n=20, fn=lambda p: p * (1 + .09 * noise.noise(p * 7))), tube(m, [(-.20, 0, z + 1.22), (-.36, -.08, z + 1.22), (-.44, -.16, z + 1.50), (-.46, -.20, z + 1.66)], .055, e, n=12, taper=lambda t: 1.1 - .35 * t), tube(m, [(.20, 0, z + 1.20), (.29, -.04, z + .95), (.16, -.20, z + .90)], .055, e, n=12, taper=lambda t: 1.1 - .3 * t), ball(m, .050, e, (-.46, -.21, z + 1.71), n=14), tube(m, [(.02, -.135, z + 1.555), (.02, -.15, z + 1.535)], .016, e, n=8)] + [tube(m, [(-.20, -.10 - .01 * i, z + .80 - .04 * i), (0, -.19, z + .95 - .04 * i), (.20, -.10, z + 1.20 - .03 * i)], .028, e, n=8) for i in range(4)]; return join(L)
def amphora(x, y, z=0., k=1., rx=0., rz=0.): return dup("amph", lambda: join([lathe(smoothprof([(.002, 0), (.03, .01), (.05, .10), (.13, .34), (.155, .52), (.12, .68), (.050, .76), (.044, .92), (.060, .95), (.050, .97), (.036, .95), (.034, .8)], 5), mat("ampc", (.50, .235, .115), .75, vary=.6, vscale=5, bump=(40, .4), col2=(.62, .42, .27)), 40, cap=False)] + [tube(mat("ampc"), [(q * .046, 0, .90), (q * .12, 0, .89), (q * .135, 0, .78), (q * .11, 0, .66)], .014, n=8) for q in (-1, 1)]), (x, y, z), (rx, 0, rz), k)
def paving(x0, x1, y0, y1, seed=0, z=0.):
    rs = np.random.RandomState(seed); ms = [trav((.47 * k, .385 * k, .29 * k)) for k in (1., .86, 1.13)]; L = []; y = y0
    while y < y1:
        d = rs.uniform(.55, .85); x = x0 - rs.uniform(0, .6)
        while x < x1: w = rs.uniform(.6, 1.15); L.append(box(ms[rs.randint(3)], w - .022, d - .022, .12, None, (x + w / 2, y + d / 2, z - .06 + rs.normal(0, .003)), (rs.normal(0, .004), rs.normal(0, .004), rs.normal(0, .006)), .018, 2)); x += w
        y += d
    join(L); mesh("joint", [(x0 - 1, y0, z - .016), (x1 + 1, y0, z - .016), (x1 + 1, y1, z - .016), (x0 - 1, y1, z - .016)], [(0, 1, 2, 3)], soil((.20, .16, .10)), False); grass(x0, x1, y0, y1, 1500, .035, seed, z - .02, lambda a, b: noise.noise(Vector((a * 3, b * 3, 2))) < .15, (.16, .22, .05))
def forum():
    """The busy heart of Rome: temple ahead, basilica on the right, stalls on the left, hills and smoke behind."""
    sunset_sky((-.62, -.30, .62), 6.2, (1., .80, .56), (.10, .24, .52), (.95, .74, .50), (.42, .56, .70), .80, .85, .014); paving(-5.5, 5.2, -3.2, 13.); mesh("far", [(-140, 13, -.05), (140, 13, -.05), (140, 200, -.05), (-140, 200, -.05)], [(0, 1, 2, 3)], soil((.34, .27, .16)), False); temple(-.9, 15.5); a = arcade(); [dup("arcade", a, (3.9, 1.2 + 2.3 * i, 0), (0, 0, -pi / 2)) for i in range(7)]; putcol(-4.0, 11.5, .5, 6.2, .34); [putcol(-5.4, 7.0 + 2.2 * i, .1, 4.2, .24) for i in range(3)]; [box(trav(), .7, 2.3, .4, None, (-5.4, 8.1 + 2.2 * i, 4.55), None, .02) for i in range(2)]; statue(1.15, 8.2, -.3); statue(-3.4, 9.0, .6); ball(BR(), 1, None, (-4., 11.5, 7.2), None, (.3, .3, .42), n=20)
    stall(-2.75, 2.5, .55, (.50, .05, .035), (.82, .70, .48), 2); stall(-3.3, 5.0, .7, (.10, .24, .32), (.80, .70, .50), 5); [amphora(*p) for p in ((-1.72, 1.55, 0, .95, .06, .3), (-1.48, 1.80, 0, 1.05, -.05, 2), (-1.86, 1.95, 0, .85, 0, 1), (2.95, 2.3, 0, 1., .05, .6), (3.1, 2.75, 0, .9, 0, 2))]; basket(2.72, 2.0, 0, .20, .20); pile(2.72, 2.0, .17, .17, (.85, .42, .05), (.95, .60, .10), 40, .042, 2)
    for i, (x, y, w, h) in enumerate(((-15, 34, 9, 5), (-5, 42, 10, 8), (6, 40, 9, 7), (16, 33, 9, 6), (26, 45, 11, 9), (-26, 44, 10, 8))): lowhouse(x, y, w, h, i)
    hills(95, 14, 170, 3, (.24, .25, .13)); hills(130, 24, 220, 9, (.26, .30, .26)); [pine(x, y, h, i) for i, (x, y, h) in enumerate(((-8.5, 24, 9), (8.6, 25, 10), (12.5, 30, 9), (-14, 28, 10)))]; [cypress(x, y, h, i) for i, (x, y, h) in enumerate(((-6.5, 16, 6.5), (-7.6, 18.5, 7.5), (5.6, 20, 7)))]; bunting((-4.9, 6.5, 4.2), (3.6, 4.8, 4.0), .9, 15); LIFE.append(flock(7, 22, 9.5, -7, 1.3)) if flock(0) is not None else None
LEAF = smoothprof([(0, .012), (.10, .03), (.20, .17), (.30, .25), (.38, .15), (.50, .31), (.62, .17), (.74, .25), (.84, .14), (.94, .13), (1., .01)], 3)
def nestset():
    """High in an old oak: the nest in a fork, leaves all round, Rome far below."""
    sunset_sky((.55, .55, .42), 5.6, (1., .76, .46), (.10, .26, .55), (1., .78, .52), (.50, .60, .70), .85, .9, .014); bk = NG("bark", .95); rg = bk.noise(1, 5, (9, 9, 1.6), .8); c = bk.mix(bk.r(rg, .36, .62), (.30, .195, .115), (.085, .050, .030)); c = bk.mix(bk.r(bk.noise(5, 4), .58, .70, 0, .8), c, (.20, .23, .07)); bk.bump(rg, 1., .045); bm = bk.done(c)
    def limb_(P, r, tp=.5, seed=0): P = smoothprof(P, 8); o = tube(bm, P, r, n=28, taper=lambda t: 1 - tp * t); [setattr(v, "co", v.co + v.normal * (.16 * r * noise.noise(Vector(v.co) * 5 + Vector((seed, 0, 0))) + .07 * r * noise.noise(Vector((v.co.x * 20, v.co.y * 20, v.co.z * 4))))) for v in o.data.vertices]; return o
    join([limb_([(.95, .55, -3.), (.86, .50, -1.), (.74, .42, .2), (.60, .34, .95), (.62, .40, 1.9), (.80, .50, 3.2)], .30, .35), limb_([(.66, .38, .15), (.35, .16, .34), (-.10, .02, .42), (-.62, -.02, .50), (-1.25, .10, .72)], .120, .6, 3), limb_([(.60, .36, .95), (.25, .40, 1.45), (-.25, .45, 1.72), (-.9, .5, 1.95), (-1.7, .6, 2.15)], .095, .7, 5), limb_([(.70, .46, .42), (.36, .44, .20), (.02, .36, .13), (-.44, -.225, .13), (-.72, -.615, .13), (-1.12, -1.17, .20), (-1.5, -1.7, .34)], .058, .25, 11), limb_([(.05, .03, .40), (.14, .22, .72), (.10, .34, 1.1)], .045, .7, 9)])
    lf = [leafm((.085, .20, .030), .38), leafm((.15, .25, .035), .40), leafm((.30, .24, .04), .42)]; rs = np.random.RandomState(2); B = [([], []) for _ in lf]; C = []
    for c_, r_, n in (((-.95, .25, .95), .34, 260), ((-.65, -.45, 1.10), .22, 150), ((.15, .45, 1.55), .42, 340), ((-.55, .55, 1.98), .42, 330), ((.95, .2, 1.65), .45, 480), ((-1.15, .75, 1.75), .42, 420), ((-.1, .8, 1.9), .55, 560), ((1.05, -.1, .75), .28, 170), ((-1.25, .2, .55), .30, 200), ((.72, -.62, 1.55), .20, 90), ((.5, .7, 2.3), .5, 300)):
        for _ in range(n):
            p = Vector(c_) + Vector(rs.normal(0, 1, 3)) * r_ * .55
            if p.y < .30 and -1.45 < p.x < .45 and .30 < p.z < 1.62: continue
            d = Vector(rs.normal(0, 1, 3)) + Vector((0, -.2, -.5)); d.normalize(); s_ = d.cross(Vector(rs.normal(0, 1, 3))).normalized(); nn = s_.cross(d); L = .098 * rs.uniform(.7, 1.3); V, F = B[rs.randint(3) if rs.uniform() < .55 else 0]; prof = LEAF; k = len(V)
            for t, w in prof: V += [p + d * L * t - s_ * L * w + nn * L * (.10 * w - .2 * t * t), p + d * L * t - nn * L * .2 * t * t, p + d * L * t + s_ * L * w + nn * L * (.10 * w - .2 * t * t)]
            F += [(k + 3 * j + i, k + 3 * j + i + 1, k + 3 * j + i + 4, k + 3 * j + i + 3) for j in range(len(LEAF) - 1) for i in (0, 1)]
    for (V, F), m in zip(B, lf): sway(mesh("leaves", V, F, m), .004, .9)
    # the nest
    N_ = Vector((-.16, -.02, .55)); S_ = []; tw = furm((.27, .165, .075), 1.5)
    for i in range(2600):
        a = rs.uniform(0, 6.28); r0 = rs.uniform(.16, .27); h = rs.uniform(-.06, .10) + .30 * (r0 - .16); l = rs.uniform(.10, .30); d = Vector((-math.sin(a), math.cos(a), 0)) + Vector(rs.normal(0, .32, 3)) * Vector((1, 1, .45)).length * .6; d.z *= .5; d.normalize(); p = N_ + Vector((math.cos(a) * r0, math.sin(a) * r0 * .9, h)); S_.append([tuple(p + d * l * (t - .5) - Vector((math.cos(a), math.sin(a), 0)) * l * l * .9 * (2 * t - 1) ** 2 * .9 + Vector((0, 0, .008 * math.sin(t * 9 + i)))) for t in np.linspace(0, 1, 6)])
    strands(np.array(S_), .0036, tw); ball(mat("nestin", (.16, .10, .05), .95, bump=(60, 1)), 1, None, N_ + Vector((0, 0, -.02)), None, (.20, .18, .06), n=24); dn = np.array([[tuple(N_ + Vector((math.cos(a) * r, math.sin(a) * r, .035)) + Vector(q) * .05 * t) for t in (0, .5, 1)] for a, r, q in zip(rs.uniform(0, 6.28, 500), .17 * np.sqrt(rs.uniform(0, 1, 500)), rs.normal(0, .6, (500, 3)))]); strands(dn, .0016, furm((.72, .64, .52), 1.1))
    # Rome below
    G = -13.; K = [lowhouse_at(0, 0, -400 - 30 * i, 4.6 + .7 * (i % 4), 2.6 + .9 * (i % 3), i) for i in range(9)]; M_ = [next(c for c in k.children if c.type == "MESH") for k in K]
    for i in range(330):
        d = 15 + 95 * rs.uniform(0, 1) ** 1.25; a = rs.uniform(-.55, .55); x, y = math.sin(a) * d, math.cos(a) * d
        if (x + 8) ** 2 + (y - 46) ** 2 < 90 or abs(x - .25 * y + 3) < 1.1: continue
        link(bpy.data.objects.new("roof", M_[i % 9].data), None, (x, y, G + rs.uniform(-.3, .3)), (0, 0, .35 + rs.normal(0, .18) + (pi / 2 if i % 2 else 0)))
    t = temple(-8, 42, 1.0, .25); t.location.z = G; [(lambda c: setattr(c, "location", Vector((c.location.x, c.location.y, G + 4))))(dup("cypr2", lambda: ball(leafm((.030, .085, .028)), 1, n=14), (math.sin(a) * d, math.cos(a) * d, 0), None, (.7, .7, 2.9))) for a, d in zip(rs.uniform(-.5, .5, 60), rs.uniform(18, 90, 60))]
    mesh("plain", [(-160, 4, G), (160, 4, G), (160, 260, G), (-160, 260, G)], [(0, 1, 2, 3)], soil((.42, .33, .20)), False); hills(120, 12, 200, 4, (.27, .29, .17)); hills(165, 20, 260, 8, (.33, .38, .36)); [(pine(x, y, 8, i)) for i, (x, y) in enumerate(())]; return N_
def lowhouse_at(x, y, z, w, h, seed): 
    """Ochre town house with a tiled roof, shutters and a cornice."""
    r = random.Random(seed); m = plasterwall(r.choice(((.66, .42, .20), (.62, .30, .16), (.70, .56, .36), (.56, .36, .22)))); rt = rooft(); e = empty(None, (x, y, z), (0, 0, r.uniform(-.5, .5))); L = [box(m, w, w * .8, h, None, (0, 0, h / 2), None, .02)] + [patch(rt, lambda u, v: Vector((lerp(-w / 2 - .25, w / 2 + .25, u), q * lerp(0, w * .4 + .3, v), h + w * .16 * (1 - v) + .03 * abs(math.sin(u * 22 * pi)))), 90, 4, None, .05) for q in (-1, 1)] + [box(woodm((.13, .09, .06), 2, .7), .42, .05, .70, None, ((i + .5) * w / 3 - w / 2, -w * .4 - .01, zz), None, .01) for i in range(3) for zz in ([h * .32] if h < 3 else [h * .28, h * .68])]; j = join(L); j.parent = e; return e
# ================================================================= the tavern
def tavern():
    """Thermopolium at the edge of the Forum: Pompeian wall, sunken jars in the counter, lamps, an arch full of daylight."""
    sunset_sky((.45, .75, .55), 5.4, (1., .80, .56), (.12, .28, .55), (1., .80, .56), (.52, .62, .70), .9, .8, .014); BY = 2.2; fr = imgmat("frescom", "fresco.png", .82, bump=.35); H = (.62, 1.72, 0., 2.35)
    uvpatch(fr, lambda u, v: Vector((lerp(-3.4, .62, u), BY, lerp(0, 3.0, v))), 2, 2); uvpatch(fr, lambda u, v: Vector((lerp(1.72, 4.6, u), BY, lerp(0, 3.0, v))), 2, 2); st = trav((.60, .49, .36)); [setattr(o, "location", Vector((1.17, BY - .04, 0))) for o in archwall(st, 1.42, 3.0, .98, 2.28, .42)]; bm = woodm((.20, .115, .055), 1, .7, .6); join([box(bm, .16, 6., .20, None, (x, -.5, 2.98), None, .02) for x in (-2.4, -1.5, -.6, .3, 1.2, 2.1)] + [box(woodm((.26, .155, .08), 0, .75, .6), 7, 6, .05, None, (0, -.5, 3.11), None, 0)]); paving(-3.5, 3.5, -3., 2.6, 4)
    # street seen through the arch
    paving(-1, 5, 2.7, 9., 7); a = arcade(); [dup("arcade", a, (-1.2 + 2.3 * i, 11.5, 0)) for i in range(4)]; [cypress(x, y, h, i) for i, (x, y, h) in enumerate(((1.15, 8.6, 4.4), (3.6, 9.6, 5)))]; amphora(1.62, 3.3, 0, 1., .05, .4); hills(70, 12, 120, 3, (.24, .25, .13))
    # counter with jars
    cw = plasterwall((.58, .50, .40)); join([box(cw, 2.3, .56, .86, None, (-1.10, 1.50, .43), None, .015), box(st, 2.4, .64, .07, None, (-1.10, 1.50, .90), None, .015)]); dk = mat("jarin", (.03, .02, .014), .9); rim = mat("dolium", (.46, .22, .11), .7, vary=.5, vscale=9, bump=(40, .4)); [join([tube(rim, [(x + .15 * math.cos(q), 1.50 + .15 * math.sin(q), .945) for q in np.linspace(0, 6.283, 40)[:-1]], .024, closed=True, n=10), cyl(dk, .148, .006, None, (x, 1.50, .936), n=36)]) for x in (-1.85, -1.30, -.75)]
    sh = woodm((.25, .14, .065), 0, .6, .5); join([box(sh, 2.3, .26, .05, None, (-1.10, BY - .14, z), None, .008) for z in (1.62, 2.12)] + [box(sh, .05, .22, .16, None, (x, BY - .12, z - .10), None, .008) for x in (-2.0, -.2) for z in (1.62, 2.12)]); [amphora(x, BY - .16, 1.645, .44 + .05 * (i % 3), 0, i * 1.3) for i, x in enumerate((-2.1, -1.84, -1.60, -1.34, -.50, -.26))]; [pot2(x, BY - .16, z, k_, i) for i, (x, z, k_) in enumerate(((-1.05, 1.645, .8), (-.78, 1.645, .6), (-2.0, 2.145, .9), (-1.6, 2.145, .75), (-1.2, 2.145, .95), (-.7, 2.145, .7), (-.35, 2.145, .9)))]; bl = mat("bread", (.52, .27, .09), .85, vary=.7, vscale=12, bump=(30, .6), col2=(.74, .52, .28)); [ball(bl, 1, None, (x, 1.38 + .05 * (i % 2), .99), (0, 0, i), (.115, .115, .060), n=26, fn=lambda p: p * (1 - .10 * abs(math.cos(4 * math.atan2(p.y, p.x))) ** 8 * (p.z > 0))) for i, x in enumerate((-.38, -.14))]; basket(-1.55, .98, 0, .24, .26); pile(-1.55, .98, .22, .20, (.30, .035, .10), (.16, .02, .09), 70, .034, 4)
    gl = mat("garlic", (.78, .70, .56), .6, sss=.2); [[ball(gl, 1, None, (x + .038 * math.cos(j * 2.4), 1.15 + .038 * math.sin(j * 2.4), 2.66 - j * .062), None, (.050, .050, .052), n=20, fn=lambda p: Vector((p.x * (1 - .8 * ss(.25, 1., p.z)) * (1 - .08 * abs(math.cos(math.atan2(p.y, p.x) * 4))), p.y * (1 - .8 * ss(.25, 1., p.z)), p.z))) for j in range(7)] + [tube(mat("rope2", (.36, .25, .13), .9, bump=(150, .6)), [(x, 1.15, 2.9), (x, 1.15, 2.2)], .008, n=6)] for x in (-.10, -2.35)]
    for x, y, z in ((-.62, .72, 2.22), (-2.0, .5, 2.3)): br = BR(); join([lathe(smoothprof([(.001, 0), (.055, .005), (.085, .035), (.070, .055), (.02, .062)], 4), br, 32, loc=(x, y, z))] + [tube(br, [(x + .07 * math.cos(q), y + .07 * math.sin(q), z + .04), (x, y, z + .42)], .003, n=5) for q in (0, 2.1, 4.2)] + [tube(br, [(x, y, z + .42), (x, y, 2.9)], .004, n=5), tube(br, [(x, y - .07, z + .035), (x, y - .125, z + .045)], .016, n=10)]); ball(glow((1., .55, .16), 24.), 1, None, (x, y - .125, z + .085), None, (.010, .010, .028), n=12, fn=lambda p: p * (1 - .4 * max(0, p.z))); light("POINT", (x, y - .13, z + .10), 9, (1., .58, .25), .03)
    # the table in front
    T_ = woodm((.30, .165, .075), 0, .45, .16); L = [box(T_, 2.6, .185, .05, None, (0, -.52 + i * .19, TABLE - .025), (0, 0, .002 * (-1) ** i), .010) for i in range(5)] + [box(T_, .12, .74, .10, None, (x, -.14, TABLE - .10), None, .012) for x in (-.95, .95)] + [box(T_, .10, .10, TABLE - .1, None, (x, y, (TABLE - .1) / 2), None, .012) for x in (-.95, .95) for y in (-.42, .14)]; join(L)
    light("AREA", (1.2, BY - .2, 1.5), 60, (1., .84, .62), 1.0, target=(.2, 0, 1.2)); light("AREA", (-1.7, -1.9, 2.3), 62, (1., .76, .50), .9, target=(0, .2, 1.2)); light("AREA", (1.9, -1.8, 1.5), 20, (.66, .78, 1.), 1.3, target=(0, .2, 1.2)); return Motes(36, (-1.4, -1., .9), (1.5, 1.8, 2.4), .0013, (1., .86, .62), 1.1)
TABLE = .80
def goblet_(k=1.):
    """Big dented bronze goblet with a wine nobody should drink: murky, scummy, things float in it."""
    e = anim(empty()); g = NG("bronze", .32, metal=1.); c = g.mix(g.r(g.noise(5, 4), .35, .7), (.62, .36, .13), (.34, .17, .06)); vd = g.r(g.noise(6, 5), .60, .70); c = g.mix(vd, c, (.13, .30, .23)); g.bump(g.ma("ADD", g.noise(7, 2), g.ma("MULTIPLY", g.noise(60, 3), .3)), .4, .012); m = g.done(c, g.r(g.noise(20, 3), .3, .7, .22, .5), metal=g.ma("SUBTRACT", 1., g.ma("MULTIPLY", vd, .8)))
    R_ = .128; lathe(smoothprof([(.001, 0), (.085, 0), (.090, .010), (.060, .026), (.022, .050), (.020, .075), (.032, .088), (.020, .100), (.030, .112), (.085, .140), (.118, .190), (R_, .262), (R_ + .006, .285), (R_ + .010, .292), (R_ + .002, .296), (R_ - .006, .288), (R_ - .008, .262), (.100, .185), (.001, .150)], 5), m, 72, parent=e, cap=False); tube(m, [(.1235 * math.cos(a), .1235 * math.sin(a), .215 + .008 * math.cos(a * 16)) for a in np.linspace(0, 6.283, 130)[:-1]], .0045, e, closed=True, n=6); w = NG("wine", .07, coat=1., spec=.7); sw_ = w.noise(9, 5, None, 2.2); wc = w.mix(w.r(sw_, .38, .64), (.085, .012, .030), (.060, .050, .018)); sc = w.r(w.noise(15, 5, None, 1.2), .57, .66); wc = w.mix(w.ma("MULTIPLY", sc, .85), wc, (.30, .26, .12)); w.bump(w.ma("ADD", sc, w.ma("MULTIPLY", sw_, .5)), .35, .006); wm_ = w.done(wc, w.r(sc, 0, 1, .06, .5)); s = anim(empty(e, (0, 0, .262))); lathe([(R_ - .0075, 0), (R_ * .6, .0008), (.0005, .001)][::-1] and [(.0005, .001), (R_ * .6, .0008), (R_ - .0078, .003)], wm_, 60, parent=s, cap=False)
    rs = np.random.RandomState(7); bb = glassm((.62, .46, .30), .35, .02); P = [(r_ * math.cos(a), r_ * math.sin(a), .002) for r_, a in zip((R_ - .018) * np.sqrt(rs.uniform(.25, 1, 60)), rs.uniform(0, 6.28, 60))]; dots(bb, P, rs.uniform(.0025, .0095, 60), s, 12); e.scale = (k,) * 3; return e, s
def eggm():
    g = NG("eggshell", .42, sss=.25, coat=.1); c = g.mix(g.r(g.noise(5, 3), .35, .7), (.84, .77, .64), (.74, .64, .49)); c = g.mix(g.r(g.n("TexVoronoi", {"Vector": g.co, "Scale": 15}).outputs[0], .20, .12, 0, .5), c, (.40, .26, .14)); g.bump(g.noise(120, 2), .08, .003); return g.done(c)
def egg(k=1.): m = MATS.get("eggshell") or eggm(); return anim(ball(m, 1, None, None, None, None, n=44, fn=lambda p: Vector((p.x * .036 * (1 - .16 * p.z), p.y * .036 * (1 - .16 * p.z), p.z * .046)) * k))
def scroll_(W_=.62):
    """Papyrus on turned rods; set(L) lets a given length hang from the top roller, run down and spill along the ground."""
    e = anim(empty()); rod = woodm((.24, .115, .05), 0, .35, .4); br = BR(); join([tube(rod, [(-W_ / 2 - .07, 0, 0), (W_ / 2 + .07, 0, 0)], .016, e, n=14)] + [ball(br, 1, e, (q * (W_ / 2 + .085), 0, 0), None, (.030, .027, .027), n=18) for q in (-1, 1)] + [tube(mat("papr", (.76, .58, .33), .85), [(-W_ / 2, 0, 0), (W_ / 2, 0, 0)], .034, e, n=24)]); pm = imgmat("scrollm", "scroll.png", .86, bump=.25)
    def sheet_(zg, run=1.15, y0=-.036):
        """zg: height of the roller above the ground.  Returns set(k): k = 0 rolled up .. 1 fully unrolled."""
        dn = zg - .03; tot = dn + run; nu, nv = 22, 150
        def f(x, s_):
            u = x / W_ + .5; cv = .012 * math.sin(s_ * 5.) + .016 * (2 * u - 1) ** 2
            if s_ < dn - .18: return (x, y0 - .03 * math.sin(s_ / dn * pi) - cv, -s_)
            a = min(1., (s_ - dn + .18) / .28) * pi / 2; r_ = .178
            if s_ < dn + .10: return (x, y0 - r_ * (1 - math.cos(a)) - cv * math.cos(a), -(dn - .18) - r_ * math.sin(a) + .01 * math.sin(a) * abs(2 * u - 1))
            q = s_ - dn - .10; return (x + .10 * q * q, y0 - r_ - q, -(dn - .18) - r_ + .012 * abs(math.sin(q * 7)) + .03 * (2 * u - 1) ** 2 * abs(math.sin(q * 3)))
        S_ = [(1 - jv / (nv - 1)) * tot for jv in range(nv)]; XS = [(iu / (nu - 1) - .5) * W_ for iu in range(nu)]; full = np.array([f(x, s_) for s_ in S_ for x in XS]).reshape(nv, nu, 3); o = uvpatch(pm, lambda u, v: Vector(full[round(v * (nv - 1)), round(u * (nu - 1))]), nu, nv, e, .0016); g_ = anim(tube(mat("papr", (.76, .58, .33), .85), [(-W_ / 2, 0, 0), (W_ / 2, 0, 0)], 1., e, n=28)); g_.data.transform(Matrix.Identity(4)); g0 = np.empty(len(g_.data.vertices) * 3); g_.data.vertices.foreach_get("co", g0); g0 = g0.reshape(-1, 3)
        def set_(k):
            L = .10 + (tot - .10) * k; P = full.copy(); hid = np.array(S_) > L; end = np.array([f(x, L) for x in XS]); P[hid] = end[None]; o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); o.data.update(); rr = math.sqrt(.016 ** 2 + .0011 * (tot - L) * .9) + .016; m = end[nu // 2]; hang = L < dn - .1; g_.location = (end[:, 0].mean(), m[1] + (-rr * .6 if hang else 0), m[2] + (0 if hang else rr * .8)); g_.scale = (1, rr, rr)
        set_(1.); return set_
    return e, sheet_
