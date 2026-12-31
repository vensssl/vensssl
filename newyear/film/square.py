"""The one set of the film: an old town square on New Year's Eve.  Tree at (0,9), table on the right, whale lying behind the tree, houses all round."""
from legacy import *
from scipy.ndimage import gaussian_filter
SOCK = {}                      # name -> (setter)   values that change with time: bulbs, fireworks
def setv(n, v): SOCK[n].default_value = v
TX, TY = 0., 9.
WARM = (1., .60, .24)
def add_glow(key, col, es=1., name=None, core=None):
    """Light that adds to what is behind it: sparks, flames, fireworks.  Never leaves black geometry when it goes out."""
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); a = N("ShaderNodeAddShader"); v = N("ShaderNodeValue"); v.outputs[0].default_value = es
    nt.links.new(v.outputs[0], e.inputs[1]); nt.links.new(t.outputs[0], a.inputs[0]); nt.links.new(e.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], o.inputs[0]); MATS[key] = m
    if name: SOCK[name] = v.outputs[0]
    return m
@cached
def snowmat(key):
    """Deep dry snow: soft blue shade in the hollows, fine grain, a few crystals that catch the light."""
    g = NG(key, .62, sheen=.35); c = g.mix(g.r(g.noise(.9, 4), .35, .7), (.80, .85, .93), (.62, .70, .84)); v = g.n("TexVoronoi", {"Vector": g.co, "Scale": 46}); rc = g.n("SeparateColor", {0: v.outputs["Color"]}).outputs[0]; sp = g.ma("MULTIPLY", g.ma("GREATER_THAN", rc, .965), g.ma("LESS_THAN", v.outputs["Distance"], .16))
    g.bump(g.ma("ADD", g.ma("MULTIPLY", g.noise(9, 4), 1.), g.ma("MULTIPLY", g.noise(110, 2), .35)), .55, .022); return g.done(c, g.ma("SUBTRACT", .62, g.ma("MULTIPLY", sp, .45)), (1, .93, .80), g.ma("MULTIPLY", sp, .55))
def smat(n, c, **k): return mat("sq_" + n, c, k.pop("rough", .6), **k)
def gold(): return mat("sq_gold", (.95, .62, .18), .20, 1, bump=(40, .05))
RED, GRN, BLU, GLD, WHT = (.62, .025, .022), (.03, .24, .07), (.04, .13, .46), (.92, .56, .10), (.88, .86, .80)

# ================================================================= ground
FUSE = [Vector((*p, 0)) for p in smoothprof([(-.72, 1.74), (-.52, 2.12), (-.22, 2.30), (.35, 2.05), (.95, 2.55), (1.05, 3.6), (1.22, 4.9), (2.0, 6.0), (3.1, 6.9), (3.9, 7.9), (4.25, 8.75)], 10)]
def ground():
    X0, X1, Y0, Y1, st = -10.4, 10.4, -11., 8.2, .05; nx, ny = int((X1 - X0) / st) + 1, int((Y1 - Y0) / st) + 1; rs = np.random.RandomState(4); H = gaussian_filter(rs.normal(0, 1, (ny, nx)), 16); H = H / H.std() * .016 + (lambda q: q / q.std() * .007)(gaussian_filter(rs.normal(0, 1, (ny, nx)), 4)); xs, ys = np.linspace(X0, X1, nx), np.linspace(Y0, Y1, ny)
    def dent(x, y, a, L=.135, W=.055, d=.055):
        i0, i1 = np.searchsorted(xs, (x - .32, x + .32)); j0, j1 = np.searchsorted(ys, (y - .32, y + .32))
        if i1 - i0 < 3 or j1 - j0 < 3: return
        X, Y = np.meshgrid(xs[i0:i1] - x, ys[j0:j1] - y); u = X * math.sin(a) - Y * math.cos(a); v = X * math.cos(a) + Y * math.sin(a); r = np.sqrt((u / L) ** 2 + (v / W) ** 2); H[j0:j1, i0:i1] += -d * np.clip(1.25 - r, 0, 1) ** .6 * (r < 1.25) + .016 * np.exp(-((r - 1.55) / .28) ** 2)
    def trail(P, L=.135, W=.055, stride=.34, sp=.10):
        P = [Vector((*p, 0)) for p in smoothprof(P, 14)]; d = 0; k = 0
        for a, b in zip(P, P[1:]):
            d += (b - a).length
            if d > stride: d = 0; k += 1; h = math.atan2(b.x - a.x, -(b.y - a.y)); s_ = sp * (1 if k % 2 else -1); dent(b.x + math.cos(h) * s_, b.y + math.sin(h) * s_, h, L, W)
    for P, k in (([(-7.2, 5.0), (-6.4, 3.4), (-3.6, 2.2), (-.4, 1.0), (.2, 1.2)], .2), ([(-9, 1.0), (-5.5, .3), (-2.4, .6), (-1.9, 1.1)], .13), ([(8, 1.6), (5.6, 1.9), (3, 1.7), (1.2, 1.4), (-.5, .4), (-4, -1.2), (-8, -1.4)], .14), ([(8, 5.6), (5.8, 5.2), (3.4, 5.0), (1.8, 5.1)], .13), ([(-9, 6.1), (-5, 5.7), (-1.5, 5.3), (1.0, 5.4)], .13), ([(7, -5), (4, -2.4), (1.5, -.6), (.8, 1)], .14), ([(-8.6, 2.6), (-5.4, 2.0), (-4.3, 1.6)], .12), ([(2.5, -9), (2, -5), (.6, -2.6), (-1.6, -1.4), (-3.2, -.6)], .14), ([(9, -1.6), (5, -.9), (2.6, .3), (-.6, -.2), (-3, .8)], .13), ([(-.5, 4.6), (-2, 4.0), (-3.4, 3.4)], .13)): trail(P, k, k * .42, k * 2.6, k * .8)
    X, Y = np.meshgrid(xs, ys); PX = -2.8  # furrows ploughed by the plane
    for dx, w in ((-1.0, .13), (1.0, .13), (0, .07)): u = X - PX - dx; f = np.clip((Y + 4.45 - (3.3 if dx == 0 else 0)) / .15, 0, 1) * np.clip((9 - Y) / 6., 0, 1); H += f * (-.085 * np.exp(-(u / w) ** 4) + .050 * np.exp(-((abs(u) - w * 1.55) / .075) ** 2))
    F = np.array([(p.x, p.y) for p in FUSE]); from scipy.spatial import cKDTree
    d, _ = cKDTree(F).query(np.stack([X.ravel(), Y.ravel()], 1)); H -= .020 * np.exp(-(d.reshape(X.shape) / .05) ** 2)
    e = np.minimum(np.minimum(X - X0, X1 - X), np.minimum(Y - Y0, Y1 - Y)); H = H * np.clip(e / .5, 0, 1); V = np.stack([X, Y, H], 2).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1)); a = (j * nx + i).ravel(); mesh("ground", V.tolist(), np.stack([a, a + 1, a + 1 + nx, a + nx], 1).tolist(), snowmat())
    for x0, x1, y0, y1 in ((-60, X0, -30, 80), (X1, 60, -30, 80), (X0, X1, Y1, 80), (X0, X1, -30, Y0)): mesh("groundfar", [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)], snowmat(), False)
def mound(x, y, rx, ry, h, seed=0, z=-.03): return ball(snowmat(), 1, None, (x, y, z), None, (rx, ry, h), n=40, fn=lambda p: p * (1 + .16 * noise.noise(p * 2.2 + Vector((seed * 3.1, 0, 0)))))

# ================================================================= houses
def winlit(k=0): return shade(((1., .56, .20), (1., .66, .32), (1., .48, .16))[k % 3], (2.6, 2.0, 3.0)[k % 3])
PLA = [(.62, .33, .11), (.50, .17, .11), (.20, .33, .27), (.17, .25, .38), (.62, .50, .33), (.44, .23, .17), (.33, .36, .24)]
def oldhouse(x, y, w, h, seed=0, rz=0., kind=None):
    """Old-town merchant's house, gable to the square: plaster, shutters, lit windows, wreaths, snow on every ledge."""
    r = random.Random(seed * 7 + 1); c = PLA[seed % 7]; pl = plasterwall(c, tuple(q * .7 for q in c)); tr = plasterwall((.66, .62, .54)); sn = snowmat(); wd = woodm((.15, .070, .034), 2); dk = smat("dark", (.03, .035, .05), rough=.15, coat=.6); shc = paint(((.05, .16, .11), (.24, .035, .03), (.05, .10, .22))[seed % 3], .5, .5); gr = smat("fir", (.02, .085, .035), bump=(60, 1.)); kind = kind if kind is not None else seed % 2; A = []; rh = w * .72; dp = 6.
    B = lambda m, sx, sy, sz, X, Y, Z, rot=None, bev=0: A.append(box(m, sx, sy, sz, None, (X, Y, Z), rot, bev))
    B(pl, w, dp, h, 0, dp / 2, h / 2); A.append(mesh("gable", [(-w / 2, .0, h), (w / 2, .0, h), (0, .0, h + rh), (-w / 2, dp, h), (w / 2, dp, h), (0, dp, h + rh)], [(0, 1, 2), (5, 4, 3)], pl, False))
    L = math.hypot(w / 2, rh); an = math.atan2(rh, w / 2)
    for q in (-1, 1):  # roof slopes carry a thick wavy quilt of snow
        nx_, nz_ = math.sin(an) * q, math.cos(an)
        A.append(patch(sn, lambda u, v: Vector((q * (w / 2 + .28) * (1 - v) , lerp(-.42, dp, u), h - .28 * math.tan(an) + (rh + .28 * math.tan(an)) * v)) + Vector((nx_, 0, nz_)) * (.13 + .05 * math.sin(u * 17 + v * 5 + seed) + .05 * math.sin(v * 9)), 26, 14, None, .24)); A.append(patch(wd, lambda u, v: Vector((q * (w / 2 + .24) * (1 - v), lerp(-.34, dp, u), h - .24 * math.tan(an) + (rh + .24 * math.tan(an)) * v)), 2, 2, None, .10))
        for i in range(9): t = r.uniform(.02, .98); ln = r.uniform(.10, .34); A.append(lathe([(.0005, -ln), (.018, -ln * .4), (.03, 0)], mat("ice", (.72, .85, .98), .08, coat=1, alpha=.75), 6, loc=(q * (w / 2 + .27) * (1 - t), -.42, h - .28 * math.tan(an) + (rh + .28 * math.tan(an)) * t - .05), cap=False))
        A.append(dots(smat("eave", (1., .64, .26), emit=9.), [(q * (w / 2 + .20) * (1 - t), -.46, h - .20 * math.tan(an) + (rh + .20 * math.tan(an)) * t - .10 - .03 * math.sin(t * 60)) for t in np.linspace(.02, .98, int(L / .24))], .030, None, 5))
    if kind: [B(wd, .13, .10, L * .98, q * w / 4, -.03, h + rh / 2, (0, -q * (pi / 2 - an), 0)) for q in (-1, 1)]; [B(wd, .13, .08, h - 3.0, X, -.02, 3.0 + (h - 3.0) / 2) for X in (-w / 2 + .08, w / 2 - .08, 0)]
    B(tr, w + .16, .22, .16, 0, -.06, h - .02); B(sn, w + .14, .24, .09, 0, -.08, h + .10, None, .03); B(tr, w + .10, .20, .18, 0, -.05, 2.92); B(sn, w + .10, .24, .08, 0, -.07, 3.05, None, .03)
    def win(X, Z, ww, hh, lit, k):
        B(winlit(k) if lit else dk, ww, .05, hh, X, -.012, Z); [B(tr, .08, .10, hh + .12, X + q * (ww / 2 + .03), -.03, Z) for q in (-1, 1)]; B(tr, ww + .18, .12, .09, X, -.04, Z + hh / 2 + .04); B(tr, .045, .07, hh, X, -.03, Z); [B(tr, ww, .07, .04, X, -.03, Z + f * hh) for f in (-.17, .17)]; B(tr, ww + .24, .20, .07, X, -.09, Z - hh / 2 - .04); B(sn, ww + .22, .19, .09, X, -.10, Z - hh / 2 + .035, None, .035); [B(shc, ww * .46, .05, hh + .06, X + q * (ww * .74 + .07), -.035, Z, None, .012) for q in (-1, 1)]
        if r.random() < .5: A.append(tube(gr, [(X + (ww / 2 + .05) * t, -.17 + .02 * abs(t), Z - hh / 2 + .09 - .07 * (1 - t * t)) for t in np.linspace(-1, 1, 9)], .060, n=7)); A.append(dots(smat("berry", (.80, .02, .02), rough=.2, coat=1), [(X + ww * .5 * t, -.23, Z - hh / 2 + .09 - .07 * (1 - t * t)) for t in np.linspace(-.85, .85, 7)], .024, None, 6))
    nx = max(2, int(w / 1.75)); nf = max(1, int((h - 3.3) / 2.05))
    for j in range(nf):
        for i in range(nx): win(-w / 2 + w * (i + .5) / nx, 4.15 + j * 2.05, .74, 1.20, r.random() < .74, r.randrange(3))
    win(0, h + rh * .30, .74, 1.0, True, 1); A.append(ball(winlit(2), 1, None, (0, -.01, h + rh * .66), None, (.24, .04, .24), n=18)); A.append(tube(tr, [(.27 * math.cos(a), -.03, h + rh * .66 + .27 * math.sin(a)) for a in np.linspace(0, 6.28, 21)[:-1]], .045, closed=True, n=6))
    # ground floor: a shop window with goods, a door with a wreath
    D = w * .30 * (1 if seed % 2 else -1); S0 = -D * .62; sw_ = w * .52; B(winlit(1), sw_, .05, 1.65, S0, -.012, 1.48); [B(wd, .09, .14, 1.80, S0 + q * sw_ / 2, -.05, 1.48) for q in (-1, -.33, .33, 1)]; B(wd, sw_ + .16, .16, .10, S0, -.06, 2.33); B(wd, sw_ + .16, .24, .55, S0, -.05, .36)
    for i in range(7): X = S0 + sw_ * (i - 3) / 7.6; k = r.uniform(.12, .22); A.append(ball(smat("g%d" % (i % 4), (RED, GRN, GLD, WHT)[i % 4], rough=.3), 1, None, (X, -.10, .78 + k), None, (k * .8, .05, k), n=12))
    aw = cloth("aw%d" % (seed % 3), ((.52, .045, .035), (.045, .22, .12), (.06, .12, .34))[seed % 3], "cotton", stripes=(WHT, .9, .5) if 0 else None); A += [patch(aw, lambda u, v: Vector((S0 + (u - .5) * (sw_ + .3), -.10 - .85 * v, 2.72 - .42 * v)), 8, 3, None, .02), patch(sn, lambda u, v: Vector((S0 + (u - .5) * (sw_ + .3), -.12 - .80 * v, 2.80 - .38 * v + .035 * math.sin(u * 19 + seed))), 24, 5, None, .09)]
    B(wd, 1.0, .10, 2.15, D, -.03, 1.08, None, .02); B(tr, 1.24, .12, .14, D, -.04, 2.22); [B(tr, .12, .12, 2.2, D + q * .56, -.04, 1.1) for q in (-1, 1)]; B(winlit(0), .62, .05, .42, D, -.075, 1.78); wreath(D, -.13, 1.28, .24, A); B(sn, 1.5, .75, .14, D, -.35, .05, None, .06)
    [B(brk(), .5, .5, 1.3, q * w * .26, dp * .45, h + rh * .60 + .25) for q in ((1,) if seed % 2 else (-1,))]; q = 1 if seed % 2 else -1; B(sn, .62, .62, .2, q * w * .26, dp * .45, h + rh * .60 + .97, None, .08)
    o = join(A); o.location = (x, y, -.02); o.rotation_euler = (0, 0, rz); mv = Matrix.Rotation(rz, 3, "Z"); return o, Vector((x, y, 0)) + mv @ Vector((q * w * .26, dp * .45, h + rh * .60 + 1.2))
def brk(): return bricks((.26, .085, .05), (.17, .055, .035), soot=.7)
def wreath(x, y, z, r, A=None, parent=None, rot=None):
    g = smat("fir", (.02, .085, .035), bump=(60, 1.)); L = [tube(g, [(x + r * math.cos(a), y, z + r * math.sin(a)) for a in np.linspace(0, 6.283, 29)[:-1]], r * .30, closed=True, n=9), dots(smat("berry", (.80, .02, .02), rough=.2, coat=1), [(x + r * math.cos(a), y - r * .27, z + r * math.sin(a)) for a in np.linspace(0, 6.283, 10)[:-1]], r * .11, None, 7)]; bw = cloth("bow_red", RED, "satin"); L += [ball(bw, 1, None, (x + q * r * .30, y - r * .32, z - r), (0, q * .45, 0), (r * .30, r * .12, r * .19), n=14) for q in (-1, 1)] + [ball(bw, r * .12, None, (x, y - r * .38, z - r), n=10)] + [patch(bw, lambda u, v, q=q: Vector((x + q * r * (.08 + .25 * v) + (u - .5) * r * .22, y - r * .33, z - r * (1 + .75 * v))), 3, 6, None, .006) for q in (-1, 1)]
    if A is not None: A += L; return L
    o = join(L); 
    if parent: o.parent = parent
    return o
def townhall(x, y, h=15.):
    """Clock tower: brick, white corners, lit clock a minute before midnight, copper spire under snow."""
    b, tr, sn, co = brk(), plasterwall((.70, .66, .58)), snowmat(), smat("copper", (.10, .27, .22), rough=.5, vary=.5); A = []; B = lambda m, sx, sy, sz, X, Y, Z, bev=0: A.append(box(m, sx, sy, sz, None, (X, Y, Z), None, bev)); w = 3.6
    B(b, w, w, h, 0, 0, h / 2); [B(tr, .4, .4, h, q * w / 2, -w / 2, h / 2) for q in (-1, 1)]; [B(tr, w + .5, w + .5, .28, 0, 0, z) for z in (h * .42, h * .70, h)]; [B(sn, w + .44, w + .44, .16, 0, 0, z + .20, .06) for z in (h * .42, h * .70, h)]
    for z in (h * .30, h * .55, h * .62 + .0): [B(winlit(0), .5, .06, 1.1, X, -w / 2 - .02, z) for X in (-.8, .8)]; [B(tr, .72, .14, .10, X, -w / 2 - .05, z - .6) for X in (-.8, .8)]
    zc = h * .855; A += [ball(smat("clockf", (1., .86, .60), emit=1.7), 1, None, (0, -w / 2 - .06, zc), None, (1.22, .07, 1.22), n=48), tube(gold(), [(1.27 * math.cos(a), -w / 2 - .12, zc + 1.27 * math.sin(a)) for a in np.linspace(0, 6.283, 41)[:-1]], .09, closed=True, n=8)]; bk = smat("hand", (.012, .012, .016), rough=.4)
    for i in range(12): a = i * pi / 6; l_ = .26 if i % 3 == 0 else .15; A.append(box(bk, .055 if i % 3 else .08, .03, l_, None, (1.02 * math.sin(a), -w / 2 - .155, zc + 1.02 * math.cos(a)), (0, a, 0), 0))
    A.append(lathe([(w * .72, 0), (w * .40, 1.1), (w * .26, 2.6), (.05, 5.6)], co, 8, loc=(0, 0, h + .1), rot=(0, 0, pi / 8), smooth=False)); A.append(lathe([(w * .56, .72), (w * .43, 1.12), (w * .29, 2.6), (.10, 5.2), (.02, 5.7)], sn, 8, loc=(0, 0, h + .12), rot=(0, 0, pi / 8), smooth=False)); A.append(ball(gold(), .22, None, (0, 0, h + 5.8), n=16))
    o = join(A); o.location = (x, y, 0); hd = []
    for ln, wd_ in ((.92, .075), (.62, .11)): e = anim(empty(o, (0, -w / 2 - .19, zc))); box(bk, wd_, .035, ln, e, (0, 0, ln * .42), None, .01); hd.append(e)
    light("AREA", (x, y - w / 2 - 1.4, h * .80), 55, (1, .80, .52), 1.6, target=(x, y, h * .80))
    def clock(m): hd[0].rotation_euler = (0, -m * pi / 30 * -1, 0) if 0 else (0, m / 60 * 2 * pi, 0); hd[1].rotation_euler = (0, (11 + m / 60) / 12 * 2 * pi if m >= 0 else m / 720 * 2 * pi, 0)
    return clock

# ================================================================= the tree
def spray(seed):
    """One fir branch, a metre long: twig, side twigs, needles, a pillow of snow."""
    rs = np.random.RandomState(seed); bk = smat("bark", (.08, .045, .025), rough=.9); A = [tube(bk, [(0, 0, 0), (0, .5, .03), (0, 1., -.06)], .014, n=5, taper=lambda t: 1 - .6 * t)]; TW = [((0, 0, 0), (0, 1., -.05), .16)]
    for i in range(11): t = .10 + i * .083; q = 1 if i % 2 else -1; l = .44 * (1 - t * .62); a = Vector((0, t, .03 * math.sin(t * 3) - .03 * t)); b = a + Vector((q * l * .80, l * .62, -.05)); A.append(tube(bk, [a, b], .006, n=4)); TW.append((tuple(a), tuple(b), .13))
    P, D, Ln = [], [], []
    for a, b, l in TW:
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); n = int(230 * (b - a).length + 24)
        for t in rs.uniform(0, 1, n): v = Vector(rs.normal(0, 1, 3)); v = (v - d * v.dot(d)).normalized(); v.z = abs(v.z) * .55 + .05 if rs.rand() < .75 else v.z; P.append(a.lerp(b, t)); D.append((v * .85 + d * .75).normalized()); Ln.append(l * rs.uniform(.7, 1.1) * (1 - .35 * t))
    P, D, Ln = np.array(P), np.array(D), np.array(Ln); S_ = np.stack([P, P + D * Ln[:, None] * .5 + np.array([0, 0, .006]), P + D * Ln[:, None] * 1.0], 1); hm = furm((.022, .105, .040), 1.7); e = strands(S_, .0062, hm); g = [join(A), e]
    s = [ball(snowmat(), 1, None, (q * .10 * k, .30 + .22 * k, .055), (-.05, 0, q * -.5), (.085, .20 - .02 * k, .032), n=14, fn=lambda p: p * (1 + .25 * noise.noise(p * 2 + Vector((seed, 0, 0))))) for k, q in ((0, 1), (1, -1), (1.6, 1), (2.4, -1), (2.6, .4))]; g.append(join(s))
    for o in g: o.location = (0, 0, -900)
    return g
def treeR(z): return 3.05 * max(.02, 1 - (z - .55) / 8.75) ** .92
def tree_(dense=1.):
    rs = random.Random(3); SP = [spray(i) for i in range(4)]; lathe([(.34, 0), (.24, .9), (.18, 2)], smat("bark", (.08, .045, .025), rough=.9), 14, loc=(TX, TY, -.05)); lathe(smoothprof([(treeR(z) * .70, z - .1) for z in np.linspace(.75, 8.9, 14)], 3), smat("inner", (.006, .022, .010), rough=.95), 30, loc=(TX, TY, 0)); z = .72; k = 0
    while z < 9.0:
        R = treeR(z); n = max(4, int(2 * pi * R / .40 * dense)); s = lerp(1.12, .50, (z - .7) / 8.3)
        for i in range(n):
            a = 2 * pi * (i + .5 * (k % 2)) / n + rs.uniform(-.08, .08); r0 = max(0, R - .72 * s); rot = (rs.uniform(-.42, -.20), rs.uniform(-.15, .15), a - pi / 2); g = SP[rs.randrange(4)]
            [inst(o, None, (TX + r0 * math.cos(a), TY + r0 * math.sin(a), z + rs.uniform(-.05, .05)), rot, s * rs.uniform(.9, 1.12)) for o in g]
        z += lerp(.36, .22, (z - .7) / 8.3); k += 1
    p = lambda t, tn=9.5, off=.06, a0=0.: (lambda z, a: Vector((TX + (treeR(z) + off) * math.cos(a), TY + (treeR(z) + off) * math.sin(a), z)))(.72 + 8.1 * t ** .86, a0 - 2 * pi * tn * t ** .82)
    # the big spiral of bulbs: waits for the lever, then wakes up from the bottom to the top
    cab = smat("cable", (.01, .03, .015)); T = np.linspace(0, .995, 470); tube(cab, [p(t) - Vector((0, 0, .03)) for t in np.linspace(0, .995, 700)], .010, n=4); C = [(1., .55, .16), (1., .60, .22), (1., .10, .05), (1., .66, .28), (.12, .75, .22), (1., .58, .20), (.14, .35, 1.), (1., .60, .22)]
    b_, f_ = sph(1, 8, 6)
    for ci in range(8):
        V, F, ph = [], [], []
        for i in range(ci, len(T), 8): q = p(T[i]); k0 = len(V); V += [q + Vector((v.x, v.y, v.z * 1.45)) * .046 for v in b_]; F += [tuple(j + k0 for j in g) for g in f_]; ph += [T[i]] * len(b_)
        key = "spiral%d" % ci; g = NG(key, .2, coat=1); at = g.n("Attribute", attribute_name="ph").outputs["Fac"]; v = g.n("Value"); SOCK[key] = v.outputs[0]; on = g.r(g.ma("SUBTRACT", v.outputs[0], at), 0, .02); fl = g.r(g.ma("ABSOLUTE", g.ma("SUBTRACT", g.ma("SUBTRACT", v.outputs[0], .01), at)), .05, 0, 0, 1.6); m = g.done(tuple(x * .25 for x in C[ci]), None, C[ci], g.ma("ADD", .06, g.ma("MULTIPLY", on, g.ma("MULTIPLY", g.ma("ADD", 1., fl), 15.)))); o = mesh("bulbs", V, F, m); o.data.attributes.new("ph", "FLOAT", "POINT").data.foreach_set("value", ph)
    # warm fairy lights that are always on
    pts = []; 
    for i in range(330): z = .8 + 8.0 * rs.random() ** 1.35; a = rs.uniform(0, 6.283); R = treeR(z) + rs.uniform(-.10, .10); pts.append((TX + R * math.cos(a), TY + R * math.sin(a), z))
    dots(smat("fairy", (1., .62, .24), emit=13.), pts, .021, None, 5)
    # beads, glass balls, bows
    B_ = [ball(mat("bb%d" % i, c, r_, me, coat=1), 1, None, (0, 0, -900), n=22) for i, (c, r_, me) in enumerate((((.75, .02, .02), .10, .7), ((.95, .60, .16), .12, 1), ((.05, .16, .55), .10, .7), ((.03, .35, .12), .12, .7), ((.80, .80, .84), .10, 1), ((.55, .06, .30), .12, .7)))]; cp = lathe([(.25, 0), (.25, .2), (.1, .3)], gold(), 10, loc=(0, 0, -900))
    for i in range(150): z = .75 + 7.8 * rs.random() ** 1.4; a = rs.uniform(0, 6.283); k_ = lerp(.150, .075, z / 9) * rs.uniform(.75, 1.15); R = treeR(z) + .03; q = (TX + R * math.cos(a), TY + R * math.sin(a), z - .10); inst(B_[rs.randrange(6)], None, q, None, k_); inst(cp, None, (q[0], q[1], q[2] + k_ * .93), None, k_)
    for s_ in (0, 1): P = [p(t, 5.5, .10, s_ * pi + 1) + Vector((0, 0, -.12 * abs(math.sin(t * 70)))) for t in np.linspace(.0, .97, 620)]; (dots(gold(), P, .026, None, 5) if s_ else tube(mat("tinsel", (.80, .03, .03), .28, .6, bump=(220, 1.)), P, .034, n=6))
    # the star
    g = NG("star", .16, 1); v = g.n("Value"); SOCK["star"] = v.outputs[0]; m = g.done((1., .66, .18), None, (1., .56, .14), v.outputs[0]); V = [(0, -.13, 0), (0, .13, 0)] + [((.62 if i % 2 == 0 else .25) * math.sin(i * pi / 5), 0, (.62 if i % 2 == 0 else .25) * math.cos(i * pi / 5)) for i in range(10)]; F = [(0, 2 + (i + 1) % 10, 2 + i) for i in range(10)] + [(1, 2 + i, 2 + (i + 1) % 10) for i in range(10)]; mesh("star", V, F, m, False, None, (TX, TY, 9.72)); hl = ghost(ball(add_glow("starhalo_", (1, .55, .16), .0, "halo"), 1.0, None, (TX, TY + .3, 9.72), n=20)); hl.data.materials[0] = halom((1., .55, .18), "halo", 2.6)
    lts = [light("POINT", (TX + 3.5 * math.cos(a), TY + 3.5 * math.sin(a), z), 0, WARM, .5) for a, z in ((-1.57, 1.5), (-.6, 1.9), (-2.55, 1.9), (-1.57, 4.4), (-1.0, 7.0))]
    return lts
def halom(col, name, power=2.5):
    k = "halo" + name
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); a = N("ShaderNodeAddShader"); w = N("ShaderNodeLayerWeight"); w.inputs[0].default_value = .5; i = N("ShaderNodeMath"); i.operation = "SUBTRACT"; i.inputs[0].default_value = 1; p = N("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = power; v = N("ShaderNodeValue"); v.outputs[0].default_value = .5; q = N("ShaderNodeMath"); q.operation = "MULTIPLY"; K = nt.links.new
    K(w.outputs["Facing"], i.inputs[1]); K(i.outputs[0], p.inputs[0]); K(p.outputs[0], q.inputs[0]); K(v.outputs[0], q.inputs[1]); K(q.outputs[0], e.inputs[1]); K(t.outputs[0], a.inputs[0]); K(e.outputs[0], a.inputs[1]); K(a.outputs[0], o.inputs[0]); SOCK[name] = v.outputs[0]; MATS[k] = m; return m
def present(x, y, z, sx, sy, sz, c, rc, rz=0., parent=None):
    m = cloth("pr%s" % (c,), c, "satin"); r = cloth("rb%s" % (rc,), rc, "satin"); w = .16 * min(sx, sy); L = [box(m, sx, sy, sz, None, (0, 0, sz / 2), None, .008), box(m, sx * 1.05, sy * 1.05, sz * .20, None, (0, 0, sz * .91), None, .006), box(r, w, sy * 1.07, sz * 1.03, None, (0, 0, sz * .515), None, .003), box(r, sx * 1.07, w, sz * 1.035, None, (0, 0, sz * .515), None, .003)]; k = min(sx, sy) * .30
    for a in (.5, 2.1, 3.6, 5.2): L.append(tube(r, [Vector((math.cos(a) * k * u, math.sin(a) * k * u, sz * 1.02 + k * .75 * math.sin(v * pi))) for v, u in ((0, 0), (.25, .45), (.55, .95), (.8, .8), (1., .1))], k * .22, n=8, flat=.45))
    L.append(ball(r, k * .24, None, (0, 0, sz * 1.02 + k * .14), n=10)); o = join(L); o.location = (x, y, z); o.rotation_euler = (0, 0, rz)
    if parent: o.parent = parent
    return o
PC = [(RED, GLD), (GRN, RED), (BLU, WHT), (GLD, RED), (WHT, RED), ((.36, .05, .30), GLD), ((.05, .32, .34), WHT)]
def presents():
    rs = random.Random(8)
    for i in range(24): a = -pi / 2 + rs.uniform(-1.35, 1.35); R = rs.uniform(2.35, 3.25); s = rs.uniform(.28, .56); c, r = PC[i % 7]; present(TX + R * math.cos(a), TY + R * math.sin(a), -.03, s, s * rs.uniform(.7, 1.1), s * rs.uniform(.55, 1.05), c, r, rs.uniform(0, 3))
    for x, y, s, i in ((-2.62, 3.05, .42, 3), (-2.2, 3.2, .30, 0), (6.35, 3.2, .5, 1), (6.3, 3.75, .36, 4), (5.9, 2.85, .30, 2)): present(x, y, -.02, s, s * .9, s * .75, *PC[i], rs.uniform(0, 3))

# ================================================================= the party table
TBX0, TBX1, TBY0, TBY1, TBZ = 1.62, 5.72, 3.05, 4.05, .84
def table():
    cx, cy, W, D = (TBX0 + TBX1) / 2, (TBY0 + TBY1) / 2, TBX1 - TBX0, TBY1 - TBY0; wh = mat("tcl", (.88, .84, .77), .72, sheen=.5, bump=(210, .25)); rd = cloth("trun", (.50, .020, .022), "satin", (.36, .012, .015)); A = []
    v = []; N = 260; per = [(lerp(-W / 2, W / 2, t), -D / 2) for t in np.linspace(0, 1, 90)[:-1]] + [(W / 2, lerp(-D / 2, D / 2, t)) for t in np.linspace(0, 1, 30)[:-1]] + [(lerp(W / 2, -W / 2, t), D / 2) for t in np.linspace(0, 1, 90)[:-1]] + [(-W / 2, lerp(D / 2, -D / 2, t)) for t in np.linspace(0, 1, 30)[:-1]]; n = len(per)
    for j, (dz, o) in enumerate(((0, 0), (-.02, .012), (-.10, .02), (-.24, .032), (-.40, .042), (-.56, .05), (-.60, .05))):
        for i, (x, y) in enumerate(per): k = clamp(j / 5) * .030 * math.sin(i * .62 + math.sin(i * .17) * 2); s_ = Vector((x / (W / 2), y / (D / 2), 0)); a = Vector((s_.x if abs(s_.x) > .999 else 0, s_.y if abs(s_.y) > .999 else 0, 0)); v.append((cx + x + a.x * (o + k), cy + y + a.y * (o + k), TBZ + dz - (.045 * abs(math.sin(i * .105)) if j == 6 else 0)))
    f = [(j * n + (i + 1) % n, j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n) for j in range(6) for i in range(n)] + [tuple(range(n))]; mesh("cloth", v, f, wh).modifiers.new("s", "SOLIDIFY").thickness = .006; box(rd, W * .985, .36, .006, None, (cx, cy, TBZ + .004), None, 0); wd = woodm((.15, .07, .034), 2); [box(wd, .09, .09, TBZ - .06, None, (cx + q * (W / 2 - .2), cy + k * (D / 2 - .15), (TBZ - .06) / 2), None, .01) for q in (-1, 1) for k in (-1, 1)]
    # swags of fir with lights and bows along the front
    g = smat("fir", (.02, .085, .035), bump=(60, 1.)); fm = furm((.022, .105, .040), 1.7); rs = np.random.RandomState(3); LP = []
    for s_ in range(4):
        x0, x1 = TBX0 + W * s_ / 4, TBX0 + W * (s_ + 1) / 4; P = [Vector((lerp(x0, x1, t), TBY0 - .075, TBZ - .055 - .20 * 4 * t * (1 - t))) for t in np.linspace(0, 1, 17)]; tube(g, P, .034, n=8); i = rs.randint(0, 16, 1500); q = np.array([tuple(P[a].lerp(P[a + 1], b)) for a, b in zip(i, rs.uniform(0, 1, 1500))]); d = rs.normal(0, 1, (1500, 3)); d[:, 1] = -abs(d[:, 1]); d /= np.linalg.norm(d, axis=1)[:, None]; fur(q, d, .075, fm, None, s_, .0030, 4, .1, sag=0); LP += [P[k] + Vector((0, -.055, -.01)) for k in range(1, 16, 2)]
    dots(smat("fairy", (1., .62, .24), emit=13.), LP, .013, None, 6); bw = cloth("bow_red", RED, "satin")
    for k in range(5): x = TBX0 + W * k / 4; join([ball(bw, 1, None, (x + q * .062, TBY0 - .12, TBZ - .05), (0, q * .4, 0), (.066, .030, .042), n=14) for q in (-1, 1)] + [ball(bw, .026, None, (x, TBY0 - .145, TBZ - .05), n=10)] + [patch(bw, lambda u, v, q=q: Vector((x + q * (.02 + .06 * v) + (u - .5) * .05, TBY0 - .125, TBZ - .06 - .20 * v)), 3, 6, None, .004) for q in (-1, 1)])
    Z = TBZ + .006; cer = mat("cer", (.86, .84, .80), .15, coat=1); gl = glassm((.93, .97, .98), .16, .02); brn = mat("cookie", (.42, .19, .07), .8, bump=(60, .4), vary=.4); ic = mat("icing", (.92, .90, .86), .45, sheen=.2); plate = lambda x, y, r, z=Z: lathe(smoothprof([(.001, .004), (r * .6, .004), (r * .95, .018), (r, .026), (r * .97, .024), (r * .6, .010), (.001, .010)], 3), cer, 36, loc=(x, y, z), cap=False)
    # gingerbread house
    def ginger(x, y, k, rz):
        e = empty(None, (x, y, Z), (0, 0, rz)); L = [box(brn, .30 * k, .24 * k, .20 * k, e, (0, 0, .10 * k), None, .008), mesh("gg", [(-.15 * k, q * .12 * k, .2 * k) for q in (-1, 1)] + [(.15 * k, q * .12 * k, .2 * k) for q in (-1, 1)] + [(0, q * .12 * k, .36 * k) for q in (-1, 1)], [(0, 2, 4), (3, 1, 5), (0, 4, 5, 1), (2, 3, 5, 4)], brn, False, e)]
        for q in (-1, 1): L += [box(ic, .245 * k, .30 * k, .022 * k, e, (q * .088 * k, 0, .285 * k), (0, q * .815, 0), .01)] + [ball(smat("cd%d" % (i % 4), (RED, GRN, GLD, (.7, .1, .4))[i % 4], rough=.2, coat=1), .015 * k, e, (q * (.03 + .045 * (i // 3)) * k, (-.09 + .09 * (i % 3)) * k, (.352 - .048 * (i // 3)) * k), n=8) for i in range(9)] + [box(ic, .05 * k, .008, .06 * k, e, (q * .085 * k, -.122 * k, .12 * k), None, .002)]
        L += [box(smat("cd0", RED, rough=.2, coat=1), .065 * k, .012, .11 * k, e, (0, -.122 * k, .058 * k), None, .003)] + [tube(ic, [(-.15 * k, -.123 * k, .20 * k), (0, -.123 * k, .355 * k), (.15 * k, -.123 * k, .20 * k)], .009 * k, e, n=6)]; join(L)
    ginger(TBX0 + 1.02, 3.72, 1.15, .1); ginger(5.05, 3.75, 1.0, -.25)
    # candelabra
    fl = add_glow("flame", (1., .50, .12), 9.); wx = mat("wax", (.88, .80, .64), .5, sss=.0)
    for x, y in ((3.30, 3.72), (4.55, 3.76)):
        L = [lathe(smoothprof([(.075, 0), (.06, .015), (.018, .04), (.014, .16), (.022, .19), (.012, .22), (.012, .36)], 4), gold(), 20, loc=(x, y, Z))] + [tube(gold(), [(x + q * .12 * t, y, Z + .20 + .10 * t * t - .05 * math.sin(t * pi)) for t in np.linspace(0, 1, 9)], .008, n=7) for q in (-1, 1)]; C = [(x, y, Z + .36), (x - .12, y, Z + .30), (x + .12, y, Z + .30)]; L += [lathe([(.024, 0), (.030, .012)], gold(), 14, loc=c) for c in C] + [cyl(wx, .012, .15, None, c, n=12) for c in C]; join(L); [ghost(lathe(smoothprof([(.0005, 0), (.010, .012), (.007, .030), (.0005, .052)], 4), fl, 10, loc=(c[0], c[1], c[2] + .155), cap=False)) for c in C]
    # cookies, cupcakes, oranges, a tower of cream puffs, candy canes, crackers, glasses, bottles
    r = random.Random(5); plate(2.98, 3.32, .17); [lathe(smoothprof([(.001, 0), (.040, 0), (.044, .008), (.036, .015), (.001, .016)], 2), brn, 14, loc=(2.98 + .075 * math.cos(a) * (i % 6 > 0), 3.32 + .075 * math.sin(a) * (i % 6 > 0), Z + .022 + .014 * (i // 6) + .004 * (i % 2)), rot=(r.uniform(-.15, .15), r.uniform(-.15, .15), 0)) for i, a in enumerate(np.linspace(0, 12.56, 14))]
    for t, (rr, n) in enumerate(((.20, 9), (.13, 6), (.07, 3))):
        zt = Z + .015 + .125 * t; lathe([(rr + .03, 0), (rr + .036, .008), (.001, .010)], cer, 36, loc=(4.02, 3.62, zt)); [cyl(cer, .012, .115, None, (4.02, 3.62, zt), n=10)]
        for i in range(n): a = 2 * pi * i / n; c = (4.02 + rr * .86 * math.cos(a), 3.62 + rr * .86 * math.sin(a), zt + .010); join([lathe([(.022, 0), (.031, .034)], smat("cup%d" % (i % 3), (RED, GRN, WHT)[i % 3]), 14, loc=c), lathe(smoothprof([(.035, .033), (.034, .048), (.020, .064), (.001, .078)], 3), mat("cream%d" % (i % 2), ((.90, .86, .78), (.88, .42, .46))[i % 2], .5), 14, loc=c, fn=lambda p, a_: Vector((p.x * (1 + .10 * math.sin(a_ * 6 + p.z * 90)), p.y * (1 + .10 * math.sin(a_ * 6 + p.z * 90)), p.z))), ball(smat("berry", (.80, .02, .02), rough=.2, coat=1), .011, None, (c[0], c[1], c[2] + .082), n=8)])
    pf = mat("puff", (.66, .36, .12), .4, bump=(30, .4), vary=.4)
    for j in range(7): R = .125 * (1 - j / 7.3); n = max(1, int(2 * pi * R / .052)); [ball(pf, .030, None, (5.42 + R * math.cos(a), 3.42 + R * math.sin(a), Z + .035 + j * .044), n=12) for a in np.linspace(0, 2 * pi, n + 1)[:-1] + j]
    plate(5.42, 3.42, .19); org = mat("orange", (.90, .33, .02), .45, bump=(120, .3), coat=.2); bowl(3.62, 3.30, Z, .13, (.08, .20, .36)); [ball(org, .042, None, (3.62 + .066 * math.cos(a) * (i < 6), 3.30 + .066 * math.sin(a) * (i < 6), Z + .115 + .05 * (i >= 6)), n=16) for i, a in enumerate(np.linspace(0, 6.283, 7))]
    cw = cloth("cane", WHT, "satin", stripes=((.72, .02, .02), .05, .5)); jar = (4.78, 3.30); lathe([(.052, .002), (.056, .01), (.056, .15), (.053, .15), (.053, .012), (.001, .010)], gl, 24, loc=(*jar, Z), cap=False)
    for i in range(6): a = i * 1.05; b = Vector((jar[0] + .025 * math.cos(a), jar[1] + .025 * math.sin(a), Z + .015)); d = Vector((math.cos(a) * .10, math.sin(a) * .10, 1)).normalized(); o = Vector((math.cos(a + 1), math.sin(a + 1), 0)); tube(cw, [b, b + d * .12, b + d * .22, b + d * .255 + o * .012, b + d * .262 + o * .034, b + d * .235 + o * .052], .0085, n=8)
    for x, y in ((2.62, 3.18), (3.28, 3.17), (4.28, 3.18), (4.42, 3.30), (2.75, 3.92), (3.75, 3.93), (5.15, 3.20), (5.02, 3.24)): lathe(smoothprof([(.030, 0), (.028, .004), (.005, .010), (.004, .070), (.020, .085), (.026, .130), (.022, .175), (.021, .175), (.024, .130), (.018, .089), (.001, .080)], 3), gl, 18, loc=(x, y, Z), cap=False); lathe([(.001, .082), (.018, .089), (.0245, .130), (.024, .150), (.001, .150)], mat("fizz", (.90, .62, .18), .1, coat=1, emit=.12), 14, loc=(x, y, Z), cap=False)
    for x, y, c in ((2.80, 3.62, (.02, .10, .045)), (4.92, 3.58, (.10, .015, .02)), (3.02, 3.86, (.02, .10, .045))): lathe(smoothprof([(.042, 0), (.045, .01), (.045, .17), (.034, .22), (.016, .26), (.015, .31)], 4), mat("btl%s" % (c,), c, .06, coat=1), 24, loc=(x, y, Z)); lathe([(.017, .24), (.0185, .27), (.0185, .325), (.001, .33)], gold(), 16, loc=(x, y, Z)); lathe([(.0456, .05), (.0456, .13)], mat("blab", (.82, .74, .52), .7), 20, loc=(x, y, Z), cap=False)
    for i, (x, y) in enumerate(((3.05, 3.13), (3.92, 3.16), (4.62, 3.12), (5.55, 3.15))): m = cloth("crk%d" % (i % 3), (RED, GRN, GLD)[i % 3], "satin"); lathe([(.022, -.10), (.012, -.062), (.020, -.055), (.020, .055), (.012, .062), (.022, .10)], m, 14, loc=(x, y, Z + .022), rot=(0, pi / 2, .2 * (i - 1)))
    # the empty stand where the cake used to be
    lathe(smoothprof([(.09, 0), (.08, .012), (.022, .03), (.02, .11), (.06, .135), (.27, .145), (.275, .160), (.001, .156)], 3), cer, 44, loc=(4.02 - 1.32 + .0, 3.55, Z)) if 0 else None
    # punch bowl
    px, py = PUNCH; lathe(smoothprof([(.10, 0), (.105, .012), (.06, .03), (.13, .06), (.215, .13), (.245, .215), (.255, .225), (.236, .215), (.205, .135), (.12, .068), (.001, .062)], 4), gl, 56, loc=(px, py, Z), cap=False); lathe([(.001, .185), (.2335, .185)], mat("punch", (.55, .015, .02), .05, coat=1), 48, loc=(px, py, Z), cap=False); lathe(smoothprof([(.14, .068), (.205, .137), (.233, .185)], 3), mat("punch2", (.42, .012, .016), .1, coat=1), 48, loc=(px, py, Z), cap=False)
    [lathe([(.001, 0), (.036, 0), (.036, .006), (.001, .006)], org, 16, loc=(px + .17 * math.cos(a), py + .17 * math.sin(a), Z + .184)) for a in (.4, 2.0, 3.0, 5.3)]
PUNCH = (2.05, 3.42)
def cake():
    """Three tiers, strawberries, a gold 2027 on top.  Origin: middle of the board."""
    e = anim(empty()); ic = mat("icing", (.92, .90, .86), .45, sheen=.2); pk = mat("icingp", (.86, .30, .34), .45); st = mat("straw", (.75, .025, .02), .25, coat=.8, bump=(70, .5)); L = [box(woodm((.23, .105, .045), 0), 1.08, .40, .034, e, (0, 0, 0), None, .012)]; L += [lathe([(.205, 0), (.21, .006), (.001, .010)], gold(), 40, parent=e, loc=(0, 0, .018))]; z = .026
    for R, h in ((.185, .145), (.135, .125), (.085, .11)):
        L.append(lathe(smoothprof([(R, 0), (R, h * .5), (R, h - .02), (R - .02, h), (.001, h)], 3), ic, 48, parent=e, loc=(0, 0, z))); L += [ball(pk, .0165, e, (R * math.cos(a), R * math.sin(a), z + .010), n=8) for a in np.linspace(0, 6.283, int(R * 175))]
        L.append(lathe([(R + .003, h - .012), (R + .008, h - .002), (R * .96, h + .006)], pk, 60, parent=e, loc=(0, 0, z), cap=False, fn=lambda p, a: Vector((p.x, p.y, p.z - .028 * max(0, math.sin(a * 9)) * (p.z < h))))); z += h; L += [ball(st, 1, e, ((R - .026) * math.cos(a), (R - .026) * math.sin(a), z + .018), None, (.017, .017, .023), n=10, fn=lambda p: Vector((p.x * (1 - .35 * p.z), p.y * (1 - .35 * p.z), p.z))) for a in np.linspace(0, 6.283, int(R * 62) + 1)[:-1]]
    join(L); t = tomesh(text("2027", gold(), .115, font="caption.ttf", ext=.007)); t.parent = e; t.rotation_euler = (pi / 2, 0, 0); t.location = (0, 0, z + .055); [cyl(gold(), .003, .04, e, (x, 0, z - .005), n=6) for x in (-.09, .09)]; return e

# ================================================================= street furniture
def lantern(x, y, h=3.1, e=130, z=0., wr=True):
    m = metal((.028, .040, .040), .45, .3); lm = shade((1., .60, .24), 9.); Z = z + h; L = [lathe(smoothprof([(.17, 0), (.17, .10), (.10, .18), (.075, .5), (.055, .62), (.045, h - .1), (.075, h - .04), (.06, h)], 4), m, 16, loc=(x, y, z)), lathe([(.10, 0), (.17, .40)], lm, 6, loc=(x, y, Z + .04), smooth=False, cap=False), lathe([(.24, .40), (.20, .46), (.07, .62), (.02, .72)], m, 6, loc=(x, y, Z + .02), smooth=False), lathe([(.11, 0), (.10, .05)], m, 6, loc=(x, y, Z), smooth=False), lathe(smoothprof([(.245, .43), (.22, .53), (.12, .66), (.001, .76)], 4), snowmat(), 20, loc=(x, y, Z + .02))]
    L += [tube(m, [(x + .105 * math.cos(a), y + .105 * math.sin(a), Z + .04), (x + .175 * math.cos(a), y + .175 * math.sin(a), Z + .43)], .010, n=5) for a in np.arange(6) * pi / 3]
    if wr: wreath(x, y - .10, Z - .55, .20, L)
    j = join(L); j.visible_shadow = False; light("POINT", (x, y, Z + .24), e, (1, .58, .25), .12); ghost(ball(halom((1., .55, .20), "lamphalo", 3.2), .55, None, (x, y, Z + .24), n=20)); SOCK["lamphalo"].default_value = .32; mound(x, y, .42, .42, .16, x)
def festoon(a, b, sag=.7, n=22):
    a, b = Vector(a), Vector(b); P = [a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, 40)]; tube(smat("cable", (.01, .03, .015)), P, .009, n=4); dots(smat("fest", (1., .62, .26), emit=16.), [a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t) + .06)) for t in np.linspace(.02, .98, n)], .038, None, 6)
def pennants(a, b, sag=.35, n=14): bunting(a, b, sag, n)
WX0, WX1, WY, WZT = -9.6, -5.3, 5.5, 1.92
def stonewall():
    """Low square wall with a thick cap of snow, ivy and a string of lamps."""
    w_ = rockwall(WX0, WX1, WZT - .18, WY, .34, 3, bulge=.12); [setattr(sl, 'material', rock((.27, .27, .30), .25)) for o_ in stage().objects if o_.type == 'MESH' for sl in o_.material_slots if sl.material and sl.material.name.startswith('rock')]; sn = snowmat(); patch(sn, lambda u, v: Vector((lerp(WX0 - .08, WX1 + .10, u), WY - .12 + .56 * v, WZT - .15 + .15 * math.sin(clamp(v, .04, .96) * pi) ** .45 + .022 * math.sin(u * 31) * math.sin(v * pi))), 90, 14); box(sn, WX1 - WX0 + .1, .5, .12, None, ((WX0 + WX1) / 2, WY + .16, WZT - .20), None, .04)
    for i, x in enumerate(np.linspace(WX0, WX1, 9)): mound(x, WY - .28, .62, .36, .22 + .10 * (i % 3), i)
    dots(smat("fairy", (1., .62, .24), emit=13.), [(x, WY - .20, WZT - .34 - .10 * abs(math.sin((x - WX0) * 2.2))) for x in np.arange(WX0, WX1, .14)], .020, None, 5); g = smat("fir", (.02, .085, .035), bump=(60, 1.)); tube(g, [(x, WY - .16, WZT - .32 - .10 * abs(math.sin((x - WX0) * 2.2))) for x in np.arange(WX0, WX1, .10)], .040, n=7)
def smoke(P):
    B = []; m = softm((.36, .40, .52), .13, 2.2)
    for i, p in enumerate(P):
        for k in range(5): B.append((anim(ghost(ball(m, 1, None, (0, 0, -9), n=14))), p, k / 5 + i * .37))
    def f(t):
        for o, p, ph in B: q = (t * .10 + ph) % 1; o.location = (p.x + 1.3 * q + .2 * math.sin(q * 9 + ph * 5), p.y, p.z + 2.8 * q); o.scale = (.22 + .75 * q,) * 3 if q < .92 else (.9 * (1 - q) / .08,) * 3
    LIFE.append(f)
def sleigh(x, y, rz):
    rd = paint((.50, .025, .02), .3, .3, .16); L = []
    for q in (-1, 1): L.append(tube(gold(), [(q * .42, 1.0, .08), (q * .42, .2, .05), (q * .42, -.9, .05), (q * .42, -1.25, .22), (q * .42, -1.22, .50), (q * .42, -1.02, .46)], .028, n=8)); L += [tube(gold(), [(q * .42, yy, .06), (q * .38, yy, .36)], .018, n=6) for yy in (-.55, .1, .7)]; L.append(patch(rd, lambda u, v, q=q: Vector((q * (.42 + .06 * v), lerp(-.85, .95, u), .36 + v * (.30 + .42 * u ** 2))), 16, 6, None, .03))
    L += [box(rd, .84, 1.8, .06, None, (0, .05, .36), None, .01), box(rd, .92, .06, .72, None, (0, .95, .72), None, .02)]; o = join(L); o.location = (x, y, -.03); o.rotation_euler = (0, 0, rz); r = random.Random(3); [present(r.uniform(-.22, .22), -.5 + .26 * i, .40 + .22 * (i % 2), .34, .30, .30, *PC[i % 7], r.uniform(0, 2), o) for i in range(5)]
def snowman(x, y, rz=0.):
    e = empty(None, (x, y, -.05), (0, 0, rz)); sn = snowmat(); [ball(sn, r, e, (0, 0, z), n=32, fn=lambda p: p * (1 + .06 * noise.noise(p * 5 + Vector((z, 0, 0))))) for r, z in ((.40, .34), (.29, .88), (.21, 1.28))]; bk = smat("coal", (.012, .012, .014), rough=.6); [ball(bk, .022, e, (q * .075, -.19, 1.33), n=8) for q in (-1, 1)]; [ball(bk, .026, e, (0, -.285 + .02 * i, .80 + .10 * i), n=8) for i in range(3)]; tube(smat("carrot", (.90, .28, .02)), [(0, -.18, 1.27), (0, -.42, 1.24)], .034, e, n=10, taper=lambda t: 1 - .85 * t); [ball(bk, .014, e, (.085 * math.sin(a), -.195, 1.24 - .06 * math.cos(a)), n=6) for a in np.linspace(-.9, .9, 6)]
    sc = cloth("smsc", RED, "knit", stripes=(WHT, .07, .4)); tube(sc, [(.225 * math.cos(a), .225 * math.sin(a), 1.09) for a in np.linspace(0, 6.283, 25)[:-1]], .045, e, closed=True, n=9); tube(sc, [(.10, -.23, 1.07), (.13, -.30, .92), (.14, -.31, .74)], .042, e, n=8, flat=.45); br = smat("bark", (.08, .045, .025), rough=.9); [tube(br, [(q * .25, 0, .95), (q * .52, -.05, 1.10), (q * .72, -.05, 1.22)], .014, e, n=5) for q in (-1, 1)]; th = cloth("tophat", (.02, .02, .025), "satin"); lathe([(.27, 1.42), (.27, 1.44), (.165, 1.45), (.155, 1.72), (.001, 1.73)], th, 28, parent=e); lathe([(.163, 1.46), (.162, 1.52)], cloth("bow_red", RED, "satin"), 28, parent=e, cap=False)
# ================================================================= everything
def square(only=None):
    """Builds the whole set, returns f(t, tree, minutes): tree = how much of the spiral is lit (0..1.1), minutes on the clock."""
    nightsky((-9, 70, 38), 3.0, 1.35); w = bpy.context.scene.world; ground(); lts = tree_(); presents(); table(); stonewall(); C = []
    H = [(-13.4, 23.5, 5.4, 6.4, 0, .30), (-1.6, 25.6, 5.0, 7.4, 1, .0), (3.6, 25.2, 5.0, 6.2, 2, -.03), (8.8, 24.2, 5.2, 7.6, 3, -.15), (13.6, 21.8, 5.0, 6.4, 4, -.55), (-14.6, 16.4, 5.4, 6.8, 5, 1.15), (-15.2, 9.8, 5.6, 6.0, 6, 1.5), (13.0, 14.6, 5.2, 7.2, 8, -1.25), (13.6, 8.4, 5.4, 6.2, 7, -1.5), (-15.4, 3.2, 5.6, 6.8, 9, 1.6), (13.8, 2.0, 5.4, 6.6, 11, -1.6)]
    for x, y, a, b, s, r in H: _, c = oldhouse(x, y, a, b, s, r); C.append(c)
    smoke(C[:5]); clock = townhall(-7.4, 28.5, 15.5); far = citywin(1.1, 1.3, .55, 2.6); r = random.Random(2)
    for i in range(16): x = -34 + i * 4.6; h = r.uniform(7, 13); box(far, 4.2, 4, h, None, (x, 42 + r.uniform(-3, 3), h / 2), None, 0); mesh("rf", [(x - 2.4, 38, h), (x + 2.4, 38, h), (x, 38, h + 2.6), (x - 2.4, 46, h), (x + 2.4, 46, h), (x, 46, h + 2.6)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], snowmat(), False)
    for p in ((-4.9, 6.9), (6.6, 5.6), (-6.4, -.2), (6.7, -.4)): lantern(*p)
    festoon((-4.9, 6.9, 3.9), (-13.6, 17, 6.2), 1.1, 30); festoon((6.6, 5.6, 3.9), (12.6, 14, 6.0), .8, 24); festoon((-4.9, 6.9, 3.9), (-6.4, -.2, 3.9), .55, 22); festoon((6.6, 5.6, 3.9), (6.7, -.4, 3.9), .5, 20); festoon((-10.5, 20.8, 6.4), (6.0, 24.6, 6.6), 1.4, 46); pennants((-4.9, 6.8, 3.55), (-12.6, 10, 5.0), .5, 20); pennants((6.6, 5.6, 3.5), (12.0, 9, 4.8), .4, 16); pennants((-6.4, -.2, 3.5), (-12.8, 3.2, 4.6), .4, 16); pennants((6.7, -.4, 3.5), (12.4, 2, 4.6), .35, 16)
    sleigh(-6.6, 8.6, .7); snowman(6.9, 1.6, -.5); snowman(-7.6, 3.2, .5) if 0 else None
    for i, (x, y, a, b, h) in enumerate(((-9.4, 13, 1.6, 1.0, .7), (9.2, 12.4, 1.5, 1.0, .7), (-10.2, 7.6, 1.0, 1.4, .55), (9.8, 6.6, 1., 1.5, .6), (-10.8, .6, 1.0, 1.6, .6), (10.2, -.6, 1., 1.6, .5), (8.0, 4.4, .9, .6, .35))): mound(x, y, a, b, h, i)
    [baretree(x, y, 4.6, i) for i, (x, y) in enumerate(((-10.6, 13.6), (10.4, 11.6)))]
    # light: cold moon from behind, warm party from the front left, a soft blue fill
    light("AREA", (-4.2, -7.5, 6.5), 330, (1., .70, .42), 3.2, target=(0, 2.5, .9)); light("AREA", (6.5, -5.5, 5.5), 120, (.46, .62, 1.), 4., target=(1.5, 3, 1.)); light("AREA", (3.7, 2.2, 3.6), 60, (1., .62, .30), 1.4, target=(3.7, 4.4, 1.0)); light("AREA", (-7.5, 1.6, 4.2), 95, (1., .66, .36), 1.5, target=(-7.3, 5.5, 1.5))
    sn = [Snow((-9, -7, 0), (9, 12, 9), 2400, .016, 1.0, 5, .30, 1, .35), Snow((-16, 13, 0), (16, 24, 14), 1800, .034, 1.1, 4, .35, 2, .35)]
    base = [55, 40, 40, 40, 16]; full = [230, 150, 150, 170, 70]
    def f(t, tree=0., minute=-1.):
        for s_ in sn: s_(t)
        wind(t) if SWAY else None; [g(t) for g in LIFE]
        for i in range(8): setv("spiral%d" % i, tree)
        k = clamp(tree); q = clamp((tree - 1.) / .06); setv("star", .5 + 7.5 * q); setv("halo", .10 + 1.0 * q)
        for l, a, b, z in zip(lts, base, full, (.2, .25, .25, .55, .85)): l.data.energy = lerp(a, b, ss(z - .2, z + .15, k))
        clock(60 + minute)
    return f
