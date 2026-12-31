"""Staging tools: hands that close exactly on props, walking, ropes, wind in the fur, per-frame shapes."""
from sets2 import *
def wm(o):
    m = Matrix.LocRotScale(o.location, o.rotation_quaternion if o.rotation_mode == "QUATERNION" else o.rotation_euler, o.scale); return wm(o.parent) @ o.matrix_parent_inverse @ m if o.parent else m
def lerp3(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def blink(t, *ts): return max([0] + [1 - abs(t - x) / .10 for x in ts if abs(t - x) < .10])
def fdir(rz): return Vector((math.sin(rz), -math.cos(rz), 0))
def rdir(rz): return Vector((math.cos(rz), math.sin(rz), 0))
def towards(p, q): d = Vector(q) - Vector(p); return math.atan2(d.x, -d.y)
def gc(c, sd, g="bar"): q = c.G.get(g, c.G["bar"]); return Vector((-sd * q[0], q[2] if len(q) > 2 else 0, q[1]))
MISS = {}
def hold(c, H, **k):
    """H[side] = (world point, finger direction, palm direction, hand pose[, local point]): the chosen point of the hand lands exactly on the world point."""
    for q, h in H.items(): k["g" + q.lower()] = h[3]; k["a" + q] = (h[1], h[2])
    c.pose(**k); T = {}
    for it in range(5):
        Mi = c._tm().inverted(); M = c._tm()
        for q, h in H.items(): sd = 1 if q == "L" else -1; g = (h[4] if len(h) > 4 else gc(c, sd, h[3])) * 1.15 * c.hs; cur = wm(c.arms[q][2]) @ g; w0 = T.get(q) or M @ (c.arms[q][1].location + c.arms[q][1].rotation_quaternion @ Vector((0, 0, -c.al[1]))); T[q] = w0 + (Vector(h[0]) - cur); k[q] = tuple(Mi @ T[q])
        c.pose(**k)
    for q, h in H.items(): e = (wm(c.arms[q][2]) @ ((h[4] if len(h) > 4 else gc(c, 1 if q == "L" else -1, h[3])) * 1.15 * c.hs) - Vector(h[0])).length; MISS[(c.name, q)] = max(MISS.get((c.name, q), 0), e)
def carry(o, c, q, at, X, Y, Z):
    sd = 1 if q == "L" else -1; M = wm(c.arms[q][2]); R = M.to_3x3().normalized(); fx = lambda v: Vector((-sd * v[0], v[1], v[2])); x, z = R @ fx(X), R @ fx(Z); y = z.cross(x); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion(); o.location = M @ (fx(at) * 1.15 * c.hs)
def walkp(c, d, st=.24, lift=.075, bob=.022):
    ph = d / (4 * st); w = abs(c.legs["L"][3].x) + .015
    def foot(p):
        p %= 1.
        if p < .5: return st * (1 - 4 * p), 0., 0.
        q = (p - .5) * 2; return st * (-1 + 2 * (q * q * (3 - 2 * q))), math.sin(q * pi) * lift, .45 * math.sin(q * pi)
    a, b = foot(ph), foot(ph + .5); return dict(fL=(w, -a[0], a[1], -a[2]), fR=(-w, -b[0], b[1], -b[2]), hz=-.045 + bob * abs(math.sin(2 * pi * ph)), lean=(.05, .035 * math.sin(2 * pi * ph), 0)), math.sin(2 * pi * ph)
def swing(c, sw, a=.14): x = c.wide - .01; return dict(L=(x, -.05 - a * sw, c.shz - sum(c.al) * .93), R=(-x, -.05 + a * sw, c.shz - sum(c.al) * .93))
def headm(c): return wm(c.head)
def stare(c, loc, tgt, t, i=0, turn=.75, **k):
    rz = towards(loc, tgt); body = rz * turn if abs(rz) < 2.6 else rz; hd = rz - body; s_ = math.sin(t * .9 + i * 1.7); kw = dict(loc=loc, rz=body, lean=(.012 * math.sin(t * 1.1 + i), .014 * s_, 0), hx=.010 * s_, hz=-.012, head=(k.pop("tilt", 0.) + .012 * math.sin(t * 1.3 + i), .04 * math.sin(t * .8 + i * 2), hd * .7), look=(hd * .5, .02), lid=blink(t, .35 + (i * .47) % 1.1, 1.9 + (i * .61) % 1.3, 3.2), br=t * 2 + i); kw.update(k); c.pose(**kw)
class Rope:
    """A rope between two moving points, rebuilt for every frame."""
    def __init__(s, r=.012, m=None, n=22): s.n, s.r = n, r; s.o = tube(m or mat("rope2", (.36, .25, .13), .9, bump=(150, .6)), [(i * .1, 0, 0) for i in range(n)], r, n=8)
    def __call__(s, a, b, sag=.15):
        a, b = Vector(a), Vector(b); P_ = [a.lerp(b, t) + Vector((0, 0, -sag * math.sin(t * pi))) for t in np.linspace(0, 1, s.n)]; V = []
        for i, p in enumerate(P_): tn = (P_[min(i + 1, s.n - 1)] - P_[max(i - 1, 0)]).normalized(); x = tn.cross(Vector((0, 0, 1))).normalized(); y = x.cross(tn); V += [tuple(p + (x * math.cos(q) + y * math.sin(q)) * s.r) for q in np.linspace(0, 2 * pi, 9)[:-1]]
        s.o.data.vertices.foreach_set("co", np.array(V, np.float32).ravel()); s.o.data.update()
class Gale:
    """Wind in the fur: every strand bends from its root, tips most, in gusts that travel over the coat."""
    def __init__(s, c):
        s.H = []; s.last = None
        for o in c.root.children_recursive:
            if o.type != "CURVES": continue
            a = o.data.attributes["position"]; n = len(a.data); P_ = np.empty(n * 3, np.float32); a.data.foreach_get("vector", P_); P_ = P_.reshape(-1, 3); k = o.data.curves[0].points_length; s.H.append((o, P_, k))
    def __call__(s, amt, wd, t):
        if amt == 0 and s.last == 0: return
        s.last = amt
        for o, P_, k in s.H:
            R = wm(o).to_3x3().normalized().inverted() @ Vector(wd); L = np.linalg.norm(P_.reshape(-1, k, 3)[:, -1] - P_.reshape(-1, k, 3)[:, 0], axis=1); rt = P_.reshape(-1, k, 3)[:, 0]; g = amt * (.75 + .45 * np.sin(rt[:, 2] * 16 + rt[:, 0] * 11 + t * 23)) * L; q = (np.linspace(0, 1, k) ** 1.6)[None, :, None]; N = P_.reshape(-1, k, 3) + g[:, None, None] * q * np.array(tuple(R), np.float32)[None, None, :]; o.data.attributes["position"].data.foreach_set("vector", N.astype(np.float32).ravel()); o.data.update_tag()
# ---------------------------------------------------------------- the signal post
FWD, MED = Vector((-1, 0, 0)), Vector((0, -1, 0))   # Jack at his post faces -X; his right hand is on the +Y side
def LP(i, th, h=.865): return Vector(LEV) + Euler((0, 0, -pi / 2)).to_matrix() @ (Vector((-.50 - .27 * i, -.20, .06)) + Euler((th, 0, 0)).to_matrix() @ Vector((0, 0, h)))
OUT, IN = .30, -.20
def GF(th): return FWD * math.cos(th) - Vector((0, 0, math.sin(th)))   # fingers stay square to the leaning handle
def atpost(k, S, th, i=0, H=None, **kw):
    """Jack on duty: right fist round lever i, which stands at angle th."""
    S.pull(i, th); h = dict(R=(LP(i, th), GF(th), MED, "bar")); h.update(H or {}); a = dict(loc=tuple(LEV), rz=-pi / 2, mouth="flat", pR=(-1, .25, -.45)); a.update(kw); hold(k, h, **a)
def pullk(t, a, b, back=None):
    """Lever angle: snatched over between a and b with a small rattle at the stop."""
    x = clamp((t - a) / (b - a)); th = lerp(OUT, IN, x ** 1.7 * (1.7 - .7 * x)) + (.05 * math.exp(-(t - b) * 16) * math.cos((t - b) * 60) if t > b else 0)
    if back is not None and t > back: th = lerp(th, OUT, ss(back, back + .4, t))
    return th
def jackb(): grips(); Toon.barr = .0178; k = jack(); Toon.barr = .018; return k
def seat(c, h, fwd=.40, **k): w = abs(c.legs["L"][3].x) + .035; return dict(hz=h - c.hipz, fL=(w, -fwd, 0, 0), fR=(-w, -fwd, 0, 0), kn=((.25, -1, .5), (-.25, -1, .5)), **k)
# ---------------------------------------------------------------- crews on the train
def fulltrain(path, cars=3, folk=(), drv=True):
    V = [engine(), tender()] + [carriage(i, ((.40, .125, .035), (.36, .10, .03), (.42, .15, .05))[i], ((.30, .030, .022), (.05, .10, .08), (.30, .030, .022))[i]) for i in range(cars)]; tr = Train(path, V)
    if drv:
        d = driver(); d.root.parent = V[0].b; d.root.scale = (.80,) * 3; hold(d, dict(R=(V[0].reg, (0, -1, .1), (0, .1, -1), "bar")), loc=(.60, 4.06, 1.238), rz=.05, head=(.02, 0, .25), look=(.2, 0), mouth="smile", brow=.3, L=(d.wide, -.1, .1)); tr.driver = d
    for n, (nm, car, w, sd) in enumerate(folk):
        c = XTRA[nm]() if nm in XTRA else CREW[nm](); v = V[2 + car]; c.root.parent = v.b; k = .74; c.root.scale = (k,) * 3; c.pose(loc=(sd * .40, v.WY[w] + .02, 1.42 + .135 - c.hipz * k), rz=sd * .5, head=(0, 0, sd * .5), look=(sd * .2, 0), **dict(fL=(.13, -c.la * 1.02, c.hipz - c.la * .92 - .10, 0), fR=(-.13, -c.la * 1.02, c.hipz - c.la * .92 - .10, 0), kn=((.1, -1, .6), (-.1, -1, .6))), L=(.20, -.24, .10), R=(-.20, -.24, .10), mouth="smile" if n % 2 else "flat")
        for o in [q for L_ in c.legs.values() for q in L_[:3]] + ([c.skirt_ob] if hasattr(c, "skirt_ob") else []):  # below the sill, never seen
            for q in [o] + list(o.children_recursive): q.hide_render = True
    return tr
class Smoke_:
    """Everything the engine breathes out, tied to its real position along the line."""
    def __init__(s, tr, Sf, dark=.62, rate=17, n=52, whistle=(), cocks=True, wind_=(.45, .25, 0), r1=1.7, a=.82, seed=0, near=1., side=0):
        en = tr.V[0]; s.W = whistle; pos = lambda v, b: (lambda S: Vector((tr.path(S + v.y)[0] + v.x, tr.path(S + v.y)[1], v.z)))(Sf(b)); vel = lambda b: Vector((0, (Sf(b + .02) - Sf(b - .02)) / .04, 0)); s.c = [Steam(n, lambda b: (pos(en.stack, b), vel(b) * .55 + Vector((0, 0, 3.0))), rate, n / rate * .92, .20, r1, .8, wind_, 1.7, a, tint=(dark, dark * .96, dark * .93), seed=seed)]
        if cocks: s.c += [Steam(20, lambda b, c=c: (pos(c, b), vel(b) * .35 + Vector((math.copysign(2.6, c.x), -.6, .1))), 24, .78, .06, .62, .25, (0, 0, 0), 3.2, .42, seed=seed + i + 1, wisp=True, jit=.05) for i, c in enumerate(en.cocks) if c.x * side >= 0]
        if whistle: s.c.append(Steam(40, lambda b: (pos(en.whistle, b), vel(b) * .5 + Vector((.3, 0, 5.2))), 46, .85, .05, .70, .4, wind_, 3.0, .85, tint=(1.08, 1.05, 1.02), seed=seed + 9, jit=.035, near=near, on=lambda b: 1. if any(x <= b < y for x, y in whistle) else 0.))
    def __call__(s, t, cam): [c(t, cam) for c in s.c]
