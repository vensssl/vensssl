"""The cast of the hangover film: the Guy, Pliny, the Owl, the eel and a street full of Romans."""
from sets2 import *
from flex import *
from mouth import *
from kit import _patch
Toon.grips = {}
# ================================================================= cloth
@cached
def pyjama(key, n, a=(.33, .52, .78), b=(.035, .085, .27), pale=(.80, .84, .86)):
    """Flannel with stripes that run down the body and the sleeves: wide navy, thin white pinstripe."""
    g = NG(key, .88, sheen=.45); an = g.ma("ARCTAN2", g.x(0), g.ma("MULTIPLY", g.x(1), -1)) if n > 1 else g.ma("MULTIPLY", g.x(0), 140.); wob = g.ma("MULTIPLY", g.ma("SUBTRACT", g.noise(9, 2), .5), .10); q = g.ma("MULTIPLY", g.ma("ADD", an, wob), n)
    s = g.ma("COSINE", q); wide = g.r(s, .30, .42); thin = g.ma("MULTIPLY", g.r(s, -.90, -.95), 1.)
    c = g.mix(g.r(g.noise(4, 4), .35, .7), a, tuple(x * .78 for x in a)); c = g.mix(wide, c, b); c = g.mix(thin, c, pale)
    w = g.ma("ADD", g.noise(1, 1, (480, 480, 60)), g.noise(1, 1, (60, 60, 480))); c = g.mul(g.r(w, .8, 1.2, .55, 0), c, .55); g.bump(g.ma("ADD", g.ma("MULTIPLY", w, .8), g.ma("MULTIPLY", g.noise(13, 3), 1.6)), .55, .008); return g.done(c)
@cached
def toga_(key, col=(.80, .76, .67)):
    """Heavy undyed wool: slubs, a soft nap, dirt towards the folds."""
    g = NG(key, .92, sheen=.5); w = g.ma("ADD", g.noise(1, 2, (300, 300, 40)), g.noise(1, 2, (40, 40, 300))); c = g.mix(g.r(g.noise(3, 5), .35, .7), col, tuple(x * .80 for x in col)); c = g.mul(g.r(w, .8, 1.25, .5, 0), c, .70); g.bump(g.ma("ADD", w, g.ma("MULTIPLY", g.noise(16, 3), 1.2)), .5, .007); return g.done(c)
@cached
def foil(key, col=(.95, .62, .16), rough=.20):
    """Party-hat foil: crumpled facets, tiny embossed dots."""
    g = NG(key, rough, metal=1); v = g.n("TexVoronoi", {"Vector": g.co, "Scale": 13}).outputs["Distance"]; d = g.n("TexVoronoi", {"Vector": g.co, "Scale": 90}).outputs["Distance"]; c = g.mix(g.r(g.noise(6, 3), .35, .7), col, tuple(x * .72 for x in col)); g.bump(g.ma("ADD", v, g.ma("MULTIPLY", g.r(d, .35, .15), .25)), .45, .012); return g.done(c, g.r(g.noise(9, 3), .3, .7, rough, rough + .18))
def veins(o, amt=1.):
    """Bloodshot whites: branching red vessels that fade before the iris."""
    m = o.data.materials[0].copy(); nt = m.node_tree; N = nt.nodes.new; K = nt.links.new; b = nt.nodes["Principled BSDF"]; src = b.inputs["Base Color"].links[0].from_socket; co = N("ShaderNodeTexCoord").outputs["Object"]
    nz_ = N("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 30; K(co, nz_.inputs["Vector"]); ad = N("ShaderNodeVectorMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = (.035,) * 3; K(nz_.outputs[1], ad.inputs[0]); K(co, ad.inputs[2])
    v = N("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 17; K(ad.outputs[0], v.inputs["Vector"]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .060; r.inputs[2].default_value = .0; r.inputs[4].default_value = amt; K(v.outputs[0], r.inputs[0])
    nn = N("ShaderNodeVectorMath"); nn.operation = "NORMALIZE"; K(co, nn.inputs[0]); dt = N("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = (0, -1, 0); K(nn.outputs[0], dt.inputs[0]); e = N("ShaderNodeMapRange"); e.inputs[1].default_value = .80; e.inputs[2].default_value = .72; K(dt.outputs["Value"], e.inputs[0]); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; K(r.outputs[0], mu.inputs[0]); K(e.outputs[0], mu.inputs[1])
    pk = N("ShaderNodeMix"); pk.data_type = "RGBA"; pk.blend_type = "MULTIPLY"; K(e.outputs[0], pk.inputs[0]); K(src, pk.inputs[6]); pk.inputs[7].default_value = (1, .42, .36, 1); x = N("ShaderNodeMix"); x.data_type = "RGBA"; K(mu.outputs[0], x.inputs[0]); K(pk.outputs[2], x.inputs[6]); x.inputs[7].default_value = (.62, .03, .025, 1); K(x.outputs[2], b.inputs["Base Color"]); o.data.materials[0] = m
# ================================================================= feet
def sock_(s, ft, sd, col, k, heel, r):
    m = cloth("sockw", (.66, .62, .54), "knit"); tip = cloth("sockt", (.60, .10, .07), "knit"); f = lambda p: Vector((p.x * (1 - .14 * max(0, p.y)), p.y, max(p.z, -.72)))
    join([ball(m, 1, ft, (0, -.050 * k, .048 * k), None, (.056 * k, .120 * k, .048 * k), n=30, fn=f), ball(tip, 1, ft, (0, -.118 * k, .044 * k), None, (.050 * k, .056 * k, .043 * k), n=26, fn=f), ball(tip, 1, ft, (0, .046 * k, .046 * k), None, (.046 * k, .040 * k, .046 * k), n=22, fn=f), lathe([(.045, .05), (.047, .10), (.050, .16), (.054, .165), (.050, .17)], m, 24, parent=ft, cap=False)])
def sandal_(s, ft, sd, col, k, heel, r):
    le = cloth("sandal", (.20, .085, .035), "leather"); L = [ball(s.skin, 1, ft, (0, -.050 * k, .050 * k), None, (.050 * k, .108 * k, .042 * k), n=26, fn=lambda p: Vector((p.x, p.y, max(p.z, -.75)))), ball(le, 1, ft, (0, -.056 * k, .012), None, (.062 * k, .134 * k, .014), n=26, fn=lambda p: Vector((p.x, p.y, max(-.9, min(.8, p.z * 1.5))))), cyl(s.skin, .040, .11, ft, (0, .012, .04), n=18)]
    L += [ball(s.skin, 1, ft, ((i - 2) * .021 * k, -.150 * k + .012 * abs(i - 1.6), .030), None, (.0125, .020, .013), n=12) for i in range(5)]
    L += [tube(le, [(.055 * k * math.cos(a), y, .034 + .060 * k * math.sin(a)) for a in np.linspace(0, pi, 12)], .0065, ft, n=6, flat=1.) for y in (-.105 * k, -.060 * k, -.015)] + [tube(le, [(.046 * math.cos(a), .012 + .046 * math.sin(a), .125) for a in np.linspace(0, 6.283, 20)[:-1]], .006, ft, closed=True, n=6)]; join(L)
def shortsleeves(s, m):
    """A wide woollen sleeve that ends above the elbow with a real, open hem."""
    for k, q in (("L", 1), ("R", -1)):
        L, r = s.al[0], s.ar[0]; lathe(smoothprof([(r * .80, -L * .80), (r * 1.26, -L * .83), (r * 1.34, -L * .80), (r * 1.26, -L * .55), (r * 1.12, -L * .25), (r * 1.08, 0), (r * 1.0, r * .50), (r * .70, r * .86), (.001, r * 1.08)], 5), m, 40, parent=s.arms[k][0], cap=False, fn=lambda p, a: p * 1. + Vector((math.cos(a), math.sin(a), 0)) * .006 * math.sin(a * 6 + q) * clamp(-p.z / L)); q_ = limb(s.skin, r * .84, (s.ar[0] + s.ar[1]) / 2 * .985, L); old = s.arms[k][0].data; s.arms[k][0].data = q_.data; bpy.data.objects.remove(q_)
def shod(fn, mk):
    o = Toon._shoe; Toon._shoe = fn
    try: return mk()
    finally: Toon._shoe = o
# ================================================================= the Guy
def partyhat(s, tilt=(-.10, .34, 0), loc=(.055, -.01, .0)):
    """A crooked gold foil cone with a fringe, zigzag and an elastic under the chin."""
    top = max(p.z for p in s.hv); z = top * .90; e = anim(empty(s.head, (loc[0], loc[1], z + loc[2]), tilt)); g, r_ = foil(), foil((.80, .10, .08), .25); h = .30; r = .112; L = [lathe(smoothprof([(r, 0), (r * .66, h * .34), (r * .33, h * .67), (.006, h)], 5), g, 56, cap=False, fn=lambda p, a: p * 1. + Vector((.030 * (p.z / h) ** 2 * math.sin(p.z * 9), 0, 0)))]
    rad = lambda q: r * (1 - q / h) + .003
    for k, zz in enumerate((.055, .17)):
        n = 20; P = [Vector((rad(zz + d) * math.cos(a), rad(zz + d) * math.sin(a), zz + d)) for i, a in enumerate(np.linspace(0, 2 * pi, n + 1)[:-1]) for d in ((.018 if i % 2 else -.012),)]; L.append(tube(r_, P, .0055, closed=True, n=6))
    rs = np.random.RandomState(4); st = [foil((.95, .62, .16)), foil((.80, .10, .08), .25), foil((.10, .34, .70), .25)]
    def strips(c, n, ln, rr, up):
        V, F = [], []
        for i in range(n):
            a = rs.uniform(0, 6.283); d = Vector((math.cos(a), math.sin(a), rs.uniform(*up))).normalized(); p = Vector(c) + Vector((math.cos(a), math.sin(a), 0)) * rr; sd = d.cross(Vector((0, 0, 1))).normalized() * .0035; l = ln * rs.uniform(.6, 1.2); k = len(V)
            for t in (0, .5, 1): q = p + d * l * t + Vector((0, 0, -.35 * l * t * t)); V += [q - sd, q + sd]
            F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4)]
        return V, F
    for i, m in enumerate(st): L.append(mesh("fr", *strips((0, 0, .004), 90, .034, r * .99, (-.5, .2)), m, False)); L.append(mesh("pm", *strips((0, 0, h - .012), 60, .050, .002, (-.6, 1.2)), m, False))
    j = join(L); j.parent = e; j.modifiers.new("s", "SOLIDIFY").thickness = .0015; s.phat = e; s.phat0 = tuple(e.rotation_euler)
def guy():
    """Mid twenties, wrecked."""
    Toon.bone_ = .45; Toon.smile_ = (.085, .040, .030); navy = cloth("pjpipe", (.030, .060, .19), "cotton"); tp, tl, tq = pyjama(26), pyjama(9), pyjama(1)
    def dress(s):
        s.mw = 1.; s.fat_ = 0; collar(s, tp, None, .02, .046, .070, .065); placket(s, tp, -.08, s.z1 - .035, 5, mat("pjbtn", (.90, .88, .80), .25, coat=.8), 0, .021); stitch(s, [s.out(-.022, z, .016) for z in np.linspace(-.07, s.z1 - .05, 20)], (.80, .84, .88)); pocket(s, tp, .100, .315, .085, .085, False); [add(s, tube(navy, [s.out(x, .358, .017) for x in np.linspace(.060, .140, 9)], .0045, s.tor, n=6))]
        band(s, -.125, -.100, navy, .004, .007)
        for q in "LR": add_cuff(s, s.arms[q][1], s.al[1], navy, 1.13)
        [veins(s.eyes[q]) for q in "LR"]; mop(s); partyhat(s)
    Toon.hump_ = .06; Toon.bone_ = 1.
    g = shod(sock_, lambda: Toon("guy", head=(.208, .232, .288), jaw=.17, crown=-.03, cheek=.03, chin=.07, box_=1.04, eyes=(.076, .024, .0530), eye=(.12, .27, .36), lids=.20, nose=("natural", 1.04), mouth=(-.475, .98), tone=(.78, .49, .36), blush=.50, stubble=(.42, .25, .17), hair=(.120, .052, .022), style="slick", hairn=300, brow=(.62, (.085, .040, .018)), ears=.95, seed=12, body=((-.16, .176, .148), (-.06, .194, .164), (.10, .200, .168), (.30, .206, .162), (.47, .196, .140), (.56, .140, .105), (.63, .066, .066)), leg=.86, hip=(.078, .14), th=(.088, .070), sh=(.170, .505), arm=(.285, .275), ar=(.072, .058), hand=1.10, neck=.066, top=tp, sleeve=tl, trous=tq, extra=(dress,), foot=1.0)); Toon.bone_ = .55; Toon.hump_ = 0.; Gape(g); return onepiece(g, flexmat(tl, 9), flexmat(tl, 11))
def mop(s, n=17000, K=10):
    """Slept-on hair: fine strands gathered in some ninety locks, each with its own direction, lift and curl; a fringe falls on the forehead."""
    rs = np.random.RandomState(s.seed + 1); hm = hair_mat(s.hairc); C = []
    while len(C) < 150:
        u = Vector(rs.normal(0, 1, 3)).normalized(); f = abs(math.atan2(u.x, -u.y)) / pi; lim = lerp(.60, .30, ss(.14, .30, f)) if f < .30 else lerp(.30, -.48, ss(.30, .50, f))
        if u.z > lim - .02 and all(u.dot(q[0]) < .972 for q in C[-60:]): C.append((u, f))
    L = []
    for u, f in C:
        back = ss(.45, .9, f); top = ss(.45, .9, u.z); t1 = Vector((0, 0, 1)) - u * u.z; d = Vector((.55 * math.sin(u.y * 7 + 1) + rs.normal(0, .45), (-1.0 if u.y < .15 else .7) + rs.normal(0, .35), rs.normal(0, .3))) * top + Vector((u.x * .25 + rs.normal(0, .25), lerp(-.25, .45, back) + rs.normal(0, .25), -1.)) * (1 - top); d = (d - u * d.dot(u)).normalized(); L.append((u, d, lerp(.080, .115, top) * rs.uniform(.8, 1.25), lerp(.20, .62, top) * rs.uniform(.5, 1.5), rs.uniform(-1, 1), rs.uniform(0, 6.28)))
    A = np.array([tuple(l[0]) for l in L]); P = np.zeros((n, K, 3)); k = 0
    while k < n:
        u = Vector(rs.normal(0, 1, 3)).normalized(); f = abs(math.atan2(u.x, -u.y)) / pi; lim = lerp(.60, .30, ss(.14, .30, f)) if f < .30 else lerp(.30, -.48, ss(.30, .50, f))
        if u.z < lim + .03 * math.sin(u.x * 40): continue
        if .36 < f < .56 and -.45 < u.z < .10 and abs(u.x) > .80: continue  # the ear stays free
        q = A @ np.array(tuple(u)); c, d, ln, lf, cu, ph = L[int(np.argmax(q + .0 * q))]; nr = u; r0 = s.hf(u * 1.004); c0 = s.hf(c * 1.004); sd = nr.cross(d); ln *= rs.uniform(.80, 1.08); off = r0 - c0
        for j in range(K):
            t = j / (K - 1); w = lerp(1., .22, t ** .9); ang = cu * 1.1 * t + .18 * math.sin(t * 5 + ph); dd = d * math.cos(ang) + sd * math.sin(ang); p = c0 + off * w + dd * ln * t + nr * (ln * lf * math.sin(min(1., t * 1.15) * pi * .62) + .010 * (1 - t)) + Vector((0, 0, -ln * .45 * t * t)) + sd * .004 * math.sin(t * 7 + ph); e = Vector((p.x / s.W, p.y / s.D, p.z / s.H)); m_ = 1.022 + .010 * rs.uniform()
            if e.length < m_: p = p * (m_ / e.length)
            P[k, j] = p
        k += 1
    strands(P, .00165, hm, s.head)

# ================================================================= Pliny
def drape(s, m, edge, A, wid, folds, off=.030, amp=.014, nu=70, nv=34, seed=0, tw=0.):
    """A bundle of folded wool laid over the body.  A: (angle, height) stations of its centre line, measured on the body surface."""
    t_ = np.linspace(0, 1, len(A)); fa, fz = PchipInterpolator(t_, [a[0] for a in A]), PchipInterpolator(t_, [a[1] for a in A]); W_ = wid if callable(wid) else (lambda u: wid)
    def c(u): return s.surf(float(fa(u)), float(fz(u)), 0.)
    def f(u, v):
        p0, p1 = c(max(0, u - .01)), c(min(1, u + .01)); t = (p1 - p0).normalized(); p = c(u); n = Vector((p.x / max(.02, float(s.fx(p.z))) ** 1, p.y / max(.02, float(s.fy(p.z))), .15)).normalized(); n = (n - t * n.dot(t)).normalized(); b = t.cross(n); q = v * 2 - 1; w = W_(u); fo = math.sin(v * folds * 2 * pi + 1.3 * math.sin(u * 5 + seed) + tw * u); rnd = math.sqrt(max(0, 1 - .9 * q * q)); return p + b * q * w + n * (off * rnd + amp * fo * rnd + .004 - .10 * w * q * q * 1.2)
    o = mesh("drape", *_patch(f, nu, nv), m, True, s.tor); o.data.materials.append(edge)
    for p in o.data.polygons: p.material_index = 1 if (p.index // (nu - 1)) < 2 else 0
    o.modifiers.new("s", "SOLIDIFY").thickness = .008; add(s, o); return o
def sheet(s, m, edge, x0, x1, z0, z1, yb, folds=5, amp=.016, parent=None, nu=64, nv=40, ed=(1, 0)):
    """Hanging end of the toga in front: folds deepen downwards; edge stripe on the chosen border."""
    def f(u, v): z = lerp(z1, z0, v); x = lerp(x0, x1, u) * (1 + .10 * v); return Vector((x, -yb(z, x) - amp * (.5 + v) * (1 + math.sin(u * folds * 2 * pi + .8 * math.sin(v * 3))) - .006, z + .012 * math.sin(u * 7)))
    o = mesh("sheet", *_patch(f, nu, nv), m, True, parent or s.hips); o.data.materials.append(edge)
    for p in o.data.polygons:
        c, r = p.index % (nu - 1), p.index // (nu - 1); p.material_index = 1 if (ed[0] and c > nu - 6) or r > nv - 4 else 0
    o.modifiers.new("s", "SOLIDIFY").thickness = .008; anim(o); return o
def pliny():
    """Fifties, grey, immensely sure of himself."""
    wool, tun, crim = toga_(), toga_((.72, .66, .55)), cloth("crimson", (.34, .020, .045), "wool")
    def dress(s):
        s.mw = .95; s.fat_ = 0; P_ = ((.02, .222, .200), (-.10, .245, .225), (-.34, .262, .245), (-.55, .285, .262), (-.72, .300, .272)); skirt(s, wool, P_, 11, .085)
        for q in (-1, 1): add(s, patch(crim, lambda u, v: s.out(q * .078 + (u - .5) * .022, lerp(.10, s.z1 - .01, v), .0055), 4, 26, s.tor, .002))  # the two narrow stripes of his rank
        add(s, lathe([(1.02, -.016), (1.05, 0), (1.02, .016)], tun, 40, sx=float(s.fx(s.z1)) + .004, sy=float(s.fy(s.z1)) + .004, parent=s.tor, loc=(0, 0, s.z1 - .004), cap=False))
        shortsleeves(s, tun)
        drape(s, wool, crim, ((-2.75, .03), (-2.30, .10), (-1.75, .215), (-1.15, .345), (-.60, .470), (-.05, .545), (.75, .500), (1.55, .330), (2.45, .130), (3.30, .03)), lambda u: .105 - .030 * math.exp(-((u - .52) / .14) ** 2), 3, .032, .013, seed=1)
        drape(s, wool, crim, ((-2.95, -.04), (-2.3, -.015), (-1.6, .02), (-.9, .045), (-.1, .05), (.8, .03), (1.7, .0), (2.6, -.03), (3.3, -.04)), .085, 3, .036, .014, seed=4)  # the thick roll round the waist
        yb = lambda z, x: (float(s.fy(clamp(z, s.z0, s.z1))) + .040 if z > .02 else lerp(.235, .300, clamp(-z / .72))) * math.sqrt(max(.05, 1 - (x / (.40)) ** 2)); s.sheet = sheet(s, wool, crim, .035, .190, -.66, .44, yb, 4)
        ring = mat("sealring", (.80, .52, .15), .22, 1); h = s.arms["R"][2]; wrink = mat("wr", tuple(c * .72 for c in s.tone), .6)
        def crease(P_, r): tube(s.skin, [s.on(x, z, -r * .15) for x, z in P_], r, s.head, n=8, taper=lambda q: .15 + .85 * math.sin(q * pi))
        for i, z in enumerate((.128, .150, .171)): crease([(x, z + .007 * math.cos(x * 30 + i)) for x in np.linspace(-.085 + .010 * i, .085 - .010 * i, 21)], .0036)
        for q in (-1, 1): crease([(q * x, z) for x, z in ((.050, -.086), (.064, -.108), (.074, -.134), (.077, -.160))], .0034); crease([(q * .014, .066), (q * .012, .084), (q * .016, .102)], .0032); [crease([(q * .128, .030 + .010 * k), (q * .140, .030 + .018 * k), (q * .150, .028 + .028 * k)], .0024) for k in (-1, 0, 1)]; crease([(q * x, z) for x, z in ((.040, -.030), (.062, -.042), (.090, -.040), (.108, -.028))], .0030)
    Toon.bone_ = 1.15; Toon.hump_ = .30
    p = shod(sandal_, lambda: Toon("pliny", head=(.206, .240, .304), jaw=.12, crown=-.01, cheek=.0, chin=.10, box_=1.10, eyes=(.074, .030, .0450), eye=(.20, .15, .07), lids=.30, nose=("natural", 1.26), mouth=(-.505, .92), tone=(.70, .435, .305), blush=.34, stubble=(.40, .33, .28), hair=(.40, .39, .38), style="bald", hairn=200, brow=(.98, (.30, .29, .28)), ears=1.10, seed=71, body=((-.16, .196, .165), (-.02, .206, .176), (.20, .214, .178), (.40, .222, .166), (.54, .178, .128), (.62, .104, .088), (.67, .080, .076)), belly=.02, leg=.90, hip=(.10, .17), th=(.10, .08), sh=(.184, .520), arm=(.30, .285), ar=(.078, .061), hand=1.18, neck=.076, top=tun, sleeve=tun, fore="bare", trous=tun, skirt=True, extra=(dress,), foot=1.15)); Toon.bone_ = .55; Toon.hump_ = 0.; return onepiece(crop(p), p.skin, None, .0008, False, .90)
def crop(s, n=15000, K=8):
    """Short Roman cut: grey hair combed forward from the crown in fine overlapping locks, a jagged little fringe, neat round the ears."""
    rs = np.random.RandomState(s.seed + 2); ms = [hair_mat((.44, .43, .42)), hair_mat((.24, .225, .21))]; R = [[], []]; cr = Vector((.05, .55, .84)).normalized()
    while len(R[0]) + len(R[1]) < n:
        u = Vector(rs.normal(0, 1, 3)).normalized(); az = math.atan2(u.x, -u.y); f = abs(az) / pi; lim = (.66 + .09 * math.exp(-((f - .15) / .05) ** 2) if f < .24 else lerp(.66, -.02, ss(.24, .32, f))) if f < .32 else lerp(-.02, -.55, ss(.44, .60, f))
        if u.z < lim: continue
        if .40 < f < .57 and u.z < .10: continue
        lk = round(az * 11 + math.sin(u.z * 9)) / 11; d = (u - cr); d = d - u * d.dot(u); d = d.normalized() if d.length > .05 else Vector((0, -1, 0)); d = (d + Vector((.35 * math.sin(lk * 23), -.30 if u.y < .3 else 0, -.15))).normalized(); ln = .060 * rs.uniform(.7, 1.15); p0 = s.hf(u); row = []
        for j in range(K):
            t = j / (K - 1); p = p0 + d * ln * t; e = Vector((p.x / s.W, p.y / s.D, p.z / s.H)); uu = e.normalized(); h = 1.012 + .026 * math.sin(clamp(t * 1.1 + .08) * pi * .85) * (.6 + .5 * math.sin(lk * 37 + u.z * 14)); row.append(tuple(s.hf(uu) * h))
        R[0 if rs.uniform() < .72 else 1].append(row)
    [strands(np.array(r), .00170, m, s.head) for r, m in zip(R, ms)]; return s
# ================================================================= the Owl
@cached
def plume(key, rough=.72):
    """Feather surface: its colour is painted per vertex (pale rim, dark shaft), barbs run off the shaft."""
    g = NG(key, rough, sheen=.35); a = g.n("Attribute"); a.attribute_name = "fc"; c = g.mix(g.r(g.noise(26, 3), .35, .7, 0, .55), a.outputs[0], (.030, .014, .006)); g.bump(g.noise(1, 2, (260, 260, 60)), .35, .004); return g.done(c)
def feathers(F, parent, m=None):
    """F: list of (root, down, normal, length, width, colour, rim colour, lift) -> one mesh, each feather a cupped leaf with its own shading."""
    NU, NV = 5, 7; V, Q, C = [], [], []; sh = [.55, .92, 1.05, 1.0, .86, .58, .12]
    for p, d, n, L, w, c, e, lift in F:
        d = (d - n * d.dot(n)).normalized(); b = d.cross(n); k = len(V)
        for j in range(NV):
            v = j / (NV - 1)
            for i in range(NU):
                u = i / (NU - 1) * 2 - 1; V.append(p + d * L * (v - .10 * abs(u) * v) + b * w * .5 * sh[j] * u + n * (.0025 + lift * v * v - .22 * w * u * u * sh[j])); q = max(ss(.72, 1., v), .55 * ss(.62, 1., abs(u)) * v); s_ = math.exp(-(u / .22) ** 2) * .75 * ss(.05, .3, v) * (1 - ss(.8, 1, v)); C.append([lerp(lerp(x, y, q), x * .22, s_) for x, y in zip(c, e)] + [1.])
        Q += [(k + j * NU + i, k + j * NU + i + 1, k + (j + 1) * NU + i + 1, k + (j + 1) * NU + i) for j in range(NV - 1) for i in range(NU - 1)]
    o = mesh("feathers", V, Q, m or plume(), True, parent); at = o.data.attributes.new("fc", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.array(C, np.float32).ravel()); return o
@cached
def owleye(key):
    g = NG(key, .05, coat=1.); nr = g.n("VectorMath", {0: g.co}, operation="NORMALIZE").outputs[0]; d = g.n("VectorMath", {0: nr, 1: (0, -1, 0)}, operation="DOT_PRODUCT").outputs["Value"]; an = g.ma("ARCTAN2", g.x(0), g.x(2)); ray = g.r(g.n("TexNoise", {"Vector": g.n("CombineXYZ", {0: g.ma("MULTIPLY", g.ma("COSINE", an), 9), 1: g.ma("MULTIPLY", g.ma("SINE", an), 9), 2: g.ma("MULTIPLY", d, 2.)}).outputs[0], "Scale": 1.6}).outputs[0], .35, .65); c = g.mix(ray, (1., .30, .012), (1., .52, .035)); c = g.mix(g.r(d, .88, .80), c, (.72, .10, .004)); c = g.mix(g.r(d, .36, .26), c, (.02, .008, .004)); c = g.mix(g.r(d, .918, .926), c, (.002, .002, .003)); return g.done(c, emit=c, es=.10)
class Owl:
    """Small, round, and never once in a good mood."""
    def __init__(s, k=1.):
        s.root = anim(empty()); s.root.scale = (k,) * 3; s.bod = anim(empty(s.root, (0, 0, .030))); s.head = anim(empty(s.bod, (0, -.004, .292))); s.k = k; rs = np.random.RandomState(3)
        BR_, DK, PL, RU = (.155, .070, .026), (.055, .024, .010), (.62, .42, .22), (.27, .115, .035)
        bd = lambda u: Vector((u.x * .142 * (1 - .14 * u.z), u.y * .130 * (1 - .10 * u.z) - .006 * u.z, .165 + u.z * .172)); hd = lambda u: Vector((u.x * .158, u.y * .132, .030 + u.z * .116)); core = mat("owlcore", (.05, .025, .012), .95)
        def sn(fn, u, e=.01): a = u.orthogonal().normalized(); b = u.cross(a); p = fn(u); n = (fn((u + a * e).normalized()) - p).cross(fn((u + b * e).normalized()) - p).normalized(); return p, (n if n.dot(u) > 0 else -n)
        ball(core, 1, s.bod, None, None, None, n=30, fn=lambda p: bd(p) * .975); ball(core, 1, s.head, None, None, None, n=30, fn=lambda p: hd(p) * .96); F = []
        for r_ in range(15):
            z = lerp(-.93, .90, r_ / 14); n = int(30 * math.sqrt(1 - z * z) + 6)
            for i in range(n):
                a = (i + .5 * (r_ % 2)) / n * 2 * pi + rs.normal(0, .04); u = Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)); p, nn = sn(bd, u); fr = ss(.15, -.55, u.y); c = [lerp(x, y, fr * .80) for x, y in zip(BR_, PL)]; c = (lambda k_: [x * k_ for x in c])(rs.uniform(.75, 1.2)); e = [lerp(x, y, .55 + .3 * fr) for x, y in zip(BR_, (.80, .62, .38))]
                F.append((p, Vector((0, 0, -1)) + Vector(rs.normal(0, .07, 3)), nn, .066 * rs.uniform(.9, 1.15), .040 * rs.uniform(.9, 1.1), c, e, .012))
        feathers(F, s.bod); H = []
        for r_ in range(12):
            z = lerp(-.80, .97, r_ / 11); n = int(34 * math.sqrt(max(.02, 1 - z * z)) + 4)
            for i in range(n):
                a = (i + .5 * (r_ % 2)) / n * 2 * pi; u = Vector((math.cos(a) * math.sqrt(max(0, 1 - z * z)), math.sin(a) * math.sqrt(max(0, 1 - z * z)), z))
                if u.y < -.50 and z < .55: continue
                p, nn = sn(hd, u); H.append((p, Vector((u.x * .5, .9, -.5 if z < .8 else .05)) + Vector(rs.normal(0, .08, 3)), nn, .042 * rs.uniform(.9, 1.2), .026, (lambda k_: [x * k_ for x in BR_])(rs.uniform(.7, 1.2)), RU, .007))
        for sd in (-1, 1):  # ear tufts
            for i in range(11): q = i / 10; H.append((hd(Vector((sd * (.56 + .10 * q), -.34 + .25 * q, .74)).normalized()), Vector((sd * .62, .10 + .25 * q, 1.)) + Vector(rs.normal(0, .10, 3)), Vector((sd * .25, -1, .3)).normalized(), lerp(.095, .055, q), .020, DK if i % 2 else BR_, RU, .004))
        feathers(H, s.head); s.ex, s.ez, s.er = .063, .040, .054; D = []
        for sd in (-1, 1):  # the two dishes of the face, feather by feather
            for rg, (r0, L_, col, e) in enumerate(((.072, .034, DK, (.10, .05, .02)), (.050, .036, (.58, .36, .17), (.30, .15, .06)), (.036, .030, (.74, .56, .34), (.55, .34, .16)))):
                n = (40, 34, 26)[rg]
                for i in range(n):
                    a = i / n * 2 * pi + .1 * rg; x, z = sd * s.ex + math.cos(a) * r0, s.ez + math.sin(a) * r0
                    if sd * x < .004: continue
                    X, Z = x / .158, (z - .030) / .116; y = -.132 * math.sqrt(max(.03, 1 - X * X - Z * Z)) - .003 - .004 * rg; D.append((Vector((x, y, z)), Vector((math.cos(a), .35 * abs(math.cos(a)), math.sin(a))), Vector((X * .5, -1, Z * .4)).normalized(), L_, .017, (lambda k_: [c * k_ for c in col])(rs.uniform(.85, 1.15)), e, .002))
        feathers(D, s.head); s.eyes, s.lids = [], []; lm = mat("owllid", (.19, .085, .032), .8, bump=(70, .5), vary=.5, vscale=40)
        for sd in (1, -1):
            c = (sd * s.ex, -.098, s.ez); e = anim(ball(owleye(), s.er, s.head, c, n=44)); s.eyes.append(e); hv, hf = sph(s.er * 1.07, 40, 26); up = [f for f in hf if len(f) == 4 and all(hv[i].z > -.002 for i in f)] + [hf[-1]]; l = anim(mesh("ol", hv, up, lm, True, s.head, c)); l.modifiers.new("s", "SOLIDIFY").thickness = .004; tube(mat("lash", (.02, .012, .01), .6), [(s.er * 1.09 * math.cos(a), -s.er * 1.09 * math.sin(a), 0) for a in np.linspace(.1, pi - .1, 20)], .0032, l, n=6); tube(mat("owlring", (.03, .014, .008), .6), [(c[0] + s.er * .99 * math.cos(a), c[1] - .012, c[2] + s.er * .99 * math.sin(a)) for a in np.linspace(0, 6.283, 41)[:-1]], .0050, s.head, closed=True, n=6); s.lids.append((l, sd))
        B = []; s.br = []
        for sd in (1, -1):  # the V of permanent rage
            e = anim(empty(s.head, (sd * .012, -.140, .060))); L = []
            for i in range(30): q = i / 29; L.append((Vector((sd * q * .105, .006 + .050 * q * q - .004 * math.sin(q * pi), q * .058 + .006 * math.sin(i * 2.1))), Vector((sd * 1., .30 * q, .62 + .25 * math.sin(i * 1.7))), Vector((0, -1, .35)).normalized(), .042, .015, DK if i % 3 else (.60, .44, .26), BR_, .004))
            feathers(L, e); s.br.append((e, sd))
        bk = mat("beak", (.115, .085, .055), .28, coat=.6, vary=.5, vscale=30, col2=(.30, .21, .11)); tube(bk, [(0, -.118, .030), (0, -.142, .022), (0, -.158, .002), (0, -.154, -.024), (0, -.143, -.040)], .0175, s.head, n=18, taper=lambda t: 1.05 - .95 * t ** 1.3); tube(bk, [(0, -.118, .000), (0, -.136, -.010), (0, -.140, -.024)], .012, s.head, n=12, taper=lambda t: 1 - .7 * t)
        s.wing = []
        for sd in (1, -1):
            e = anim(empty(s.bod, (sd * .118, .006, .262))); W = []
            for row, (n, z0, L_, w, c) in enumerate(((7, -.085, .150, .034, DK), (8, -.050, .105, .034, BR_), (8, -.020, .075, .032, RU), (6, .010, .055, .030, BR_))):
                for i in range(n): q = i / (n - 1) * 2 - 1; W.append((Vector((sd * (.022 + .006 * row - .020 * q * q), q * .062 + .004, z0)), Vector((sd * -.10, .34 + q * .16, -1.)), Vector((sd * 1., q * .75, .12)).normalized(), L_ * (1 - .12 * abs(q)), w, (lambda k_: [x * k_ for x in c])(rs.uniform(.8, 1.2)), (.46, .28, .13) if row else RU, .004))
            feathers(W, e); s.wing.append((e, sd))
        feathers([(Vector(((i - 2.5) * .016, .105, .055)), Vector(((i - 2.5) * .06, .55, -1)), Vector((0, 1, .5)).normalized(), .135, .034, DK if i % 2 else BR_, RU, 0.) for i in range(6)], s.bod); ft = mat("owlfoot", (.60, .36, .08), .55, bump=(120, .6), vary=.5, vscale=50); cl = mat("talon", (.02, .016, .014), .2, coat=.8); L = []
        for sd in (-1, 1):
            for a in (-.55, 0, .55): d = Vector((math.sin(a), -math.cos(a), 0)); b = Vector((sd * .050, -.045, 0)); P = [b + Vector((0, 0, .036)), b + d * .024 + Vector((0, 0, .026)), b + d * .050 + Vector((0, 0, .013))]; L += [tube(ft, smoothprof([tuple(q) for q in P], 4), .0125, n=10), tube(cl, [P[-1] - d * .002, P[-1] + d * .018 + Vector((0, 0, .002)), P[-1] + d * .027 - Vector((0, 0, .013))], .0068, n=8, taper=lambda t: 1 - .9 * t)]
        j = join(L); j.parent = s.root
    def pose(s, loc=(0, 0, 0), rz=0., head=(0, 0, 0), look=(0, 0), rage=1., lid=0., puff=0., lean=(0, 0, 0), flap=0., bob=0.):
        """rage 0..1 pulls the brows down; lid closes the eyes; flap opens the wings."""
        s.root.location = loc; s.root.rotation_euler = (0, 0, rz); s.bod.rotation_euler = lean; q = 1 + .09 * puff; s.bod.scale = (q, q, 1 + .02 * puff - bob); s.head.rotation_euler = head
        for e in s.eyes: e.rotation_euler = (-look[1], 0, look[0])
        for l, sd in s.lids: l.rotation_euler = (math.radians(lerp(-40, 40, max(lid, .20 * rage))), sd * -.42 * rage * (1 - lid), 0)
        for e, sd in s.br: e.rotation_euler = (.0, sd * (.10 * rage - .22 * (1 - rage)), 0); e.location.z = lerp(.078, .052, rage)
        for e, sd in s.wing: e.rotation_euler = (-.25 * flap, -sd * (.05 + 1.9 * flap), sd * .3 * flap)
# ================================================================= the eel
@cached
def slime(key):
    g = NG(key, .12, coat=1., spec=.7); c = g.mix(g.r(g.noise(7, 4), .35, .68), (.060, .085, .035), (.018, .028, .016)); v = g.r(g.n("TexVoronoi", {"Vector": g.co, "Scale": 46}).outputs[0], .30, .14, 0, .75); c = g.mix(v, c, (.16, .17, .050)); a = g.n("Attribute"); a.attribute_name = "belly"; c = g.mix(a.outputs["Fac"], c, (.50, .47, .25)); g.bump(g.noise(60, 3), .2, .004); return g.done(c, g.r(g.noise(12, 3), .3, .7, .07, .26))
class Eel:
    """A tube that can be re-shaped every frame, with a face that regrets nothing."""
    N, K = 48, 20
    def __init__(s, r=.040):
        s.r = r; v = np.zeros((s.N * s.K, 3)); s.o = mesh("eel", [tuple(x) for x in v], grid_faces(s.K, s.N) + [tuple(range(s.K))[::-1]], slime()); at = s.o.data.attributes.new("belly", "FLOAT", "POINT"); q = np.array([ss(.45, .98, math.cos(2 * pi * j / s.K)) * .8 for _ in range(s.N) for j in range(s.K)], np.float32); at.data.foreach_set("value", q)
        e = s.e = anim(empty()); m = slime(); r_ = r; L = [ball(m, 1, None, (0, -.55 * r_, .10 * r_), None, (1.06 * r_, 1.55 * r_, .78 * r_), n=32, fn=lambda p: Vector((p.x * (1 - .30 * max(0, -p.y)), p.y, max(p.z, -.15)))), ]; L[0].data.attributes.new("belly", "FLOAT", "POINT"); j = L[0]; j.parent = e
        s.jaw = anim(empty(e, (0, .5 * r_, -.05 * r_))); jj = ball(m, 1, s.jaw, (0, -1.0 * r_, -.10 * r_), None, (.96 * r_, 1.42 * r_, .46 * r_), n=32, fn=lambda p: Vector((p.x * (1 - .30 * max(0, -p.y)), p.y, min(p.z, .15)))); jj.data.attributes.new("belly", "FLOAT", "POINT").data.foreach_set("value", np.full(len(jj.data.vertices), .8, np.float32))
        mo = mat("eelmouth", (.40, .035, .05), .3, coat=.8); ball(mo, 1, s.jaw, (0, -.95 * r_, -.01 * r_), None, (.84 * r_, 1.26 * r_, .07 * r_), n=22); ball(mo, 1, e, (0, -.52 * r_, .00 * r_), None, (.92 * r_, 1.38 * r_, .06 * r_), n=22); th = mat("eeltooth", (.88, .84, .70), .2, coat=.6)
        for par, z, up, y0, n in ((e, -.02 * r_, -1, -.52, 11), (s.jaw, .03 * r_, 1, -.95, 9)): [lathe([(.095 * r_, 0), (.05 * r_, .16 * r_), (.001, .30 * r_)], th, 8, parent=par, loc=(.76 * r_ * math.cos(a), y0 * r_ + 1.20 * r_ * math.sin(a), z), rot=(0 if up > 0 else pi, 0, 0)) for a in np.linspace(-pi + .25, -.25, n)]
        for q in (-1, 1): ball(eye_mat2((.85, .62, .08)), .36 * r_, e, (q * .66 * r_, -.70 * r_, .78 * r_), (0, 0, q * .35), n=26); ball(m, 1, e, (q * .66 * r_, -.58 * r_, .88 * r_), (.35, 0, 0), (.40 * r_, .40 * r_, .30 * r_), n=20).data.attributes.new("belly", "FLOAT", "POINT"); ball(mat("nostril", (.055, .018, .014), .95), .07 * r_, e, (q * .22 * r_, -2.02 * r_, .22 * r_), n=8)
        fm = mat("eelfin", (.05, .07, .035), .25, coat=.9); s.fin = mesh("fin", [(0, 0, 0)] * (s.N * 2), [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(s.N - 1)], fm)
    def set(s, P, face, up, mouth=.5, t=0.):
        """P: centre line from tail (hidden) to neck; face: where the head looks; up: its crown."""
        Q = np.array(smoothprof([tuple(p) for p in P], 12)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; U = np.linspace(0, d[-1], s.N); C = np.stack([np.interp(U, d, Q[:, i]) for i in range(3)], 1); face = Vector(face).normalized(); V, W = [], []; fr = face
        for i in range(s.N):
            tn = Vector(C[min(i + 1, s.N - 1)] - C[max(i - 1, 0)]).normalized(); b = (face - tn * face.dot(tn)).normalized(); c = tn.cross(b); r = s.r * (.92 + .08 * math.sin(i * .5 + t * 5))
            for j in range(s.K): a = 2 * pi * j / s.K; V.append(Vector(C[i]) + (b * math.cos(a) + c * math.sin(a)) * r)
            h = s.r * .55 * ss(0, .1, i / s.N) * ss(1., .8, i / s.N) * (1 + .18 * math.sin(i * 1.9)); W += [Vector(C[i]) - b * r * .95, Vector(C[i]) - b * (r + h)]
        s.o.data.vertices.foreach_set("co", np.array(V, np.float32).ravel()); s.o.data.update(); s.fin.data.vertices.foreach_set("co", np.array(W, np.float32).ravel()); s.fin.data.update()
        y = -face; z = Vector(up); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); s.e.rotation_mode = "QUATERNION"; s.e.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion(); s.e.scale = (1.38,) * 3; s.e.location = Vector(C[-1]) + face * s.r * .35; s.jaw.rotation_euler = (.62 * mouth, 0, 0)
# ================================================================= people of Rome
def tunic(s, m, trim, belt_=True, ln=.40):
    s.mw = getattr(s, "mw", 1.); s.fat_ = 0; x, y = float(s.fx(.02)) + .014, float(s.fy(.02)) + .016 + s.belly * .6; skirt(s, m, ((.03, x, y), (-.08, x * 1.08, y * 1.08), (-ln * .6, x * 1.18, y * 1.20), (-ln, x * 1.24, y * 1.28)), 8, .06); add(s, lathe([(1.02, -.014), (1.05, 0), (1.02, .014)], trim, 40, sx=float(s.fx(s.z1)) + .004, sy=float(s.fy(s.z1)) + .004, parent=s.tor, loc=(0, 0, s.z1 - .004), cap=False))
    if belt_: belt(s, .015, (.16, .065, .025)) if False else band(s, .005, .050, cloth("rbelt", (.16, .065, .025), "leather"), .012, .008)
def cape(s, m, edge, side=1): drape(s, m, edge, ((-1.6 - side * 1.2, .16), (-1.6 - side * .5, .30), (-1.57 + side * .5, .42), (-1.57 + side * 1.35, s.z1 - .05), (-1.57 + side * 2.4, .42), (-1.57 + side * 3.4, .25), (-1.57 + side * 4.3, .12)), .085, 3, .030, .012, seed=s.seed)
def citizen(name, top, trim, seed, dress=None, **k):
    """A passer-by: own skull, own build, tunic and sandals."""
    P = dict(head=(.27, .27, .32), jaw=.15, cheek=.07, box_=1.08, eyes=(.096, .035, .072), eye=(.20, .12, .05), lids=.15, nose=("natural", 1.25), mouth=(-.50, 1.), tone=(.58, .345, .225), blush=.4, hair=(.035, .022, .016), style="curly", hairn=2200, brow=(1.5, None), ears=1.1, body=((-.16, .186, .158), (-.02, .200, .172), (.20, .206, .172), (.38, .214, .160), (.50, .160, .120), (.57, .080, .078)), leg=.72, hip=(.10, .17), th=(.092, .070), sh=(.184, .440), arm=(.265, .255), ar=(.076, .058), hand=1.18, neck=.074); P.update(k); t, tr = toga_(top), cloth("trim%s" % (trim,), trim, "wool")
    def f(s): shortsleeves(s, t); tunic(s, t, tr, ln=getattr(s, "ln_", .42)); dress and dress(s)
    return shod(sandal_, lambda: Toon(name, top=t, sleeve=t, fore="bare", trous=t, shorts=True, extra=(f,), seed=seed, **P))
CAST = dict(guy=guy, pliny=pliny,
    baker=lambda: citizen("baker", (.50, .36, .20), (.30, .13, .05), 21, lambda s: (beard(s, "full", 2600, .06), band(s, .05, .30, toga_((.74, .69, .58)), .016, .008, a0=-2.5, a1=-.64)), head=(.315, .300, .315), cheek=.14, belly=.09, style="bald", hairn=2200, body=((-.16, .245, .210), (-.02, .268, .228), (.20, .272, .225), (.38, .262, .192), (.50, .190, .140), (.57, .100, .096)), sh=(.226, .440), ar=(.092, .068), leg=.62),
    matron=lambda: citizen("matron", (.58, .17, .09), (.75, .48, .12), 33, lambda s: cape(s, toga_((.74, .52, .20)), cloth("mtr", (.40, .05, .04), "wool")), head=(.262, .262, .315), nose=("natural", .95), lash=True, lipc=(.55, .10, .085), hair=(.10, .035, .014), style="bun", hairn=5200, brow=(.75, None), mouth=(-.52, .85), tone=(.70, .43, .30), hand=1.05),
    soldier=lambda: citizen("soldier", (.42, .035, .028), (.20, .09, .035), 45, legion, head=(.265, .268, .325), jaw=.02, chin=.16, nose=("natural", 1.2), stubble=(.10, .07, .05), leg=.78, style="buzz", hairn=3000, sh=(.204, .455), ar=(.088, .066)),
    kid=lambda: citizen("kid", (.16, .34, .30), (.78, .66, .34), 52, None, head=(.255, .250, .275), cheek=.12, eyes=(.092, .0, .076), nose=("natural", .80), hair=(.16, .07, .025), style="messy", hairn=4200, brow=(.9, None), body=((-.12, .140, .125), (-.02, .150, .135), (.14, .152, .130), (.26, .150, .118), (.33, .112, .090), (.38, .062, .060)), leg=.46, sh=(.132, .300), arm=(.185, .175), ar=(.056, .046), th=(.070, .056), hand=.95, neck=.055, foot=.85),
    elder=lambda: citizen("elder", (.46, .44, .40), (.22, .07, .16), 63, lambda s: (beard(s, "long", 3200, .12), cape(s, toga_((.34, .17, .25)), cloth("eld", (.75, .55, .2), "wool"), -1)), head=(.255, .262, .345), nose=("natural", 1.45), hair=(.62, .60, .56), style="bald", hairn=3000, brow=(2., (.55, .53, .5)), tone=(.60, .37, .255), leg=.76),
    merchant2=lambda: citizen("merchant2", (.10, .22, .34), (.80, .55, .15), 74, lambda s: (beard(s, "short", 2600, .035), moustache(s, .09, .04, 420)), head=(.28, .275, .335), tone=(.345, .185, .110), hair=(.018, .012, .010), style="curly", lids=.10))
def legion(s):
    st = metal((.50, .48, .45), .30, .1); le = cloth("lleather", (.17, .065, .025), "leather"); [band(s, z, z + .058, st, .012 + .003 * (i % 2), .010) for i, z in enumerate(np.linspace(.07, .33, 5))]; [add(s, box(le, .034, .008, .17, s.hips, (0, 0, 0))) for _ in range(0)]
    for q in (-1, 1): add(s, *[patch(st, lambda u, v: Vector((q * (.090 + .125 * v + .016 * j), lerp(-.125, .125, u) * (1 - .25 * v), .580 - .070 * v ** 1.4 - .026 * j + .010 * math.cos((u - .5) * 3))), 14, 8, s.tor, .006) for j in range(3)])
    rx, ry, cy = s.ring(.10, .020); cr = cloth("crest", (.55, .03, .025), "wool"); o = join([lathe(s.clear(smoothprof([(1.02, -.02), (1.04, .03), (1.02, .12), (.86, .24), (.5, .31), (.0005, .33)], 5), .10), st, 60, sx=rx, sy=ry, cap=False), tube(s.brass, [(rx * 1.05 * math.cos(a), ry * 1.05 * math.sin(a), .0) for a in np.linspace(0, 6.283, 50)[:-1]], .010, closed=True, n=8)] + [patch(st, lambda u, v: Vector((q * (rx * 1.00 - .006 * v), lerp(-.16, .02, u) * (1 - .3 * v), -.01 - .17 * v)), 8, 8, None, .008) for q in (-1, 1)]); o.parent = s.head; o.location = (0, cy, .10); rs = np.random.RandomState(1); P = np.zeros((2600, 4, 3))
    for i in range(2600): a = rs.uniform(-1.25, 1.5); r0 = Vector((rs.uniform(-.014, .014), math.sin(a) * (ry + .01), .10 + math.cos(a) * .33 + .0)); d = Vector((rs.normal(0, .08), math.sin(a), math.cos(a) * 1.1)).normalized() * .11 * rs.uniform(.85, 1.1); P[i] = [r0 + Vector((0, cy, 0)) + d * t for t in (0, .33, .66, 1)]
    strands(P, .0028, furm((.50, .025, .02), 1.5), s.head)
