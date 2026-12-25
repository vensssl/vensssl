"""The cast: who wears what.  Every garment piece is placed on the body surface with s.out(), so it always sits outside the body."""
from cast import *
SK = (.74, .46, .33)
def add(s, *o): s.parts += [x for x in o if x is not None]
def buttons(s, zs, x=0., r=.011, m=None, off=.006):
    m = m or mat("btn", (.05, .03, .02), .35, coat=.5)
    for z in zs: p = s.out(x, z, off); add(s, ball(m, 1, s.tor, p, None, (r, r * .5, r), n=12)); 
def stitch(s, pts, col=(.55, .38, .2), L=.011, r=.0016):
    m = mat("st%s" % (col,), col, .8); P = [Vector(p) for p in pts]; out = []
    for a, b in zip(P, P[1:]):
        n = max(1, int((b - a).length / (L * 1.8)))
        for i in range(n): q = a.lerp(b, (i + .2) / n); w = a.lerp(b, (i + .75) / n); out.append(tube(m, [q, w], r, s.tor, n=4))
    if out: s.parts.append(join(out))
def band(s, z0, z1, m, off=.008, th=.010, n=64, a0=0., a1=2 * pi):
    """A strip wrapped around the torso between two heights."""
    full = a1 - a0 > 6.2; A = np.linspace(a0, a1, n + 1)[:-1] if full else np.linspace(a0, a1, n); Z = [z0, z0 + .004, z1 - .004, z1]; O = [off * .2, off + th, off + th, off * .2]; v = [s.surf(a, z, o) for z, o in zip(Z, O) for a in A]; o = mesh("band", v, grid_faces(len(A), 4, full), m, True, s.tor); add(s, o); return o
def collar(s, m, z=None, r=.02, h=.05, spread=.06, tip=.055):
    """Turned-down shirt collar: two pointed leaves around the neck."""
    z = z or s.z1; rx = float(s.fx(s.z1)) + .004; ry = float(s.fy(s.z1)) + .004; add(s, lathe([(1.0, -.03), (1.04, 0), (1.0, h * .6), (.97, h * .62)], m, 40, sx=rx, sy=ry, parent=s.tor, loc=(0, 0, z), cap=False))
    for sd in (-1, 1): add(s, patch(m, lambda u, v: Vector(((rx + .006 + spread * .55 * v * (1 - .3 * u)) * math.sin(sd * (.06 + 2.6 * (1 - u))) , -(ry + .006 + spread * .62 * v * (1 - .3 * u)) * math.cos(sd * (.06 + 2.6 * (1 - u))), z + h * .60 - (h * .75 + tip * u ** 3) * v)), 26, 7, s.tor, .006))
def braces(s, col):
    m = cloth("brace%s" % (col,), col, "cotton"); br = mat("clip", (.75, .72, .65), .3, 1)
    for sd in (-1, 1):
        for bk in (False, True): zz = np.linspace(.015, s.shz + .055, 18); rib = [s.out(sd * lerp(.115, .085, k) * (1 + .15 * (s.fat_ or 0)), z, .010, bk) for k, z in zip(np.linspace(0, 1, 18), zz)]; add(s, strap(m, rib, .019, .004, s.tor))
        p = s.out(sd * .117, .035, .014); add(s, box(br, .036, .010, .046, s.tor, p, None, .004))
def strap(m, pts, w, th, parent):
    P = [Vector(p) for p in pts]; v = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((p.x, p.y, 0)); n = (n - t * n.dot(t)).normalized(); a = t.cross(n).normalized()
        for q in (a * w - n * th, a * w * 1.0 + n * th * .6, a * w * .85 + n * th, -a * w * .85 + n * th, -a * w + n * th * .6, -a * w - n * th): v.append(p + q)
    f = grid_faces(6, len(P)); f += [tuple(range(6))[::-1], tuple(range(len(v) - 6, len(v)))]; return mesh("strap", v, f, m, True, parent)
def belt(s, z=-.045, col=(.05, .022, .010), buckle=(.78, .50, .17)):
    band(s, z, z + .040, cloth("belt%s" % (col,), col, "leather"), .006, .006); p = s.out(0, z + .02, .016); m = mat("buck", buckle, .28, 1); add(s, tube(m, [p + Vector((x * .030, -.003, y * .022)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0045, s.tor, closed=True, n=6))
def pocket(s, m, x, z, w=.07, h=.075, flap=True, st=None):
    add(s, patch(m, lambda u, v: s.out(x + (u - .5) * w, z + (v - .5) * h, .007 + .006 * math.sin(u * pi) * math.sin(v * pi)), 8, 8, s.tor, .004))
    if flap: add(s, patch(m, lambda u, v: s.out(x + (u - .5) * (w + .008), z + h * .55 - v * h * .42 + .010 * abs(u - .5) * v * 2, .017), 8, 5, s.tor, .005)); buttons(s, [z + h * .20], x, .007, None, .024)
    if st: stitch(s, [s.out(x + a * w * .43, z + b * h * .43, .016) for a, b in ((-1, .5), (-1, -1), (0, -1), (1, -1), (1, .5))], st)
def placket(s, m, z0, z1, n, bm=None, x=0., w=.018):
    add(s, patch(m, lambda u, v: s.out(x + (u - .5) * w * 2, lerp(z0, z1, v), .007), 5, 24, s.tor, .005)); buttons(s, np.linspace(z0 + .02, z1 - .03, n), x, .0085, bm, .015)
def lapels(s, m, z0, z1, w=.075, shirt=None, tie=None):
    """Open coat: shirt triangle, tie, then lapels lying on top."""
    if shirt: add(s, patch(shirt, lambda u, v: s.out((u - .5) * 2 * lerp(.010, w * 1.05, v ** .8), lerp(z0, z1 + .02, v), .005), 10, 14, s.tor))
    if tie: add(s, patch(tie, lambda u, v: s.out((u - .5) * 2 * lerp(.028, .013, v), lerp(z0 - .0, z1 - .005, v), .013), 5, 14, s.tor, .006), ball(tie, 1, s.tor, s.out(0, z1 - .002, .018), None, (.021, .013, .019), n=14))
    for sd in (-1, 1): add(s, patch(m, lambda u, v: s.out(sd * (lerp(.006, w * .95, v ** .8) + u * lerp(.012, .062, math.sin(clamp(v * 1.15) * pi) ** .7 if v < .87 else .62)), lerp(z0, z1 + .025, v), .012 + .010 * math.sin(u * pi)), 9, 22, s.tor, .007))
def skirt(s, m, prof, folds=9, amp=.10, split=0.):
    """Hanging cloth from the hips. prof: (z, rx, ry) from waist down (torso space, relative to hips)."""
    z = [p[0] for p in prof][::-1]; X = PchipInterpolator(z, [p[1] for p in prof][::-1]); Y = PchipInterpolator(z, [p[2] for p in prof][::-1]); NU, NZ = 108, 30; v = []
    for zz in np.linspace(z[0], z[-1], NZ):
        k = clamp((z[-1] - zz) / (z[-1] - z[0]))
        for i in range(NU): a = 2 * pi * i / NU + 1e-3; w = 1 + amp * k * (.6 * math.sin(a * folds + .8 * math.sin(a * 2)) + .4 * math.sin(a * (folds * 1.7) + 2)); v.append((float(X(zz)) * math.cos(a) * w, float(Y(zz)) * math.sin(a) * w, zz))
    o = mesh("skirt", v, grid_faces(NU, NZ), m, True, s.hips); o.modifiers.new("s", "SOLIDIFY").thickness = .010; s.skirt_ob = o; return o
# ---- hats, sized from the skull so nothing pokes through
def brimhat(s, m, bandm, z=.16, brim=.12, crown=.22, tip=0., pinch=True, dip=.02):
    rx, ry, cy = s.ring(z, .016); f = lambda p, a: Vector((p.x * (1 - (.16 if pinch else 0) * clamp((p.z - .10) / .12) * max(0, -math.sin(a)) * (.5 + .5 * math.cos(2 * a + 0))), p.y, p.z - (.045 * clamp((p.z - crown * .75) / .06) * math.exp(-(p.x / .07) ** 2) if pinch else 0) - dip * (max(0, -math.sin(a)) - .4 * abs(math.cos(a)) ** 2) * clamp((math.hypot(p.x / rx, p.y / ry) - 1.02) / .25)))
    top = max(p.z for p in s.hv) - z; crown = max(crown, top + (.075 if pinch else .03))
    A = [lathe(smoothprof([(1.0, 0), (1 + brim / rx * .5, -.006), (1 + brim / rx, .004), (1 + brim / rx, .014), (1 + brim / rx * .5, .010), (1.02, .016)], 5) + s.clear(smoothprof([(1.02, .017), (1.0, .06), (.97, crown * .7), (.92, crown * .93), (.86, crown), (.70, crown + .022), (.0005, crown + .020)], 5), z), m, 72, sx=rx, sy=ry, fn=f, cap=False), lathe([(1.015, .016), (1.030, .020), (1.018, .062), (1.003, .066)], bandm, 72, sx=rx, sy=ry, cap=False)]
    o = join(A); o.parent = s.head; o.location = (0, cy, z); o.rotation_euler = (tip, 0, 0); s.hat = o; return o
def cap_(s, m, vis, z=.13, tip=0., puff=.05, h=.13, visor=.12, badge=None, stiff=False, drop=.05):
    rx, ry, cy = s.ring(z, .016); pr = [(1.0, 0), (1.03, .004), (1.03, .050), (1.0 + puff / rx, .085 if not stiff else .11), (1.0 + puff / rx * 1.02, .105 if not stiff else .135), (.80, h), (.0005, h + .012)]
    h = max(h, max(p.z for p in s.hv) - z + .030); pr[-2:] = [(.80, h), (.0005, h + .012)]
    A = [lathe(s.clear(smoothprof(pr, 5), z), m, 64, sx=rx, sy=ry, cap=False), patch(vis, lambda u, v: Vector(((rx * 1.0 + visor * v * .55) * math.sin((u - .5) * 2.1), -(ry * 1.0 + visor * v) * math.cos((u - .5) * 2.1), .012 - drop * v - .02 * v * v)), 26, 8, None, .008)]
    if stiff: A.append(tube(s.brass, [(rx * 1.045 * math.sin(a), -ry * 1.045 * math.cos(a), .026) for a in np.linspace(-1.2, 1.2, 24)], .006, n=6))
    if badge: b = mat("badge", (.80, .60, .22), .25, 1); A += [ball(b, 1, None, (0, -ry * 1.05 - (puff if stiff else 0) * .5, .070), (-.25, 0, 0), (.032, .009, .036), n=18), ball(b, 1, None, (0, -ry * 1.05 - (puff if stiff else 0) * .5 - .008, .070), None, (.014, .007, .016), n=12)]
    o = join(A); o.parent = s.head; o.location = (0, cy, z); o.rotation_euler = (tip, 0, 0); s.hat = o; return o
def beard(s, kind, n=2600, ln=.09):
    rs = np.random.RandomState(s.seed + 9); R = []; W, D, H = s.W, s.D, s.H
    while len(R) < n:
        x, z = rs.uniform(-1, 1) * W, rs.uniform(-1.02, .10) * H; p = s.on(x, z, .002)
        if p.y > .03 or abs(p.x) < 1e-6 or p.y == 0: continue
        f = abs(x) / W; top = s.MZ / H + .02 + .75 * max(0, f - .30) ** 1.1
        if z / H > top or (z > s.MZ - .024 and f < .26): continue
        R.append((p, (x / W * .7, -.45, -.9 if f < .6 else -.6)))
    v, fc = s.hv, s.hfaces; t = lambda q: q.y < .02 and q.z / H < s.MZ / H - .05 + .62 * max(0, abs(q.x) / W - .30) ** 1.1 and q.y < -.06 and not (q.z > s.MZ - .05 and abs(q.x) < W * .28); mesh("bcap", [q * 1.008 for q in v], [g for g in fc if all(t(v[i]) for i in g)], hair_mat(s.hairc), True, s.head); s.tuft(R, ln, .0038, .006)
def moustache(s, w=.11, ln=.07, n=520, droop=.6, col=None, thick=.018, up=.0):
    rs = np.random.RandomState(s.seed + 3); hm = hair_mat(col or s.hairc); z0 = s.MZ + .040
    for sd in (-1, 1):
        path = lambda t: s.on(sd * w * t, z0 - droop * .05 * t * t + up * t ** 3, .010 + thick * .4); tube(hm, [path(t) for t in np.linspace(.0, .92, 12)], thick, s.head, n=12, taper=lambda q: .55 + .6 * math.sin(clamp(q * .8 + .15) * pi)); R = []
        for _ in range(n): t = rs.uniform(0, 1) ** .8; p = path(t) + Vector((0, -thick * rs.uniform(.2, .95), thick * rs.uniform(-.8, .8))); R.append((p, (sd * (.55 + .5 * t), -.18, -droop + up * 9 * t)))
        s.tuft(R, ln, .0032, .003, 7 + sd, None, hm)
def glasses(s, r=.105, z=None, m=None):
    m = m or mat("specs", (.35, .04, .06), .25, coat=.8); ex = s.eyes["L"].location.x; z = s.eyes["L"].location.z; y = s.eyes["L"].location.y - s.ER - .024; g = []
    for sd in (-1, 1):
        g.append(tube(m, [(sd * ex + r * math.cos(a), y, z + r * .86 * math.sin(a) + (.018 * max(0, math.cos(a) * sd)) ** 1) for a in np.linspace(0, 2 * pi, 41)[:-1]], .0085, s.head, closed=True, n=8)); rx, ry, _ = s.ring(z, .018); g.append(tube(m, [*[(sd * max(abs((s.bvh.ray_cast(Vector((sd * 2, yy, z + .015)), Vector((-sd, 0, 0)))[0] or Vector((ex + r, 0, 0))).x) + .012, (ex + r) * (1 - .25 * j / 7)), yy, z + .018) for j, yy in enumerate(np.linspace(y, .03, 8))]], .007, s.head, n=8))
    g.append(tube(m, [(-(ex - r), y, z + .015), (0, y - .010, z + .028), (ex - r, y, z + .015)], .007, s.head, n=8)); return join(g)

# ================================================================= the cast
def pilot():
    lea = cloth("bomber", (.105, .040, .016), "leather"); shirt = cloth("p_shirt", (.66, .60, .47), "cotton"); fur = cloth("shear", (.62, .47, .28), "wool", (.44, .31, .17)); knit = cloth("p_knit", (.050, .022, .012), "knit"); s_ = (.42, .24, .10)
    def dress(s):
        s.fat_ = 0; band(s, -.115, -.045, knit, .004, .010); T = s.tor
        add(s, patch(shirt, lambda u, v: s.out((u - .5) * 2 * lerp(.012, .072, v), lerp(.30, .50, v), .004), 8, 12, T)); z = mat("zip", (.72, .66, .52), .3, 1)
        for i in range(34): p = s.out(0, -.04 + i * .0098, .008); add(s, box(z, .013, .006, .005, T, p, None, 0))
        for sd in (-1, 1):
            stitch(s, [s.out(sd * .022, q, .003) for q in np.linspace(-.04, .28, 14)], s_); pocket(s, lea, sd * .108, .045, .080, .085, True, s_); stitch(s, [s.out(sd * lerp(.03, .17, k), .335 - .012 * math.sin(k * pi), .003) for k in np.linspace(0, 1, 12)], s_)
            add(s, patch(fur, lambda u, v: s.out(sd * (lerp(.008, .070, v ** .9) + u * lerp(.035, .072, math.sin(clamp(v * 1.05) * pi) ** .6 if v < .95 else .4)), lerp(.255, .515, v), .012 + .016 * math.sin(u * pi)), 12, 22, T, .012)); rs = np.random.RandomState(3 + sd); R = []
            for _ in range(620): u, v = rs.uniform(0, 1), rs.uniform(.02, 1); p = s.out(sd * (lerp(.008, .070, v ** .9) + u * lerp(.035, .072, math.sin(clamp(v * 1.05) * pi) ** .6 if v < .95 else .4)), lerp(.255, .515, v), .024 + .012 * math.sin(u * pi)); R.append((p, (rs.normal(0, .6), -1, rs.normal(0, .6))))
            s.tuft(R, .017, .0030, .004, 20 + sd, T, hair_mat((.60, .44, .25)))
        rx, ry = float(s.fx(s.z1)), float(s.fy(s.z1)); add(s, tube(fur, [(math.cos(a) * (rx + .030), math.sin(a) * (ry + .030) + .004, s.z1 + .014 + .014 * math.sin(a)) for a in np.linspace(-.35, pi + .35, 26)], .034, T, n=14)); collar(s, shirt, None, h=.045, spread=.030, tip=.02)
        for k in ("L", "R"): fo = s.arms[k][1]; L = s.al[1]; add_cuff(s, fo, L, knit)
    return Toon("pilot", head=(.265, .285, .365), jaw=.30, crown=.02, cheek=.05, chin=.10, eyes=(.104, .055, .083), eye=(.13, .27, .22), lids=.40, nose=("big", 1.38), mouth=(-.52, .95), tone=(.75, .46, .32), blush=.62, hair=(.135, .060, .024), style="messy", hairn=5200, brow=(.9, None),
                body=((-.115, .158, .125), (.02, .160, .128), (.20, .185, .142), (.36, .205, .150), (.45, .175, .128), (.52, .095, .088)), leg=.76, hip=(.080, .15), th=(.086, .062), sh=(.180, .425), arm=(.255, .235), ar=(.068, .054), top=lea, trous=cloth("p_trous", (.23, .175, .10), "cotton"), shoe=(.055, .024, .010), extra=(dress,), seed=3)
def add_cuff(s, fo, L, m, r=1.04):
    a = s.ar[1]; o = lathe([(a * .7, -L - .012), (a * r, -L - .012), (a * (r + .10), -L + .002), (a * (r + .10), -L + .040), (a * (r + .02), -L + .048)], m, 32, parent=fo, cap=False); return o

def doubter1():
    sh_ = cloth("d1_shirt", (.72, .67, .56), "cotton", stripes=((.40, .50, .60), .030, .22)); tr = cloth("d1_tr", (.085, .060, .045), "wool", check=((.20, .13, .08), .05))
    def dress(s):
        s.fat_ = 1.6; placket(s, sh_, .0, .42, 6, mat("wbtn", (.75, .72, .65), .3, coat=.5)); band(s, -.16, -.035, tr, .006, .008); braces(s, (.52, .012, .016)); collar(s, sh_, None, h=.05, spread=.055, tip=.05); bow = cloth("d1_bow", (.45, .02, .02), "satin")
        for sd in (-1, 1): add(s, ball(bow, 1, s.tor, s.out(0, s.z1 - .035, .052) + Vector((sd * .042, 0, 0)), (0, sd * .2, 0), (.042, .020, .030), n=16, fn=lambda p: Vector((p.x, p.y * (1 + .25 * math.sin(p.z * 14)), p.z * (.55 + .5 * abs(p.x))))))
        add(s, ball(bow, .015, s.tor, s.out(0, s.z1 - .035, .058), n=12))
        moustache(s, .165, .085, 900, .75, (.085, .038, .016), .031)
    return Toon("doubter1", head=(.375, .335, .295), jaw=.02, crown=.22, cheek=.13, eyes=(.118, .055, .080), eye=(.20, .12, .05), lids=.14, nose=("ball", 1.55), mouth=(-.52, 1.05), tone=(.78, .47, .36), blush=.6, hair=(.10, .045, .018), style="bald", hairn=1500, brow=(1.5, (.085, .038, .016)), ears=1.05,
                body=((-.17, .235, .205), (-.02, .320, .285), (.12, .345, .320), (.26, .305, .265), (.38, .215, .185), (.44, .120, .115)), belly=.045, leg=.42, hip=(.125, .2), th=(.128, .098), sh=(.262, .325), arm=(.185, .165), ar=(.092, .066), neck=.12, top=sh_, trous=tr, shoe=(.030, .014, .010), fore=True, extra=(dress,), seed=7, hc=.44 + .235)

def doubter2(sit=False):
    co = cloth("d2_coat", (.055, .105, .060), "wool", (.030, .062, .036)); tr = cloth("d2_tr", (.075, .072, .070), "wool"); shirt = cloth("d2_sh", (.66, .62, .54), "cotton"); tie = cloth("d2_tie", (.30, .055, .030), "satin", stripes=((.62, .45, .12), .035, .3))
    def dress(s):
        s.fat_ = 0; lapels(s, co, .24, .60, .062, shirt, tie); collar(s, shirt, None, h=.045, spread=.02, tip=.02); placket(s, co, -.13 if sit else -.44, .235, 3 if sit else 5, mat("hornb", (.16, .09, .04), .3, coat=.6)); band(s, .055, .100, co, .006, .008); add(s, box(mat("hornb", (.16, .09, .04), .3, coat=.6), .05, .012, .055, s.tor, s.out(-.02, .078, .020), None, .008))
        for sd in (-1, 1): pocket(s, co, sd * .105, .0 if sit else -.085, .075, .07, True); stitch(s, [s.out(sd * .024, q, .013) for q in np.linspace(-.13, .22, 12)], (.10, .16, .10))
        f = cloth("d2_hat", (.20, .20, .205), "wool"); brimhat(s, f, cloth("d2_band", (.03, .03, .032), "satin"), .20, .135, .20)
        moustache(s, .055, .022, 200, .4, (.10, .09, .08), .008)
    s = Toon("doubter2", head=(.205, .245, .415), jaw=.22, crown=.05, cheek=.03, chin=.36, eyes=(.082, .075, .068), eye=(.25, .30, .33), lids=.24, nose=("natural", 1.25), mouth=(-.50, .80), tone=(.72, .47, .36), blush=.25, hair=(.13, .115, .10), style="under", hatz=.20, hairn=1500, brow=(1.0, None), ears=1.0,
             body=(((-.15, .172, .138), (-.12, .176, .140)) if sit else ((-.46, .250, .215), (-.30, .222, .188), (-.12, .178, .142))) + ( (.07, .148, .118), (.30, .178, .130), (.48, .200, .135), (.57, .160, .118), (.65, .078, .078),), leg=.98, hip=(.075, .14), th=(.074, .056), sh=(.180, .545), arm=(.31, .29), ar=(.062, .050), neck=.062, top=co, trous=tr, shoe=(.022, .018, .016), foot=1.12, extra=(dress,), seed=12, hc=.65 + .40)
    if sit:  # the coat falls open over both thighs
        for k, sd in (("L", 1), ("R", -1)): o = lathe([(.082, -.27), (.093, -.272), (.096, -.255), (.092, -.10), (.090, .02), (.070, .06)], co, 36, cap=False, fn=lambda p, a: Vector((p.x * (1 + .03 * math.sin(a * 5)), p.y * (1 + .03 * math.sin(a * 5)), p.z))); o.parent = s.legs[k][0]
    return s

def bartender():
    sh_ = cloth("bt_sh", (.36, .10, .055), "cotton", check=((.75, .60, .42), .060)); ap = cloth("bt_ap", (.76, .73, .66), "cotton", (.62, .57, .48)); tr = cloth("bt_tr", (.045, .048, .062), "denim")
    def dress(s):
        s.fat_ = .7; collar(s, sh_, None, h=.055, spread=.06, tip=.05); placket(s, sh_, .30, .52, 3); band(s, -.18, -.06, tr, .004, .006)
        def apr(u, v):
            z = lerp(-.47, .40, v); w = lerp(.250, .130, ss(.52, .90, v)); x = (u - .5) * 2 * w
            if z > -.12: return s.out(x, z, .016)
            p = s.out(x, -.12, .016); k = -.12 - z; return Vector((x * (1 + .10 * k), p.y - .10 * k - .014 * math.sin(u * 15) * min(1, k * 4), z))
        add(s, patch(ap, apr, 40, 50, s.tor, .007)); band(s, .015, .050, ap, .010, .012)
        for sd in (-1, 1): add(s, strap(ap, [s.out(sd * lerp(.118, .085, k), lerp(.385, .535, k), .020) for k in np.linspace(0, 1, 10)], .014, .004, s.tor))
        stitch(s, [s.out((u - .5) * .25, .388, .026) for u in np.linspace(0, 1, 10)], (.45, .40, .32)); pocket(s, ap, .0, .06, .17, .10, False, (.45, .40, .32)); tw = cloth("towel", (.62, .66, .62), "cotton", stripes=((.50, .06, .05), .05, .18))
        add(s, patch(tw, lambda u, v: s.out(-.155 + (u - .5) * .075, .045 - v * .19, .034 + .010 * math.sin(u * 9 + v * 3)), 14, 12, s.tor, .008))
        beard(s, "full", 4200, .115); moustache(s, .115, .06, 500, .55, None, .020)
    return Toon("bartender", head=(.315, .300, .340), jaw=.02, crown=.08, cheek=.06, box_=1.18, eyes=(.112, .070, .070), eye=(.08, .20, .34), lids=.18, nose=("ball", 1.35), mouth=(-.50, .9), tone=(.76, .46, .34), blush=.55, hair=(.36, .35, .34), style="slick", hairn=2600, brow=(1.45, (.30, .29, .28)), ears=1.1,
                body=((-.20, .265, .215), (.0, .310, .265), (.16, .325, .280), (.36, .335, .245), (.50, .270, .195), (.60, .130, .120)), belly=.03, leg=.74, hip=(.120, .2), th=(.128, .098), sh=(.300, .455), arm=(.270, .245), ar=(.110, .084), hand=1.28, neck=.125, top=sh_, trous=tr, shoe=(.028, .020, .016), foot=1.2, fore=True, extra=(dress,), seed=21, hc=.60 + .275)

def guest():
    dr = cloth("g_dress", (.045, .115, .33), "cotton", (.028, .070, .22), check=None); wh = cloth("g_white", (.78, .74, .67), "cotton")
    def dress(s):
        s.fat_ = .3; skirt(s, dr, ((.066, .206, .181), (.0, .240, .215), (-.12, .290, .266), (-.30, .330, .310), (-.46, .372, .350)), 11, .075); band(s, .045, .085, wh, .004, .008); buttons(s, np.linspace(.12, .36, 5), 0, .011, mat("pearl", (.80, .76, .70), .2, coat=1)); dots = mat("dots", (.72, .72, .70), .7); rs = random.Random(4)
        for i in range(70): a = i * 2.39996; z = .10 + (i % 24) / 24 * .30; add(s, ball(dots, 1, s.tor, s.surf(a, z, .001), (0, 0, a + pi / 2), (.0085, .003, .0085), n=8))
        for i in range(150): a = i * 2.39996; k = (i / 150) ** .8; z = lerp(-.14, -.45, k); r = lerp(.29, .372, k); h = s.skirt_ob.closest_point_on_mesh(Vector((r * math.cos(a) * 1.2, r * .94 * math.sin(a) * 1.2, z))); o = ball(dots, 1, s.hips, h[1] + h[2] * .001, None, (.0085, .0085, .003), n=8); o.rotation_euler = h[2].to_track_quat("Z", "Y").to_euler()
        rx, ry = float(s.fx(s.z1)), float(s.fy(s.z1)); add(s, *[patch(wh, lambda u, v, sd=sd: s.surf(-pi / 2 + sd * (.05 + 1.5 * u), s.z1 - .012 - v * (.075 - .030 * u) - .012 * abs(math.sin(u * 16)) * v, .008 + .008 * v), 30, 7, s.tor, .006) for sd in (-1, 1)]); pe = mat("pearl", (.80, .76, .70), .2, coat=1)
        for a in np.linspace(0, 2 * pi, 25)[:-1]: add(s, ball(pe, .0125, s.tor, s.surf(a, s.z1 - .010 + .012 * math.sin(a), .013), n=10))
        glasses(s, .098); ex, ry, _ = s.ring(-.10, .012); [ball(mat("earr", (.75, .10, .08), .2, coat=1), .021, s.head, (sd * (ex + .014), .02, -.115), n=14) for sd in (-1, 1)]
    return Toon("guest", head=(.300, .295, .315), jaw=.20, crown=.05, cheek=.12, chin=.04, eyes=(.110, .035, .078), eye=(.10, .33, .16), lids=.12, nose=("button", 1.35), mouth=(-.52, .82), tone=(.80, .52, .41), blush=.65, hair=(.50, .095, .020), style="curly", hairn=5200, brow=(.62, (.34, .07, .02)), lash=True, lipc=(.55, .03, .04), ears=.8,
                body=((-.06, .220, .200), (.065, .195, .170), (.22, .228, .205), (.34, .205, .170), (.42, .155, .130), (.485, .078, .075)), leg=.60, hip=(.095, .16), sh=(.180, .365), arm=(.205, .195), ar=(.072, .044), hand=.92, neck=.062, top=dr, shoe=(.42, .03, .035), foot=.92, skirt=True, fore=None, extra=(dress,), seed=31, hc=.485 + .265)

def judge():
    ro = cloth("j_robe", (.017, .015, .021), "wool", (.030, .026, .036)); wh = cloth("j_wh", (.80, .77, .70), "cotton")
    def dress(s):
        s.fat_ = 0; pass
        for i in range(30): # pleats fall from the yoke
            a = 2 * pi * i / 30 + .06
            if abs(math.sin(a) + 1) < .02: continue
            add(s, tube(ro, [s.surf(a, z, .004) for z in np.linspace(.58, -.795, 26)], .020, s.tor, n=8, taper=lambda q: .25 + 1.1 * q))
        band(s, .575, .635, ro, .010, .012)
        for sd in (-1, 1): add(s, patch(wh, lambda u, v: s.out(sd * (.008 + .042 * u) + sd * .010 * v, s.z1 - .012 - v * (.15 + .02 * u), .026 + .006 * v), 6, 10, s.tor, .006))
        add(s, lathe([(1.0, -.02), (1.08, 0), (1.06, .035), (.98, .04)], wh, 36, sx=float(s.fx(s.z1)), sy=float(s.fy(s.z1)), parent=s.tor, loc=(0, 0, s.z1), cap=False))
    return Toon("judge", head=(.180, .185, .215), jaw=.10, crown=.10, cheek=.16, chin=.06, eyes=(.068, .040, .048), eye=(.18, .14, .10), lids=.22, nose=("ball", .95), mouth=(-.54, .62), tone=(.78, .44, .35), blush=.75, hair=(.30, .285, .26), style="bald", hairn=900, brow=(3.0, (.74, .72, .68)), ears=.95,
                body=((-.80, .560, .450), (-.50, .500, .395), (-.18, .450, .345), (.10, .425, .320), (.36, .420, .300), (.52, .370, .255), (.62, .235, .170), (.70, .080, .080)), leg=.90, hip=(.15, .2), th=(.10, .08), sh=(.320, .490), arm=(.31, .28), ar=(.120, .118), hand=1.05, neck=.062, top=ro, trous=ro, shoe=(.02, .015, .012), extra=(dress,), seed=41, hc=.70 + .165)

def guard():
    un = cloth("gu_un", (.040, .080, .215), "wool", (.026, .052, .145)); tr = cloth("gu_tr", (.028, .036, .070), "wool"); bk = cloth("gu_blk", (.016, .015, .017), "leather")
    def dress(s):
        s.fat_ = 1; placket(s, un, -.02, .40, 6, s.brass, w=.020); [pocket(s, un, sd * .125, .275, .085, .080, True, (.10, .16, .34)) for sd in (-1, 1)]; band(s, -.185, -.05, tr, .004, .006); belt(s, -.075, (.016, .015, .017)); collar(s, un, None, h=.05, spread=.05, tip=.04); b = mat("badge", (.80, .60, .22), .25, 1)
        c = s.out(.125, .375, .016); add(s, ball(b, 1, s.tor, c, None, (.024, .008, .028), n=16)); tie = cloth("gu_tie", (.016, .016, .020), "satin"); add(s, patch(tie, lambda u, v: s.out((u - .5) * 2 * lerp(.026, .012, v), lerp(.23, .435, v), .021), 5, 12, s.tor, .006), ball(tie, .017, s.tor, s.out(0, .440, .030), n=12))
        for sd in (-1, 1): add(s, patch(un, lambda u, v: s.surf(-pi / 2 + sd * (pi / 2 + (v - .5) * .30), lerp(.335, .425, u), .012), 10, 6, s.tor, .008), ball(s.brass, .009, s.tor, s.surf(0 if sd > 0 else pi, .420, .024), n=10))
        p = s.surf(-.25, -.055, .034); add(s, tube(bk, [p + Vector((0, 0, .02)), p + Vector((.012, 0, -.16))], .017, s.tor, n=10)); cap_(s, un, bk, .135, .03, .075, .150, .115, True, True, .030); moustache(s, .070, .030, 260, .3, (.20, .10, .04), .013)
    return Toon("guard", head=(.330, .315, .300), jaw=-.06, crown=.16, cheek=.16, chin=0, eyes=(.110, .000, .070), eye=(.12, .24, .36), lids=.40, nose=("ball", 1.15), mouth=(-.55, .85), tone=(.79, .50, .39), blush=.6, hair=(.22, .11, .045), style="under", hatz=.135, hairn=1500, brow=(.02, None), ears=1.1,
                body=((-.20, .275, .240), (-.04, .315, .285), (.10, .310, .280), (.26, .265, .220), (.38, .225, .175), (.47, .115, .110)), belly=.03, leg=.60, hip=(.120, .19), th=(.125, .092), sh=(.238, .345), arm=(.220, .200), ar=(.090, .068), neck=.115, top=un, trous=tr, shoe=(.016, .015, .017), foot=1.05, extra=(dress,), seed=52, hc=.47 + .245)

def cellmate():
    st = cloth("c_st", (.66, .63, .56), "cotton", (.54, .50, .43), stripes=((.050, .048, .055), .085, .46)); tr = cloth("c_tr", (.66, .63, .56), "cotton", (.54, .50, .43), stripes=((.050, .048, .055), .0775, .46)); sl = cloth("c_sl", (.66, .63, .56), "cotton", (.54, .50, .43), stripes=((.050, .048, .055), .0875, .46))
    def dress(s):
        s.fat_ = .5; band(s, .725, .755, cloth("c_col", (.050, .048, .055), "cotton"), -.002, .010); placket(s, st, .52, .73, 3); band(s, -.16, -.11, st, .002, .010)
        num = text("0956", mat("c_ink", (.03, .03, .035), .8), .060, None, font="serif.ttf"); pt = mat("c_patch", (.74, .70, .60), .9, bump=(200, .3)); add(s, patch(pt, lambda u, v: s.out(.175 + (u - .5) * .155, .475 + (v - .5) * .075, .008), 10, 5, s.tor, .004)); p = s.out(.175, .475, .016); q = s.out(.205, .475, .016); num.parent = s.tor; num.location = p; num.rotation_euler = (pi / 2, 0, math.atan2(q.y - p.y, q.x - p.x))
    return Toon("cellmate", head=(.255, .270, .300), jaw=-.26, crown=.20, cheek=.10, chin=.10, box_=1.12, eyes=(.088, .055, .058), eye=(.20, .11, .05), lids=.14, nose=("broken", 1.05), mouth=(-.55, .85), tone=(.63, .37, .26), blush=.60, stubble=(.16, .11, .10), hair=(.045, .028, .020), style="buzz", hairn=5000, brow=(1.7, None), ears=1.15,
                body=((-.17, .215, .180), (.02, .235, .195), (.24, .330, .245), (.46, .440, .285), (.62, .400, .255), (.72, .220, .190), (.77, .135, .130)), leg=.72, hip=(.105, .19), th=(.120, .092), sh=(.350, .545), arm=(.350, .315), ar=(.128, .100), hand=1.50, neck=.130, top=st, sleeve=sl, trous=tr, shoe=(.045, .030, .022), foot=1.25, extra=(dress,), seed=61, hc=.77 + .205)

# ---- the crowd
def taxi():
    v_ = cloth("tx_v", (.62, .36, .030), "wool", (.44, .23, .016)); sh_ = cloth("tx_s", (.60, .62, .60), "cotton"); tr = cloth("tx_t", (.055, .060, .075), "denim")
    def dress(s): s.fat_ = .2; collar(s, sh_, None, h=.05, spread=.05, tip=.04); lapels(s, v_, .16, .50, .070, sh_, cloth("tx_tie", (.05, .10, .06), "satin")); buttons(s, (-.02, .05, .12), 0, .010); [pocket(s, v_, sd * .11, .02, .07, .05, False) for sd in (-1, 1)]; cap_(s, cloth("tx_cap", (.62, .36, .030), "wool"), cloth("gu_blk", (.016, .015, .017), "leather"), .170, 0, .045, .13, .11, True)
    return Toon("taxi", head=(.285, .30, .325), jaw=-.05, crown=.10, cheek=.02, chin=.12, eyes=(.105, .050, .074), eye=(.12, .08, .04), nose=("hook", 1.5), mouth=(-.52, 1.0), tone=(.56, .33, .215), stubble=(.12, .08, .07), hair=(.03, .02, .015), style="under", hatz=.170, hairn=1500, brow=(.9, None), body=((-.15, .195, .165), (.05, .225, .200), (.22, .225, .180), (.40, .220, .155), (.48, .165, .125), (.55, .085, .085)), leg=.62, sh=(.205, .425), arm=(.235, .215), ar=(.080, .058), top=v_, sleeve=sh_, trous=tr, fore=True, extra=(dress,), seed=71, hc=.55 + .27)
def lady():
    pk = cloth("ld_c", (.62, .205, .235), "wool", (.46, .13, .16)); fur = hair_mat((.55, .47, .38))
    def dress(s):
        s.fat_ = 0; skirt(s, pk, ((.036, .141, .121), (-.03, .168, .146), (-.16, .215, .190), (-.38, .245, .222), (-.58, .262, .240)), 7, .05); placket(s, pk, .02, .36, 4, mat("ld_b", (.70, .55, .25), .25, 1)); band(s, .015, .055, cloth("ld_b", (.09, .02, .03), "leather"), .004, .006); rs = np.random.RandomState(2); R = []
        for _ in range(2600): a = rs.uniform(0, 2 * pi); z = rs.uniform(.375, .505); p = s.surf(a, z, .006); R.append((p, (p.x, p.y, -.12)))
        s.tuft(R, .050, .0034, .006, 3, s.tor, fur); h = cloth("ld_h", (.30, .055, .085), "wool"); rx, ry, cy = s.ring(.13, .044); o = join([lathe(smoothprof([(1.02, -.04), (1.10, -.035), (1.06, .0), (1.0, .06), (.92, .16), (.65, .245), (.0005, .270)], 6), h, 60, sx=rx, sy=ry, cap=False), ball(cloth("ld_fl", (.75, .55, .45), "satin"), 1, None, (rx * .92, -ry * .45, .05), (0, 0, .9), (.052, .022, .052), n=20, fn=lambda p: p * (1 + .22 * math.cos(math.atan2(p.x, p.z) * 5)))]); o.parent = s.head; o.location = (0, cy, .13); s.hat = o
    return Toon("lady", head=(.245, .260, .315), jaw=.34, crown=.02, cheek=.05, eyes=(.098, .040, .080), eye=(.07, .22, .44), lids=.24, nose=("button", .95), mouth=(-.55, .72), tone=(.82, .56, .46), blush=.5, hair=(.62, .42, .15), style="bob", hatz=.15, hairn=3000, brow=(.5, (.35, .20, .07)), lash=True, lipc=(.60, .02, .05), ears=0, body=((-.05, .150, .128), (.04, .128, .108), (.20, .165, .150), (.32, .162, .126), (.42, .130, .105), (.50, .060, .060)), leg=.74, hip=(.072, .12), sh=(.142, .375), arm=(.225, .215), ar=(.056, .042), hand=.86, neck=.052, top=pk, shoe=(.09, .02, .03), foot=.86, skirt=True, extra=(dress,), seed=81, hc=.50 + .255)
def jazzman():
    su = cloth("jz_s", (.42, .30, .075), "wool", (.30, .20, .045), check=((.62, .48, .18), .07)); sh_ = cloth("jz_sh", (.28, .035, .10), "satin"); 
    def dress(s): s.fat_ = 0; lapels(s, su, .14, .52, .066, sh_, cloth("jz_t", (.03, .03, .035), "satin")); collar(s, sh_, None, h=.045, spread=.03, tip=.02); buttons(s, (.03, .11), 0, .012); band(s, -.19, -.14, su, .002, .006); add(s, patch(cloth("jz_h", (.70, .66, .58), "cotton"), lambda u, v: s.out(.112 + (u - .5) * .045, .335 + v * .035 * (1 - abs(2 * u - 1) * .6), .018), 8, 5, s.tor, .004)); brimhat(s, cloth("jz_hat", (.07, .040, .022), "wool"), cloth("jz_t", (.28, .035, .10), "satin"), .17, .075, .145, 0, False, .0); moustache(s, .058, .016, 160, .2, (.015, .010, .008), .007)
    return Toon("jazzman", head=(.262, .285, .335), jaw=.16, crown=.08, cheek=.10, eyes=(.104, .052, .082), eye=(.12, .06, .025), lids=.20, nose=("ball", 1.3), mouth=(-.50, 1.15), tone=(.235, .115, .065), blush=.25, hair=(.014, .010, .008), style="under", hatz=.17, hairn=1500, brow=(1.0, None), body=((-.19, .178, .150), (.02, .160, .135), (.24, .200, .150), (.41, .225, .150), (.49, .170, .122), (.56, .080, .080)), leg=.80, hip=(.078, .13), th=(.082, .062), sh=(.200, .435), arm=(.260, .245), ar=(.068, .052), neck=.066, top=su, trous=su, shoe=(.55, .50, .42), extra=(dress,), seed=91, hc=.56 + .285)
def newsboy():
    ve = cloth("nb_v", (.14, .175, .145), "knit", (.09, .12, .10)); sh_ = cloth("nb_s", (.64, .60, .50), "cotton"); tr = cloth("nb_t", (.20, .125, .065), "wool")
    def dress(s): s.fat_ = 0; collar(s, sh_, None, h=.045, spread=.05, tip=.04); band(s, -.10, -.065, ve, .003, .008); band(s, .255, .275, ve, .001, .005, a0=-pi, a1=0.); b = cloth("nb_bag", (.40, .30, .17), "denim"); add(s, strap(b, [s.out(lerp(-.115, .135, k), lerp(.355, -.03, k), .014) for k in np.linspace(0, 1, 16)], .018, .004, s.tor), strap(b, [s.out(lerp(-.115, .135, k), lerp(.355, -.03, k), .014, True) for k in np.linspace(0, 1, 16)], .018, .004, s.tor)); cap_(s, cloth("nb_cap", (.24, .155, .085), "wool", check=((.42, .30, .17), .055)), cloth("nb_vis", (.24, .155, .085), "wool"), .145, 0, .085, .130, .080)
    return Toon("newsboy", head=(.300, .295, .305), jaw=.10, crown=.04, cheek=.15, eyes=(.112, .030, .092), eye=(.08, .32, .20), lids=.04, nose=("button", 1.05), mouth=(-.50, 1.05), tone=(.82, .54, .42), blush=.55, freckles=True, hair=(.55, .19, .045), style="under", hatz=.145, hairn=1700, brow=(.9, (.36, .12, .03)), ears=1.3, body=((-.10, .145, .125), (.05, .142, .122), (.20, .152, .126), (.29, .142, .115), (.37, .068, .066)), leg=.44, hip=(.070, .12), th=(.074, .058), foot=.88, sh=(.138, .270), arm=(.165, .155), ar=(.056, .044), hand=.84, neck=.055, top=ve, sleeve=sh_, trous=tr, shoe=(.06, .030, .016), extra=(dress,), seed=101, hc=.37 + .245)
def granny():
    dr = cloth("gr_d", (.20, .115, .235), "cotton", (.13, .07, .16)); kn = cloth("gr_k", (.42, .38, .20), "knit", (.30, .27, .13))
    def dress(s):
        s.fat_ = .2; skirt(s, dr, ((.10, .212, .194), (-.02, .232, .214), (-.14, .268, .245), (-.36, .300, .285), (-.52, .318, .302)), 9, .06); add(s, mesh("shawl", [s.surf(a, lerp(.418, .372 - .26 * abs(math.sin(a)) ** 5, v), .012 + .022 * v) for v in np.linspace(0, 1, 9) for a in np.linspace(0, 2 * pi, 61)[:-1]], grid_faces(60, 9), kn, True, s.tor)); add(s, ball(mat("brooch", (.10, .35, .30), .15, coat=1), .021, s.tor, s.out(0, .375, .030), n=16)); glasses(s, .080, m=mat("wire", (.75, .60, .30), .25, 1)); b = s.hf(Vector((0, .45, .89)).normalized()); hm = s.hair; ball(hm, 1, s.head, b + Vector((0, .02, .065)), None, (.095, .095, .085), n=28); s.tuft([(b + Vector((.092 * math.cos(q) * math.cos(w), .02 + .092 * math.sin(q) * math.cos(w), .065 + .082 * math.sin(w))), (-math.sin(q), math.cos(q), .4)) for q, w in np.random.RandomState(1).uniform((0, -1), (6.28, 1.5), (900, 2))], .055, .0036, 0, 8)
    return Toon("granny", head=(.262, .270, .275), jaw=.14, crown=.02, cheek=.17, chin=.14, eyes=(.092, .025, .062), eye=(.20, .30, .42), lids=.26, nose=("hook", 1.0), mouth=(-.50, .75), tone=(.80, .56, .47), blush=.6, hair=(.68, .66, .64), style="bun", hairn=4200, brow=(.8, (.60, .58, .55)), ears=.95, body=((-.05, .200, .185), (.10, .198, .180), (.24, .205, .172), (.34, .175, .140), (.42, .070, .070)), leg=.56, hip=(.08, .14), sh=(.162, .300), arm=(.185, .175), ar=(.068, .046), hand=.88, neck=.058, top=dr, shoe=(.05, .035, .03), foot=.9, skirt=True, extra=(dress,), seed=111, hc=.42 + .205)
def cook():
    j = cloth("ck_j", (.76, .74, .68), "cotton", (.66, .63, .55)); tr = cloth("ck_t", (.42, .42, .42), "cotton", check=((.06, .06, .07), .045))
    def dress(s):
        s.fat_ = .8; [buttons(s, np.linspace(.08, .40, 5), x, .012, mat("ckb", (.10, .10, .11), .3, coat=.5)) for x in (-.055, .055)]; sc = cloth("ck_sc", (.55, .035, .025), "cotton"); rx, ry = float(s.fx(s.z1)), float(s.fy(s.z1)); add(s, tube(sc, [(math.cos(a) * (rx + .012), math.sin(a) * (ry + .012), s.z1 - .004 + .012 * math.sin(a)) for a in np.linspace(0, 2 * pi, 33)[:-1]], .027, s.tor, closed=True, n=12), ball(sc, .030, s.tor, s.out(0, s.z1 - .03, .050), n=14)); band(s, -.17, -.10, j, .002, .008); moustache(s, .150, .040, 520, .1, None, .014, .075); m = cloth("ck_h", (.78, .76, .71), "cotton"); rx, ry, cy = s.ring(.165, .016)
        o = join([lathe(s.clear([(1.0, 0), (1.02, .004), (1.02, .06), (1.02, .110), (1.0, .114)], .165), m, 60, sx=rx, sy=ry, cap=False), lathe(smoothprof([(1.0, .108), (1.22, .160), (1.34, .230), (1.20, .310), (.72, .350), (.0005, .345)], 6), m, 80, sx=rx, sy=ry, cap=False, fn=lambda p, a: Vector((p.x * (1 + .05 * math.sin(a * 11)), p.y * (1 + .05 * math.sin(a * 11)), p.z + .012 * math.sin(a * 5))))]); o.parent = s.head; o.location = (0, cy, .165); o.rotation_euler = (0, .04, 0); s.hat = o
    return Toon("cook", head=(.320, .300, .315), jaw=.0, crown=.12, cheek=.18, eyes=(.112, .045, .076), eye=(.10, .06, .03), nose=("ball", 1.7), mouth=(-.55, 1.0), tone=(.76, .46, .32), blush=.7, hair=(.03, .020, .015), style="under", hatz=.165, hairn=1500, brow=(1.0, None), body=((-.18, .235, .205), (.02, .275, .250), (.18, .270, .235), (.34, .230, .180), (.43, .190, .150), (.50, .100, .098)), belly=.03, leg=.52, hip=(.11, .18), th=(.11, .085), sh=(.218, .375), arm=(.205, .185), ar=(.088, .062), neck=.10, top=j, trous=tr, shoe=(.03, .025, .022), extra=(dress,), seed=121, hc=.50 + .255)
CAST = dict(pilot=pilot, doubter1=doubter1, doubter2=doubter2, bartender=bartender, guest=guest, judge=judge, guard=guard, cellmate=cellmate)
CROWD = dict(taxi=taxi, lady=lady, jazzman=jazzman, newsboy=newsboy, granny=granny, cook=cook)
