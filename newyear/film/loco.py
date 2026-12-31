"""The train, built from zero: Cape narrow-gauge 4-4-0, tender, three carriages.  Nose to -Y, wheels stand on the rail top ZR, x = 0 between the rails."""
from places import *
from kit import _patch
ZR, GA = .20, .53
# ---------------------------------------------------------------- shapes
def rr(x0, y0, x1, y1, r=.06, n=7):
    """Rounded rectangle; r may be one radius or four (bl, br, tr, tl)."""
    R = r if isinstance(r, (tuple, list)) else (r,) * 4; o = []
    for (cx, cy, a0), q in zip(((x0 + R[0], y0 + R[0], pi), (x1 - R[1], y0 + R[1], 1.5 * pi), (x1 - R[2], y1 - R[2], 0), (x0 + R[3], y1 - R[3], .5 * pi)), R): o += [(cx + q * math.cos(a0 + k * pi / 2 / n), cy + q * math.sin(a0 + k * pi / 2 / n)) for k in range(n + 1)]
    return o
def circ(x, y, r, n=40): return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * pi, n + 1)[:-1]]
SIDE, FRONT = (pi / 2, 0, pi / 2), (pi / 2, 0, 0)     # plate drawn as (y, z) / as (x, z)
def plate(m, outline, holes=(), th=.04, bev=.010, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """Flat sheet of any outline with any holes; every edge, the holes included, is rounded."""
    c = bpy.data.curves.new("plate", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; bev = min(bev, th * .48); c.extrude = th / 2 - bev; c.bevel_depth = bev; c.bevel_resolution = 2; c.offset = -bev; c.materials.append(m)
    for P in (outline, *holes): s = c.splines.new("POLY"); s.points.add(len(P) - 1); s.use_cyclic_u = True; [setattr(q, "co", (*p, 0, 1)) for q, p in zip(s.points, P)]
    o = bpy.data.objects.new("plate", c); dg = workshop([o]); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); return link(bpy.data.objects.new("plate", me), parent, loc, rot)
def cy(m, r, y0, y1, x, z, p=None, n=40, bev=.012, r2=None): return cyl(m, r2 or r, y1 - y0, p, (x, y1, z), (pi / 2, 0, 0), r2=r if r2 else None, n=n, bev=bev)
def cx(m, r, x0, x1, y, z, p=None, n=24, bev=.008): return cyl(m, r, x1 - x0, p, (x0, y, z), (0, pi / 2, 0), n=n, bev=bev)
def ringy(m, R, r, y, z, p=None, n=64, a0=0, a1=2 * pi, x=0): f = a1 - a0 > 6.2; A = np.linspace(a0, a1, n + 1); A = A[:-1] if f else A; return tube(m, [(x + R * math.cos(a), y, z + R * math.sin(a)) for a in A], r, p, closed=f, n=8)
def stand(o, p): o.parent = p; return o
# ---------------------------------------------------------------- surfaces
@cached
def enamel(key, col, gloss=.20, top=2.3, stack=None, dust=.42):
    """Hand-painted engine enamel: soot from above and round the chimney, red dust thrown up from the track, rain streaks, hairline scratches, chips to primer and steel."""
    g = NG(key, coat=.8); z = g.x(2); c = g.mix(g.r(g.noise(1.6, 5), .32, .7), col, tuple(x * .62 for x in col)); c = g.mix(g.r(g.noise(9, 4), .45, .75, 0, .22), c, tuple(min(1, x * 1.7 + .015) for x in col)); st = g.r(g.noise(1, 5, (15, 15, .9), .3), .54, .76, 0, .55); c = g.mix(st, c, (.055, .042, .030))
    d = g.ma("MULTIPLY", g.r(g.ma("ADD", z, g.ma("MULTIPLY", g.noise(4.5, 6), .75)), 1.95, 1.05, 0, dust), g.r(g.noise(26, 4), .25, .7, .55, 1.)); c = g.mix(d, c, (.40, .235, .120)); s = g.ma("MULTIPLY", g.r(g.ma("ADD", z, g.ma("MULTIPLY", g.noise(3, 6), .5)), top, top + .55, 0, .75), g.r(g.noise(14, 5), .3, .6, .6, 1.)); c = g.mix(s, c, (.014, .012, .011))
    if stack: q = g.r(g.n("VectorMath", {0: g.co, 1: stack}, operation="DISTANCE").outputs["Value"], .95, .25, 0, .85); s = g.ma("MAXIMUM", s, q); c = g.mix(q, c, (.012, .011, .010))
    sc = g.r(g.noise(1, 2, (5, 130, 70), .5), .665, .70, 0, .55); c = g.mix(sc, c, tuple(min(1, x * 1.8 + .10) for x in col)); ch = g.r(g.noise(17, 6), .715, .73, 0, 1.); c = g.mix(ch, c, (.17, .14, .12)); g.bump(g.ma("ADD", g.ma("MULTIPLY", g.noise(1.3, 2), .7), g.ma("ADD", g.ma("MULTIPLY", g.noise(70, 3), .10), g.ma("MULTIPLY", ch, -.3))), .30, .045); f = g.ma("MAXIMUM", d, s); g.put(g.r(f, 0, .8, .8, .05), g.b.inputs["Coat Weight"]); return g.done(c, g.ma("ADD", g.r(g.noise(5, 5), .3, .7, gloss, gloss + .16), g.ma("MULTIPLY", f, .5)))
@cached
def oily(key, col=(.042, .040, .042), rough=.34, dust=.55, zt=.9):
    """Dark working steel: oil film, runs, bare worn metal, dust in the corners."""
    g = NG(key, metal=1, coat=.25); n1 = g.noise(6, 6); c = g.mix(g.r(n1, .35, .7), col, tuple(min(1, x * 2.3 + .02) for x in col)); w = g.r(g.noise(21, 5), .62, .72, 0, .8); c = g.mix(w, c, (.33, .30, .27)); rs = g.r(g.noise(3.4, 6), .60, .72, 0, .55); c = g.mix(rs, c, (.13, .05, .022)); d = g.ma("MULTIPLY", g.r(g.ma("ADD", g.x(2), g.ma("MULTIPLY", g.noise(6, 5), .5)), zt + .25, zt - .35, 0, dust), 1.); c = g.mix(d, c, (.33, .20, .11)); g.bump(g.ma("ADD", g.noise(45, 4), g.ma("MULTIPLY", n1, .8)), .22, .012); return g.done(c, g.ma("ADD", g.r(g.noise(9, 5), .3, .7, rough - .14, rough + .22), g.ma("MULTIPLY", d, .35)), metal=g.r(g.ma("MAXIMUM", d, rs), 0, 1, 1, .1))
@cached
def bright(key, col=(.86, .56, .19), rough=.13):
    """Polished brass / copper / steel: soft hammer marks, finger smears, tarnish in patches."""
    g = NG(key, metal=1); t = g.r(g.noise(5, 6), .52, .75, 0, .65); c = g.mix(t, col, (col[0] * .42, col[1] * .34, col[2] * .30)); g.bump(g.ma("ADD", g.noise(7, 3), g.ma("MULTIPLY", g.noise(90, 3), .12)), .12, .012); return g.done(c, g.ma("ADD", g.r(g.noise(13, 5), .3, .75, rough - .05, rough + .14), g.ma("MULTIPLY", t, .22)))
def P(): return dict(gn=enamel((.008, .090, .044), .15, 2.45, (0, .28, 3.1)), red=enamel((.36, .016, .010), .22, 9, None, .28), bk=oily(), smk=oily((.022, .021, .022), .46, .0, .2), br=bright(), cu=bright((.80, .33, .16), .18), st=bright((.52, .51, .50), .22), cream=enamel((.62, .50, .30), .3, 9, None, .6))
def coalm(): 
    if "coalm" in MATS: return MATS["coalm"]
    g = NG("coalm", .32, coat=.4); r_ = g.n("NewGeometry").outputs["Random Per Island"]; c = g.mix(r_, (.006, .006, .008), (.030, .028, .030)); g.bump(g.noise(26, 5), .8, .02); return g.done(c, g.r(g.noise(12, 4), .3, .7, .18, .55))
def firem(k=9.):
    if "firem" in MATS: return MATS["firem"]
    g = NG("firem", .9); n = g.noise(7, 5, None, 1.4); c = g.mix(g.r(n, .38, .62), (1., .10, .008), (1., .52, .10)); return g.done(c, None, c, g.r(n, .3, .7, k * .3, k))
def lumps(m, pts, parent=None, seed=0):
    """Broken lumps: every one its own faceted stone."""
    rs = random.Random(seed); b, f = sph(1, 9, 7); V, F = [], []
    for p, r in pts:
        k = len(V); q = Euler([rs.uniform(0, 6) for _ in range(3)]).to_matrix(); o = Vector([rs.uniform(-50, 50) for _ in range(3)]); sx = [rs.uniform(.7, 1.25) for _ in range(3)]
        for x in b: y = x * (1 + .55 * noise.noise(x * 1.15 + o)); V.append(Vector(p) + q @ Vector((y.x * sx[0], y.y * sx[1], y.z * sx[2])) * r)
        F += [tuple(j + k for j in g) for g in f]
    o = mesh("lumps", V, F, m, False, parent); return o
# ---------------------------------------------------------------- wheels
def wheel(R, sd, ns=12, crank=0., rim=None, spoke=None, parent=None, hub=.10):
    """Spoked wheel, axle along X.  Tyre, flange, tapered spokes, boss; drivers carry a crescent counterweight and a crank pin."""
    q = P(); e = anim(empty(parent)); rm, sp = rim or q["st"], spoke or q["red"]; T = [(R * .885, -.045), (R + .035, -.050), (R + .046, -.040), (R + .042, -.028), (R + .010, -.014), (R + .002, .000), (R - .004, .050), (R - .016, .062), (R * .90, .062), (R * .885, .050), (R * .885, -.045)]
    L = [lathe(T, rm, 72, rot=(0, pi / 2, 0), cap=False), lathe([(R * .80, -.030), (R * .895, -.034), (R * .895, .046), (R * .81, .042), (R * .80, .030), (R * .80, -.030)], sp, 72, rot=(0, pi / 2, 0), cap=False), lathe(smoothprof([(.0005, -.055), (hub, -.055), (hub * 1.05, -.02), (hub, .055), (hub * .78, .078), (hub * .55, .092), (.0005, .095)], 4), sp, 32, rot=(0, pi / 2, 0)), lathe(smoothprof([(.034, .085), (.036, .112), (.020, .122), (.0005, .123)], 4), rm, 20, rot=(0, pi / 2, 0))]
    for a in np.linspace(0, 2 * pi, ns + 1)[:-1] + .13: L.append(tube(sp, [(0.004, r * math.cos(a), r * math.sin(a)) for r in np.linspace(hub * .8, R * .83, 6)], .030 * (R / .58) ** .5, n=10, flat=.62, taper=lambda t: 1.15 - .40 * t))
    L.append(dots(rm, [(.052, R * .85 * math.cos(a), R * .85 * math.sin(a)) for a in np.linspace(0, 2 * pi, 17)[:-1]], .010))
    if crank:  # pin at +Y of the wheel, weight on the other side
        A = [(R * .80 * math.cos(a), R * .80 * math.sin(a)) for a in np.linspace(pi - .78, pi + .78, 18)] + [(R * .42 * math.cos(a) - .05 * R, R * .56 * math.sin(a)) for a in np.linspace(pi + .72, pi - .72, 14)]; L += [plate(sp, A, (), .052, .014, (.026, 0, 0), SIDE), plate(sp, [(.0 + (hub * 1.05) * math.cos(a), hub * 1.05 * math.sin(a)) for a in np.linspace(pi / 2, 1.5 * pi, 14)] + [(crank + .062 * math.cos(a), .062 * math.sin(a)) for a in np.linspace(-pi / 2, pi / 2, 14)], (), .05, .014, (.066, 0, 0), SIDE), cx(q["st"], .036, .05, .335, crank, 0)]
    for o in L: o.parent = None
    j = join(L)
    if sd < 0:
        for v in j.data.vertices: v.co.x *= -1
        j.data.flip_normals()
    j.parent = e; return e
def bogie(p, y, rs, r=.27, wb=.62, k=.5):
    """Small four-wheel truck: frame bars, leaf springs, axle boxes with lids."""
    q = P(); W = []; A = []
    for d in (-wb / 2, wb / 2):
        for sd in (-1, 1): w = wheel(r, sd, 9, 0, None, None, p, .062); w.location = (sd * .512, y + d, ZR + r); W.append((w, r))
        A.append(cx(q["bk"], .040, -.50, .50, y + d, ZR + r))
        for sd in (-1, 1): A += [box(q["bk"], .12, .15, .17, None, (sd * .685, y + d, ZR + r), None, .025), cx(q["br"], .042, .742 if sd > 0 else -.762, .762 if sd > 0 else -.742, y + d, ZR + r, n=18), dots(q["st"], [(sd * .748, y + d + a * .052, ZR + r + b * .062) for a in (-1, 1) for b in (-1, 1)], .011)]
    for sd in (-1, 1):
        A += [plate(q["bk"], rr(y - wb / 2 - .16, ZR + r + .055, y + wb / 2 + .16, ZR + r + .155, .03), [circ(y + a, ZR + r + .105, .026, 20) for a in (-.12, 0, .12)], .035, .008, (sd * .685, 0, 0), SIDE)]
        for i in range(5): h = .27 - i * .045; A.append(tube(q["st"], [(sd * .70, y + h * a, ZR + r - .03 - i * .017 + .050 * a * a) for a in np.linspace(-1, 1, 9)], .034, n=8, flat=.25))
        A.append(box(q["bk"], .085, .05, .115, None, (sd * .70, y, ZR + r - .055), None, .012))
    return W, A
# ---------------------------------------------------------------- the engine
YD, ZC, RD, CR, LR_ = (2.10, 3.44), 1.74, .58, .205, 1.02
class Vehicle:
    def __init__(s, L, a, b): s.L, s.a, s.b_ = L, a, b; s.e = anim(empty()); s.b = anim(empty(s.e)); s.W = []; s.rods = []; s.tick = []
    def roll(s, d):
        """d = metres travelled.  Wheels, rods, crossheads and pistons are all computed from it."""
        for w, r in s.W: w.rotation_euler = (d / r, 0, 0)
        for f in s.rods: f(d)
def chimney(m, br, p): return [lathe(smoothprof([(.235, -.10), (.225, -.02), (.170, .06), (.140, .16), (.135, .40), (.150, .62), (.205, .78), (.268, .87), (.292, .905), (.296, .935), (.268, .950), (.235, .935), (.190, .84), (.125, .60), (.11, .3)], 6), m, 64, parent=p, loc=(0, .30, ZC + .585), cap=False), lathe(smoothprof([(.262, .845), (.300, .888), (.310, .925), (.292, .962), (.262, .955)], 5), br, 64, parent=p, loc=(0, .30, ZC + .585), cap=False), lathe([(.146, .145), (.158, .155), (.158, .185), (.146, .195)], br, 48, parent=p, loc=(0, .30, ZC + .585), cap=False)]
def lamp(p, y, z, on=22.):
    q = P(); br, cu = q["br"], q["cu"]; A = [lathe(smoothprof([(.0005, -.17), (.10, -.165), (.155, -.11), (.180, .0), (.190, .10), (.205, .125), (.208, .150), (.190, .156)], 5), br, 48, rot=(pi / 2, 0, 0), loc=(0, y, z), cap=False), lathe(smoothprof([(.192, .02), (.150, -.05), (.05, -.11), (.0005, -.115)], 5), bright((.92, .90, .84), .08), 40, rot=(pi / 2, 0, 0), loc=(0, y, z), cap=False), lathe(smoothprof([(.080, .16), (.090, .20), (.060, .235), (.070, .26), (.045, .30), (.0005, .305)], 4), br, 28, loc=(0, y + .02, z)), box(q["bk"], .26, .24, .035, None, (0, y + .02, z - .215), None, .012), tube(q["bk"], [(-.225, y, z - .19), (-.232, y, z), (-.15, y, z + .19), (0, y, z + .245), (.15, y, z + .19), (.232, y, z), (.225, y, z - .19)], .014, n=8), dots(br, [(.198 * math.cos(a), y - .152, z + .198 * math.sin(a)) for a in np.linspace(0, 2 * pi, 13)[:-1]], .012)]
    j = join(A); j.parent = p; bulb = ball(mat("lampcore", (1., .76, .38), .3, emit=on), .055, p, (0, y - .02, z), n=16); gl = lathe(smoothprof([(.188, 0), (.13, .030), (.0005, .045)], 5), glassm((1., .93, .78), .35, .02), 40, parent=p, rot=(pi / 2, 0, 0), loc=(0, y - .145, z), cap=False); hal = lathe([(.0005, 0), (.17, .0005)], mat("lampglow", (1., .72, .32), .5, emit=on * .22), 32, parent=p, rot=(pi / 2, 0, 0), loc=(0, y + .06, z), cap=False); return j
def engine():
    v = Vehicle(5.0, .64, 3.44); q = P(); gn, red, bk, smk, br, cu, st = (q[k] for k in ("gn", "red", "bk", "smk", "br", "cu", "st")); b = v.b; A = []
    # boiler, smokebox, firebox
    A += [cy(gn, .56, .70, 3.15, 0, ZC, n=96, bev=.01), cy(smk, .605, -.10, .74, 0, ZC, n=96, bev=.035), ringy(smk, .590, .030, -.088, ZC), ringy(smk, .600, .022, .735, ZC)]
    for y in (.80, 1.28, 1.92, 2.45, 3.02): A.append(lathe([(.558, -.026), (.572, -.024), (.576, -.012), (.576, .012), (.572, .024), (.558, .026)], br, 96, rot=(pi / 2, 0, 0), loc=(0, y, ZC), cap=False)); A.append(box(br, .05, .06, .045, None, (0, y, ZC - .585), None, .01))
    A.append(dots(smk, [(.606 * math.cos(a), y, ZC + .606 * math.sin(a)) for y in (-.045, .06, .60, .69) for a in np.linspace(0, 2 * pi, 53)[:-1]], .0135)); A.append(dots(gn, [(.561 * math.cos(a), y, ZC + .561 * math.sin(a)) for y in (1.10, 1.13, 2.14, 2.17, 2.80) for a in np.linspace(0, 2 * pi, 49)[:-1]], .0095))
    # smokebox door: dished, clamped, strap hinges, wheel and dart handle, brass number ring
    yf = -.10; A += [lathe(smoothprof([(.0005, .115), (.16, .105), (.34, .065), (.425, .030), (.450, .012), (.455, -.01)], 6), smk, 72, rot=(pi / 2, 0, 0), loc=(0, yf - .012, ZC), cap=False), ringy(st, .462, .016, yf - .014, ZC), dots(st, [(.522 * math.cos(a), yf - .014, ZC + .522 * math.sin(a)) for a in np.linspace(0, 2 * pi, 25)[:-1]], .016)]
    for z in (-.17, .17): A += [tube(st, [(.50 - i * .072, yf - .030 - .085 * ss(0, 1, i / 6), ZC + z * (1 - .10 * i / 6)) for i in range(7)], .030, n=8, flat=.38, taper=lambda t: 1.15 - .5 * t), cyl(st, .026, .13, None, (.515, yf - .034, ZC + z - .065), n=16), dots(br, [(.43 - i * .11, yf - .062 - .032 * i, ZC + z * (1 - .03 * i)) for i in range(3)], .012)]
    for a in np.linspace(0, 2 * pi, 9)[:-1] + .39: A.append(box(st, .034, .045, .095, None, (.462 * math.cos(a), yf - .045, ZC + .462 * math.sin(a)), (0, pi / 2 - a, 0), .010))
    A += [ringy(br, .105, .0125, yf - .205, ZC, n=40), cy(br, .034, yf - .235, yf - .10, 0, ZC, n=24), tube(st, [(0, yf - .185, ZC), (-.045, yf - .200, ZC - .10), (-.055, yf - .205, ZC - .165)], .013, n=8), ball(br, .021, None, (-.056, yf - .206, ZC - .18), n=12)] + [tube(br, [(0, yf - .205, ZC), (.105 * math.cos(a), yf - .205, ZC + .105 * math.sin(a))], .0085, n=6) for a in np.linspace(0, 2 * pi, 6)[:-1]]
    A += [box(st, .30, .10, .026, None, (0, yf - .05, ZC - .50), None, .008)]
    # chimney, dome, sandbox, safety valve, bell, whistle
    A += chimney(smk, br, None); A += [lathe(smoothprof([(.335, -.12), (.315, -.045), (.265, .015), (.240, .07), (.238, .26), (.225, .36), (.165, .46), (.07, .505), (.0005, .510)], 7), br, 72, loc=(0, 1.60, ZC + .555))]; A += [lathe([(.243, .075), (.252, .083), (.252, .105), (.243, .113)], cu, 64, loc=(0, 1.60, ZC + .555), cap=False), dots(br, [(.292 * math.cos(a), 1.60 + .292 * math.sin(a), ZC + .555 - .006 - .075 * abs(math.cos(a)) ** 2) for a in np.linspace(0, 2 * pi, 21)[:-1]], .0125)]
    A += [lathe(smoothprof([(.240, -.10), (.222, -.03), (.196, .01), (.192, .15), (.165, .215), (.06, .245), (.055, .275), (.0005, .285)], 6), gn, 56, loc=(0, 1.08, ZC + .555)), lathe([(.196, .125), (.205, .132), (.205, .150), (.196, .158)], br, 48, loc=(0, 1.08, ZC + .555), cap=False)]
    for sd in (-1, 1): A.append(tube(cu, [(sd * .17, 1.08, ZC + .60), (sd * .33, 1.12, ZC + .52), (sd * .53, 1.22, ZC + .28), (sd * .605, 1.34, ZC), (sd * .60, 1.44, ZC - .35), (sd * .585, 1.50, 1.05), (sd * .565, 1.53, .42), (sd * .545, 1.565, .30)], .0155, n=10))
    yb = 2.24; A += [lathe(smoothprof([(.150, .0), (.146, .022), (.112, .06), (.088, .13), (.080, .20), (.045, .24), (.0005, .25)], 6), br, 48, loc=(0, yb, ZC + .615)), ball(st, .030, None, (0, yb, ZC + .605), n=12), tube(bk, [(-.19, yb, ZC + .52), (-.185, yb, ZC + .72), (-.13, yb, ZC + .885), (0, yb, ZC + .925), (.13, yb, ZC + .885), (.185, yb, ZC + .72), (.19, yb, ZC + .52)], .0185, n=10), cx(bk, .014, -.18, .18, yb, ZC + .855), box(bk, .46, .10, .05, None, (0, yb, ZC + .545), None, .014)]
    yw = 2.72; v.whistle = Vector((.17, yw, ZC + 1.02)); A += [lathe(smoothprof([(.085, -.06), (.080, .02), (.035, .04), (.028, .12), (.050, .14), (.055, .155), (.028, .165), (.028, .18)], 4), br, 28, loc=(.17, yw, ZC + .54)), cyl(br, .046, .20, None, (.17, yw, ZC + .735), n=28), lathe(smoothprof([(.046, 0), (.040, .025), (.012, .04), (.010, .06), (.0005, .065)], 4), br, 24, loc=(.17, yw, ZC + .935)), tube(st, [(.17, yw + .03, ZC + .68), (.18, yw + .18, ZC + .72), (.18, 3.05, ZC + .74)], .008, n=6), lathe(smoothprof([(.125, -.05), (.115, .03), (.085, .05), (.080, .18), (.095, .20), (.095, .22), (.0005, .225)], 4), br, 36, loc=(-.15, yw, ZC + .54)), cyl(st, .026, .11, None, (-.19, yw, ZC + .755), n=14), cyl(st, .026, .11, None, (-.11, yw, ZC + .755), n=14)]
    # handrails, pipes, steam pipes
    for sd in (-1, 1):
        zr, xr = ZC + .33, .515; A += [tube(br, [(sd * (xr + .0), .02, zr), (sd * (xr + .02), .06, zr)] + [(sd * (xr + .022), y, zr) for y in np.linspace(.2, 3.0, 8)], .0150, n=10)] + [ball(br, .027, None, (sd * (xr + .02), y, zr), n=12) for y in (.12, .95, 1.75, 2.6)] + [tube(br, [(sd * .46, y, zr), (sd * (xr + .02), y, zr)], .011, n=6) for y in (.12, .95, 1.75, 2.6)]
        A += [tube(smk, [(sd * .53, .40, ZC - .22), (sd * .66, .42, ZC - .36), (sd * .765, .47, ZC - .56), (sd * .80, .52, .94)], .066, n=18), tube(cu, [(sd * .62, 3.1, 1.36), (sd * .63, 2.6, 1.36), (sd * .615, 1.9, 1.40), (sd * .60, 1.78, 1.62), (sd * .55, 1.76, 1.80)], .020, n=10), ball(br, .045, None, (sd * .565, 1.76, 1.78), n=16)]
        # running board with a rolled brass edge, valance, splashers, steps
        A += [box(red, .50, 3.30, .045, None, (sd * .78, 1.52, 1.045), None, .016), tube(br, [(sd * 1.032, y, 1.045) for y in np.linspace(-.12, 3.16, 12)], .017, n=8), box(gn, .024, 3.24, .075, None, (sd * 1.008, 1.52, .990), None, .008), dots(br, [(sd * 1.022, y, .990) for y in np.arange(.02, 3.1, .165)], .0095)]
        A.append(dots(st, [(sd * x, y, 1.069) for x in (.66, .76, .86, .96) for y in np.arange(-.04, 3.1, .115)], .010))
        for yd in YD:
            ro = .70; arc = [(yd + ro * math.cos(a), .785 + ro * math.sin(a)) for a in np.linspace(.40, pi - .40, 30)]; A += [plate(gn, arc, (), .030, .008, (sd * .655, 0, 0), SIDE), loft([[(sd * x, *arc[i]) for x in (.44, .67)] + [(sd * x, yd + (ro + .016) * math.cos(.40 + (pi - .80) * i / 29), .785 + (ro + .016) * math.sin(.40 + (pi - .80) * i / 29)) for x in (.67, .44)] for i in range(30)], gn), tube(br, [(sd * .676, y, z) for y, z in arc], .0135, n=8)]
        for y0_, z_, w_ in ((3.75, .42, .34), (3.75, .72, .30), (-.02, .55, .24)): A += [box(bk, .24, w_, .032, None, (sd * .93, y0_, z_), None, .010), dots(st, [(sd * (.86 + .035 * i), y0_ + (j - 2) * .055, z_ + .017) for i in range(5) for j in range(5)], .0085)]
        for d in (-.13, .13): A.append(tube(bk, [(sd * .99, 3.75 + d, 1.04), (sd * .99, 3.75 + d, .74), (sd * 1.0, 3.75 + d * 1.1, .42)], .015, n=8))
        A.append(tube(bk, [(sd * .99, -.02, 1.02), (sd * 1.0, -.02, .55)], .016, n=8))
    # frame, buffer beam, buffers, hook, cowcatcher
    for sd in (-1, 1): A.append(plate(bk, rr(-.30, .62, 4.50, 1.02, .05), [rr(.55, .72, 1.35, .90, .08), rr(2.55, .66, 2.98, .94, .08)] + [circ(y, .78, .13, 28) for y in YD], .045, .010, (sd * .40, 0, 0), SIDE))
    yb_ = -.36; A += [plate(red, rr(-.93, .74, .93, 1.06, .05), (), .085, .018, (0, yb_, 0), FRONT), plate(q["cream"], rr(-.90, .77, .90, 1.03, .04), [rr(-.875, .795, .875, 1.005, .03)], .092, .004, (0, yb_, 0), FRONT), dots(st, [(x, yb_ - .046, z) for x in np.linspace(-.80, .80, 9) for z in (.80, 1.00) if abs(abs(x) - .6) > .12 and abs(x) > .12], .017)]
    for sd in (-1, 1): A += [cy(red, .085, yb_ - .17, yb_ - .03, sd * .60, .90, n=32), cy(st, .052, yb_ - .27, yb_ - .15, sd * .60, .90, n=24), lathe(smoothprof([(.0005, .040), (.09, .034), (.128, .014), (.130, -.008), (.10, -.020), (.0005, -.02)], 5), st, 40, rot=(pi / 2, 0, 0), loc=(sd * .60, yb_ - .27, .90)), ringy(bk, .098, .013, yb_ - .045, .90, x=sd * .60, n=32), tube(cu, [(sd * .30, yb_ - .03, .86), (sd * .30, yb_ - .10, .84), (sd * .30, yb_ - .13, .72), (sd * .28, yb_ - .11, .60)], .022, n=10)]
    A += [plate(st, rr(-.10, .82, .10, .98, .03), (), .02, .006, (0, yb_ - .052, 0), FRONT), tube(st, [(0, yb_ - .04, .90), (0, yb_ - .13, .90), (0, yb_ - .185, .925), (0, yb_ - .175, .975), (0, yb_ - .135, .985)], .022, n=12)]
    for i in range(3): c_ = Vector((0, yb_ - .165 + .012 * i, .865 - i * .062)); A.append(tube(st, [c_ + (Vector((.026 * math.cos(a), 0, .044 * math.sin(a))) if i % 2 == 0 else Vector((0, .026 * math.cos(a), .044 * math.sin(a)))) for a in np.linspace(0, 2 * pi, 17)[:-1]], .0095, closed=True, n=8))
    n = 15; rail_ = lambda k: Vector((lerp(-.84, .84, k), -.52 - .62 * (1 - abs(2 * k - 1) ** 1.5), .30))
    for i in range(n):
        k = i / (n - 1); a_ = Vector((lerp(-.70, .70, k), yb_ - .03, .74)); d_ = rail_(k); A.append(tube(red, [a_.lerp(d_, t) + Vector((0, .13 * math.sin(t * pi) * (1 - .4 * abs(2 * k - 1)), -.06 * math.sin(t * pi))) for t in np.linspace(0, 1, 10)], .0255, n=10))
    A += [tube(bk, [rail_(k) + Vector((0, 0, -.008)) for k in np.linspace(0, 1, 31)], .034, n=10), tube(red, [(lerp(-.76, .76, k), yb_ - .045 - .02 * math.sin(k * pi), .735) for k in np.linspace(0, 1, 15)], .032, n=10), tube(st, [(0, yb_, .62), rail_(.5)], .018, n=8)]
    # cylinders with valve chests, guides
    for sd in (-1, 1):
        x = sd * .83; A += [cy(gn, .180, .23, .80, x, .785, n=48, bev=.02), cy(bk, .195, .20, .25, x, .785, n=48), cy(bk, .195, .78, .83, x, .785, n=48), lathe(smoothprof([(.0005, .04), (.09, .034), (.150, .010), (.155, -.01)], 4), st, 36, rot=(pi / 2, 0, 0), loc=(x, .195, .785), cap=False), box(gn, .25, .46, .16, None, (x, .515, .985), None, .035), dots(st, [(x + .168 * math.cos(a), y, .785 + .168 * math.sin(a)) for a in np.linspace(0, 2 * pi, 13)[:-1] for y in (.196, .834)], .0145), dots(br, [(sd * (.83 + .127), y, .985 + z) for y in (.34, .46, .58, .70) for z in (-.045, .045)], .010), tube(cu, [(x, .27, .60), (x, .25, .50), (x + sd * .02, .16, .44)], .013, n=8), tube(cu, [(x, .77, .60), (x, .79, .50), (x + sd * .02, .84, .44)], .013, n=8), ringy(br, .183, .010, .40, .785, x=x), ringy(br, .183, .010, .64, .785, x=x), cy(st, .055, .83, .88, x, .785, n=24)]
        for dz in (-.082, .082): A.append(box(st, .055, .74, .026, None, (x, 1.20, .785 + dz), None, .008))
        A.append(plate(bk, rr(-.09, .64, .16, 1.03, .03), [rr(-.040, .715, .040, .855, .02)], .035, .008, (x if sd > 0 else x - .07, 1.565, 0), FRONT))
    # cab
    side = rr(3.08, 1.03, 4.56, 2.98, (.05, .05, .05, .05)); hole = rr(3.44, 1.92, 4.36, 2.80, (.10, .10, .26, .26), 9); door = rr(4.18, 1.09, 4.70, 1.93, .10)
    for sd in (-1, 1): X = sd * .90; A += [plate(gn, side, [hole], .042, .012, (X, 0, 0), SIDE), plate(br, rr(3.405, 1.885, 4.395, 2.835, (.12, .12, .29, .29), 9), [hole], .058, .008, (X, 0, 0), SIDE), plate(q["cream"], rr(3.17, 1.13, 4.46, 1.80, .06), [rr(3.185, 1.145, 4.445, 1.785, .055)], .049, .004, (X, 0, 0), SIDE), dots(br, [(sd * .924, y, z) for y in (3.115, 4.525) for z in np.arange(1.10, 2.95, .13)] + [(sd * .924, y, 1.065) for y in np.arange(3.2, 4.5, .13)], .0105), tube(br, [(sd * .935, 4.60, 1.20), (sd * .985, 4.61, 1.26), (sd * .985, 4.61, 2.30), (sd * .935, 4.60, 2.36)], .016, n=10), box(woodm((.30, .13, .05), 1, .25), .10, .96, .045, None, (sd * .915, 3.90, 1.905), None, .016)]
    num = lambda sd: tomesh(text("7", br, .40, font="serif.ttf", ext=.012)); 
    for sd in (-1, 1): o = num(sd); o.rotation_euler = (pi / 2, 0, sd * pi / 2); o.location = (sd * .925, 3.82, 1.47); A += [o]; A.append(tube(br, [(sd * .926, 3.82 + .245 * math.cos(a), 1.47 + .245 * math.sin(a)) for a in np.linspace(0, 2 * pi, 49)[:-1]], .012, closed=True, n=8))
    A += [plate(gn, rr(-.90, 1.03, .90, 2.98, .05), [circ(-.655, 2.50, .165), circ(.655, 2.50, .165), circ(0, ZC, .545, 60)], .042, .012, (0, 3.09, 0), FRONT)] + [ringy(br, .172, .019, 3.066, 2.50, x=sd * .655, n=40) for sd in (-1, 1)] + [ringy(br, .570, .020, 3.066, ZC)]
    roof = lambda u, w: Vector(((u - .5) * 2 * 1.08, lerp(2.92, 4.80, w), 2.965 + .235 * (1 - ((u - .5) * 2) ** 2) ** .9 - .02 * abs((u - .5) * 2) ** 8)); r_ = patch(smk, roof, 45, 12, None, .045); A += [r_, *[tube(smk, [roof(u, w) + Vector((0, 0, .008)) for u in np.linspace(0, 1, 31)], .020, n=8) for w in (.012, .33, .66, .988)], *[tube(smk, [roof(u, w) for w in np.linspace(0, 1, 6)], .024, n=8) for u in (0, 1)], dots(smk, [roof(u, w) + Vector((0, 0, .028)) for u in np.linspace(.03, .97, 27) for w in (.33, .66)], .009), box(gn, .50, .55, .06, None, (0, 3.86, 3.235), None, .02)]
    A += [box(woodm((.24, .125, .06), 1, .6, .8), .215, 1.60, .035, None, (-.75 + i * .25, 3.86, 1.20), None, .008) for i in range(7)] + [box(bk, 1.7, 1.5, .10, None, (0, 3.80, 1.13), None, .02)]
    # backhead: fire door, gauges, regulator, pipes, wheels
    yk = 3.34; A += [cy(smk, .565, 3.10, yk, 0, ZC, n=72, bev=.03), dots(st, [(.52 * math.cos(a), yk + .004, ZC + .52 * math.sin(a)) for a in np.linspace(0, 2 * pi, 29)[:-1]], .015), plate(smk, circ(0, 1.50, .185, 40), [circ(0, 1.50, .130, 40)], .06, .014, (0, yk + .02, 0), FRONT), plate(smk, circ(0, 0, .150, 36), (), .035, .010, (-.27, yk + .13, 1.50), (pi / 2, 0, .95)), tube(st, [(-.18, yk + .04, 1.44), (-.22, yk + .12, 1.44)], .014), tube(st, [(-.18, yk + .04, 1.56), (-.22, yk + .12, 1.56)], .014)]
    fire = ball(firem(), 1, None, (0, yk + .012, 1.50), None, (.135, .014, .135), n=24); A.append(fire)
    dial = mat("dialw", (.90, .86, .74), .4, emit=.12); hand = mat("dialh", (.02, .02, .02), .5)
    for i, (x, z, r) in enumerate(((-.23, 2.17, .115), (.05, 2.25, .135), (.30, 2.12, .090))):
        A += [lathe(smoothprof([(.0005, 0), (r * 1.05, 0), (r * 1.12, .03), (r * 1.05, .062), (r * .92, .058)], 4), br, 40, rot=(-pi / 2, 0, 0), loc=(x, yk - .04, z), cap=False), cyl(dial, r * .95, .008, None, (x, yk - .002, z), (-pi / 2, 0, 0), n=36), tube(hand, [(x - r * .2 * math.cos(1 + i), yk + .013, z - r * .2 * math.sin(1 + i)), (x + r * .72 * math.cos(1 + i), yk + .013, z + r * .72 * math.sin(1 + i))], .0045, n=6), dots(hand, [(x + r * .80 * math.cos(a), yk + .008, z + r * .80 * math.sin(a)) for a in np.linspace(-.6, pi + .6, 11)], .0042), tube(cu, [(x, yk - .03, z - r), (x * .9, yk + .02, z - r - .07), (x * .7, yk + .01, ZC + .10)], .010, n=8)]
    for i, (x, z, c_) in enumerate(((-.40, 1.92, red), (.42, 1.86, red), (-.42, 1.66, br), (.36, 1.62, br))): A += [tube(c_, [(x + .062 * math.cos(a), yk + .10, z + .062 * math.sin(a)) for a in np.linspace(0, 2 * pi, 25)[:-1]], .0105, closed=True, n=8), cy(br, .016, yk, yk + .115, x, z, n=12)] + [tube(c_, [(x, yk + .10, z), (x + .06 * math.cos(a), yk + .10, z + .06 * math.sin(a))], .007, n=6) for a in np.linspace(0, 2 * pi, 6)[:-1]]
    for x in (-.12, .14): A += [cyl(glassm((.85, .95, 1.), .4), .013, .24, None, (x, yk + .06, 1.80), n=14), cyl(br, .022, .035, None, (x, yk + .06, 1.785), n=14), cyl(br, .022, .035, None, (x, yk + .06, 2.02), n=14)]
    for i in range(5): x = -.47 + i * .235; A.append(tube(cu, [(x, yk + .03, 1.36), (x * .95, yk + .055, 1.70), (x * .7, yk + .045, 2.05), (x * .6, yk + .02, 2.34), (x * .5, 3.13, 2.44)], .0125, n=8))
    A += [cy(st, .030, yk, yk + .09, .19, 1.955, n=16), cyl(st, .020, .52, None, (.72, 3.55, 1.20), n=12), box(woodm((.34, .15, .06), 0, .35), .34, .30, .05, None, (-.62, 4.30, 1.72), None, .02), cyl(bk, .022, .52, None, (-.62, 4.30, 1.20), n=12)]
    v.reg = Vector((.40, yk + .165, 2.03)); A.append(tube(st, [(.19, yk + .09, 1.955), (.24, yk + .115, 1.965), (.33, yk + .150, 2.01)], .015, n=10)); A.append(tube(br, [(.33, yk + .150, 2.01), (.47, yk + .180, 2.055)], .0185, n=12))
    j = join(A); j.parent = b; lamp(b, -.06, ZC + .92); v.lamp = Vector((0, -.24, ZC + .92)); v.stack = Vector((0, .30, ZC + 1.54)); v.valve = Vector((-.15, 2.72, ZC + .9)); fl = light("POINT", (0, 3.75, 1.62), 26, (1., .42, .12), .12, parent=b); v.firel = fl; v.cocks = [Vector((sd * .87, y, .44)) for sd in (-1, 1) for y in (.14, .86)]
    # wheels on the unsprung root, rods driven from the crank angle
    B = [];
    for y in (.30, .98):
        for sd in (-1, 1): w = wheel(.28, sd, 9, 0, None, None, v.e, .065); w.location = (sd * .512, y, ZR + .28); v.W.append((w, .28))
        B.append(cx(bk, .04, -.5, .5, y, ZR + .28))
    for y in YD: B.append(cx(bk, .06, -.5, .5, y, ZR + RD))
    B.append(box(bk, .22, .95, .10, None, (0, .64, .50), None, .02)); j2 = join(B); j2.parent = v.e
    for sd in (-1, 1):
        ph = 0 if sd > 0 else pi / 2; D = []
        for y in YD: w = wheel(RD, sd, 14, CR, None, None, v.e, .115); w.location = (sd * .512, y, ZR + RD); D.append(w)
        cr = anim(empty(v.e)); xc, xm = sd * .655, sd * .755; prof = lambda L: [(-.075 * math.cos(a), .075 * math.sin(a)) for a in np.linspace(-pi / 2, pi / 2, 14)] + [(.10, .038), (L / 2, .030), (L - .10, .038)] + [(L + .075 * math.cos(a), .075 * math.sin(a)) for a in np.linspace(pi / 2, -pi / 2, 14)] + [(L - .10, -.038), (L / 2, -.030), (.10, -.038)]
        W_ = YD[1] - YD[0]; q1 = [plate(st, prof(W_), (), .040, .010, (xc, 0, 0), SIDE), plate(bk, rr(.16, -.014, W_ - .16, .014, .013), (), .046, .003, (xc, 0, 0), SIDE)] + [cx(br, .048, xc - .028, xc + .028, y, 0, n=28) for y in (0, W_)] + [cyl(br, .017, .05, None, (xc, y, .068), n=12) for y in (0, W_)]; o = join(q1); o.parent = cr
        ro = anim(empty(v.e)); q2 = [plate(st, prof(LR_), (), .044, .011, (xm, 0, 0), SIDE), plate(bk, rr(.17, -.013, LR_ - .17, .013, .012), (), .050, .003, (xm, 0, 0), SIDE)] + [cx(br, .050, xm - .032, xm + .032, y, 0, n=28) for y in (0, LR_)] + [cyl(br, .018, .055, None, (xm, y, .070), n=12) for y in (0, LR_)]; o = join(q2); o.parent = ro  # origin at the crosshead end
        ch = anim(empty(v.e)); xp = sd * .83; o = join([box(st, .10, .15, .135, None, (xp, 0, 0), None, .022), cy(st, .024, -.66, -.02, xp, 0, n=20), cx(br, .034, min(xm - sd * .035, xp + sd * .06), max(xm - sd * .035, xp + sd * .06), 0, 0)]); o.parent = ch
        def go(d, D=D, cr=cr, ro=ro, ch=ch, ph=ph):
            a = d / RD + ph
            for w in D: w.rotation_euler = (a, 0, 0)
            py, pz = CR * math.cos(a), CR * math.sin(a); cr.location = (0, YD[0] + py, ZR + RD + pz); zc = .785; dz = ZR + RD + pz - zc; yy = YD[0] + py - math.sqrt(LR_ ** 2 - dz ** 2); ch.location = (0, yy, zc); ro.location = (0, yy, zc); ro.rotation_euler = (math.atan2(dz, YD[0] + py - yy), 0, 0)
        v.rods.append(go)
    v.roll(0.); return v
def tender():
    v = Vehicle(2.75, .55, 2.15); q = P(); gn, red, bk, br, st = (q[k] for k in ("gn", "red", "bk", "br", "st")); A = []; R_ = lambda hw, y0, y1, z, r=.16: [(x, y, z) for x, y in rr(-hw, y0, hw, y1, r, 6)]
    A += [loft([R_(.86, .10, 2.55, 1.02), R_(.88, .08, 2.57, 1.05), R_(.88, .08, 2.57, 1.86), R_(.90, .06, 2.59, 1.92), R_(.965, .0, 2.65, 2.06), R_(.975, -.01, 2.66, 2.09), R_(.955, .01, 2.64, 2.09), R_(.87, .09, 2.56, 1.93), R_(.85, .11, 2.54, 1.70)], gn, cap=True), tube(br, [(x, y, 2.092) for x, y in rr(-.968, -.003, .968, 2.653, .17, 6)], .017, closed=True, n=8), box(bk, 1.70, 2.72, .10, None, (0, 1.32, .965), None, .025)]
    for sd in (-1, 1): A += [plate(q["cream"], rr(.24, 1.14, 2.42, 1.80, .07), [rr(.256, 1.156, 2.404, 1.784, .062)], .012, .004, (sd * .884, 0, 0), SIDE), dots(gn, [(sd * .882, y, z) for y in np.arange(.20, 2.5, .092) for z in (1.085, 1.855)], .0095), tube(br, [(sd * .90, .03, 1.16), (sd * .95, .02, 1.22), (sd * .95, .02, 1.98)], .015, n=8), plate(bk, rr(.0, .60, 2.62, .92, .05), [rr(.42, .67, .72, .85, .05), rr(1.18, .67, 1.52, .85, .05), rr(1.98, .67, 2.28, .85, .05)], .04, .01, (sd * .74, 0, 0), SIDE), box(bk, .20, .30, .03, None, (sd * .90, .30, .48), None, .01), tube(bk, [(sd * .93, .30, .92), (sd * .94, .30, .48)], .016, n=8)]
    for i in range(9): z = 1.20 + i * .075; A.append(tube(st, [(-.25, 2.60, z), (.25, 2.60, z)], .011, n=6)) if i % 2 == 0 else None
    A += [tube(st, [(sd * .25, 2.585, 1.12), (sd * .25, 2.61, 1.2), (sd * .25, 2.61, 1.80), (sd * .25, 2.585, 1.85)], .013, n=8) for sd in (-1, 1)]
    A += [plate(red, rr(-.90, .80, .90, 1.05, .04), (), .07, .016, (0, 2.68, 0), FRONT)] + [cy(st, .055, 2.70, 2.84, sd * .60, .92, n=20) for sd in (-1, 1)] + [lathe(smoothprof([(.0005, .03), (.10, .026), (.125, .0), (.0005, -.02)], 4), st, 32, rot=(-pi / 2, 0, 0), loc=(sd * .60, 2.85, .92)) for sd in (-1, 1)]
    A = [x for x in A if x]; j = join(A); j.parent = v.b; r = random.Random(4); hz = lambda x, y: 1.80 + .42 * math.exp(-(x / .52) ** 2 - ((y - 1.35) / .85) ** 2) + .05 * noise.noise(Vector((x * 4, y * 4, 0))); C = []
    for i in range(620): x, y = r.uniform(-.78, .78), r.uniform(.19, 2.46); k = r.uniform(.045, .105); C.append(((x, y, hz(x, y) + r.uniform(-.03, .03)), k))
    lumps(coalm(), C, v.b, 3); mesh("coalb", *_patch(lambda u, w: Vector(((u - .5) * 1.68, lerp(.13, 2.52, w), hz((u - .5) * 1.68, lerp(.13, 2.52, w)) - .05)), 20, 24), coalm(), True, v.b); w1, a1 = bogie(v.e, .55, 0, .28, .66); w2, a2 = bogie(v.e, 2.10, 0, .28, .66); v.W = w1 + w2; o = join(a1 + a2); o.parent = v.e; v.roll(0); return v
# ---------------------------------------------------------------- carriages
@cached
def varnish(key, col, axis=2, gloss=.16):
    """French-polished teak: long grain, medullary flecks, deep clear coat, sun-bleached lower edge, red dust."""
    st = [13, 13, 13]; st[axis] = .7; g = NG(key, coat=.9); gr = g.noise(1, 6, tuple(st), 1.9); f = g.noise(1, 3, tuple(x * 8 for x in st)); c = g.mix(g.r(gr, .30, .72), col, tuple(x * .28 for x in col)); c = g.mul(g.r(f, .45, .75, 0, .55), c, .5); c = g.mix(g.r(g.noise(2.6, 5), .5, .75, 0, .35), c, tuple(min(1, x * 1.8) for x in col)); d = g.ma("MULTIPLY", g.r(g.ma("ADD", g.x(2), g.ma("MULTIPLY", g.noise(4, 6), .7)), 1.75, 1.10, 0, .75), g.r(g.noise(24, 4), .25, .7, .5, 1.)); c = g.mix(d, c, (.42, .25, .13)); g.bump(g.ma("ADD", g.ma("MULTIPLY", gr, .6), g.ma("MULTIPLY", f, .25)), .22, .010); g.put(g.r(d, 0, .7, .9, .1), g.b.inputs["Coat Weight"]); return g.done(c, g.ma("ADD", g.r(g.noise(6, 4), .3, .7, gloss, gloss + .15), g.ma("MULTIPLY", d, .45)))
CL, CW = 4.5, .86
def carriage(i=0, body=(.40, .125, .035), low=(.30, .030, .022), people=()):
    """Teak coach: matchboard panels, arched drop windows in brass frames, curtains, lamps, seats and passengers inside, end balconies, clerestory roof."""
    v = Vehicle(CL + .55, .85, CL - .85 + .3); q = P(); bk, br, st = q["bk"], q["br"], q["st"]; tk, tl = varnish(body), enamel(low, .2, 9, None, .8); tz = varnish((.24, .070, .022)); y0, y1 = .48, CL + .12; Z0, Z1 = 1.02, 2.62; A = []; nw = 5; pit = (y1 - y0 - .24) / nw; WY = [y0 + .12 + pit * (k + .5) for k in range(nw)]; ww = pit * .33; win = [rr(y - ww, 1.66, y + ww, 2.34, (.03, .03, ww * .75, ww * .75), 10) for y in WY]
    for sd in (-1, 1):
        X = sd * CW; A += [plate(tk, rr(y0, Z0, y1, Z1, .05), win, .055, .014, (X, 0, 0), SIDE), plate(tl, rr(y0 + .03, Z0 + .03, y1 - .03, 1.52, .04), (), .066, .012, (X, 0, 0), SIDE), box(tz, .10, y1 - y0 - .02, .055, None, (X, (y0 + y1) / 2, 1.555), None, .018), box(tz, .085, y1 - y0 - .02, .045, None, (X, (y0 + y1) / 2, 2.46), None, .015), tube(br, [(sd * (CW + .036), y, 1.50) for y in np.linspace(y0 + .06, y1 - .06, 9)], .008, n=6)]
        A += [box(tz, .080, .035, .50, None, (X, y0 + .08 + k * .145, 1.27), None, .012) for k in range(int((y1 - y0 - .1) / .145))]
        for y, w in zip(WY, win): A += [plate(br, rr(y - ww - .030, 1.63, y + ww + .030, 2.37, (.04, .04, ww * .82, ww * .82), 10), [w], .078, .010, (X, 0, 0), SIDE), box(tz, .125, ww * 2 + .10, .036, None, (sd * (CW + .010), y, 1.622), None, .012)]
        A += [box(tz, .076, .055, 1.02, None, (X, y0 + .12 + pit * k, 2.05), None, .014) for k in range(nw + 1)]
        g_ = glassm((.93, .96, .94), .22, .03); G = join([plate(g_, w, (), .008, .001, (sd * (CW - .004), 0, 0), SIDE) for w in win]); G.parent = v.b
        cur = cloth("curt%d" % i, ((.46, .05, .06), (.55, .36, .10), (.10, .20, .30))[i % 3], "satin")
        for y in WY:
            for e_ in (-1, 1): A.append(patch(cur, lambda u, w, y=y, e_=e_: Vector((sd * (CW - .065 + .010 * math.sin(u * 19)), y + e_ * (ww + .03 - u * ww * (.62 - .34 * math.sin(clamp(w * 1.3) * pi))), lerp(2.36, 1.68, w))), 16, 12, None, .004))
            A.append(tube(br, [(sd * (CW - .065), y - ww - .05, 2.375), (sd * (CW - .065), y + ww + .05, 2.375)], .008, n=6))
    # ends with a door each, balcony, rails, steps
    for y, s_ in ((y0, -1), (y1, 1)):
        A += [plate(tk, rr(-CW, Z0, CW, Z1 + .05, .05), [rr(-.24, 1.74, .24, 2.36, (.03, .03, .16, .16))] + [rr(sd * .55 - .15, 1.72, sd * .55 + .15, 2.32, (.03, .03, .11, .11)) for sd in (-1, 1)], .055, .014, (0, y, 0), FRONT), plate(tz, rr(-.31, 1.05, .31, 2.44, (.03, .03, .20, .20)), [rr(-.24, 1.74, .24, 2.36, (.03, .03, .16, .16)), rr(-.23, 1.14, .23, 1.62, .04)], .085, .014, (0, y, 0), FRONT), ball(br, .028, None, (.26, y + s_ * .065, 1.68), n=14)]
        yb = y + s_ * .24; A += [box(bk, 1.70, .46, .06, None, (0, yb, 1.00), None, .018)] + [tube(bk, [(x, yb + s_ * .19, 1.02), (x, yb + s_ * .19, 1.60)], .011, n=6) for x in np.linspace(-.80, .80, 17) if abs(x) > .27] + [tube(br, [(sd * .26, yb + s_ * .19, 1.02), (sd * .26, yb + s_ * .19, 1.62), (sd * .34, yb + s_ * .19, 1.66), (sd * .80, yb + s_ * .19, 1.66), (sd * .83, yb + s_ * .10, 1.66), (sd * .84, y + s_ * .03, 1.66)], .017, n=8) for sd in (-1, 1)] + [tube(bk, [(sd * .80, yb + s_ * .19, 1.02), (sd * .80, yb + s_ * .19, 2.56)], .020, n=8) for sd in (-1, 1)]
        for sd in (-1, 1): A += [box(woodm((.24, .125, .06), 1, .6), .22, .34, .03, None, (sd * .86, yb, z), None, .010) for z in (.48, .76)] + [tube(bk, [(sd * .94, yb + d, 1.0), (sd * .94, yb + d, .47)], .013, n=6) for d in (-.16, .16)] + [cy(st, .050, min(yb + s_ * .22, yb + s_ * .34), max(yb + s_ * .22, yb + s_ * .34), sd * .60, .92, n=20), lathe(smoothprof([(.0005, .03), (.10, .026), (.122, .0), (.0005, -.02)], 4), st, 28, rot=(-s_ * pi / 2, 0, 0), loc=(sd * .60, yb + s_ * .35, .92))]
        c_ = [Vector((0, yb + s_ * (.24 + .028 * k), .90 - .035 * math.sin(k / 5 * pi))) for k in range(6)]; A += [tube(st, [c + (Vector((.024 * math.cos(a), .030 * math.sin(a), 0)) if k % 2 else Vector((0, .030 * math.sin(a), .024 * math.cos(a)))) for a in np.linspace(0, 2 * pi, 13)[:-1]], .008, closed=True, n=6) for k, c in enumerate(c_)]
    # clerestory roof
    rf = oily((.105, .095, .085), .62, 0., .1); ry0, ry1 = y0 - .42, y1 + .42; ro = lambda x: Z1 + .035 + .20 * max(0., 1 - (x / 1.0) ** 2) ** .75
    sec = lambda y, k: [(x * k, y, lerp(Z1 + .06, ro(x), k)) for x in np.linspace(-1.0, 1.0, 33)] + [(x * k, y, lerp(Z1 + .06, ro(x), k) - .045) for x in np.linspace(1.0, -1.0, 33)]; A += [loft([sec(ry0, .97), sec(ry0 + .015, 1.), sec(ry1 - .015, 1.), sec(ry1, .97)], rf), loft([[(x, y, z) for x, z in rr(-.40, 2.70, .40, 3.03, (.02, .02, .10, .10))] for y in (y0 + .1, y1 - .1)], tk)]; A += [tube(rf, [(x, y, ro(x) + .004) for x in np.linspace(-.99, .99, 25)], .012, n=6) for y in np.linspace(ry0 + .3, ry1 - .3, 6)]
    r2 = lambda x: 3.02 + .085 * (1 - (x / .50) ** 2); A.append(loft([[(x, y, r2(x)) for x in np.linspace(-.50, .50, 21)] + [(x, y, r2(x) - .035) for x in np.linspace(.50, -.50, 21)] for y in (y0 - .02, y1 + .02)], rf)); lit = mat("clere", (1., .62, .26), .5, emit=1.0); [A.extend([plate(lit, rr(y - .20, 2.86, y + .20, 2.965, .03), (), .012, .002, (sd * .402, 0, 0), SIDE), plate(br, rr(y - .22, 2.845, y + .22, 2.98, .035), [rr(y - .20, 2.86, y + .20, 2.965, .03)], .020, .004, (sd * .404, 0, 0), SIDE)]) for sd in (-1, 1) for y in WY]; A += [lathe(smoothprof([(.07, 0), (.075, .05), (.035, .06), (.035, .10), (.095, .11), (.085, .15), (.0005, .17)], 4), rf, 24, loc=(0, y, 3.09)) for y in WY[::2]]
    # inside
    fl = woodm((.30, .16, .08), 1, .5); wp = MATS.get("cwp") or wallpaper((.30, .10, .08), (.42, .20, .12)); A += [box(fl, 1.62, y1 - y0 - .06, .05, None, (0, (y0 + y1) / 2, 1.03), None, .01), box(mat("cceil", (.62, .52, .36), .7), 1.62, y1 - y0 - .08, .02, None, (0, (y0 + y1) / 2, 2.63), None, .002)]; ve = cloth("velv%d" % i, ((.36, .030, .045), (.05, .16, .12), (.10, .08, .26))[i % 3], "satin")
    for k, y in enumerate(WY):
        for sd in (-1, 1): A += [box(ve, .62, .40, .16, None, (sd * .48, y + .02, 1.34), None, .06, 4), box(ve, .62, .13, .62, None, (sd * .48, y + .24, 1.66), (-.12, 0, 0), .055, 4), box(tz, .66, .06, .10, None, (sd * .48, y + .30, 1.98), (-.12, 0, 0), .03, 3)]
    for y in (WY[1] - pit / 2, WY[3] + pit / 2): A += [lathe(smoothprof([(.02, .16), (.05, .13), (.03, .05), (.10, .02), (.105, .0), (.06, -.015)], 4), br, 28, loc=(0, y, 2.44)), ball(mat("clamp", (1., .66, .28), .4, emit=9.), 1, None, (0, y, 2.385), None, (.062, .062, .072), n=18)]; light("POINT", (0, y, 2.30), 9, (1., .62, .28), .09, parent=v.b)
    A += [box(bk, 1.45, y1 - y0 + .2, .12, None, (0, (y0 + y1) / 2, .94), None, .02)] + [tube(bk, [(sd * .60, .95, .88), (sd * .60, 1.55, .62), (sd * .60, CL - 1.05, .62), (sd * .60, CL - .35, .88)], .018, n=8) for sd in (-1, 1)] + [box(woodm((.20, .10, .05), 1, .6), .42, .70, .24, None, (0, CL / 2 + .3, .72), None, .03)]
    j = join(A); j.parent = v.b
    for n_, (c, k, sd) in enumerate(people): c.root.parent = v.b; c.seat = (sd * .48, WY[k] + .0, 1.42)
    w1, a1 = bogie(v.e, .85 + .15, 0); w2, a2 = bogie(v.e, CL - .85 + .45, 0); v.a, v.b_ = 1.0, CL - .40; v.W = w1 + w2; o = join(a1 + a2); o.parent = v.e; v.roll(0); v.WY = WY; return v
# ---------------------------------------------------------------- track, ballast and points
def rail(m, P_, z=0., side=0., parent=None):
    """Flat-bottomed rail swept along a path: head, web, foot."""
    S = [(-.055, 0), (.055, 0), (.055, .012), (.014, .030), (.012, .118), (.032, .130), (.036, .145), (.034, .166), (.026, .172), (-.026, .172), (-.034, .166), (-.036, .145), (-.032, .130), (-.012, .118), (-.014, .030), (-.055, .012)]; Q = [Vector((*p, 0)) for p in P_]; sec = []
    for i, p in enumerate(Q): t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); n = Vector((t.y, -t.x, 0)); sec.append([p + n * (side + a) + Vector((0, 0, z + h + .028)) for a, h in S])
    return loft(sec, m, parent=parent)
@cached
def railm(key):
    g = NG(key, metal=1); nz_ = g.n("SeparateXYZ", {0: g.n("NewGeometry").outputs["Normal"]}).outputs[2]; tp = g.ma("MULTIPLY", g.r(nz_, .6, .95), g.r(g.x(2), .185, .195)); c = g.mix(g.r(g.noise(9, 6), .35, .65), (.15, .060, .028), (.075, .035, .022)); c = g.mix(g.r(g.noise(4, 4), .5, .7, 0, .6), c, (.33, .20, .12)); c = g.mix(tp, c, (.62, .60, .58)); g.bump(g.noise(60, 4), .3, .006); return g.done(c, g.r(tp, 0, 1, .75, .20), metal=g.r(tp, 0, 1, .15, 1.))
def ballast(lo, hi, n, seed=0, avoid=None, k=(.018, .046), z=.03, parent=None):
    rs = random.Random(seed); L = []; m = MATS.get("ballm")
    if not m: g = NG("ballm", .9); r_ = g.n("NewGeometry").outputs["Random Per Island"]; c = g.mix(r_, (.40, .25, .15), (.17, .13, .11)); c = g.mix(g.r(g.noise(14, 4), .4, .7, 0, .5), c, (.52, .36, .22)); g.bump(g.noise(40, 4), .6, .01); m = g.done(c)
    while len(L) < n:
        x, y = rs.uniform(lo[0], hi[0]), rs.uniform(lo[1], hi[1])
        if avoid and avoid(x, y): continue
        r = rs.uniform(*k); L.append(((x, y, z + r * .2), r))
    b, f = sph(1, 6, 5); V, F = [], []
    for p, r in L:
        q = len(V); o = Vector([rs.uniform(-50, 50) for _ in range(3)]); a = rs.uniform(0, 6)
        for x in b: w = x * (1 + .6 * noise.noise(x * 1.2 + o)) * r; V.append((p[0] + w.x * math.cos(a) - w.y * math.sin(a), p[1] + w.x * math.sin(a) + w.y * math.cos(a), p[2] + w.z * .75))
        F += [tuple(j + q for j in g) for g in f]
    return mesh("ballast", V, F, m, False, parent)
def sleepers(P_, step=.58, w=1.75, near=None):
    wd = woodm((.20, .115, .065), 0, .8, .9); A, B = [], []; d = 0; last = Vector((*P_[0], 0)); r = random.Random(7); bm = oily((.06, .045, .035), .6, .6, .3); Q = [Vector((*p, 0)) for p in P_]
    for i, p in enumerate(Q):
        d += (p - last).length; last = p
        if d < step: continue
        d = 0; t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); a = math.atan2(t.y, t.x) - pi / 2; A.append(box(wd, w + r.uniform(-.06, .06), .235, .13, None, (p.x, p.y, -.034), (0, r.uniform(-.008, .008), a + r.uniform(-.02, .02)), .018))
        if near and p.y > near: continue
        n = Vector((t.y, -t.x, 0))
        for sd in (-1, 1): c = p + n * sd * GA; B += [box(bm, .24, .15, .016, None, (c.x, c.y, .034), (0, 0, a), .004)] + [cyl(bm, .020, .034, None, (*(c + n * e * .085 + t * f * .045).xy, .036), n=6, bev=.004) for e in (-1, 1) for f in (-1, 1)]
    return join(A + B)
# ---------------------------------------------------------------- moving the whole thing
class Train:
    """path(s) -> (x, y) with s growing along the line.  The nose of the engine is at distance S - v t."""
    def __init__(s, path, cars): s.path, s.V = path, cars; s.off = np.cumsum([0] + [c.L for c in cars])
    def at(s, S, t, slack=0., bump=1.):
        """S: position of the nose; slack: how far the couplings are stretched open, each car a little later."""
        for i, (c, o) in enumerate(zip(s.V, s.off)):
            p = S + o + slack * i; a, b = Vector((*s.path(p + c.a), 0)), Vector((*s.path(p + c.b_), 0)); d = (b - a).normalized(); rz = math.atan2(-d.x, d.y); c.e.location = a - d * c.a; c.e.rotation_euler = (0, 0, rz); w = p * 1.0; q = bump * (.55 if i else 1)
            c.b.location = (.010 * q * nz(w * .8 + i * 3, 1), 0, .012 * q * nz(w * 1.7 + i * 5, 2)); c.b.rotation_euler = (.0035 * q * math.sin(w * 1.9 + i), .012 * q * nz(w * .9 + i * 2, 3), .003 * q * nz(w * .7 + i, 4)); c.roll(-p)
