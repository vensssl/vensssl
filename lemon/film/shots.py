"""Every shot: build() returns f(t), t in seconds from the start of that shot.  CUT = the edit, taken from the real narration."""
from places import *
import json
FPS = 24
CUT = [("hook", 0, 3.5), ("squirt", 3.5, 4.92), ("glass", 4.92, 5.64), ("ink", 5.64, 9.86), ("bulb", 9.86, 11.26), ("toast", 11.26, 12.2), ("lamp", 12.2, 13.18), ("rub", 13.18, 15.29), ("pola", 15.29, 16.13), ("flash", 16.13, 16.96), ("photo", 16.96, 18.42), ("walk", 18.42, 19.90), ("note", 19.90, 20.94), ("cctv", 20.94, 22.74), ("sand", 22.74, 24.98), ("sofa", 24.98, 27.21), ("tv", 27.21, 31.31), ("show", 31.31, 34.31), ("juice", 34.31, 36.42), ("train", 36.42, 40.8)]
MB = dict(hook=.35, squirt=.35, walk=.3, train=.35)
HERE_ = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE_, "../tex")
# ---------------------------------------------------------------- helpers
def wm(o):
    m = Matrix.LocRotScale(o.location, o.rotation_quaternion if o.rotation_mode == "QUATERNION" else o.rotation_euler, o.scale); return wm(o.parent) @ o.matrix_parent_inverse @ m if o.parent else m
def lerp3(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def blink(t, *ts): return max([0] + [1 - abs(t - x) / .10 for x in ts if abs(t - x) < .10])
def snap(o, c, q, g, want, local=None):
    """If the arm could not quite reach, the prop stays in the hand, not in the air."""
    sd = 1 if q == "L" else -1; o.location = Vector(o.location) + wm(c.arms[q][2]) @ ((local or gc(c, sd, g)) * 1.15 * c.hs) - Vector(want)
def fdir(rz): return Vector((math.sin(rz), -math.cos(rz), 0))
def towards(p, q): d = Vector(q) - Vector(p); return math.atan2(d.x, -d.y)
def gc(c, sd, g="bar"): q = c.G.get(g, c.G["bar"]); return Vector((-sd * q[0], q[2] if len(q) > 2 else 0, q[1]))      # middle of what the hand holds, hand units
MISS = {}
def hold(c, H, **k):
    """Pose c so that chosen points of its hands land exactly on world points.  H[side] = (world point, finger direction, palm direction, hand pose[, local point])."""
    for q, h in H.items(): k["g" + q.lower()] = h[3]; k["a" + q] = (h[1], h[2])
    c.pose(**k); T = {}
    for it in range(5):
        M = c._tm(); Mi = M.inverted()
        for q, h in H.items():
            sd = 1 if q == "L" else -1; g = (h[4] if len(h) > 4 else gc(c, sd, h[3])) * 1.15 * c.hs; X = wm(c.arms[q][2]); cur = X @ g; w0 = T.get(q) or M @ (c.arms[q][1].location + c.arms[q][1].rotation_quaternion @ Vector((0, 0, -c.al[1]))); T[q] = w0 + (Vector(h[0]) - cur); k[q] = tuple(Mi @ T[q])
        c.pose(**k)
    e = max((wm(c.arms[q][2]) @ ((h[4] if len(h) > 4 else gc(c, 1 if q == "L" else -1, h[3])) * 1.15 * c.hs) - Vector(h[0])).length for q, h in H.items()); MISS[c.name] = max(MISS.get(c.name, 0), e); return e
def carry(o, c, q, at, X, Y, Z):
    """Prop follows the hand rigidly.  at: hand-local point (hand units); X, Y, Z: the prop's axes in hand space (for the left hand x is mirrored)."""
    sd = 1 if q == "L" else -1; M = wm(c.arms[q][2]); R = M.to_3x3().normalized(); fx = lambda v: Vector((-sd * v[0], v[1], v[2])); x, z = R @ fx(X), R @ fx(Z); y = z.cross(x); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion(); o.location = M @ (fx(at) * 1.15 * c.hs)
def walkp(c, d, st=.24, lift=.075, w=None, bob=.022):
    """Feet stay planted while they carry weight; d = distance walked."""
    ph = d / (4 * st); w = w or abs(c.legs["L"][3].x) + .015
    def foot(p):
        p %= 1.
        if p < .5: return st * (1 - 4 * p), 0., 0.
        q = (p - .5) * 2; return st * (-1 + 2 * (q * q * (3 - 2 * q))), math.sin(q * pi) * lift, .45 * math.sin(q * pi)
    a, b = foot(ph), foot(ph + .5); return dict(fL=(w, -a[0], a[1], -a[2]), fR=(-w, -b[0], b[1], -b[2]), hz=-.045 + bob * abs(math.sin(2 * pi * ph)), lean=(.05, .035 * math.sin(2 * pi * ph), 0)), math.sin(2 * pi * ph)
def swing(c, sw, a=.14): x = c.wide - .01; return dict(L=(x, -.05 - a * sw, c.shz - sum(c.al) * .93), R=(-x, -.05 + a * sw, c.shz - sum(c.al) * .93))
def headm(c): return wm(c.head)
def cheek(c, x, z, off=0.):
    """World point and outward normal of the face at (x, z) in head space."""
    p = c.on(x, z); e = .012; n = (c.on(x + e, z) - c.on(x - e, z)).cross(c.on(x, z + e) - c.on(x, z - e)).normalized(); n = n if n.y < 0 else -n; M = headm(c); N = (M.to_3x3() @ n).normalized(); return M @ p + N * off, N
def stare(c, loc, tgt, t, i=0, turn=.75, **k):
    """A bystander: body half turned, head the rest of the way, eyes last; breathes, blinks and shifts weight."""
    rz = towards(loc, tgt); body = rz * turn; hd = rz - body; s_ = math.sin(t * .9 + i * 1.7); kw = dict(loc=loc, rz=body, lean=(.012 * math.sin(t * 1.1 + i), .014 * s_, 0), hx=.010 * s_, hz=-.012, head=(k.pop("tilt", 0.) + .012 * math.sin(t * 1.3 + i), .04 * math.sin(t * .8 + i * 2), hd * .7), look=(hd * .5, .02), lid=blink(t, .35 + (i * .47) % 1.1, 1.9 + (i * .61) % 1.3, 3.2 + (i * .3) % .6), br=t * 2 + i); kw.update(k); c.pose(**kw)
def crowd(names): return {n: CUST[n]() for n in names.split()}
def yell(lines): return lines
# ---------------------------------------------------------------- 1  the hook
CROWD = dict(kid=(-.70, .72, .9), babushka=(-1.42, 1.15, .7), lumber=(1.74, 1.05, .75), fedora=(-1.10, 2.05, .8), puffer=(-.42, 2.55, .8), grunge=(.52, 2.55, .7), wrap=(1.30, 3.62, .8), blackgold=(1.78, 2.05, .8))
def bystanders(t, C, tgt, skip=(), quiet=0.):
    M = dict(kid=dict(mouth="o", brow=.9, tilt=-.22), babushka=dict(mouth="frown", brow=-.2, brang=-.1, tilt=-.12), lumber=dict(mouth="open", mo=.6, brow=.8, tilt=-.06), fedora=dict(mouth="flat", brow=.7, brow2=-.1), puffer=dict(mouth="o", brow=.8, mo=.8), grunge=dict(mouth="flat", brow=.1), wrap=dict(mouth="smirk", brow=.9, brow2=.2), blackgold=dict(mouth="o", mo=.6, brow=.7))
    for i, (n, c) in enumerate(C.items()):
        if n in skip: continue
        x, y, tu = CROWD[n]; stare(c, (x, y, 0), tgt, t, i, tu, **dict(M[n]))
def s_hook():
    hall(); Toon.barr = .018; a, b = lead(), partner(); C = crowd(" ".join(CROWD)); cam = Cam(24, 5.6); sn = Snow((-6, 7.0, 0), (6, 13, 6), 460, .022, .9, seed=1); wet = Drops(5, lambda i, t: None); bag = sack()
    nose = Vector((0, -.385, 1.735))
    wet.f = lambda i, t: ((nose.x, nose.y, nose.z - 4.9 * ((t - .55 - i * .82) ** 2)), 1.1) if 0 <= t - .55 - i * .82 < .55 else ((nose.x, nose.y + .002, nose.z), clamp((t - .55 - i * .82 + .4) / .4) * 1.1) if -.4 < t - .55 - i * .82 < 0 else None
    pd = [anim(puddle(0, 0, 0, .10, 1)), anim(puddle(.9, .25, 0, .12, 2))]; [setattr(o, "location", p) for o, p in zip(pd, ((.03, -.36, .003), (.93, .02, .003)))]
    def f(t):
        wind(t); sn(t); q = kf(t, (0, 0.), (1.92, .012), (2.62, .95), (3.5, 1.)); pull = ss(1.92, 2.62, t); fr = ss(2.2, 2.5, t)
        wv = math.sin((t - .32) * 2 * pi * 2.35) * (1 - fr); up = ss(.10, .42, t); dn = ss(2.75, 3.25, t); lk = kf(t, (0, (0, 0)), (2.72, (0, 0)), (2.84, (-.42, .0)), (3.08, (-.42, .0)), (3.18, (.42, 0)), (3.5, (.42, 0)))
        ka = dict(loc=(0, 0, 0), lean=(.17 - .05 * fr, 0, 0), head=(-.07, .10 * math.sin(t * 2.2) * (1 - fr) + .05, .03), look=lk, lid=.18 * (1 - ss(1.2, 1.45, t)) + blink(t, 1.02, 2.72, 3.12), brow=lerp(-.25, .45, ss(1.15, 1.4, t)) + .35 * ss(2.72, 2.9, t), brow2=lerp(.35, .55, ss(1.15, 1.4, t)) + .3 * ss(2.72, 2.9, t), brang=-.22 * ss(2.8, 3.0, t), mouth="flat" if t < 1.18 else "smirk" if t < 1.42 else "beam" if t < 2.74 else "smirk" if t < 2.86 else "press", br=t * 2.5, pR=(-1, .3, -.6), hz=-.012)
        P0, P1 = Vector((-.42, -.30, 1.16)), Vector((-.115 + .085 * wv, -.555, 1.60 + .015 * abs(wv))); P2 = Vector((-.30, -.42, 1.66)); P = P0.lerp(P1, up).lerp(P2, pull); hold(a, dict(R=(P, (.55 * wv * (1 - .6 * pull) - .05, .04, 1.), (-.05, -1, .05), "wide", Vector((0, 0, -.06)))), **ka)
        b.pose(loc=(.93, .32, 0), rz=-.16, lean=(.03, 0, 0), head=(.05, -.06 + .03 * math.sin(t * 1.5), .16), look=lerp3((.10, 0), (-.40, -.02), ss(2.95, 3.1, t)), lid=.42 + .5 * blink(t, .8, 2.4, 3.3), lidl=.62 + .3 * blink(t, .8, 2.4, 3.3), brow=.35, brang=-.38, mouth="wavy", L=(.50, -.10, -.06), R=(-.50, -.18, -.06), gl="open", gr="bar", br=t * 2.2, hz=-.012); carry(bag, b, "R", (b.G["bar"][0], 0, b.G["bar"][1]), (0, 1, 0), (1, 0, 0), (0, 0, 1))
        bystanders(t, C, (.35, 0, 0))
        cam.at(lerp3((.0, -.80, 1.755), (.16, -3.75, 1.84), q), lerp3((0, 0, 1.795), (.26, 0, 1.50), q), (0, lerp(-.42, -.28, q), 1.8), t=t, shake=.010 * math.sin(clamp((t - 1.92) / .8) * pi), lens=lerp(24, 27.5, q)); cam.c.dof.aperture_fstop = lerp(4., 5.6, q)
    return f
def sack():
    """Cloth money bag on a rope handle.  Origin in the middle of the handle, which runs along X through the closed fist."""
    e = anim(empty()); m = cloth("sackc", (.62, .52, .36), "cotton", (.46, .37, .24)); rp = mat("rope2", (.36, .25, .13), .9, bump=(150, .6)); H_ = [(-.012, 0, -.150), (-.055, 0, -.075), (-.088, 0, -.022), (-.078, 0, 0), (0, 0, 0), (.078, 0, 0), (.088, 0, -.022), (.055, 0, -.075), (.012, 0, -.150)]
    join([lathe(smoothprof([(.0005, -.425), (.09, -.42), (.138, -.35), (.132, -.26), (.078, -.185), (.026, -.150), (.022, -.140), (.026, -.130), (.055, -.105), (.060, -.098), (.050, -.100), (.0005, -.125)], 5), m, 40, parent=e, fn=lambda p, a: Vector((p.x * (1 + .06 * math.sin(a * 5 + p.z * 14)), p.y * (1 + .06 * math.sin(a * 4 + 1)), p.z))), tube(rp, [tuple(p) for p in smoothprof(H_, 5)], .0165, e, n=12, taper=lambda t: 1 if .30 < t < .70 else .62), tube(rp, [(.028 * math.cos(a), .028 * math.sin(a), -.142) for a in np.linspace(0, 6.28, 21)[:-1]], .0075, e, closed=True, n=6)]); return e
# ---------------------------------------------------------------- 2  the disguise
def s_squirt():
    hall(counter=False); grips(lem=.062, lem2=.054); Toon.barr = .018; al = LEAD_["arm"]; LEAD_["arm"] = (.440, .425); a = lead(); LEAD_["arm"] = al; b = partner(); C = crowd("kid fedora puffer grunge wrap"); CR = dict(CROWD); cam = Cam(32, 3.6); sn = Snow((-6, 7.0, 0), (6, 13, 6), 420, .022, .9, seed=1); le = halflemon(); X0 = -.20; top = Vector((X0 + .02, -.12, 2.215)); eye = Vector((.50, -.02, 1.76)); T0 = .26
    def drop(i, t):
        if i >= 34:  # the squirt that goes the wrong way
            j = i - 34; u = (t - .50 - j * .022) / .20
            if not 0 < u < 1: return None
            p = top.lerp(eye, u) + Vector((0, 0, .16 * math.sin(u * pi))); return p, 2.0 - .10 * j, 1.1
        per = .30; s_ = (t - T0 - i * .043) ; n = math.floor(s_ / (per * 1.45)); u = s_ - n * per * 1.45
        if s_ < 0 or n < 0: return None
        r = random.Random(i * 31 + n); a_, k = r.uniform(0, 6.28), r.uniform(.2, .95); x, y = top.x + math.cos(a_) * .035 * k, top.y + math.sin(a_) * .035 * k; z = top.z - .004 - .15 * u - 4.9 * u * u; surf_ = 2.045 - 1.5 * ((x - X0) ** 2 + (y + .02) ** 2)
        if z > surf_: return (x, y, z), r.uniform(.8, 1.35), 1.9
        z2 = top.z - .004; u0 = .145; v = u - u0; q = v / .28
        if q > 1: return None
        out = Vector((math.cos(a_), math.sin(a_) - .5, 0)).normalized(); p = Vector((x, y, surf_)) + out * (.55 * v) * (1 + k); p.z += .85 * v - 4.9 * v * v * 1.3; return p, .75 * (1 - q * .5), 1.0
    jm = mat("juiceS", (.98, .80, .16), .06, coat=1, alpha=.50, emit=.10); ST = []
    for i in range(7):  # thin wobbling streams between the lemon and his hair
        r = random.Random(i); a_ = i * 2 * pi / 7; k = 0 if i == 6 else .036; o = anim(empty()); tube(jm, [(.0035 * math.sin(z * 9 + i), .0035 * math.cos(z * 11 + i), -z) for z in np.linspace(0, 1, 40)], .0040, o, n=8, taper=lambda t, i=i: max(.10, .55 + .75 * math.sin(t * (17 + i) + i * 2) * (.3 + t))); ST.append((o, Vector((math.cos(a_) * k, math.sin(a_) * k, 0)), r.uniform(0, 6)))
    def stream(t, sq):
        on_ = ss(T0 - .02, T0 + .10, t)
        for o, d, p in ST: L_ = .235 * on_; o.location = top + d * 1.1 - Vector((0, 0, .02 * ((t * 7 + p) % 1))); o.rotation_euler = (.05 * math.sin(t * 9 + p), .05 * math.cos(t * 8 + p), t * 31 + p); w = (.6 + .8 * sq) * (on_ > .01); o.scale = (w, w, max(.001, L_))
    dr = Drops(40, drop, .0125, jm); eyeS = Drops(7, lambda i, t: ((eye + Vector((math.sin(i * 2.1) * .5 * (t - .70), -.25 * (t - .70) - .02, math.cos(i * 1.7) * .45 * (t - .70) - 4.9 * (t - .70) ** 2))), .8, 1.) if .70 < t < .95 else None, .012, jm)
    def f(t):
        t0 = t + .6; wind(t0); sn(t0); z = ss(-.02, .20, t); sq = .5 + .5 * math.sin((t - T0) * 2 * pi * 2.6); sq = sq * ss(.18, .30, t); ht = ss(.68, .76, t); L = Vector((top.x, top.y, top.z)) + Vector((0, 0, .010 * sq)); g = "lem2" if sq > .5 else "lem"
        ka = dict(loc=(X0, 0, 0), hz=-.02, lean=(-.02, 0, 0), nod=(0, -.02, -.11), head=(-.24 - .04 * sq, .05 * math.sin(t * 5), 0), look=(0, .1), lid=1., brow=lerp(.35, -.5, ss(T0, T0 + .1, t)) + .25 * sq + .5 * ss(1.0, 1.2, t), brang=.15, mouth="flat" if t < T0 else ("press" if sq < .55 else "o") if t < 1.02 else "smile", mo=.55, br=t * 3, gl="fist", pR=(-1, .15, .1))
        hold(a, dict(R=(L + Vector((0, 0, .022)), (.10, -.50, .86), (1., .05, -.10), g)), **ka); le.location = L; le.rotation_euler = (.10, .06 * sq, 0); le.scale = (1.32 * (1 - .13 * sq), 1.32 * (1 + .05 * sq), 1.32); dr(t); eyeS(t); stream(t, sq)
        jerk = ht * math.exp(-max(0, t - .72) * 5); lookb = ss(.05, .3, t); kb = dict(loc=(.60, .46, 0), rz=-.32, lean=(-.02 - .10 * jerk, .05 * ht, 0), head=(.02 - .30 * jerk + .16 * ss(.95, 1.2, t), -.10 * lookb, -.10 + .16 * ht), look=(-.35 * lookb, .12), lid=lerp(.30, 1., ht), brow=lerp(.4, -.4, ht), brang=-.35 + .1 * ht, mouth="wavy" if t < .70 else "o" if t < 1.0 else "frown", mo=1.3, L=(.50, -.10, -.06), br=t * 3); hu = ss(.80, 1.02, t)
        b.pose(**{**kb, "R": lerp3((-.50, -.14, -.04), (-.17, -.40, .90), hu)}, gr="open" if hu < .5 else "hold", aR=((.30, .25, .92), (.25, .97, 0)) if hu > .45 else None)
        for i, (n, c) in enumerate(C.items()): x, y, tu = CR[n]; stare(c, (x - .15 * (n == "kid"), y, 0), (.1, 0, 0), t0, i, tu, mouth=dict(kid="open", fedora="frown", puffer="o", grunge="flat", wrap="smirk")[n], brow=.8)
        cam.at(lerp3((.05, -3.1, 1.70), (.10, -1.78, 1.86), z), lerp3((.10, 0, 1.55), (.080, 0, 1.86), z), (X0, -.20, 1.95), t=t, shake=.02 * math.exp(-max(0, t - .20) * 12) * (t > .1), lens=32)
    return f
def tellerset(): cage(); return teller()
def s_glass():
    te = tellerset(); grips(); cam = Cam(44, 3.2); a = lead(); OB = ((-4, 4, -.33, .33, CT + .005),); M0 = te.gl.location.copy()
    def f(t):
        wind(t + 2); k = ss(.06, .62, t); te.gl.location = M0 + Vector((0, -.040 * k, -.058 * k)); te.gl.rotation_euler = (.10 * k, 0, 0); kw = dict(loc=(0, .78, 0), hz=-.012, lean=(.03, 0, 0), head=(.10 + .07 * k, 0, .02), look=(0, .10 + .12 * k), lid=.0 + blink(t, .02) * .6, brow=lerp(-.1, .55, k), brow2=lerp(-.1, .95, k), mouth="flat", br=t * 2, L=(.17, -.30, .22), gl="flat", aL=((-.2, -1, 0), (0, 0, -1)), obst=OB)
        te.pose(**kw); e = te.eyes["L"].location; loc = Vector((-(e.x + .078), e.y - te.ER - .030, e.z + .012)) + Vector((0, -.040 * k, -.058 * k)); P = headm(te) @ loc; hold(te, dict(R=(P + Vector((-.004, 0, -.004)), (.42, .10, .90), (.75, .60, -.25), "pinch")), **{q: v for q, v in kw.items() if q != "obst"}, pR=(-1, .2, -.8))
        a.pose(loc=(-.47, -.74, 0), rz=pi + .1, br=t, head=(0, 0, 0), L=(.33, -.05, .02)); cam.at((.10, -1.62 + .16 * k, 1.58), (.015, .7, 1.50), (0, .52, 1.43), t=t)
    return f
# ---------------------------------------------------------------- 3  invisible ink
def strokes(x0, y0, z, k):
    """HI MOM as brush strokes: list of polylines on the paper."""
    L = {"H": ([(0, 0), (0, 1)], [(0, .5), (.55, .55)], [(.6, 1), (.56, 0)]), "I": ([(.1, 1), (.1, 0)],), "M": ([(0, 0), (.06, 1), (.36, .35), (.70, 1), (.78, 0)],), "O": ([(.36 + .34 * math.cos(a), .5 + .50 * math.sin(a)) for a in np.linspace(pi / 2, pi / 2 + 6.5, 22)],)}; W_ = dict(H=.82, I=.40, M=1.02, O=.92); out = []; x = x0
    for ch in "HI MOM":
        if ch == " ": x += .42 * k; continue
        for s_ in L[ch]: P = [Vector((x + a * k, y0 + b * k * 1.15, z)) for a, b in s_]; Q = []; [Q.extend([p.lerp(q, u) for u in np.linspace(0, 1, 9)[:-1]]) for p, q in zip(P, P[1:])]; out.append(Q + [P[-1]])
        x += W_[ch] * k
    return out
def s_ink():
    kitchen(); grips(); a = lead(); cam = Cam(35, 3.4); PX, PY, Z = -.02, -.58, TZ + .0015; pw = NG("paperI", .82); pw.bump(pw.noise(120, 3), .2, .003); box(pw.done(pw.mix(pw.r(pw.noise(4, 4), .4, .7), (.86, .82, .72), (.80, .75, .63))), .46, .32, .002, None, (PX, PY, Z), (0, 0, .03), 0); S_ = strokes(PX - .180, PY - .035, Z + .0022, .071); tot = 0; V, F, U = [], [], []; path = []
    for s_ in S_:
        base = len(V)
        for i, p in enumerate(s_):
            if i: tot += (p - s_[i - 1]).length
            d = (s_[min(i + 1, len(s_) - 1)] - s_[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x, 0)); w = .0062 * (.75 + .35 * abs(math.sin(i * .5 + base))) * (.7 if i in (0, len(s_) - 1) else 1)
            for q, h in ((-1, 0), (-.5, .0009), (0, .0012), (.5, .0009), (1, 0)): V.append(p + n * w * q + Vector((0, 0, h))); U.append(tot)
            path.append((tot, p)); 
            if i: k = base + (i - 1) * 5; F += [(k + j, k + 5 + j, k + 6 + j, k + 1 + j) for j in range(4)]
        tot += .05
    g = NG("inkwet", .06, coat=1); o = mesh("ink", V, F, g.m, True); at = o.data.attributes.new("u", "FLOAT", "POINT"); at.data.foreach_set("value", U); u = g.n("Attribute", attribute_name="u").outputs["Fac"]; rv, dv = g.n("Value"), g.n("Value"); al = g.ma("MULTIPLY", g.ma("LESS_THAN", u, rv.outputs[0]), g.r(g.ma("SUBTRACT", u, dv.outputs[0]), 0, .42)); g.put(g.ma("MULTIPLY", al, .80), g.b.inputs["Alpha"]); g.done((.46, .37, .17)); T0, T1 = 1.62, 3.12; key_(rv.outputs[0], (T0, -.01), (T1, tot)); key_(dv.outputs[0], (T0 + .65, -.43), (4.02, tot))
    for v_ in (rv, dv): 
        for fc in anim_curves(g.nt): [setattr(k_, "interpolation", "LINEAR") for k_ in fc.keyframe_points]
    br = anim(empty()); wd = paint((.10, .22, .34), .3, .5, .3); fe = metal((.72, .66, .52), .25); join([lathe(smoothprof([(.0035, .040), (.0065, .055), (.0085, .10), (.0060, .17), (.0030, .245), (.0005, .25)], 4), wd, 18, parent=br), lathe([(.0052, .026), (.0060, .030), (.0060, .050), (.0042, .056)], fe, 18, parent=br, cap=False)]); rs = np.random.RandomState(1); n = 500; q = rs.uniform(0, 6.28, n); r_ = .0050 * rs.uniform(0, 1, n) ** .5; P = np.stack([np.stack([np.cos(q) * r_ * (1.25 * math.sin(clamp(k * .9 + .25) * pi) if k < .95 else .1), np.sin(q) * r_ * (1.25 * math.sin(clamp(k * .9 + .25) * pi) if k < .95 else .1), .030 * (1 - k) + 0 * q], 1) for k in np.linspace(0, 1, 7)], 1); strands(P, .0006, furm((.30, .19, .10)), br)
    bowl(.44, -.62, TZ, .085, (.62, .64, .60)); lathe([(.0004, .030), (.066, .0305)], mat("juiceb", (.92, .80, .36), .06, coat=1), 40, loc=(.44, -.62, TZ), cap=False); [dup("lemH", lambda: join(half_(1.18, True)), p, r_) for p, r_ in (((-.42, -.36, TZ + .001), (0, 0, 0)), ((-.36, -.72, TZ + .034), (2.5, .3, 1)), ((-.47, -.55, TZ + .001), (0, 0, 2)))]; heap(-.62, -.42, TZ, 34, .22, 3, .3); toaster(.72, -.36, TZ, .35); puddle(-.30, -.48, TZ + .0005, .03, 3); puddle(.33, -.76, TZ + .0005, .02, 5)
    def tip(t):
        s_ = lerp(0, tot, clamp((t - T0) / (T1 - T0)))
        for (a_, p), (b_, q_) in zip(path, path[1:]):
            if a_ <= s_ <= b_: w = (s_ - a_) / max(1e-6, b_ - a_); return p.lerp(q_, w) + Vector((0, 0, .016 * math.sin(w * pi) if b_ - a_ > .045 else 0))
        return path[-1][1].copy() if s_ > 0 else path[0][1].copy()
    axb = Vector((-.22, .50, .84)).normalized()
    def f(t):
        wind(t); p = tip(t) + Vector((0, 0, .11 * (1 - ss(T0 - .45, T0, t)) + .12 * ss(T1, T1 + .35, t))) + Vector((.10, .05, 0)) * ss(T1 + .05, T1 + .6, t); br.rotation_mode = "QUATERNION"; br.location = p; br.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(axb); H_ = p + axb * .086
        hold(a, dict(R=(H_, -axb, (.55, -.62, .5), "pinch")), loc=(.12, .15, 0), rz=.0, hz=-.05, lean=(.52, 0, -.05), head=(.05, 0, -.10), look=(-.1, -.25), lid=.2 + blink(t, 1.1, 2.9), brow=.3, mouth="smirk", L=(.34, -.42, .10), gl="flat", aL=((-.2, -1, 0), (0, 0, -1)), obst=((-1.3, 1.3, -.98, -.14, TZ + .009),), pR=(-1, .1, .2), br=t * 2); snap(br, a, "R", "pinch", H_)
        q = ss(.55, 1.75, t); q2 = ss(1.7, 4.2, t); cam.at(lerp3(lerp3(lerp3((-.86, -1.05, 1.62), (-.90, -.78, 1.60), ss(-.2, .9, t)), (-.10, -1.36, 1.38), q), (.0, -1.17, 1.21), q2), lerp3(lerp3((-1.02, 2.0, 1.62), (-.02, -.50, .85), q), (.0, -.60, .810), q2), lerp3((-1.1, 2.0, 1.6), (0, -.58, .80), ss(.55, 1.5, t)), t=t, lens=lerp(33, 40, q2))
    return f
def anim_curves(idb):
    a = idb.animation_data.action
    try: return list(a.fcurves)
    except AttributeError: return [fc for l in a.layers for s_ in l.strips for cb in s_.channelbags for fc in cb.fcurves]
# ---------------------------------------------------------------- 3b  the idea
def s_lamp(): return s_bulb(2.34)
def s_bulb(o0=0.):
    kitchen(); grips(lem=.049, lem2=.043); a, b = lead(), partner(); cam = Cam(35, 4.0); AX, AY = -.30, .24; pe, em = pendant(AX + .02, AY - .02, 2.52); T0 = 2.45; o = o0; key_(em, (-1, 0.), (T0 - .02 - o, 0.), (T0 + .03 - o, 38.), (T0 + .08 - o, 14.), (T0 + .13 - o, 30.), (4, 30.)); lb = light("POINT", (AX + .02, AY - .02, 2.46), 0, (1, .72, .36), .05); keyl(lb, (-1, 0.), (T0 - .02 - o, 0.), (T0 + .03 - o, 60.), (T0 + .08 - o, 20.), (T0 + .13 - o, 48.), (4, 48.)); heap(-.70, -.55, TZ, 60, .30, 3, .3); toaster(.40, -.52, TZ, -.62, 1.25); le = halflemon(); pp = anim(empty()); box(MATS.get("paperI") or C_("paperw", (.86, .82, .72), rough=.85, bump=(90, .15)), .23, .30, .0025, pp, (.075, 0, -.135), (0, 0, 0), 0); bowl(-.10, -.74, TZ, .08, (.62, .64, .60)); puddle(.02, -.80, TZ + .0005, .03, 3); OB = ((-1.3, 1.3, -.98, -.14, TZ + .009),)
    for fcs in (anim_curves(MATS["bulb_on"].node_tree), anim_curves(lb.data)): [[setattr(k_, "interpolation", "LINEAR") for k_ in fc.keyframe_points] for fc in fcs]
    def f(t):
        t += o0; wind(t); l1, l2, ob = ss(.70, .95, t), ss(1.42, 2.05, t), ss(T0 - .02, T0 + .16, t); hop = math.exp(-max(0, t - T0) * 6) * (t > T0) * math.sin(clamp((t - T0) / .3) * pi)
        look = lerp3(lerp3((.46, -.42), (-.42, -.34), l1), (.50, -.44), ss(1.36, 1.62, t)); look = lerp3(look, (0, .02), ss(T0 + .05, T0 + .2, t)); hd = lerp3(lerp3((.20, .04, .30), (.17, -.04, -.26), ss(.78, 1.12, t)), (.20, .10, .38), l2); hd = lerp3(hd, (-.06, 0, .05), ob); hd = (hd[0], hd[1] + .05 * math.sin(t * 5) * ob, hd[2])
        ka = dict(loc=(AX, AY, 0), hz=-.012 + .03 * hop, lean=(.05 - .05 * ob, 0, 0), head=hd, look=look, lid=.16 * (1 - ob) + blink(t, .55, 1.38, 2.36), brow=lerp(.15, 1., ob), brow2=lerp(-.35, 1., ob), mouth="flat" if t < 1.2 else "smirk" if t < T0 + .12 else "beam", br=t * 2, pR=(-1, .3, -.4), pL=(1, .3, -.4))
        PL = Vector((AX + .17, AY - .42, 1.20 - .05 * l1)); PR = Vector((AX - .17, AY - .42, 1.22 + .16 * l1 - .05 * l2 + .10 * ob)); hold(a, dict(L=(PL, (-.10, -.62, .78), (-.55, .55, .50), "card"), R=(PR, (.35, -.90, .25), (.25, -.05, 1), "lem")), **ka); carry(le, a, "R", (a.G["lem"][0], 0, a.G["lem"][1]), (0, 1, 0), (0, 0, 0), (1, 0, 0)); carry(pp, a, "L", (a.G["card"][0], 0, -.092), (0, -1, 0), (0, 0, 0), (0, 0, 1)) ; pp.rotation_quaternion = pp.rotation_quaternion @ Quaternion((0, 0, 1), 0)
        us = ss(2.66, 2.78, t); b.pose(loc=(.64, .70, 0), rz=-.30, hz=-.012, lean=(.0, 0, 0), head=lerp3((.02, 0, -.28), (.05, .08, .38), ss(2.72, 2.98, t)), look=lerp3((-.38, -.04), (-.06, .02), us), lid=.40 + .6 * blink(t, .9, 2.0, 2.68) - .22 * us, brow=.5 + .3 * us, brang=-.40, mouth="wavy", L=(.50, -.10, -.06), br=t * 2.3); pe.rotation_euler = (.012 * math.sin(t * 2.1), .018 * math.sin(t * 1.7), 0); lb.location = pe.matrix_basis @ Vector((0, 0, -.54)) if 0 else lb.location
        q = ss(-.2, 3.2, t); cam.at(lerp3((-.34, -2.42, 1.62), (-.16, -2.05, 1.70), q), lerp3((-.05, 0, 1.50), (.02, 0, 1.72), q), (AX, AY - .22, 1.8), t=t)
    return f
def s_toast():
    """His own reflection, eye to eye with the toaster."""
    kitchen(); grips(); a = lead(); cam = Cam(25, 3.6); heap(-.62, -.62, TZ, 30, .18, 3, .3); T_ = Vector((.10, -.56, TZ)); toaster(*T_, -.84, 1.75); puddle(-.05, -.66, TZ + .0005, .035, 2); dup("lemH", lambda: join(half_(1.18, True)), (.02, -.78, TZ + .001), (0, 0, 1))
    def f(t):
        wind(t + 1.4); k = ss(-.3, .55, t); w = ss(.50, .66, t); a.pose(loc=(-.06, .40 - .08 * k, -.80), rz=.10, lean=(.10, 0, 0), head=(.04, .10 * math.sin(t * 3.2), .20), look=(.16, -.03), lid=.12 + blink(t, .30), lidl=.12 + blink(t, .30, .68), brow=.35 + .5 * w, brow2=.9, mouth="flat" if t < .50 else "smile", br=t * 2, L=(.30, -.38, .30), R=(-.30, -.38, .30), gl="flat", gr="flat", aL=((0, -1, 0), (0, 0, -1)), aR=((0, -1, 0), (0, 0, -1)), obst=((-1.3, 1.3, -.98, -.14, TZ + .009),))
        cam.at((-1.06 + .10 * t, -.70, 1.08), (.0, -.32, 1.00), (.17, -.3, 1.0), t=t); cam.c.dof.focus_distance = lerp(1.05, 1.45, ss(.1, .45, t))
    return f
# ---------------------------------------------------------------- 4  the test
def s_rub():
    kitchen(); grips(lem=.047, lem2=.042); a, b = lead(), partner(); cam = Cam(42, 2.8); heap(.55, -.52, TZ, 50, .26, 8, .3); le = halflemon(); AX, AY = -.10, .20
    dr = Drops(8, lambda i, t: ((AX - .10 + .014 * math.sin(i * 3), AY - .20, 1.60 - 4.9 * (((t + i * .17) % .62) ** 2) * (((t + i * .17) % .62) < .4)), .9) if t > .5 and ((t + i * .17) % .62) < .40 else None)
    def f(t):
        wind(t); an = t * 2 * pi * 1.75; r_ = .030; press = ss(.0, .24, t); cx, cz = -.088 + r_ * .7 * math.cos(an), -.085 + r_ * 1.35 * math.sin(an)
        ka = dict(loc=(AX, AY, 0), hz=-.012, lean=(.04, .02 * math.sin(an), 0), head=(-.10, .10 + .035 * math.cos(an), .16 + .03 * math.sin(an)), look=kf(t, (0, (-.2, .05)), (.9, (-.2, .05)), (1.1, (.05, .02)), (2.1, (.05, .02))), lid=.55 + .45 * blink(t, .45, 1.35), lidl=.18 + .8 * blink(t, .45, 1.35), brow=-.35, brow2=.55, brang=.1, mouth="press" if (t * 1.75) % 1 < .6 else "flat", br=t * 3, L=(.33, -.12, .06), pR=(-1, .1, -.6)); a.pose(**ka); P, N = cheek(a, cx, cz, .003 + .10 * (1 - press)); up = Vector((0, 0, 1)); fd = (up - N * up.dot(N)).normalized(); fd = (fd * .80 + N.cross(up).normalized() * .6).normalized(); g = "lem2" if math.sin(an * 2) > .3 else "lem"; push = .020
        hold(a, dict(R=(P, fd, -N, g, gc(a, -1, g) + Vector((push, 0, 0)))), **ka); carry(le, a, "R", (a.G[g][0] + push, 0, a.G[g][1]), (0, 1, 0), (0, 0, 0), (-1, 0, 0)); dr(t)
        b.pose(loc=(.72, .78, 0), rz=-.42, hz=-.012, head=(.04, 0, -.18), look=(-.35, .0), lid=.38 + .6 * blink(t, .7, 1.5), brow=.5, brang=-.4, mouth="wavy" if t < 1.0 else "frown", br=t * 2.2, L=(.50, -.10, -.06))
        cam.at(lerp3((.16, -1.52, 1.76), (.10, -1.32, 1.76), t / 2.1), (AX + .055, 0, 1.755), (AX, AY - .20, 1.76), t=t)
    return f
def polaroid():
    """Folding-era instant camera.  Local axes: lens looks along -Y, up is Z; the round grip of radius .036 stands at x=0."""
    e = anim(empty()); bk, wh, gl = mat("pb", (.022, .022, .026), .45, bump=(120, .2)), mat("pw", (.80, .79, .74), .35, coat=.3), mat("cam_g", (.02, .03, .06), .04, coat=1); X = .128; L = [box(bk, .06, .024, .10, e, (.040, 0, -.004), None, .004), cyl(bk, .036, .115, e, (0, 0, -.0575), n=32), box(wh, .150, .095, .085, e, (X, .0, -.030), None, .012, 3), box(bk, .152, .125, .030, e, (X, -.012, -.078), None, .008), box(wh, .150, .060, .070, e, (X, .014, .045), None, .014, 3), box(bk, .135, .012, .060, e, (X, -.020, .046), None, .004), cyl(bk, .034, .030, e, (X - .012, -.046, -.022), (pi / 2, 0, 0), n=32), cyl(gl, .024, .006, e, (X - .012, -.074, -.022), (pi / 2, 0, 0), n=28), box(bk, .040, .010, .030, e, (X + .045, .046, .052), None, .004), box(gl, .026, .004, .018, e, (X + .045, .052, .052), None, .002), cyl(mat('pbtn', (.80, .06, .04), .3, coat=.5), .010, .010, e, (X - .05, .0, .080), n=16), box(bk, .120, .004, .003, e, (X, .049, -.012), None, 0), box(bk, .044, .003, .012, e, (X - .04, .0485, -.050), None, .001), box(bk, .100, .004, .006, e, (X, -.0755, -.080), None, 0)] + [box(mat("rb%d" % i, c, .5), .012, .004, .084, e, (X + .030 + i * .0121, q_ * .0485, -.030), None, 0) for q_ in (-1, 1) for i, c in enumerate(((.10, .35, .62), (.10, .50, .24), (.92, .66, .08), (.90, .32, .05), (.75, .06, .06)))]; join(L)
    fm = bpy.data.materials.new("flash_m"); fm.use_nodes = True; n = fm.node_tree.nodes["Principled BSDF"]; n.inputs["Base Color"].default_value = (.9, .9, .9, 1); n.inputs["Roughness"].default_value = .15; n.inputs["Emission Color"].default_value = (.86, .93, 1, 1); n.inputs["Emission Strength"].default_value = .15; MATS["flash_m"] = fm; box(fm, .085, .004, .032, e, (X + .012, -.0275, .048), None, .001); return e, n.inputs["Emission Strength"]
def aimcam(e, p, d):
    y = -Vector(d).normalized(); x = y.cross(Vector((0, 0, 1))).normalized(); z = x.cross(y); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion(); e.location = p; return x, y, z
def polaset(): kitchen(); grips(cam=.036); heap(-.62, -.55, TZ, 60, .30, 3, .3); return lead(), polaroid()
def s_pola():
    a, (pc, em) = polaset(); cam = Cam(33, 4.5); AX, AY = -.16, .26; toaster(.55, -.42, TZ, .5)
    def f(t):
        wind(t); u = 1 - (1 - clamp(t / .30)) ** 3; ov = .03 * math.exp(-max(0, t - .3) * 9) * math.sin(max(0, t - .3) * 30); P = Vector((lerp(AX + .33, AX + .455, u), lerp(-.02, -.07, u), lerp(1.36, 1.735, u) + ov)); d = Vector((.10, 1., .02)); x, y, z = aimcam(pc, P, d); tr = .006 * math.sin(t * 40)
        hold(a, dict(L=(P + Vector((tr, 0, 0)), (.12, -1, .10), (-.99, -.12, 0), "cam")), loc=(AX, AY, 0), hz=-.012, lean=(.0, -.05 * u, 0), twist=.10 * u, head=(-.05, .12 * u, -.24 * u), look=(-.2, 0), lid=lerp(.35, 1., ss(.0, .16, t)), brow=lerp(.4, -.9, u), brang=.25 * u, mouth="press", br=t * 3, R=(-.36, -.10, .02), gr="fist"); pc.location.x += tr
        cam.at((-.60 + .10 * t, -1.48, 1.80), (.085, .0, 1.735), (.0, -.05, 1.8), t=t)
    return f
def s_flash():
    a, (pc, em) = polaset(); b = partner(); cam = Cam(33, 5.); AX, AY = -.22, .26; T0 = .10; fl = light("SPOT", (0, 0, 0), 0, (.90, .95, 1.), .03, spread=1.5); fl.parent = pc; fl.location = (.140, -.05, .048); fl.rotation_euler = (pi / 2, 0, pi); fl.rotation_euler = Euler((-pi / 2, 0, 0)); fl.rotation_euler = Vector((0, -1, 0)).to_track_quat("-Z", "Z").to_euler(); keyl(fl, (0, 0.), (T0 - .042, 0.), (T0, 900.), (T0 + .083, 520.), (T0 + .30, 0.), (1., 0.)); key_(em, (0, .15), (T0 - .042, .15), (T0, 60.), (T0 + .083, 30.), (T0 + .30, .15), (1., .15)); toaster(.62, -.45, TZ, .5)
    def f(t):
        wind(t); P = Vector((AX + .455, -.07, 1.735)); d = Vector((.10, 1., .02)); aimcam(pc, P, d); s_ = math.exp(-max(0, t - T0) * 8) * (t > T0); w = ss(.45, .62, t)
        hold(a, dict(L=(P, (.12, -1, .10), (-.99, -.12, 0), "cam")), loc=(AX, AY, 0), hz=-.012, lean=(0, -.05, 0), twist=.10, head=(-.05 - .10 * s_, .12, -.24), look=(.30 * w, -.05), lid=lerp(1., .30, w), lidl=lerp(1., .05, w), brow=lerp(-.9, .5, w), brang=.25 * (1 - w), mouth="press" if t < .5 else "flat", br=t * 3, R=(-.36, -.10, .02), gr="fist")
        b.pose(loc=(.74, 1.02, 0), rz=-.2, hz=-.012, head=(.04 - .15 * s_, .05, -.16), look=(-.1, 0), lid=lerp(.4, 1., ss(T0 - .02, T0 + .06, t)) - .4 * ss(.55, .75, t), brow=.5, brang=-.4, mouth="wavy", br=t, L=(.50, -.10, -.06)); cam.at((.34, -1.62 - .05 * t, 1.80), (.10, 0, 1.80), (.0, -.05, 1.8), t=t, shake=.02 * s_)
    return f
# ---------------------------------------------------------------- 5  the photograph
def photocard():
    """Instant photo that develops: white card, picture fading in from grey-green."""
    e = anim(empty()); wh = mat("card_w", (.88, .87, .82), .42, coat=.2, bump=(150, .05)); W_, H_ = .114, .138; box(wh, W_, .0022, H_, e, None, None, .0006); m = bpy.data.materials.new("photo_m"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); fp = os.path.join(TEX, "photo.png"); t.image = bpy.data.images.load(fp) if os.path.exists(fp) else None; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = (.20, .25, .215, 1); nt.links.new(t.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], n.inputs["Base Color"]); n.inputs["Roughness"].default_value = .22; n.inputs["Coat Weight"].default_value = .6; MATS["photo_m"] = m; o = mesh("pic", [(-.0485, -.0040, -.038), (.0485, -.0040, -.038), (.0485, -.0040, .061), (-.0485, -.0040, .061)], [(0, 1, 2, 3)], m, False, e); uv = o.data.uv_layers.new(name="UVMap"); [setattr(uv.data[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; return e, x.inputs[0]
def s_photo():
    kitchen(); grips(); a, b = lead(), partner(); cam = Cam(36, 1.8); ph, dv = photocard(); key_(dv, (0, .05), (.78, 1.), (1.5, 1.)); AX, AY = .12, .24; heap(.60, -.50, TZ, 40, .24, 8, .3); roll = anim(ball(juice(), 1, None, (0, 0, -9), n=14, fn=lambda v: Vector((v.x * (1 - .25 * v.z), v.y, v.z))))
    def f(t):
        wind(t); rk = ss(.80, 1.06, t); P = Vector((-.030 - .050 * rk, -.385, 1.690 - .050 * rk)); n = Vector((0, -1, .10)).normalized(); fd = Vector((.45, .08, .88)).normalized(); w = ss(.95, 1.15, t)
        ka = dict(loc=(AX, AY, 0), hz=-.012, lean=(.10, 0, 0), head=(.06 - .10 * w, .03 * math.sin(t * 2), -.05), look=lerp3((-.18, -.12), (-.12, -.08), rk), lid=0. + blink(t, .55), brow=lerp(.6, 1.2, w), mouth="flat" if t < .95 else "o" if t < 1.22 else "beam", mo=.8, br=t * 3, L=(.33, -.12, .02), pR=(-1, .2, -.8))
        loc = P + Vector((-.030, .001, -.066)); hold(a, dict(R=(loc, fd, tuple(n), "card")), **ka); carry(ph, a, "R", (a.G["card"][0], 0, a.G["card"][1]), (0, 1, 0), (0, 0, 0), (0, 0, 1)); ph.rotation_quaternion = Matrix((Vector((1, 0, 0)), -n, Vector((1, 0, 0)).cross(-n))).transposed().to_quaternion(); ph.location = P; snap(ph, a, "R", "card", loc)
        z_ = lerp(.02, -.155, ss(.85, 1.48, t) ** 1.2); p_, N = cheek(a, -.100 + .004 * math.sin(z_ * 60), z_, .001); roll.location = p_; roll.rotation_euler = a.head.rotation_euler; roll.scale = (.0085, .0065, .0125)
        b.pose(loc=(.78, .95, 0), rz=-.3, hz=-.012, head=(.04, 0, -.22), look=(-.35, 0), lid=.4 + .6 * blink(t, .4), brow=.6, brang=-.4, mouth="wavy", br=t, L=(.50, -.10, -.06)); cam.at(lerp3((-.02, -.70, 1.735), (.0, -.87, 1.750), ss(.4, 1.4, t)), lerp3((-.02, 0, 1.715), (.030, 0, 1.755), rk), lerp(.315, .84, rk), t=t); cam.c.dof.aperture_fstop = lerp(1.8, 2.8, rk)
    return f
# ---------------------------------------------------------------- 6  the robbery
def s_walk():
    D = hall(counter=False); a, b = lead(), partner(); C = crowd("fedora wrap kid"); bag = sack(); cam = Cam(30, 5.0); sn = Snow((-3, 6.9, 0), (3, 12, 6), 700, .020, .45, seed=4, wind_=.35); s2 = Snow((-1.0, 4.6, 0), (1.0, 6.3, 3.4), 170, .009, .35, seed=9, wind_=.25); light("AREA", (0, 8.4, 2.6), 420, (.66, .82, 1.), 2.2, target=(0, 4, 1.)); bm = ghost(quad(beam((.62, .78, 1.), .0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0))); light("AREA", (.8, 1.6, 2.6), 60, (1, .80, .55), 1.4, target=(0, 4.5, 1.5))
    def f(t):
        wind(t * .5); sn(t); s2(t); th = lerp(1.0, 1.52, 1 - (1 - clamp(t / .75)) ** 2.4); [setattr(e, "rotation_euler", (0, 0, q * th * -1)) for e, q in D]; v = .98; d = v * t; wa, sa = walkp(a, d + .30, .27, .09, bob=.03); wb, sb = walkp(b, d + .02, .24, .08, bob=.03); hb = .012 * math.sin((d + .3) / .27 * pi)
        a.pose(loc=(-.36 + .08 * d, 5.95 - d, 0), rz=.03, **{**wa, "lean": (-.03, wa["lean"][1] * 1.3, 0)}, **swing(a, sa, .20), twist=.10 * sa, head=(-.02 + hb, .04 * sa, -.05 * sa), look=(0, .02), lid=.30, brow=-.05, brow2=.35, mouth="flat" if t < .8 else "smirk", br=t); b.pose(loc=(.20 + .20 * ss(.2, 1.3, d), 6.62 - d, 0), rz=-.03, **{**wb, "lean": (.02, wb["lean"][1] * 1.3, 0)}, L=(.50, -.05 - .16 * sb, -.06), R=(-.50, -.05 + .16 * sb, -.06), gr="open", gl="bar", twist=.08 * sb, head=(.02, .04 * sb, -.05 * sb), look=(-.05, .02), lid=.50, lidl=.70, brow=.2, brang=-.35, mouth="wavy", br=t); carry(bag, b, "L", (b.G["bar"][0], 0, b.G["bar"][1]), (0, 1, 0), (0, 0, 0), (0, 0, 1)); bag.rotation_quaternion = bag.rotation_quaternion @ Quaternion((1, 0, 0), .16 * math.sin((d + .1) / .24 * pi / 2))
        for i, (n, x, y) in enumerate((("fedora", -1.55, 3.55), ("wrap", 1.42, 3.95), ("kid", 1.02, 2.75))): stare(C[n], (x, y, 0), (.1, 5.6 - d, 0), t * .6, i, .85, mouth="o", brow=.8)
        q = t / 1.48; cam.at(lerp3((.05, 1.55, .34), (.0, 1.18, .42), q), lerp3((.06, 6, 1.52), (.08, 5, 1.50), q), (-.1, 5.6 - d, 1.4), t=t * .5)
    return f
def note_(): return None
def s_note():
    te = tellerset(); grips(); a, b = lead(), partner(); cam = Cam(33, 4.5); pw = C_("paperw", (.86, .82, .72), rough=.85, bump=(90, .15)); nt = anim(empty()); box(pw, .33, .25, .0015, nt, None, None, 0); ink = mat("mark", (.05, .06, .22), .6)
    [label(s_, None, .056, (dx, .066 - i * .064, .0012), (0, 0, r_), nt, ext=.0004, m=ink) for i, (s_, dx, r_) in enumerate((("THIS IS", -.01, .04), ("A ROBBERY", .0, -.03), ("PLEASE", .02, .05)))]; OB = ((-4, 4, -.33, .33, CT + .004),)
    def f(t):
        wind(t + 1); up = ss(.46, .60, t); hu = ss(.52, .80, t); wd = ss(.05, .42, t); nt.location = (.02, -.06, CT + .0012); nt.rotation_euler = (0, 0, .06)
        te.pose(loc=(.03, .74, 0), hz=-.012, lean=(.12 - .06 * hu, 0, 0), head=(lerp(.46, .10, hu), lerp(.42, .02, hu), .0), look=lerp3((0, -.34), (-.10, .20), up), lid=.0 + blink(t, .47), brow=lerp(.3, .2, up), brow2=lerp(.3, .95, ss(.66, .82, t)), mouth="flat", br=t * 2, L=(.20, -.34, .22), R=(-.20, -.34, .22), gl="flat", gr="flat", aL=((-.1, -1, 0), (0, 0, -1)), aR=((.1, -1, 0), (0, 0, -1)), obst=OB)
        a.pose(loc=(-.42, -.80, 0), rz=pi + .28, hz=-.012, lean=(.12, 0, 0), head=(.05, 0, .05), R=lerp3((-.10, -.52, .36), (-.24, -.42, .36), wd), gr="flat", aR=((.35, 1, 0), (0, 0, -1)), L=(.34, -.10, .02), obst=OB, br=t * 2); b.pose(loc=(.62, -.92, 0), rz=pi - .30, hz=-.012, head=(.03, 0, -.05), br=t, L=(.50, -.10, -.06), R=(-.50, -.10, -.06))
        cam.at((.0, -1.62 + .10 * t, 2.30), (.02, .40, 1.27), (.0, .45, 1.35), t=t)
    return f
def tapeset(): D = hall(); a, b = lead(), partner(); C = crowd("fedora puffer kid wrap grunge blackgold"); return a, b, C, Snow((-6, 7.0, 0), (6, 13, 6), 300, .022, .9, seed=1)
def cctvpose(a, b, C, sn, t, near=0.):
    wind(t); sn(t); L = ss(.0, .45, t); hr = ss(.30, .55, t) * (1 - ss(1.05, 1.28, t)); st = math.sin((t - .55) * 2 * pi * 1.9) * hr; sm = ss(1.10, 1.30, t); ka = dict(loc=(.02, -1.30, 0), hz=-.012, lean=(lerp(.02, .16, L), 0, 0), head=(lerp(-.45, -.78, L), .10 * math.sin(t * 2.2) + .16 * hr, .05 * math.sin(t * 1.4)), look=(0, .22), lid=.12 + blink(t, .28, 1.0, 2.3, 3.4), brow=lerp(.3, .95, sm), brow2=lerp(.6, .95, sm), mouth="flat" if t < .5 else "smirk" if t < 1.12 else "beam", br=t * 2, L=(.34, -.20, .10), pR=(-1, .2, .2)); a.pose(**ka)
    if hr > .02: p = a.on(-.10, .20, .030, True) if 0 else Vector((-.168, -.03 + .05 * st, .225 + .010 * st)); P = headm(a) @ p; r0 = Vector((-.36, -1.62, 1.25)); P = r0.lerp(P, ss(0, 1, hr)); hold(a, dict(R=(P, (.62, .42 + .2 * st, .55), (.80, .10, -.60), "flat", Vector((.018, 0, -.09)))), **ka)
    else: a.pose(**ka, R=(-.34, -.20, .10))
    b.pose(loc=(.98, -.72, 0), rz=-.35, hz=-.012, head=(-.15, 0, -.12), look=lerp3((-.35, .1), (0, .2), ss(.9, 1.1, t)), lid=.42 + .5 * blink(t, .7, 1.9), lidl=.66, brow=.4, brang=-.4, mouth="wavy", br=t, L=(.50, -.10, -.06))
    for i, (n, c) in enumerate(C.items()): x, y, tu = CROWD[n]; stare(c, (x, y - .3, 0), (.2, -1.2, 0), t, i, tu, mouth=("frown", "o", "o", "smirk", "flat", "o")[i], brow=.7)
def s_cctv():
    S_ = tapeset(); cam = Cam(27, 9)
    def f(t): cctvpose(*S_, t); cam.at((.0, -2.62, 2.52), (.10, -.55, 1.55), (0, -1.4, 1.9)); cam.o.location = Vector((0, -2.62, 2.52))
    return f
def s_tape():
    """The tape as it runs on television: tight on the grin."""
    S_ = tapeset(); cam = Cam(43, 9)
    def f(t): cctvpose(*S_, .80 + t * .9); cam.at((.0, -2.52, 2.38), (.055, -1.42, 1.80), (0, -1.5, 1.85)); cam.o.location = Vector((0, -2.52, 2.38))
    return f
# ---------------------------------------------------------------- 7  six days
def sub():
    """Long sandwich, round enough to close a fist on.  Runs along X; the bitten end is at x=0."""
    e = anim(empty()); br = mat("bread", (.66, .38, .14), .7, vary=.6, vscale=16, bump=(50, .5), col2=(.42, .19, .055)); cr = mat("crumb", (.86, .74, .52), .9, bump=(60, 1.)); R = .042; join([lathe(smoothprof([(.033, .012), (.040, .016), (R, .05), (R, .20), (.037, .235), (.018, .25), (.0005, .252)], 4), br, 32, parent=e, rot=(0, pi / 2, 0), cap=False), ball(cr, 1, e, (.016, 0, 0), None, (.010, .036, .036), n=18, fn=lambda p: p * (1 + .15 * noise.noise(p * 4)))] + [patch(mat("lett", (.20, .48, .08), .5, vary=.4, vscale=30), lambda u, v: Vector((lerp(.012, .235, u), -.038 - .012 * v, .004 + .007 * math.sin(u * 60) * v)), 80, 4, e, .002), box(mat("ham", (.78, .32, .30), .4), .215, .010, .007, e, (.125, -.042, -.004), None, .002), box(mat("chez", (.92, .60, .08), .4), .20, .010, .004, e, (.12, -.042, -.010), None, .001)]); return e
def s_sand():
    busstop(); grips(sub=.042); b = partner(); grips(); d = detA(); cam = Cam(40, 3.6); sw = sub(); T1, T2 = .78, 1.34; to = light("SPOT", (-1.5, -2.6, 1.75), 0, (1, .95, .82), .03, target=(-.10, .3, 1.42), spread=.38); keyl(to, (0, 0.), (T1 - .04, 0.), (T1 + .04, 420.), (T1 + .10, 260.), (T1 + .16, 400.), (2.3, 400.)); R_, B_ = light("AREA", (2.2, -1.4, 1.8), 0, (1., .03, .02), .8, target=(0, .3, 1.2)), light("AREA", (-2.3, -.9, 1.9), 0, (.03, .10, 1.), .8, target=(0, .3, 1.2)); F_ = lambda t, ph: 85 * max(0, math.sin(t * 2 * pi * 1.9 + ph)) ** 2 * ss(1.0, 1.25, t); [keyl(l, *[(i / 24, F_(i / 24, ph)) for i in range(56)]) for l, ph in ((R_, 0), (B_, pi))]; cr = Drops(6, lambda i, t: None, .006)
    pg = mat("cr_", (.80, .62, .36), .9); CR_ = [anim(ball(pg, .006, None, (0, 0, -9), n=7)) for _ in range(7)]; steam = Puffs(6, 2, (.80, .86, .95), .10)
    def f(t):
        wind(t); fz = ss(T1 - .02, T1 + .08, t); hit = math.exp(-max(0, t - T2) * 7) * (t > T2); ch = math.sin(t * 2 * pi * 2.6) * (1 - fz); X = -.16
        hd = lerp3((.10 + .035 * ch, 0, .06), (-.02, 0, -.22), ss(T1 + .06, T1 + .24, t)); hd = lerp3(hd, (.02, .05, .30), ss(T2 + .14, T2 + .42, t)); lk = lerp3((0, -.20), (-.42, .02), fz); lk = lerp3(lk, (.50, .10), ss(T2 + .06, T2 + .20, t)); sq = .035 * hit
        kb = dict(loc=(X, .52, 0), hz=.52 + .185 - .76, hy=0, lean=(.05, .05 * hit, 0), nod=(0, 0, -.03 * hit), squash=1 - sq, head=hd, look=lk, lid=lerp(.42, .0, fz) + .95 * blink(t, .35, T1 + .30) + .30 * ss(T1 + .30, T1 + .5, t), brow=lerp(.1, 1., fz), brang=lerp(-.2, -.42, fz), mouth="open", mo=lerp(.62 + .28 * ch, .85, fz), fL=(.17, -.46, 0, 0), fR=(-.17, -.46, 0, 0), kn=((.3, -1, .4), (-.3, -1, .4)), br=t * 3, L=(.30, -.36, .06), gl="hold", aL=((-.3, -.9, -.3), (-.4, .1, -.9)), pR=(-1, .1, -.7)); b.pose(**kb); M = headm(b); mo_ = M @ (b.on(0, b.MZ - .008) + Vector((0, -.004, 0))); ax = Vector((-.74, -.60, -.30)).normalized(); P = mo_ + ax * .178; pd = Vector((.30, -.40, .86)); pd = (pd - ax * pd.dot(ax)).normalized(); fd = ax.cross(pd)
        hold(b, dict(R=(P, fd, pd, "sub")), **kb); sw.rotation_mode = "QUATERNION"; y_ = Vector((0, 1, -.25)); y_ = (y_ - ax * y_.dot(ax)).normalized(); z = ax.cross(y_); sw.rotation_quaternion = Matrix((ax, z.cross(ax), z)).transposed().to_quaternion(); sw.location = mo_ - ax * .012
        sh = b._tm() @ (Vector((b.shx + .02, -.02, b.shz + b.ar[0] + .008))); u = ss(T2 - .30, T2, t); P2 = Vector((.75, -.15, 1.95)).lerp(sh, u ** 1.6); in_ = ss(T2 - .55, T2 - .05, t); hold(d, dict(R=(P2, (-.93, -.25, -.28), (-.10, .0, -1), "hold", Vector((.022, 0, -.075)))), loc=(lerp(1.75, 1.18, in_), .40, 0), rz=-.70, hz=-.012, lean=(.08 * in_, 0, 0), head=(.10, 0, -.10), look=(-.2, -.2), lid=.1 + blink(t, 1.7), brow=-.4, brang=.1, mouth="flat", br=t * 2, L=(.56, -.30, .10), pR=(-1, .2, .3)); VIS[d.root] = t > T2 - .6
        for i, o in enumerate(CR_): s_ = t - T1 - .02 * i; o.location = mo_ + Vector((.02 * math.sin(i * 3) + .10 * math.sin(i) * s_, -.05 - .12 * s_, -.02 - 4.9 * s_ * s_)) if 0 < s_ < .45 else Vector((0, 0, -9))
        steam(t, .10, tuple(mo_ + Vector((.05, -.10, .02))), .10, .8, .15) if t < 1.2 else steam(t, 1.45, tuple(mo_ + Vector((.05, -.10, .02))), .14, .8, .2); q = ss(0, 2.24, t); cam.at(lerp3((-.05, -2.25, 1.46), (.08, -1.98, 1.50), q), lerp3((-.04, .4, 1.36), (.08, .4, 1.42), q), (X, .22, 1.5), t=t, shake=.008 * hit)
    return f
# ---------------------------------------------------------------- 8, 9  three months of freedom
def sitA(hz=0.): return dict(hz=SEAT + .165 - .92 + hz, fL=(.13, -.60, .024, 0, .1), fR=(-.13, -.56, .024, 0, -.1), kn=((.25, -1, .7), (-.25, -1, .7)))
def cream(a, le, t, ka, sp=1.4, side=-1):
    an = t * 2 * pi * sp; cx, cz = side * .122 + .012 * math.cos(an), -.105 + .036 * math.sin(an); a.pose(**ka); P, N = cheek(a, cx, cz, .003); up = Vector((0, 0, 1)); fd = (up - N * up.dot(N)).normalized(); fd = (fd * .80 + N.cross(up).normalized() * .6 * -side).normalized(); hold(a, dict(R=(P, fd, -N, "lem", gc(a, -1, "lem") + Vector((.020, 0, 0)))), **ka); carry(le, a, "R", (a.G["lem"][0] + .020, 0, a.G["lem"][1]), (0, 1, 0), (0, 0, 0), (-1, 0, 0))
def s_sofa():
    lounge(os.path.join(TEX, "news"), False if 0 else True); grips(lem=.047); a = lead(); le = halflemon(); cam = Cam(33, 6.5); H1 = heap(-.76, -.84, .022, 80, .36, 4, .25); H2 = heap(.62, -.86, .022, 56, .30, 9, .3); H3 = heap(.62, -.03, SEAT, 14, .16, 7, .3); A = [(o, i / len(H)) for H in (H1, H2, H3) for i, o in enumerate(H)]; [anim(o) for o, _ in A]; Z = [tuple(o.location) for o, _ in A]; SC = [o.scale[0] for o, _ in A]
    pg, red = C_("paperw", (.86, .82, .72), rough=.85, bump=(90, .15)), C_("calr", (.62, .10, .07)); PG = []
    for i, mth in enumerate(("JANUARY", "JANUARY", "FEBRUARY", "FEBRUARY", "MARCH", "MARCH", "APRIL", "APRIL")):
        e = anim(empty()); patch(pg, lambda u, v: Vector(((u - .5) * .30, .022 * math.sin(u * 5 + i) + .02 * math.sin(v * 4), (v - .5) * .34)), 12, 12, e, .0015); r_ = lambda x, z: Vector((x, .022 * math.sin((x / .30 + .5) * 5 + i) + .02 * math.sin((z / .34 + .5) * 4) - .004, z)); patch(red, lambda u, v: r_((u - .5) * .298, .095 + v * .073), 12, 5, e, .0012)
        for s_, z_, sz, m in ((mth, .131, .040, C_("banw", (.93, .88, .76))), (str((8, 19, 6, 22, 4, 17, 2, 14)[i]), -.035, .155, mat("calk", (.05, .045, .05), .7))):
            o = tomesh(text(s_, m, sz, font="caption.ttf", ext=0)); 
            for v in o.data.vertices: v.co = r_(v.co.x, z_ + v.co.y) + Vector((0, -.0022, 0))
            o.rotation_euler = (0, 0, 0); o.parent = e
        e.scale = (.62,) * 3; PG.append(e)
    def f(t):
        wind(t * 2); T = 2.23; g = clamp((t - .05) / (T - .35))
        for (o, k), z, sc in zip(A, Z, SC): s_ = clamp((g - k * .93) / .06); b_ = s_ * (1 + .5 * math.sin(s_ * pi)); o.scale = (sc * b_,) * 3; o.location = (z[0], z[1], z[2] + .10 * (1 - s_))
        kn = .5 + .5 * math.sin(t * 6); ka = dict(loc=(-.10, .02, 0), **sitA(), lean=(-.20, .03, 0), head=(-.02 + .02 * math.sin(t * 9), .10, .08), look=(0, .05), lid=.80 + .2 * blink(t, .7, 1.6), brow=.3, mouth="smile", br=t * 3, L=(.36, .10, .44), gl="open", pL=(1, .2, .2), pR=(-1, .1, -.6)); ka["fL"] = (.13, -.60, .026, -.25 * kn, .1); cream(a, le, t, ka, 2.0)
        for i, e in enumerate(PG):
            u = (t - .02 - i * .245) / .80
            if not 0 < u < 1: e.location = (0, 0, -9); continue
            s_ = i % 3; e.location = (lerp(.62, -.74, u), -1.95 + .16 * s_, 1.610 + .012 * (s_ - 1) + .018 * math.sin(u * pi) + .006 * math.sin(u * 9 + i)); e.rotation_euler = (.25 * math.sin(u * 5 + i), .55 * (u - .4) + .1 * math.sin(i), -.75 + 1.5 * u + .2 * math.sin(i * 2)) 
        cam.at((0, -2.95, 1.34), (.0, .1, 1.02), (0, -.1, 1.2)); cam.o.location = Vector((0, -2.95, 1.34)); cam.o.rotation_quaternion = (Vector((0, .1, 1.02)) - Vector((0, -2.95, 1.34))).to_track_quat("-Z", "Y")
    return f
def s_tv():
    lounge(os.path.join(TEX, "tape"), True, 2.3); grips(lem=.047); a = lead(); le = halflemon(); cam = Cam(32, 7.0); heap(-.66, -.84, .022, 80, .36, 4, .25); heap(.80, -.86, .022, 56, .30, 9, .3); heap(.62, -.03, SEAT, 14, .16, 7, .3); N_ = 100; RL, BL = [light("AREA", p, 0, c, 1.0, target=q, sizey=1.1) for p, c, q in (((1.05, 2.75, 1.65), (1., .02, .015), (-.1, .0, 1.3)), ((1.25, 2.75, 1.65), (.02, .07, 1.), (-.1, .0, 1.3)))]; RF, BF = [light("AREA", p, 0, c, 1.3, target=(-.1, .0, 1.2)) for p, c in (((2.0, -1.5, 1.9), (1., .02, .015)), ((-2.0, -1.4, 1.9), (.02, .07, 1.)))]; T0 = 1.95; am = lambda t: ss(T0, T0 + 1.3, t); fl = lambda t, ph: (.5 + .5 * math.sin(t * 2 * pi * 1.25 + ph)) ** 1.6
    for l, e_, ph in ((RL, 210, 0), (BL, 300, pi), (RF, 46, 0), (BF, 70, pi)): keyl(l, *[(i / 24, e_ * am(i / 24) * fl(i / 24, ph)) for i in range(N_)])
    def f(t):
        wind(t); kn = .5 + .5 * math.sin(t * 5); al = ss(3.52, 3.64, t); ka = dict(loc=(.20, .02, 0), **sitA(), lean=(-.16, 0, 0), rz=.10, head=lerp3((-.03 + .02 * math.sin(t * 3), .08 * math.sin(t * 1.6), .34), (-.05, .04, .20), ss(3.60, 3.85, t)), look=lerp3((.30, .04), (.55, .04), al), lid=.30 * (1 - al) + blink(t, .9, 2.4, 3.50), brow=lerp(.05, .5, al), brow2=lerp(.3, .6, al), mouth="smile" if t < 3.64 else "smirk", br=t * 2.5, L=(.40, -.16, .24), gl="hold", aL=((-.2, -1, 0), (-.2, 0, -1)), pR=(-1, .1, -.6)); ka["fL"] = (.13, -.60, .026, -.22 * kn, .1); a.pose(**ka); PR = Vector((.02, -.30, SEAT + .36 + .012 * math.sin(t * 2.5))); hold(a, dict(R=(PR, (.45, -.88, .12), (.25, .10, 1), "lem")), **ka); carry(le, a, "R", (a.G["lem"][0], 0, a.G["lem"][1]), (0, 1, 0), (0, 0, 0), (1, 0, 0))
        q = ss(-.3, 4.1, t); cam.at(lerp3((.02, -2.55, 1.36), (.05, -2.02, 1.42), q), lerp3((-.03, .3, 1.20), (-.02, .3, 1.29), q), (.15, .1, 1.3) if t < 0 else 3.0, t=t); cam.c.dof.focus_distance = lerp(2.55, 2.05, q)
    return f
# ---------------------------------------------------------------- 10, 11  the footage
def mug():
    e = anim(empty()); m = mat("tinycup", (.80, .78, .70), .2, coat=.8); join([lathe(smoothprof([(.0005, -.020), (.014, -.020), (.018, -.012), (.0185, .020), (.0175, .021), (.0165, .010), (.0005, .008)], 4), m, 32, parent=e, cap=False), lathe([(.0005, .012), (.0168, .0125)], mat("coffee", (.07, .03, .012), .1, coat=1), 24, parent=e, cap=False), tube(m, [(.018 + .012 * math.sin(a), 0, .012 * math.cos(a)) for a in np.linspace(0, pi, 12)], .0032, e, n=6)]); return e
def interset():
    interro(os.path.join(TEX, "tape")); grips(); a = lead(); Toon.barr = .0185; A_ = detA(); Toon.barr = .018; B_ = detB(); tl = light("AREA", (-.66, -.20, 1.32), 0, (.70, .84, 1.), .40, target=(0, .20, 1.62)); r = random.Random(3); tl.visible_glossy = False; keyl(tl, *[(i / 24, 9 + 1.6 * math.sin(i * .42) + .9 * math.sin(i * 1.1 + 1)) for i in range(80)]); nb = anim(empty()); pw = C_("paperw", (.86, .82, .72), rough=.85, bump=(90, .15)); join([box(cloth("nbk", (.30, .05, .04), "leather"), .31, .022, .42, nb, None, None, .006), box(pw, .295, .016, .405, nb, (0, -.014, 0), None, .002)] + [box(C_("inkl", (.10, .12, .30)), .22 - .05 * (i % 3), .002, .005, nb, (0, -.0232, .15 - i * .034), None, 0) for i in range(9)] + [tube(metal((.7, .7, .7), .25), [(-.13 + i * .026 + .004 * math.cos(q), -.004 + .020 * math.sin(q), .212 + .008 * math.cos(q)) for q in np.linspace(0, 6.28, 11)[:-1]], .0022, nb, closed=True, n=5) for i in range(11)]); return a, A_, B_, mug(), nb
def dets(A_, B_, mg, nb, t):
    A_.barr = .0185; hold(A_, dict(R=(Vector((.33, .66, 1.47 + .02 * ss(1.2, 1.6, t))), (-.35, -.85, .25), (-.80, .35, .30), "pinch")), loc=(.68, 1.25, 0), rz=-.34, hz=-.012, lean=(.03, 0, 0), head=(.12, 0, -.22 + .03 * math.sin(t)), look=(-.18, -.12), lid=blink(t, .6, 2.2), brow=-.35, brow2=.5, mouth="flat", br=t * 2, L=(.62, -.10, .06)); X = wm(A_.arms["R"][2]); mg.rotation_euler = (0, 0, .35); mg.location = X @ (gc(A_, -1, "pinch") * 1.15 * A_.hs) - Euler((0, 0, .35)).to_matrix() @ Vector((.064, 0, .0)); mg.scale = (1.7,) * 3
    P = Vector((.62, .23, .75)); n = Vector((.32, .48, .72)).normalized(); x = Vector((.85, -.52, 0)); x = (x - n * x.dot(n)).normalized(); up = n.cross(x); nb.rotation_mode = "QUATERNION"; nb.rotation_quaternion = Matrix((x, -n, up)).transposed().to_quaternion() if x.cross(-n).dot(up) > 0 else Matrix((-x, -n, up)).transposed().to_quaternion(); nb.location = P
    low = P - up * .07 - n * .013; hold(B_, dict(L=(low + x * .07, tuple(x * -.9 + up * .35), tuple(n), "flat", Vector((-.046, 0, -.075)))), loc=(.82, .55, 0), rz=-.55, hz=-.012, head=(-.06 + .10 * ss(2.0, 2.3, t), -.06, -.24), look=(-.24, .10), lid=blink(t, 1.0, 2.6), brow=.1, brow2=.8, mouth="flat", br=t * 2.2, R=(-.20, -.26, .26 + .008 * math.sin(t * 22)), gr="pinch", pL=(1, .2, -.6)); snap(nb, B_, "L", "flat", low + x * .07, Vector((-.046, 0, -.075)))
def s_show():
    a, A_, B_, mg, nb = interset(); cam = Cam(33, 4.2); OB = ((-.64, .64, -.92, -.08, .806),); T1 = 1.42
    def f(t):
        wind(t); dets(A_, B_, mg, nb, t); c0 = ss(T1 - .30, T1 - .1, t); c1 = ss(T1, T1 + .22, t); c2 = ss(T1 + .55, T1 + 1.1, t); lk = lerp3((.0, .02), (-.46, -.05), ss(.30, .42, t)); hd = lerp3((0, .03, .10), (.05, 0, -.42), ss(.36, .70, t)); hd = lerp3(hd, (.02, -.10, -.46), c2); m = "beam" if t < .75 else "smile" if t < T1 else "flat" if t < T1 + .20 else "press" if t < T1 + .75 else "o"
        a.pose(loc=(0, .24, 0), hz=.50 + .165 - .92, fL=(.13, -.42, 0), fR=(-.13, -.42, 0), kn=((.2, -1, .6), (-.2, -1, .6)), lean=(.06 + .05 * c1 - .02 * c2, 0, 0), nod=(0, -.03 * c2, -.012 * c2), head=hd, look=lk, lid=lerp(.12, .0, c1) + blink(t, .32, T1 - .06, 2.35), brow=lerp(.35, .1, c1) + .7 * c2, brang=lerp(0, -.42, c1), mouth=m, mo=lerp(1, .55, ss(T1, T1 + .16, t)) if m == "grin" else .7 if m == "o" else 1, br=t * 2.5, L=(.24, -.50, .17), R=(-.24, -.50, .17), gl="flat", gr="flat", aL=((-.45, -1, 0), (0, 0, -1)), aR=((.45, -1, 0), (0, 0, -1)), obst=OB)
        q = ss(-.1, 2.7, t); cam.at(lerp3((.12, -2.50, 1.64), (.02, -1.28, 1.66), q), lerp3((-.10, .3, 1.36), (-.02, .3, 1.58), q), (0, .05, 1.58), t=t, lens=lerp(28.5, 38, q))
    return f
def s_juice():
    a, A_, B_, mg, nb = interset(); cam = Cam(50, 2.2); wd = anim(ball(juice(), 1, None, (0, 0, -9), n=16)); ft = Vector((-(.028), -.033, -.150))
    dr = Drops(1, lambda i, t: ((wd.location.x, wd.location.y, wd.location.z - 4.9 * (t - 1.52) ** 2), .95) if 1.52 < t < 1.90 else None)
    def f(t):
        wind(t); dets(A_, B_, mg, nb, t + 3); c = ss(.02, .34, t); u = ss(.62, .98, t); k3 = ss(1.22, 1.32, t); ka = dict(loc=(0, .24, 0), hz=.50 + .165 - .92, fL=(.13, -.42, 0), fR=(-.13, -.42, 0), kn=((.2, -1, .6), (-.2, -1, .6)), lean=(.08, 0, 0), head=lerp3(lerp3((.05, -.03, -.10), (.12, .04, -.16), u), (.02, .06, .02), ss(1.26, 1.55, t)), look=lerp3(lerp3((-.10, -.08), (-.26, -.34), ss(.56, .70, t)), (0, .0), k3), lid=blink(t, .50, 1.21) * .95, brow=lerp(.5, 1.05, k3), brang=-.42, mouth="press" if t < 1.0 else "flat" if t < 1.45 else "frown", br=t * 2, L=(.24, -.50, .17), gl="flat", aL=((-.45, -1, 0), (0, 0, -1)), pR=(-1, .1, -.8)); a.pose(**ka, obst=((-.64, .64, -.92, -.08, .806),)); ka["L"] = tuple(a._tm().inverted() @ wm(a.arms["L"][2]).translation) if 0 else (.24, -.50, .185); P, N = cheek(a, -.098, -.125, .012); Q = Vector((-.098, -.42, 1.575)); P0 = P + Vector((-.12, -.14, -.22)); p = P0.lerp(P, c).lerp(Q, u) - Vector((0, 0, .03 * math.sin(u * pi))); fd = Vector((.40, .42, .82)).normalized().lerp(Vector((.22, .10, .97)).normalized(), u); pd = Vector((.72, .55, -.42)).lerp(Vector((.35, .92, -.10)), u)
        hold(a, dict(R=(p, fd, pd, "point", Vector((.0035, -.033, -.148)))), **ka); wt = ss(.36, .50, t); X = wm(a.arms["R"][2]); wd.location = X @ (Vector((.0085, -.034, -.144)) * 1.15 * a.hs); k = wt * (1 - .75 * ss(1.50, 1.53, t)); wd.scale = (.0062 * k, .0055 * k, .0078 * k); dr(t)
        cam.at(lerp3((-.02, -1.05, 1.60), (-.02, -.98, 1.60), t / 2.1), lerp3((-.015, .2, 1.575), (-.012, .2, 1.575), t / 2), (0, -.02, 1.6), t=t); cam.c.dof.focus_distance = kf(t, (.60, .88), (.85, .60), (1.18, .60), (1.36, .86))
    return f
# ---------------------------------------------------------------- 12  tomorrow
def s_train():
    fx_, arm = station(); grips(bott=.043); Toon.barr = .0170; k = baboon(); Toon.barr = .018; grips(); PL, PV = (.02, -.10), 1.; BX, BY_ = -.86, -.10; st_ = woodm((.36, .22, .12), 1, .7, .8); Z = .30; cr = woodm((.42, .27, .14), 0, .6, .7); join([box(cr, .52, .42, .035, None, (BX, BY_ + .12, Z + .335), None, .008)] + [box(cr, .50, .025, .085, None, (BX, BY_ + .12 + q * .195, Z + .05 + i * .105), None, .006) for q in (-1, 1) for i in range(3)] + [box(cr, .025, .38, .085, None, (BX + q * .24, BY_ + .12, Z + .05 + i * .105), None, .006) for q in (-1, 1) for i in range(3)]); LV = lever(-.235, -.36, Z, 1.02); L2, L3 = lever(.0 - .06, .10, Z, 1.02, (.05, .16, .36)), lever(-.06, .56, Z, 1.02, (.80, .52, .06)); bc = join([box(cr, .34, .30, .44, None, (-1.33, -.40, Z + .22), None, .008)] + [box(cr, .36, .32, .03, None, (-1.33, -.40, Z + .455), None, .006)] + [box(cr, .35, .012, .05, None, (-1.33, -.555, Z + .10 + i * .13), None, .004) for i in range(3)]); bt = beer(); bt.scale = (1.35,) * 3; others = [beer(), beer()]; [setattr(o, "location", (x, y, Z + .47 + .085)) for o, x, y in zip(others, (-1.45, -1.40), (-.33, -.48))]; REST = Vector((-1.25, -.44, Z + .47 + .1165)); lo, W0 = loco(); w1, W1 = wagon(); w2, W2 = wagon((.10, .16, .28)); sm = [anim(ghost(ball(softm((.88, .86, .82), .34, 1.1), 1, None, (0, 0, -9), n=18, fn=lambda p: p * (1 + .22 * noise.noise(p * 1.8))))) for _ in range(30)]; cam = Cam(33, 5.0); mo = Motes(24, (-1.6, -1.5, .6), (1.2, 2.5, 2.4)); bounce_ = light("AREA", (-.4, -4, 1.4), 60, (1, .88, .72), 3, target=(-.8, 0, 1.)); V_ = 6.4; S0 = 24.5
    def on(y): e = .05; x = fx_(y); d = Vector((fx_(y - e) - x, -e, 0)).normalized(); return Vector((x, y, .12)), towards((0, 0, 0), d)
    def f(t):
        wind(t); mo(t); s_ = S0 - V_ * t + .32 * 0
        for e, W, off in ((lo, W0, 0), (w1, W1, 7.3), (w2, W2, 11.5)):
            p, _ = on(s_ + off); q, _ = on(s_ + off + 3.4); d = p - q; e.location = p; e.rotation_euler = (0, .006 * math.sin(t * 11 + off), towards(q, p)); [setattr(w, "rotation_euler", (V_ * t / r, 0, 0)) for w, r in W]
        for i, o in enumerate(sm):
            b0 = i * .16 - .5; u = (t - b0) / 1.7
            if not 0 < u < 1: o.location = (0, 0, -9); continue
            y = S0 - V_ * b0 + .3; p, _ = on(y); r = random.Random(i); o.location = p + Vector((1.5 * u ** 1.4 + r.uniform(-.7, .7) * u, 1.6 * u * .5, 2.95 + 2.0 * u ** .7)); k_ = .22 + 1.05 * u ** .7; f_ = 1 - ss(.55, 1, u); o.scale = (k_ * f_, k_ * f_, k_ * .85 * f_)
        pu = ss(1.02, 1.30, t); ov = .06 * math.exp(-max(0, t - 1.30) * 9) * math.cos((t - 1.3) * 30) * (t > 1.3); th = lerp(-.36, .30, pu) + ov; LV.rotation_euler = (-th, 0, 0); arm.rotation_euler = (0, lerp(0, .75, ss(1.25, 1.45, t)) + .08 * math.exp(-max(0, t - 1.45) * 6) * math.sin(max(0, t - 1.45) * 22), 0); H_ = LV.matrix_basis @ Vector((0, 0, 1.02)) if 0 else Vector((-.235, -.36, Z + .08)) + Euler((-th, 0, 0)).to_matrix() @ Vector((-.085, 0, 1.02))
        gr_, li = ss(2.62, 2.95, t), ss(3.02, 3.62, t); cur = Vector((-1.28, -.26, Z + .80)).lerp(REST - Vector((0, 0, .05)), gr_); DR = Vector((-1.08, -.64, Z + 1.02)); cur = cur.lerp(DR, li) + Vector((0, 0, .06 * math.sin(li * pi))); hb = "hold" if t < 2.93 else "bott"
        lk = kf(t, (0, (-.10, -.02)), (.5, (-.10, -.02)), (.62, (-.30, .0)), (2.2, (-.30, .0)), (2.34, (-.40, -.28)), (2.95, (-.40, -.28)), (3.1, (0, 0)), (4.4, (0, 0))); hd = lerp3((.10, 0, -.14), (.10, 0, -.32), ss(.55, .85, t)); hd = lerp3(hd, (.20, -.05, -.42), ss(2.3, 2.6, t)); hd = lerp3(hd, (.02, .05, -.02), ss(3.05, 3.45, t)); hd = (hd[0], hd[1] + .03 * math.sin(t * 1.4), hd[2]); rl = ss(1.75, 2.05, t)
        sit = Z + .352 + .165 - .44; hold(k, dict(L=(H_, (-.05, -1, .10), (0, .10, -1), "bar"), R=(cur, (.05, -.98, -.10), (.96, .06, 0), hb)), loc=(BX, BY_ + .02, 0), rz=.06, hz=sit, fL=(.16, -.34, Z, 0), fR=(-.16, -.34, Z, 0), kn=((.6, -1, .3), (-.6, -1, .3)), lean=(.06 + .05 * math.sin(pu * pi), .05 * pu * (1 - pu) * 4, 0), head=hd, look=lk, lid=.22 + blink(t, .55, 1.9, 2.28, 3.75) * .8, brow=-.1 + .6 * ss(3.4, 3.7, t), brow2=-.1 + .9 * ss(3.4, 3.7, t), mouth="flat" if t < 3.5 else "smirk", br=t * 1.8, pR=(-1, .3, -.3), pL=(1, .3, -.4))
        bt.rotation_mode = "QUATERNION"
        if t < 2.94: bt.location = REST; bt.rotation_quaternion = (1, 0, 0, 0)
        else: bt.rotation_quaternion = Euler((.16 * li, .12 * li, .2 * li)).to_quaternion(); bt.location = wm(k.arms["R"][2]) @ (gc(k, -1, "bott") * 1.15 * k.hs) + bt.rotation_quaternion @ Vector((0, 0, .05))
        q = ss(-.3, 4.4, t); cam.at(lerp3((-.66, -3.10, 1.52), (-.66, -2.92, 1.50), q), lerp3((-.50, .5, 1.30), (-.62, .5, 1.28), q), (BX, -.2, 1.3), t=t)
    return f
# ---------------------------------------------------------------- the cover
def s_cover():
    """Poster: his wet face against a cold blue bank, one bright lemon.  Own pose, own light."""
    hall(counter=False); grips(lem=.060); a, b, te = lead(), partner(), teller(); grips(); C = crowd("fedora kid"); le = halflemon(); cam = Cam(30, 3.4)
    for o in bpy.context.scene.objects:  # the room goes cold; only the face and the lemon are warm
        if o.type == "LIGHT": c = o.data.color; warm = c[0] > c[2]; o.data.energy *= .16 if warm else 1.5; o.data.color = (.36, .58, 1.) if not warm else (.62, .76, 1.)
    key_l = light("AREA", (-.75, -1.7, 2.5), 34, (1., .95, .86), .45, target=(0, -.2, 1.75)); light("AREA", (.9, -1.5, 1.3), 5, (.75, .86, 1.), .8, target=(0, -.2, 1.7)); light("AREA", (1.05, .55, 2.3), 95, (.30, .56, 1.), .6, target=(0, -.1, 1.8)); light("AREA", (-1.0, .55, 2.0), 46, (.30, .56, 1.), .6, target=(0, -.1, 1.75)); light("SPOT", (-.9, -1.6, 1.9), 15, (1., .80, .34), .1, target=(-.19, -.42, 1.54), spread=.5); L_ = Vector((-.170, -.42, 1.545)); r = random.Random(4); DR = [(L_ + Vector((r.uniform(-.09, .10), r.uniform(-.10, .02), -.075 - r.uniform(0, .20))), r.uniform(.8, 1.9)) for _ in range(9)] + [(Vector((r.uniform(-.42, .42), r.uniform(-.5, -.2), r.uniform(1.45, 2.15))), r.uniform(.7, 1.5)) for _ in range(13)]; DR = [(p, k) for p, k in DR if abs(p.x) > .215 or p.z < 1.40]; fl = Drops(len(DR), lambda i, t: (DR[i][0], DR[i][1], 1.45))
    def f(t):
        wind(2.); ka = dict(loc=(.045, 0, 0), lean=(.15, 0, 0), head=(-.07, .09, .07), look=(-.07, .02), lid=.0, brow=.75, brow2=1.1, mouth="beam", L=(.33, -.12, .02), pR=(-1, .1, -.7)); hold(a, dict(R=(L_, (-.12, -.30, .95), (.30, -.94, -.12), "lem", gc(a, -1, "lem") + Vector((.012, 0, 0)))), **ka); carry(le, a, "R", (a.G["lem"][0] + .012, 0, a.G["lem"][1]), (0, 1, 0), (0, 0, 0), (-1, 0, 0)); le.scale = (1.28,) * 3; fl(t); b.pose(loc=(.76, 1.10, 0), rz=-.34, head=(.05, -.10, .12), look=(-.12, 0), lid=.42, lidl=.80, brow=.4, brang=-.42, mouth="wavy", L=(.50, -.10, -.06)); te.pose(loc=(-.58, 1.10, .10), rz=.35, head=(.04, .05, .06), look=(.02, 0), brow=-.1, brow2=.8, mouth="flat"); stare(C["fedora"], (-1.25, 2.2, 0), (0, 0, 0), 1); stare(C["kid"], (.18, 2.3, 0), (0, 0, 0), 1, mouth="o")
        cam.at((-.01, -1.14, 1.77), (-.01, 0, 1.90), (0, -.40, 1.8))
    return f
def s_plain():
    """What the Polaroid really saw: wallpaper."""
    kitchen(); cam = Cam(40, 0)
    def f(t): cam.o.location = Vector((.20, -.25, 1.95)); cam.o.rotation_quaternion = Euler((pi / 2 + .02, .05, .10)).to_quaternion()
    return f
SHOTS = {n: ((a, b), globals()["s_" + n]) for n, a, b in CUT}; EXTRA = dict(plain=.05, tape=4.1, cover=.05); SHOTS.update({n: ((0, d), globals()["s_" + n]) for n, d in EXTRA.items()})
