"""Clothes, hats, hair pieces shared by the whole series.  Every garment piece is placed on the body surface with s.out(), so it always sits outside the body."""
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
    add(s, patch(m, lambda u, v: s.out(x + (u - .5) * w * 2, lerp(z0, z1, v), .0095), 7, 34, s.tor, .005)); buttons(s, np.linspace(z0 + .02, z1 - .03, n), x, .0085, bm, .015)
def lapels(s, m, z0, z1, w=.075, shirt=None, tie=None):
    """Open coat: shirt triangle, tie, then lapels lying on top."""
    if shirt: add(s, patch(shirt, lambda u, v: s.out((u - .5) * 2 * lerp(.010, w * 1.05, v ** .8), lerp(z0, z1 + .02, v), .0095), 26, 34, s.tor))
    if tie: add(s, patch(tie, lambda u, v: s.out((u - .5) * 2 * lerp(.028, .013, v), lerp(z0 - .0, z1 - .005, v), .0165), 7, 26, s.tor, .006), ball(tie, 1, s.tor, s.out(0, z1 - .002, .018), None, (.021, .013, .019), n=14))
    for sd in (-1, 1): add(s, patch(m, lambda u, v: s.out(sd * (lerp(.006, w * .95, v ** .8) + u * lerp(.012, .062, math.sin(clamp(v * 1.15) * pi) ** .7 if v < .87 else .62)), lerp(z0, z1 + .025, v), .0150 + .010 * math.sin(u * pi)), 11, 34, s.tor, .007))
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

def add_cuff(s, fo, L, m, r=1.04):
    a = s.ar[1]; o = lathe([(a * .7, -L - .012), (a * r, -L - .012), (a * (r + .10), -L + .002), (a * (r + .10), -L + .040), (a * (r + .02), -L + .048)], m, 32, parent=fo, cap=False); return o

