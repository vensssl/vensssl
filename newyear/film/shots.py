"""Every shot: build() returns f(t), t in seconds from the start of that shot.  CUT = the edit, taken from the real narration.  One set for everything."""
from guests import *
import json
CUT = [("plane", 0, 3.25), ("ken", 3.25, 5.25), ("cake", 5.25, 7.375), ("lever", 7.375, 8.75), ("fuse", 8.75, 9.875), ("whale", 9.875, 11.0), ("boom", 11.0, 13.6), ("world", 13.6, 21.1)]
MB = dict(plane=.35, fuse=.16, boom=.3, world=.2)
PALM = lambda sd: Vector((-sd * .029, 0, -.055))
# ================================================================= who is who
def who(names):
    """Builds the guests with their festive things; returns a dict."""
    C = {}
    def mk(n, fn, r=.018): Toon.barr = r; C[n] = fn(); Toon.barr = .018; return C[n]
    for n in names:
        if n == "ken": k = mk(n, ken); k.ph = partyhat(k, RED, GLD, .78, max(p.z for p in k.hv) + .035, -.10)
        elif n == "lead": c = mk(n, lead); tinselneck(c, (.95, .60, .14)); join([c.body] + [c.parts[-1]]) if 0 else None
        elif n == "partner": c = mk(n, partner); antlers(c, .06)
        elif n == "jack": c = mk(n, jack, .0165); ry = c.ring(.122, .016)[1]; holly(c.hat, (.060, -ry * 1.05 - .022, .040), .95)
        elif n == "vicki": c = mk(n, vicki); m = mat("tinselg", (.95, .62, .16), .22, .9, bump=(200, 1.)); w = c.ring(.17, .055); tube(m, [(w[0] * math.cos(a), w[2] + w[1] * math.sin(a), .20 + .02 * math.sin(a * 3)) for a in np.linspace(0, 6.283, 41)[:-1]], .024, c.head, closed=True, n=8); [bauble(c.head, (w[0] * math.sin(a), w[2] - w[1] * math.cos(a) - .02, .185), .027, q) for a, q in ((-.8, RED), (0, BLU), (.8, RED))]
        elif n == "keeperA": c = mk(n, lambda: keeperA(True), .0205); c.wt = walkie()
        elif n == "keeperB": c = mk(n, lambda: keeperB(True), .0205); c.wt = walkie(.11); bw = cloth("bow_red", RED, "satin"); p = c.out(0, c.z1 - .055, .05); join([ball(bw, 1, c.tor, p + Vector((q * .055, 0, 0)), (0, q * .3, 0), (.056, .026, .040), n=14) for q in (-1, 1)] + [ball(bw, .022, c.tor, p + Vector((0, -.015, 0)), n=10)])
        elif n == "teller": c = mk(n, teller); H = c.H; [bauble(c.head, (c.W * 1.05 * math.sin(a) , .035 - c.D * 1.09 * math.cos(a), z * H), .026, q) for a, z, q in ((-.7, .95, RED), (.1, .80, GLD), (.8, 1.0, BLU), (-.25, 1.35, GRN), (.55, 1.5, RED))]; V = [(0, -.02, 0), (0, .02, 0)] + [((.085 if i % 2 == 0 else .036) * math.sin(i * pi / 5), 0, (.085 if i % 2 == 0 else .036) * math.cos(i * pi / 5)) for i in range(10)]; mesh("ts", V, [(0, 2 + (i + 1) % 10, 2 + i) for i in range(10)] + [(1, 2 + i, 2 + (i + 1) % 10) for i in range(10)], gold(), False, c.head, (0, .035, 2.45 * H))
        elif n == "pilot": c = mk(n, pilot); c.ph = anim(empty()); e = partyhat(c, BLU, GLD, .95, 0.); e.parent = c.ph; e.location = (0, 0, 0)
        elif n in ("cadet0", "cadet1"): c = mk(n, lambda: cadet(int(n[-1])), .0105); c.mug = mug()
        elif n == "captain": c = mk(n, captain, .0165); c.cd = candle_()
        elif n in ("beaver0", "beaver1", "beaver2"): i = int(n[-1]); c = mk(n, lambda: beaver(i), .0100); c.sp = sparkler(str(i)); tube(smat("sph", RED), [(0, 0, -.05), (0, 0, .055)], .0098, c.sp, n=10); c.cp = canopy(i); c.i = i
        else: mk(n, dict(wojtek=wojtek, swiss0=lambda: swiss(0), swiss1=lambda: swiss(1), digger=digger, shoemaker=shoemaker, runner=runner, emu=Emu, whale=Whale, inky=Inky)[n])
    if "wojtek" in C: C["crate"] = crate_()
    for n in ("shoemaker", "vicki"):
        if n in C: C[n].stool = anim(join([box(woodm((.23, .105, .045), 0), .62, .10, .035, None, (0, -.17 + .115 * i, .325), None, .006) for i in range(4)] + [box(woodm((.15, .07, .034), 2), .06, .40, .32, None, (q * .24, 0, .155), None, .006) for q in (-1, 1)]))
    if "swiss0" in C: C["map"] = mapsheet()
    if "lead" in C: C["cake"] = cake()
    return C
P0 = dict(teller=(2.15, 4.90), shoemaker=(3.05, 4.95), vicki=(3.95, 4.85), wojtek=(5.15, 5.02), cadet0=(-.98, 3.85), cadet1=(-.18, 3.92), captain=(-.58, 4.70), swiss0=(-3.60, 4.35), swiss1=(-2.62, 4.42), emu=(-4.75, 2.75), digger=(-5.75, 3.35), jack=(-2.02, 1.52), ken=(.42, .85), keeperA=(-.36, .82), keeperB=(1.30, .88))
Zs = -.018   # boots press a little into the snow
def shell_(c): return abs(c.legs["L"][3].x) + .02
def stand(c, x, y, rz=0., tgt=None, twist=.35, z=0., **k):
    """Standing guest who turns towards a point: torso takes a share, the head the rest."""
    if tgt is not None:
        d = towards((x, y, 0), tgt) - rz; d = (d + pi) % (2 * pi) - pi; d = clamp(d, -1.75, 1.75); tw = clamp(d * twist, -.55, .55); h = k.get("head", (0, 0, 0)); k["head"] = (h[0], h[1], h[2] + clamp(d - tw, -1.15, 1.15)); k["twist"] = tw + k.get("twist", 0)
    k.setdefault("hz", -.010); w = shell_(c); k.setdefault("fL", (w, 0, 0)); k.setdefault("fR", (-w, .02, 0)); c.pose(loc=(x, y, Zs + z), rz=rz, **k)
def carrymug(c, x, y, rz, up=0., t=0., **k):
    """Right hand holds the glass by its handle, upright."""
    R = Matrix.Rotation(rz + k.get("twist", 0) * .6, 3, "Z"); p = Vector((x, y, Zs + c.hipz + c.shz)) + R @ Vector((-lerp(.20, .30, up), -lerp(.30, .30, up), lerp(-.13, .24, up) + .015 * math.sin(t * 5))); fd, pd = R @ Vector((.10, -.98, .05)), R @ Vector((1, .1, 0)); w = shell_(c); k.setdefault("fL", (w, 0, 0)); k.setdefault("fR", (-w, .02, 0))
    hold(c, dict(R=(p, fd, pd, "bar")), loc=(x, y, Zs), rz=rz, **k); stickup(c.mug, c, "R", 1.)
def stickup(o, c, q, flip=1.):
    """Prop in the grip, its long axis as upright as the hand allows; its +X side points away from the palm."""
    sd = 1 if q == "L" else -1; X = wm(c.arms[q][2]); o.location = X @ (gc(c, sd) * 1.15 * c.hs); M = X.to_3x3().normalized(); a = M @ Vector((0, 1, 0)); a = a if a.z > 0 else -a; f = M @ Vector((0, 0, -1)); f = (f - a * a.dot(f)).normalized(); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Matrix((f, a.cross(f), a)).transposed().to_quaternion()
def upright(c, q, o, p, rz, **k):
    R = Matrix.Rotation(rz, 3, "Z"); sd = 1 if q == "L" else -1; hold(c, {q: (p, R @ Vector((-sd * .10, -.98, .05)), R @ Vector((-sd, .1, 0)), "bar")}, rz=rz, **k); stickup(o, c, q)
class Crowd:
    """Everybody who is not the star of the shot.  mode(t): what they look at and how happy they are."""
    def __init__(s, names): s.C = who(names); s.n = names; s.br = Breath([c for n, c in s.C.items() if isinstance(c, Toon) and not n.startswith('beaver')][:14])
    def __call__(s, t, at=None, joy=0., face="smile", turn=None, skip=(), T=0., pos={}):
        """at: point they watch.  joy 0..1: arms up, cheering.  turn: (point, k) slow turn towards a point."""
        C = s.C; s_ = s
        for i, n in enumerate(s.n):
            c = C.get(n)
            if n in skip or n not in P0 and n not in ("inky", "runner", "whale") and not n.startswith("beaver"): continue
            tt = T + t; ph = i * 1.7
            if n == "inky": c.pose(tt, joy, (.25 * math.sin(tt), .05)); continue
            if n == "whale": continue
            if n.startswith("beaver"):
                k = c.i; bx, by, bz = ((-3.1, 1.9, 4.9), (2.5, 6.2, 5.2), (5.6, 3.4, 5.9))[k]; sp_ = (.34, .40, .36)[k]; z = pos.get(n, (0, 0, 0))[2] + bz - sp_ * tt; x, y = bx + pos.get(n, (0, 0))[0] + .25 * math.sin(tt * .8 + k * 2), by + pos.get(n, (0, 0))[1]; sw = .10 * math.sin(tt * 1.5 + k); rz = .25 * math.sin(tt * .7 + k); c.cp.location = (x, y + .02, z + c.hipz + c.shz + .02); c.cp.rotation_euler = (0, sw, rz)
                kick = .06 * math.sin(tt * 5 + k); p = Vector((x, y, z + c.hipz + c.shz)) + Matrix.Rotation(rz, 3, "Z") @ Vector((-.40, -.12, .02 + .015 * math.sin(tt * 9))); upright(c, "R", c.sp, p, rz, loc=(x, y, z), lean=(0, sw * .5, 0), fL=(.085, -.05 + kick, .035, -.3), fR=(-.085, -.05 - kick, .035, -.3), mouth="smile" if joy < .5 else "grin", brow=.3, lid=blink(tt, 1.1 + k), L=(.20, -.12, .33 + .02 * math.sin(tt * 7)), gl="open", br=tt); continue
            if n == "runner":
                v = 2.1; x = pos.get(n, (-6.0, 0))[0] + v * tt; w, sw = walkp(c, x, .30, .16, bob=.05); y = 5.52; g = dict(w); g["lean"] = (.16, w["lean"][1], 0); c.pose(loc=(x, y, Zs), rz=pi / 2, **g, L=(.20, -.16 - .16 * sw, .33), R=(-.20, -.16 + .16 * sw, .33), gl="fist", gr="fist", head=(-.08, 0, -.55), mouth="open", mo=.55, lid=.15, br=tt * 4); continue
            x, y = pos[n][:2] if n in pos else P0[n]; J = joy * (.86 + .14 * math.sin(tt * 9 + ph)); bz = -.010 - .035 * joy * abs(math.sin(tt * 5.2 + ph)); rz = pos[n][2] if n in pos and len(pos[n]) > 2 else .04 * -x; tgt = at
            if turn: tp, k, side = turn; full = towards((x, y, 0), tp); q = ((ph * 7) % 1 > .5) * 2 - 1; rz = full - side.get(n, q) * .95; tgt = None; tw = side.get(n, q) * .95 * k; kw = dict(twist=tw * .38, head=(-.10 * k, 0, tw * .62 - side.get(n, q) * .35 * (1 - k)))
            else: kw = {}
            m = face if joy < .5 else ("beam", "laugh", "grin", "open")[i % 4]; bl = blink(tt, .5 + (ph % 1.3), 2.2 + (ph % .9)); base = dict(mouth=m, lid=bl, brow=.25 + .5 * joy, br=tt * 2 + ph, hz=bz, **kw); a_ = c.shz if isinstance(c, Toon) else 0; wv = .07 * math.sin(tt * 8 + ph) * joy
            if n == "emu": c.pose((x, y, Zs), rz + .35, neck=(.10 * math.sin(tt * 1.3) - .15 * joy, 0, .35 * math.sin(tt * .9)), head=(.05, .12 * math.sin(tt * 2.1), kw.get("head", (0, 0, 0))[2]), beak=.28 * joy * (math.sin(tt * 9) > 0), bob=-.02 * joy * abs(math.sin(tt * 5))); continue
            if n in ("cadet0", "cadet1"): (turn or stand) and carrymug(c, x, y, rz, J, tt, **({**base, "head": kw.get("head", (0, .05 * math.sin(tt * 2 + ph), clamp(towards((x, y, 0), tgt) - rz, -.9, .9) if tgt is not None else 0))}), L=(c.wide + .02, -.10, a_ - .30) if joy < .1 else (.36 + wv, -.10, a_ + .34 * J)); continue
            if n == "captain": base.update(brow=-.75, brang=.40, mouth="frown" if joy < .5 else "smirk"); h = kw.get("head", (.28 * (1 - joy), 0, .12 * math.sin(tt * 1.1))); base["head"] = h; upright(c, "R", c.cd, Vector((x, y, Zs + c.hipz + a_)) + Matrix.Rotation(rz, 3, "Z") @ Vector((-.36, -.34, -.06)), rz, loc=(x, y, Zs), fL=(shell_(c), 0, 0), fR=(-shell_(c), .02, 0), L=(.235, .02, .10), gl="fist", pL=(1, .5, 0), **base); continue
            if n == "wojtek":
                w = shell_(c); R = Matrix.Rotation(rz, 3, "Z"); ct = Vector((x, y, Zs + 1.12 + .05 * J)) + R @ Vector((0, -.70, 0)); C["crate"].location = ct; C["crate"].rotation_euler = (0, 0, rz); hh = {q: (ct + R @ Vector((sd * .372, .02, -.03)), R @ Vector((0, -1, 0)), R @ Vector((-sd, 0, 0)), "flat", PALM(sd)) for q, sd in (("L", 1), ("R", -1))}; hd = kw.get("head", (0, 0, clamp(towards((x, y, 0), tgt) - rz, -.9, .9) if tgt is not None else .08 * math.sin(tt))); base.pop("twist", 0); base["head"] = hd; hold(c, hh, loc=(x, y, Zs), rz=rz, fL=(w, 0, 0), fR=(-w, 0, 0), **base); continue
            if n in ("swiss0", "swiss1"):
                if n == "swiss0": C["map"].location = (-3.12, 3.92, 1.06 + .03 * J); C["map"].rotation_euler = (.12, 0, 0)
                M0 = C["map"].location; sd = -1 if n == "swiss0" else 1; q = "R" if sd < 0 else "L"; E_ = Vector((M0.x + sd * .44, M0.y - .002, M0.z + .10)); w = shell_(c); hd = (.30 * (1 - joy), 0, -sd * .35 + .1 * math.sin(tt + ph)) if not turn else kw["head"]; base.update(head=hd, brow=.6 if joy < .5 else .8, brang=-.35, mouth="wavy" if joy < .5 else m); rz = 0. if not turn else rz * .0; base.pop("twist", 0)
                o_ = dict(L=(-.08 * 0 + .30, -.10, a_ + .40 * J)) if q == "R" else dict(R=(-.30, -.10, a_ + .40 * J)); o_ = o_ if joy > .1 else {}; hold(c, {q: (E_, Vector((-sd * .55, -.5, .55)).normalized(), Vector((-sd * .3, .3, -.2)).normalized() if 0 else Vector((-sd, -.2, -.6)).normalized(), "card")}, loc=(x, y, Zs), rz=rz, fL=(w, 0, 0), fR=(-w, 0, 0), **base, **o_); continue
            if n == "digger" and not turn: base.update(mouth="wavy" if joy < .5 else "o", brow=.9, brang=-.5, lid=0., look=(0, 0)); stand(c, x, y, rz + .95, tgt=(P0["emu"][0], P0["emu"][1] - .3), lean=(-.12, 0, 0), L=(.20, -.26, a_ - .12), R=(-.16, -.28, a_ - .16), gl="wide", gr="wide", **base); continue
            if n in ("teller",) and joy < .5: base.update(mouth="flat", brow=-.15, lid=.22 + bl)
            if n == "teller" and joy >= .5: base.update(mouth="smirk", brow=.35)
            if joy > .1:
                wide = c.wide; o_ = {}; o_["L"] = (wide * 1.05 + wv, -.14, lerp(a_ - sum(c.al) * .8, a_ + sum(c.al) * .72, J)); o_["R"] = (-wide * 1.05 - wv, -.14, lerp(a_ - sum(c.al) * .8, a_ + sum(c.al) * .66, J)); base.update(o_, gl="wide", gr="wide")
                if n == "teller": base.update(R=(-.20, -.20, .10), gr="fist")
            if hasattr(c, 'stool'): c.stool.location = (x, y, -.02); c.stool.rotation_euler = (0, 0, .1 * i)
            stand(c, x, y, rz, tgt=tgt, z=.335 if hasattr(c, 'stool') else 0., **base)
        s.br(T + t)
class Breath:
    """Little clouds in the frosty air."""
    side = 0.
    def __init__(s, cs, n=2): m = softm((.72, .80, .95), .075, 1.6); s.c = [(c, [anim(ghost(ball(m, 1, None, (0, 0, -9), n=12))) for _ in range(n)], i * .37) for i, c in enumerate(cs)]
    def __call__(s, t):
        for c, B, ph in s.c:
            for j, o in enumerate(B):
                q = (t / 1.25 + ph + j / len(B)) % 1.; M = wm(c.head); z = getattr(c, "MZ", -.15); p = M @ (c.on(0, z) + Vector((0, -.03, 0))); d = M.to_3x3() @ Vector((0, -1, 0)); o.location = p + d * (.11 + .32 * q) + Vector((s.side * (.8 + .8 * q), 0, .10 * q)); k = (.018 + .115 * q) * (1 if q < .75 else (1 - q) / .25); o.scale = (k,) * 3
# ================================================================= fuse, sparks, fireworks
FL_ = np.cumsum([0] + [(b - a).length for a, b in zip(FUSE, FUSE[1:])])
def fuseat(s): s = clamp(s, 0, FL_[-1]); return Vector((float(np.interp(s, FL_, [p.x for p in FUSE])), float(np.interp(s, FL_, [p.y for p in FUSE])), .012))
class Fuse:
    def __init__(s):
        cl = cloth("fusec", (.62, .10, .05), "cotton", stripes=((.90, .84, .70), .05, .4)); tube(cl, [p + Vector((0, 0, .012)) for p in FUSE], .0135, n=7); e = s.e = anim(empty()); m = add_glow("fspark", (1., .60, .18), 26.); s.S = []
        for k in range(3):
            rs = np.random.RandomState(k + 31); V, F = [], []
            for i in range(70): d = Vector(rs.normal(0, 1, 3)); d.z = abs(d.z) * 1.2; d.normalize(); r0, r1 = rs.uniform(.01, .09), rs.uniform(.10, .34); a = d.orthogonal().normalized() * .0040; b = d.cross(a); n = len(V); V += [d * r0 + a, d * r0 - a * .5 + b * .8, d * r0 - a * .5 - b * .8, d * r1]; F += [(n, n + 1, n + 3), (n + 1, n + 2, n + 3), (n + 2, n, n + 3)]
            s.S.append(anim(ghost(mesh("fs", V, F, m, False, e))))
        s.h = ghost(ball(halom((1., .62, .22), "fhalo", 4.2), .34, e, n=20)); SOCK["fhalo"].default_value = 1.8; ghost(ball(add_glow("fcore", (1., .85, .55), 40.), .022, e, n=10)); s.l = light("POINT", (0, 0, .16), 26, (1., .62, .24), .04, parent=e); s.sm = [anim(ghost(ball(softm((.60, .62, .72), .16, 2.), 1, None, (0, 0, -9), n=12))) for _ in range(9)]; s.tr = [anim(ghost(ball(add_glow("fember", (1., .42, .08), 9.), .008, None, (0, 0, -9), n=6))) for _ in range(26)]
    def __call__(s, t, d, on=True, puffs=9):
        """d: how far along the fuse the fire is."""
        p = fuseat(d) if on else Vector((0, 0, -9)); s.e.location = p; s.l.data.energy = (22 + 9 * math.sin(t * 61) + 6 * math.sin(t * 97)) if on else 0; [setattr(o, "scale", (1, 1, 1) if int(t * 24) % 3 == i else (0, 0, 0)) for i, o in enumerate(s.S)]
        for i, o in enumerate(s.sm): q = d - .22 * i - .12; o.location = (fuseat(q) + Vector((.04 * math.sin(i * 5), .04 * math.cos(i * 3), .05 + .040 * i))) if on and q > 0 and i < puffs else (0, 0, -9); o.scale = (.04 + .018 * i,) * 3
        for i, o in enumerate(s.tr): q = d - .055 * i; a = i * 2.4; u = i / 26; o.location = (fuseat(q) + Vector((.16 * u * math.cos(a), .16 * u * math.sin(a), max(.01, .10 * math.sin(u * 3.0 + (i % 5) * .2))))) if on and q > 0 else (0, 0, -9)
COL = dict(g=(1., .60, .14), r=(1., .07, .04), b=(.10, .32, 1.), n=(.10, 1., .22), w=(1., .84, .60), p=(.95, .16, .62))
HOLE = Whale.LOC + Vector((.42, 1.55, 3.42))
BURST = [(.10, 0., 25, 17.5, 6.6, "g", 1), (.34, -7.8, 27, 13.5, 4.6, "r", 0), (.52, 8.0, 26, 14.0, 4.8, "b", 0), (.78, -4.2, 29, 21., 5.4, "n", 0), (1.02, 5.6, 28, 21.5, 5.2, "r", 1), (1.26, -9.5, 26, 19.5, 5.0, "g", 0), (1.46, 10.0, 28, 20.5, 5.2, "n", 1), (1.66, -.4, 27, 23.5, 6.0, "b", 1), (1.90, -7.0, 26, 15.0, 5.0, "p", 0), (2.10, 7.6, 27, 15.8, 5.4, "g", 1), (2.34, -9.6, 29, 23.0, 5.4, "b", 1), (2.52, 3.6, 28, 24.5, 5.6, "r", 0), (2.74, -4.0, 26, 18.0, 5.2, "g", 1), (2.90, 9.6, 27, 22.5, 5.2, "n", 0)]
class Fireworks:
    def __init__(s):
        s.B = []
        for i, (t0, x, y, z, R, c, two) in enumerate(BURST):
            rs = np.random.RandomState(i + 3); V, F, V2, F2 = [], [], [], []; N = 170
            for j in range(N):
                zz = 1 - 2 * (j + .5) / N; a = j * 2.39996; rr = math.sqrt(1 - zz * zz); d = Vector((rr * math.cos(a), rr * math.sin(a), zz)); d = (d + Vector(rs.normal(0, .05, 3))).normalized(); r1 = rs.uniform(.82, 1.02) if j % 5 else rs.uniform(.45, .60); r0 = r1 * rs.uniform(.30, .55); w = .0085; e1 = d.orthogonal().normalized() * w; e2 = d.cross(e1); tip = d * r1; n = len(V); mid = d * (r0 * .2 + r1 * .8); V += [d * r0, mid + e1, mid - e1 * .5 + e2 * .87, mid - e1 * .5 - e2 * .87, tip]; F += [(n, n + 1, n + 2), (n, n + 2, n + 3), (n, n + 3, n + 1), (n + 4, n + 2, n + 1), (n + 4, n + 3, n + 2), (n + 4, n + 1, n + 3)]
                for q in range(2): p = d * r1 * rs.uniform(.6, 1.12) + Vector(rs.normal(0, .03, 3)); n = len(V2); k = .011; V2 += [p + Vector((k, 0, 0)), p + Vector((-k * .5, 0, k)), p + Vector((-k * .5, 0, -k)), p + Vector((0, k, 0))]; F2 += [(n, n + 1, n + 2), (n, n + 1, n + 3), (n + 1, n + 2, n + 3), (n, n + 2, n + 3)]
            m = add_glow("fw%d" % i, COL[c], 0., "fw%d" % i); m2 = add_glow("fg%d" % i, COL["w" if c != "w" else "g"], 0., "fg%d" % i); e = anim(empty(None, (x, y, z), (rs.uniform(-1, 1), rs.uniform(-1, 1), 0))); ghost(mesh("fw", V, F, m, False, e)); ghost(mesh("fg", V2, F2, m2, False, e)); h = ghost(ball(halom(COL[c], "fh%d" % i, 2.6), 1.15, e, n=20))
            tr = anim(ghost(lathe([(.0005, 0), (.05, .75), (.09, .97), (.0005, 1.)], add_glow("rk%d" % i, (1., .74, .38), 0., "rk%d" % i), 8, cap=False))); tr.rotation_mode = "QUATERNION"; s.B.append((t0, Vector((x, y, z)), R, COL[c], e, tr, i))
        # the jet out of the blowhole
        rs = np.random.RandomState(9); s.J = [(anim(ghost(lathe([(.0005, -.32), (.022, -.05), (.030, 0), (.0005, .06)], add_glow("jet%d" % (i % 4), COL["grbn"[i % 4]] if i % 2 else COL["g"], 16.), 6, cap=False))), rs.uniform(0, 1), rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(9.5, 14.5)) for i in range(84)]; [setattr(o[0], "rotation_mode", "QUATERNION") for o in s.J]
        s.fl = ghost(ball(halom((1., .74, .36), "muzzle", 3.6), 2.6, None, HOLE + Vector((0, 0, .7)), n=24)); s.jl = light("POINT", HOLE + Vector((-.3, -1.6, 1.8)), 0, (1., .70, .34), .5); s.sm = [anim(ghost(ball(softm((.55, .50, .52), .055, 2.), 1, None, (0, 0, -9), n=14))) for _ in range(12)]
        s.L = [light("AREA", (0, -10.5, 13), 0, (1, 1, 1), 7., target=(0, 3, .5)), light("AREA", (0, 21, 17), 0, (1, 1, 1), 9., target=(0, 4, 0))]
    def __call__(s, t):
        acc = Vector((0, 0, 0)); tot = 0.
        for t0, c, R, col, e, tr, i in s.B:
            q = t - t0; up = t0 * .55 if t0 < .5 else .30
            if q >= 0: g = 1 - math.exp(-q * 4.6); r = R * (.05 + .95 * g); e.scale = (r,) * 3; e.location = c - Vector((0, 0, .55 * q * q)); I = (math.exp(-q * 1.55) if q > .05 else 1.6) * (1 - ss(1.5, 2.3, q)); setv("fw%d" % i, 4.6 * I); setv("fg%d" % i, 9. * ss(.25, .6, q) * math.exp(-max(0, q - .5) * 1.0) * (.6 + .4 * math.sin(t * 47 + i))); setv("fh%d" % i, .55 * math.exp(-q * 3.2)); f = math.exp(-q * 3.4) * R / 5
            else: e.scale = (0, 0, 0); f = 0.
            acc += Vector(col) * f; tot += f
            k = clamp((t - (t0 - up)) / up)
            if 0 < k < 1 and q < 0: p = HOLE.lerp(c, k ** .8); d = (c - HOLE).normalized(); tr.location = p - d * 2.4; tr.rotation_quaternion = d.to_track_quat("Z", "Y"); tr.scale = (1.4, 1.4, 2.4); setv("rk%d" % i, 9.)
            else: tr.location = (0, 0, -30)
        for o, ph, a, b, v in s.J:
            T = 1.05; q = ((t + ph * T * .12) if t < .3 else t) / T + ph; cyc = math.floor(q); u = (q - cyc) * T; born = t - u
            if born < -.02 or t <= 0: o.location = (0, 0, -30); continue
            V0 = Vector((a * 1.5, b * 1.1, v)); p = HOLE + V0 * u - Vector((0, 0, 4.9 * u * u)); d = V0 - Vector((0, 0, 9.8 * u)); o.location = p if p.z > .5 else (0, 0, -30); o.rotation_quaternion = d.to_track_quat("Z", "Y"); k = 1.3 * (1 - (u / T) ** 2); o.scale = (k, k, k * clamp(d.length / 7, .3, 2))
        fl = math.exp(-t * 7) if t > 0 else 0; setv("muzzle", 3.2 * fl + 0.); s.jl.data.energy = (420 * fl + 190 + 30 * math.sin(t * 40)) if t > 0 else 0
        for i, o in enumerate(s.sm): u = t * 1.1 - i * .06; o.location = HOLE + Vector((math.sin(i * 2.4) * (.3 + 1.6 * u), math.cos(i * 1.7) * .8 * u, .3 + 1.7 * u)) if 0 < u < 3.2 else (0, 0, -30); o.scale = (.25 + .85 * max(0, min(u, 3.2)),) * 3
        c = acc / tot if tot > 1e-4 else Vector((1, .7, .4)); c = c.lerp(Vector((1, .80, .55)), .30); 
        for l, k in zip(s.L, (900, 1500)): l.data.color = tuple(c); l.data.energy = k * min(1.7, tot)
def words3d():
    """HAPPY NEW YEAR 2027 in thick bevelled gold."""
    g = NG("goldtxt", .16, 1, coat=.4); m = g.done((1., .47, .065), None, (1., .40, .05), .16); L = []
    for s_, z, sz in (("HAPPY", 9.95, 1.30), ("NEW YEAR", 8.76, 1.08), ("2027", 7.46, 1.46)):
        o = text(s_, m, sz, font="caption.ttf", ext=.15); o.data.bevel_depth = .035; o.data.bevel_resolution = 2; o = tomesh(o); e = anim(empty(None, (.15, .6, z))); o.parent = e; o.rotation_euler = (pi / 2 + .02, 0, 0); o.location = (0, 0, 0); L.append(e)
    return L
def back(k): k = clamp(k) - 1; return 1 + 2.4 * k ** 3 + 1.4 * k ** 2
def base_(names): sq = square(); return sq, Crowd(names)
def nearsnow(cam, tgt, n=70, seed=5, d=(.9, 2.6)):
    """Big soft flakes right in front of the lens."""
    c, g = Vector(cam), Vector(tgt); z = (g - c).normalized(); lo = c + z * d[0]; w = 1.5; return Snow((lo.x - w, min(lo.y, (c + z * d[1]).y), lo.z - 2.2), (lo.x + w, max(lo.y, (c + z * d[1]).y) + .01, lo.z + 1.6), n, .0072, 1.15, 3, .3, seed, .5, 14)
ALL = ["teller", "shoemaker", "vicki", "wojtek", "cadet0", "cadet1", "captain", "swiss0", "swiss1", "emu", "digger", "runner", "beaver0", "beaver1", "beaver2", "inky", "whale"]
# ================================================================= 1  the plane
PLX, PLY = -2.8, -4.45
class Parked:
    """The aeroplane in the snow; the pilot stands in the roof hatch."""
    def __init__(s):
        s.p = Plane(rivets=True); s.c = who(["pilot"])["pilot"]; P = s.p.att; s.zt = Plane.WZ + .05 + .11; m = metal((.42, .42, .43), .3); tube(cloth("hatch", (.20, .070, .030), "leather"), [(.245 * math.cos(a), .36 + .215 * math.sin(a), s.zt + .010) for a in np.linspace(0, 6.283, 41)[:-1]], .034, P, closed=True, n=10); sn = snowmat()
        [patch(sn, lambda u, v, q=q: Vector((q * lerp(.42, 3.55, u), lerp(-.14, .92, v), Plane.WZ + .05 + .028 * lerp(.42, 3.55, u) + .118 * (1 - ((v - .35) / .75) ** 2) + .045 * math.sin(clamp(u, .03, .97) * pi) ** .3 * math.sin(clamp(v, .03, .97) * pi) ** .4 + .012 * math.sin(u * 25))), 40, 9, P) for q in (-1, 1)]
        gl = smat("fir", (.02, .085, .035), bump=(60, 1.)); wreath(0, 0, 0, .0001, None, P) if 0 else None; s.lamp = light("SPOT", (0, -1.75, 1.02), 0, (1, .84, .58), .06, target=(0, -8, .9), parent=P, spread=1.2)
        s.hz = s.zt + .02 - s.c.hipz; s.c.root.parent = P; [box(woodm((.36, .20, .095), 0), .46, .40, .115, P, (0, .36, s.hz - .062 - i * .125), None, .008) for i in range(7)]
    def pose(s, t, y, spin=0., rpm=0., hat=1., roll=0., pitch=0., yaw=0., px=PLX, **k):
        c = s.c; s.p.roll_ = -y / .30; s.p.pose((px, y, -.035), yaw, s.p.tp + pitch, roll, spin, rpm, 1., (0, 0), t); base = dict(loc=(0, .36, s.hz), lean=(s.p.tp * 1.0 * 0, 0, 0), mouth="flat", lid=.46 + blink(t, 1.05, 2.9), brow=-.1, br=t * 1.4); base.update(k); c.pose(**base); s.p.lampm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 14.; s.lamp.data.energy = 60
def headtop(c): return max(p.z for p in c.hv)
def s_plane():
    sq, cr = base_(ALL + ["jack", "ken", "keeperA", "keeperB"]); pk = Parked(); c = pk.c; cam = Cam(24, 0); cam.c.clip_start = .004; lv = leverbox(); W = cr.C["whale"]; ns = nearsnow((PLX, -7, 2.6), (0, 3, 2.4), 60); dt = pk.p.tp; tip = Matrix.Rotation(-dt, 3, "X") @ Vector((0, -1.70 - .21, 1.24)); Y1 = PLY; ny, nz_ = Y1 + tip.y, tip.z + .0095 - .035
    rs = np.random.RandomState(3); m = snowmat(); sp = [(anim(ball(m, 1, None, (0, 0, -9), n=7)), rs.uniform(0, .95), rs.choice((-1, 1)), rs.uniform(-1, 1, 3), rs.uniform(.012, .045)) for _ in range(150)]; pf = [(anim(ghost(ball(softm((.70, .76, .88), .24, 2.), 1, None, (0, 0, -9), n=14))), i * .045, (-1, 1)[i % 2], rs.uniform(-1, 1, 3)) for i in range(26)]; pile = [mound(PLX + q * 1.0, PLY - .36, .30, .20, .20, q + 3) for q in (-1, 1)]; [anim(o) for o in pile]; TS = .92
    def yof(t): q = clamp(t / TS); return Y1 + 5.4 * (1 - q) ** 2.2
    def f(t):
        sq(t, 0., -1.4 + t * .0); lv(.27); cr(t, at=(PLX, PLY, 2), face="smile", skip=("ken", "keeperA", "keeperB"), pos=dict(runner=(-7.4, 0), beaver0=(-2.6, 2.5, 1.0), beaver1=(-.8, 2., .8)))
        stand(cr.C["jack"], *P0["jack"], .25, tgt=(PLX, PLY, 0), mouth="flat", lid=0., brow=-.2)
        peek(cr.C["ken"], t); stand(cr.C["keeperA"], -6.9, 3.2, 1.1, mouth="flat", lid=blink(t, 1.9), L=(.18, -.12, .1)); stand(cr.C["keeperB"], -7.9, 3.6, -.6, mouth="o", mo=.6, brow=.6); [stickup(cr.C[n].wt, cr.C[n], "R") for n in ("keeperA", "keeperB")]
        W.pose(t, 0., (-.3, -.1), .30); y = yof(t); v = (yof(t - .02) - yof(t + .02)) / .04; k = math.exp(-max(0, t - TS) * 6) * (t > TS); shudder = .035 * k * math.sin((t - TS) * 26); slide = clamp(v / 6)
        # the hat: his right hand brings it from chest to head, calmly
        a, b = 1.12, 1.62; q = ss(a, b, t); rel = ss(b + .12, b + .42, t); M = lambda: wm(pk.p.att); H = Vector((0, .36 - .01, pk.hz + c.hipz + c.hc)); topz = headtop(c) + .035
        hp = Vector((-.16, .36 - .34, pk.hz + c.hipz + .22)).lerp(Vector((0, .36 - .005, pk.hz + c.hipz + c.hc + topz)), q) + Vector((0, -.16 * math.sin(q * pi), .05 * math.sin(q * pi)))
        grip_ = hp + Vector((-.050, -.010, .085)); rest = Vector((-.30, .36 - .25, pk.zt + .16)); g = grip_.lerp(rest, rel) + Vector((-.14 * math.sin(rel * pi), 0, 0)); pk.pose(t, y, spin=2.9 * (y - Y1) + pi / 2, rpm=clamp(v / 5) * 1., pitch=-.045 * slide + shudder, roll=.03 * math.sin(t * 19) * slide)
        A = M(); R3 = A.to_3x3(); hold(c, dict(R=(A @ g, R3 @ Vector((.45, -.25, .85 if rel < .5 else .1)).normalized(), R3 @ Vector((.9, .1, -.1)).normalized(), "card" if rel < .35 else "open")), loc=(0, .36, pk.hz), mouth="flat" if t < 1.75 else "smirk", lid=.46 + blink(t, 1.05, 2.35), brow=-.1 + .25 * ss(1.75, 1.95, t), br=t * 1.4, head=(.06 * shudder * 10, 0, 0), L=(.30, -.22, .10), gl="flat")
        # the cone is carried by the fingers, then sits on the hair
        c.ph.location = A @ (hp + (Vector((0, 0, 0)))); c.ph.rotation_mode = "QUATERNION"; c.ph.rotation_quaternion = A.to_quaternion() @ Euler((lerp(.10, .0, q), 0, 0)).to_quaternion(); T_ = min(t, TS)
        for o, t0, sd, r, s_ in sp:
            d = t - t0
            if d < 0 or t0 > TS or d > 1.1: o.location = (0, 0, -9); continue
            v0 = (yof(t0 - .02) - yof(t0 + .02)) / .04; p = Vector((PLX + sd * 1.0 + r[0] * .08, yof(t0) - .28, .06)) + Vector((sd * (.4 + .9 * abs(r[0])) * (.3 + v0 * .16), -v0 * (.55 + .30 * r[1]), 1.0 + v0 * .22 * (1 + r[2]))) * d - Vector((0, 0, 4.9 * d * d)); o.location = p if p.z > -.02 else (p.x, p.y, -9); o.scale = (s_,) * 3
        for o, t0, sd, r in pf: d = t - t0 * .9; o.location = (PLX + sd * (1.0 + (.2 + .4 * abs(r[0])) * d), yof(t0 * .9) - .15 - 1.6 * d * (1 - t0), .12 + .45 * d) if 0 < d < 1. else (0, 0, -9); o.scale = ((.12 + .55 * d) * (1 - max(0, d - .5) * 2),) * 3 if 0 < d < 1. else (0, 0, 0)
        for o in pile: o.location.y = y - .36
        z0 = Vector((PLX, ny - .010 - .0, nz_)); u1 = ss(.98, 1.42, t); u2 = ss(1.95, 3.05, t); pos = Vector((PLX, ny - .012, nz_)).lerp(Vector((PLX + .30, PLY - 2.75, 3.02)), u1) + Vector((0, -.55 * math.sin(u1 * pi), .10 * math.sin(u1 * pi))); pos = pos.lerp(Vector((PLX + 1.55, PLY - .55, 3.80)), u2); hd = Vector((PLX, PLY + .36, 3.18)); tg = Vector((PLX, 3., nz_ + .0)).lerp(hd, u1).lerp(Vector((.50, 5.5, 1.75)), u2); cam.at(pos, tg, None, t=t, shake=.010 * k, lens=lerp(lerp(21, 34, u1), 23, u2)); cam.o.location = pos if t < 1. else cam.o.location; ns(t)
    return f
def peek(c, t):
    """Ken behind the wall: only the bored eyes and the tiny hat."""
    zr = WZT - .10 - 1.33 + .03 * math.sin(t * 1.4); c.pose(loc=(-6.9, WY + .82, zr), rz=0, lid=.46, look=(.3 * math.sin(t), 0), mouth="flat", br=t)
LVX, LVY = -1.45, 1.12
def leverbox():
    """The lever swings from side to side, so the pull reads at a glance."""
    old = set(stage().objects); e = lever(LVX, LVY, .085, 1.10); new = [o for o in stage().objects if o not in old and o is not e and o.parent is None]
    for o in new: o.rotation_euler = (0, 0, pi / 2); o.location = (LVX + LVY, LVY - LVX, 0)
    wd = woodm((.23, .105, .045), 1); join([box(wd, .92, .58, .10, None, (LVX, LVY, .040), None, .01), box(paint((.60, .03, .02), .3, .4, .25), .30, .30, .24, None, (-.78, 1.50, .11), None, .015), box(gold(), .20, .012, .05, None, (-.78, 1.343, .16), None, .003), tube(cloth("fusec", (.62, .10, .05), "cotton", stripes=((.90, .84, .70), .05, .4)), [(-.78, 1.60, .15), (-.77, 1.69, .10), tuple(FUSE[0] + Vector((0, 0, .012)))], .0135, n=7)])
    def f(a): e.rotation_euler = (a, 0, pi / 2); return Matrix.Translation(e.location) @ Matrix.Rotation(pi / 2, 4, "Z") @ Matrix.Rotation(a, 4, "X")
    return f
# ================================================================= 2  Ken over the wall
def s_ken():
    sq, cr = base_(["ken", "keeperA", "keeperB", "swiss0", "swiss1", "beaver0"]); C = cr.C; k, a, b = C["ken"], C["keeperA"], C["keeperB"]; KX = -6.95; AX, AY, BX, BY = -8.02, 4.45, -5.84, 4.40; cr.br.side = .20; cam = Cam(31, 9.); ns = nearsnow((-8.3, -.6, 1.7), (-6.9, 5.5, 1.8), 34); G = Vector((0, 0, -.097)); pr = present(0, 0, -.17, .44, .40, .34, *PC[1]); e = anim(empty()); pr.parent = e; pr.location = (0, 0, -.17); m = snowmat(); rs = np.random.RandomState(4); cb = [(anim(ball(m, .012 + .022 * rs.rand(), None, (0, 0, -9), n=8)), rs.uniform(-1, 1, 3), (.10, .58, 1.12)[i % 3] + rs.uniform(0, .25)) for i in range(60)]
    def f(t):
        sq(t, 0., -1.2); ns(t); cr(t, at=(-7, 5, 1), skip=("ken", "keeperA", "keeperB"), T=3.2)
        # 1 he pulls himself up behind the wall, 2 crosses above the edge with his feet tucked in, 3 plops down on top; the body never enters the stone
        up_, go, sit = ss(.0, .62, t), ss(.56, 1.02, t), ss(.98, 1.22, t); st = .010 * math.sin(t * 25) * (1 - ss(.5, .7, t)); bob = .022 * math.exp(-max(0, t - 1.22) * 7) * math.sin((t - 1.22) * 18) * (t > 1.22); top = WZT + .005
        z = lerp(lerp(.74, 1.84, up_), 1.665, sit) + .05 * math.sin(go * pi); y = WY + lerp(1.02, .08, go); tk = ss(.42, .60, t); out_ = ss(.96, 1.24, t); ft = {}
        for q, sd in (("fL", 1), ("fR", -1)): w = Vector((sd * .24, .06, .02)).lerp(Vector((sd * .30, -.04, .30)), tk).lerp(Vector((sd * (.25 + .01 * sd), -.44, .135)), out_); ft[q] = (w.x, w.y, w.z, -.30 * out_)
        lk = kf(t, (0, -.35), (.5, .0), (1.25, 0), (1.42, -.45), (1.66, -.45), (1.86, .45)); pc = Vector((KX + .67, y - .18, z + .82 + st)); e.location = pc; e.rotation_euler = (.10, .20, -.25)
        hk = ss(.26, 1.10, t); S_ = Vector((KX - .415, y, z + .955)); E = Vector((KX - .68, WY + .38, top + .012)).lerp(Vector((KX - .74, WY + .06, top + .012)), hk) + Vector((-.16, -.10, .46)) * math.sin(hk * pi); far = (E - S_).length  # the hand holds the edge, swings over with him and plants itself beside him
        if far > .79: E = S_ + (E - S_) * (.79 / far)
        hold(k, dict(R=(E, (-.15, -1, -.05), (0, 0, -1), "flat", PALM(-1)), L=(pc + Vector((.10, -.235, -.05)), (-.80, -.10, -.35), (-.15, 1, .1), "hold", Vector((-.045, 0, -.085)))), loc=(KX, y, z + st + bob), lean=(lerp(.10, -.02, sit), 0, 0), hz=0, head=(lerp(.0, .10, sit), 0, lk * .75), look=(lk * .5, 0), lid=.44 + blink(t, .55, 1.56), brow=-.1, mouth="flat", br=t * 2, kn=((.7, -1., .5), (-.7, -1., .5)), pL=(1, .3, -.6), pR=(-1, .5, .1), **ft)
        for o, r, t0 in cb: d = t - t0; p = Vector((KX + r[0] * .75, WY - .14 - .30 * (1 + r[1]) * d, top - .05 + .6 * abs(r[2]) * d - 4.9 * d * d)); o.location = p if d > 0 and p.z > .15 else (0, 0, -9)
        w = shell_(a); ay = .06 * math.sin(t * 2.2); hd = Vector((AX, AY, 1.50)) + Vector((-.20, -.38, 0)); hold(a, dict(R=(hd, (.10, -.97, .20), (.95, .1, .1), "bar")), loc=(AX, AY, Zs), rz=-.35, fL=(w, 0, 0), fR=(-w, .04, 0), head=(-.02, 0, -.85 + ay), twist=-.2, look=(-.3, .05), lid=blink(t, .7), brow=.35, mouth="o" if (t * 4.3) % 1 < .5 else "flat", mo=.6, L=(.30, -.10, .06), br=t * 2); stickup(a.wt, a, "R")
        w = shell_(b); hold(b, dict(R=(Vector((BX, BY, 0)) + Vector((-.26, -.36, .92)), (.35, -.92, .1), (.92, .35, .1), "bar")), loc=(BX, BY, Zs), rz=.30, fL=(w, 0, 0), fR=(-w, 0, 0), head=(-.10, 0, .80 + .10 * math.sin(t * 2.6)), twist=.2, look=(.35, .05), lid=blink(t, 1.1), brow=.7, brang=-.3, mouth="o" if (t * 3.7 + .4) % 1 < .5 else "wavy", mo=.6, L=(.17, -.33, .60), gl="flat", aL=((-.9, -.3, .1), (0, -.1, -1)), br=t * 3); stickup(b.wt, b, "R")
        q = ss(0, 2., t); cam.at(lerp3((-8.05, -.35, 1.60), (-7.80, .45, 1.72), q), lerp3((-6.88, 5.5, 2.12), (-6.90, 5.5, 2.24), q), (KX, WY, 2.0), t=t)
    return f
# ================================================================= 3  the cake
CKY = 2.12
def robbers(C, t, x, d, wink=0., grin=1., yawA=-1.05, yawB=1.08, tip=1., y=CKY, headA=0., look=None):
    """A walks backwards, B forwards, the board between them; both on tiptoe."""
    A, B, ck = C["lead"], C["partner"], C["cake"]; zb = 1.03 + .012 * math.sin(d * 14); ck.location = (x, y, zb); ck.rotation_euler = (0, .02 * math.sin(d * 7), 0)
    for c, sd, dd in ((A, -1, -d), (B, 1, d)):
        w, sw = walkp(c, dd, .15, .10, bob=.02); tp = lambda F: (F[0], F[1], F[2] + .072 * tip, F[3] + .42 * tip); rz = -sd * pi / 2; X = x + sd * (.47 + (.37 if sd < 0 else .47)); ex = x + sd * .45; hh = {q: (Vector((ex, y + (s2 * -sd) * -.125 * -1, zb - .0185)), (-sd, 0, 0), (0, 0, 1), "flat", PALM(s2)) for q, s2 in (("L", 1), ("R", -1))}
        k = dict(loc=(X, y, Zs), rz=rz, fL=tp(w["fL"]), fR=tp(w["fR"]), hz=-.055 + .02 * abs(sw), lean=(.10, .02 * sw, 0), br=t * 2)
        if c is A: hold(A, hh, **k, head=(.02, 0, yawA), look=look or (-.10, 0), mouth="beam", mo=1, lid=.0 + blink(t, .5), lidl=None if wink < .01 else wink, brow=.45, brow2=None if wink < .01 else -.6 * wink + .3) if 0 else hold(A, hh, **k, head=(.02 + .05 * wink, .10 * wink, yawA), look=look or (-.10, 0), mouth="beam", lid=max(blink(t, .4), wink), lidl=blink(t, .4), brow=.45 - 1.0 * wink, brow2=.45 + .3 * wink)
        else: hold(B, hh, **k, head=(.06, 0, yawB), look=(.12, 0), mouth="smirk" if grin > .5 else "flat", lid=.50 + blink(t, 1.1), brow=-.35, brang=.12)
def s_cake():
    sq, cr = base_(["teller", "shoemaker", "vicki", "wojtek", "lead", "partner", "inky", "whale", "beaver1", "beaver2"]); C = cr.C; cam = Cam(29, 9.); ns = nearsnow((3.5, -2.6, 1.6), (3.4, 2, 1.4), 60)
    def f(t):
        sq(t, 0., -.8); ns(t); x = 4.10 - .52 * t; cr(t, at=(x, CKY, 1.3), face="flat", T=5.2, pos=dict(teller=(2.02, 4.85), shoemaker=(3.02, 4.82), vicki=(3.90, 4.80), wojtek=(5.45, 5.02), beaver1=(-.3, 0, 1.0), beaver2=(-.5, 2., .7))); C["whale"].pose(t, 0., (-.2, -.25), .35); wk = ss(1.22, 1.32, t) * (1 - ss(1.62, 1.74, t)); robbers(C, t, x, .52 * t, wk, yawA=-1.12 - .10 * ss(.9, 1.15, t)); b = C["cake"].location
        cam.at((lerp(3.75, 3.20, t / 2.1), -3.0, 1.95), (lerp(3.80, 3.22, t / 2.1), CKY, 1.68), (x - .8, CKY - .1, 1.7), t=t)
    return f
# ================================================================= 4  the lever, the fuse, the whale
def s_lever():
    sq, cr = base_(["jack", "cadet0", "cadet1", "captain", "whale", "beaver0", "beaver1", "teller", "runner", "shoemaker"]); C = cr.C; j = C["jack"]; lv = leverbox(); fu = Fuse(); light('AREA', (-2.9, -1.4, 1.5), 105, (1., .74, .46), 1.0, target=(-2.2, 1.4, 1.)); light('AREA', (-.6, 2.6, 2.4), 26, (.55, .72, 1.), .7, target=(-2.2, 1.5, 1.1)); cam = Cam(21.5, 9.); ns = nearsnow((-1.3, -1.9, 1.05), (-1., 3, 2.6), 60); T0, T1 = .22, .56
    def f(t):
        q = clamp((t - T0) / (T1 - T0)); q = q ** 1.7; a = lerp(.27, -.30, q) - .05 * math.exp(-max(0, t - T1) * 11) * math.sin((t - T1) * 40) * (t > T1); sp = clamp((t - .60) / .66); sq(t, 1.10 * sp ** .85 if t > .60 else 0., -.35); ns(t); L = lv(a); w = shell_(j); jx, jy, _ = *P0["jack"], 0; cr(t, at=(0, 9, 4) if t > .6 else (jx, jy, 1), joy=0, face="open" if t > .75 else "smile", T=7.4, skip=("jack",), pos=dict(runner=(-15.5, 0), cadet0=(.55, 3.5), cadet1=(1.25, 3.7), captain=(.95, 4.6), beaver1=(-1.2, -1., 1.6), beaver0=(-.8, 2., 1.0)))
        g = L @ Vector((0, 0, .90)); ax = L.to_3x3() @ Vector((0, 0, 1)); pd = Vector((1, .10, 0)); pd = (pd - ax * pd.dot(ax)).normalized(); fd = ax.cross(pd) * 1.; fd = fd if fd.y < 0 else -fd
        hold(j, dict(L=(g, fd, -pd if 0 else (-1) * pd * -1 if 0 else -Vector((1, 0, 0)), "bar")), loc=(jx, jy, Zs), rz=.10, fL=(w, -.03, 0), fR=(-w - .02, .10, 0), hz=-.02 - .02 * q, lean=(.06, lerp(.10, -.12, q), 0), hy=0, twist=lerp(.12, -.18, q), head=(lerp(-.10, .06, q), 0, lerp(-.10, .20, q)), look=(0, 0), lid=0., brow=-.55, brang=.20, mouth="flat", R=(-.24, -.02, .10), gr="fist", br=t * 1.5)
        on = t > .98; fu(t, max(.02, (t - .98) * 1.6), on); C["whale"].pose(t, 0., (-.35, 0), .30); q = ss(0, 1.37, t); cam.at(lerp3((-1.42, -1.50, 1.02), (-1.32, -1.78, 1.06), q), lerp3((-1.38, 3., 1.92), (-1.14, 3., 2.62), ss(.35, 1.1, t)), (jx, jy, 1), t=t, shake=.008 * math.exp(-max(0, t - T1) * 9) * (t > T1))
    return f
def crowd_all(): return ["jack", "ken", "keeperA", "keeperB", "lead", "partner"] + ALL
def stars_stand(C, t, **k):
    pass
def s_fuse():
    sq, cr = base_(["jack", "ken", "keeperA", "keeperB", "lead", "partner", "cadet0", "cadet1", "captain", "teller", "shoemaker", "vicki", "wojtek", "whale", "inky", "swiss0", "swiss1"]); C = cr.C; lv = leverbox(); fu = Fuse(); cam = Cam(19, 0); D0, D1 = 1.95, float(FL_[-1]); av = lambda a, b: sum((ext(x) for x in np.linspace(a, b, 9)), Vector((0, 0, 0))) / 9; ext = lambda x: fuseat(x) if x >= 0 else FUSE[0] + (FUSE[0] - FUSE[3]).normalized() * (-x)
    def dist(t): return lerp(D0, D1, clamp(t / 1.0) ** 1.12)
    def f(t):
        sq(t, 1.12, -.2); lv(-.30); d = dist(t); p = fuseat(d); cr(t, at=(p.x, p.y, 0), face="o", T=8.7, pos=dict(cadet0=(.38, 3.05), cadet1=(.42, 4.02), captain=(-.12, 4.75)), skip=("whale", "jack", "ken", "keeperA", "keeperB")); robbers(C, t, 3.25, 0, 0, yawA=-.5, yawB=.6, tip=0, headA=.4); fu(t, d, True, 3)
        w = P0["ken"]; stand(C["jack"], *P0["jack"], .9, tgt=(p.x, p.y, 0), mouth="flat", brow=-.5, lid=0.); stand(C["ken"], w[0], w[1] - .10, .3, tgt=(p.x, p.y, 0), mouth="flat", lid=.42); stand(C["keeperA"], P0["keeperA"][0] - .15, P0["keeperA"][1] - .15, .5, tgt=(p.x, p.y, 0), mouth="o"); stand(C["keeperB"], P0["keeperB"][0] + .2, P0["keeperB"][1] - .05, .3, tgt=(p.x, p.y, 0), mouth="o"); [stickup(C[n].wt, C[n], "R") for n in ("keeperA", "keeperB")]
        C["whale"].pose(t, 0., (lerp(-.5, 0, t), -.35), .22); e = ss(.55, 1.05, t); c0 = av(d - 3.2, d - .5); c1 = av(d + .4, d + 3.6); c0 = c0 + Vector((.10 + .75 * e, -.35 * e, 0)); cam.at((c0.x, c0.y, .40 + .55 * e), (lerp(c1.x, 4.35, e), lerp(c1.y, 9.4, e), lerp(.55, 1.45, e)), None, t=t, shake=.006)
    return f
def s_whale():
    sq, cr = base_(["whale", "teller", "shoemaker", "vicki", "wojtek", "lead", "partner", "inky", "ken", "keeperA", "beaver1", "beaver2"]); C = cr.C; cam = Cam(31, 9.); ns = nearsnow((3.7, -1.2, 1.9), (4.3, 9, 1.8), 50); WP = (4.35, 9.0); side = dict(teller=-1, shoemaker=-1, vicki=1, wojtek=1); light('AREA', (3.2, 4.6, 4.6), 150, (1., .74, .46), 1.6, target=(4.4, 9.4, 1.6)); fe = [anim(ghost(ball(softm((.60, .62, .72), .22, 2.), 1, None, (0, 0, -9), n=12))) for _ in range(7)]
    def f(t):
        sq(t, 1.12, -.08); ns(t); k = ss(.08, .62, t); cr(t, turn=((*WP, 0), k, side), face="flat", T=9.8, skip=("ken", "keeperA"), pos=dict(teller=(1.95, 4.75), shoemaker=(2.85, 4.8), vicki=(5.72, 4.75), wojtek=(6.75, 5.1), beaver1=(-1.0, 1., .9), beaver2=(.8, 2.0, 1.5)))
        A, B = C["lead"], C["partner"]; ck = C["cake"]; robbers(C, t, 4.02, 0., 0., yawA=lerp(.10, 1.15, k), yawB=lerp(-.10, -1.10, k), tip=0, y=2.05, look=(.2 * k, 0))
        for n, x, y, s_ in (("ken", 2.35, 1.35, 1), ("keeperA", 5.75, 1.75, -1)): full = towards((x, y, 0), (*WP, 0)); tw = s_ * .95 * k; stand(C[n], x, y, full - s_ * .95, twist=tw * .38, head=(-.05, 0, tw * .62 - s_ * .25 * (1 - k)), mouth="flat", lid=.42 if n == "ken" else 0.)
        stickup(C["keeperA"].wt, C["keeperA"], "R"); sm = back((t - .66) / .24) if t > .66 else 0.; C["whale"].pose(t, clamp(sm, 0, 1.06), (0, lerp(-.30, -.10, ss(.3, .55, t))), lerp(.34, .06, ss(.5, .75, t)))
        for i, o in enumerate(fe): u = t * .8 + i * .12; o.location = Vector((4.25 + .05 * math.sin(i * 3), 8.75, .05 + .55 * u)); o.scale = (.03 + .12 * u,) * 3
        q = ss(0, 1.12, t); cam.at(lerp3((3.85, -2.35, 2.15), (3.98, -1.85, 2.05), q), lerp3((4.20, 9., 1.72), (4.25, 9., 1.80), q), (4.35, 9.2, 1.8), t=t)
    return f
# ================================================================= 5  boom
def hug(C, t, J=1.):
    """Ken squeezes both keepers; they did not see it coming."""
    k, a, b = C["ken"], C["keeperA"], C["keeperB"]; kx, ky = P0["ken"]; sway_ = .035 * math.sin(t * 5.2); ax, ay = kx - .76, ky - .02; bx, by = kx + .93, ky - .02
    wa, wb = shell_(a), shell_(b); a.pose(loc=(ax, ay, Zs), rz=.05, lean=(0, .07 + sway_, 0), fL=(wa, 0, 0), fR=(-wa, 0, 0), hz=-.02, L=(.12, -.24, .20), R=(-.18, -.22, .16), gl="open", gr="fist", head=(-.05, .12 + sway_, .10), look=(.10, .05), mouth="beam", brow=.8, brang=-.3, lid=blink(t, .9, 2.1), br=t * 3); stickup(a.wt, a, "R")
    b.pose(loc=(bx, by, Zs), rz=-.05, lean=(0, -.07 + sway_, 0), fL=(wb, 0, 0), fR=(-wb, 0, 0), hz=-.02, R=(-.13, -.42, .12), L=(.42 + .04 * math.sin(t * 9), -.12, .62), gl="wide", gr="fist", head=(-.10, -.12 + sway_, -.10), mouth="laugh", brow=.8, lid=blink(t, 1.3, 2.6), br=t * 3); stickup(b.wt, b, "R")
    z = lambda c, h: Zs + c.hipz + c.shz + h; H = dict(R=(Vector((ax - .175, ay - .075, z(a, -.10))), (.25, -.88, -.30), (.75, .55, -.1), "hold", Vector((-.040, 0, -.075)) * 1), L=(Vector((bx + .23, by - .17, z(b, .015))), (-.10, -.92, -.35), (-.35, .55, -.75), "hold", Vector((.040, 0, -.075)) * -1)); wk = shell_(k); hold(k, H, loc=(kx, ky + .05, Zs), rz=0, lean=(0, sway_, 0), fL=(wk, 0, 0), fR=(-wk, 0, 0), head=(-.06, .05 * math.sin(t * 2.6), 0), look=(0, .02), lid=.44 + blink(t, 1.7), brow=.1, mouth="smile", pL=(.3, 1, .2), pR=(-.3, 1, .2), br=t * 2)
def wearhat(c): c.root.parent = None; ANIM.discard(c.ph); c.ph.parent = c.head; c.ph.rotation_mode = 'XYZ'; c.ph.location = (0, .0, headtop(c) + .030); c.ph.rotation_euler = (0, .10, 0)
def s_boom(world=False):
    sq, cr = base_(crowd_all()); C = cr.C; pk = Parked(); pl = pk.c; wearhat(pl); lv = leverbox(); fw = Fireworks(); TX_ = words3d(); cam = Cam(27, 0); ns = Snow((-3.5, -8.2, 1.0), (3.8, -5.6, 8.), 130, .010, 1.1, 3, .3, 6, .5, 12); j = C["jack"]
    hv = lambda t: .36 * max(0., t - 2.6)
    def f(t):
        sq(t, 1.12, .02 + t * .004); ns(t); fw(t + .02); lv(-.30); J = ss(.05, .40, t); cr(t, joy=J, at=(0, -12, 4), T=11., skip=("whale", "jack", "ken", "keeperA", "keeperB"), pos=dict(runner=(-26.4, 0), beaver0=(1.0, .6, 3.0 + hv(t)), beaver1=(-6.2, -1.6, 2.6 + hv(t)), beaver2=(-1.0, -.4, 2.8 + hv(t)), cadet0=(-1.55, 3.55), cadet1=(-.62, 3.35), captain=(-1.12, 4.45), swiss0=(-3.60, 4.35), swiss1=(-2.62, 4.42), emu=(-3.45, 2.30), digger=(-4.15, 3.05)))
        C["whale"].pose(t, 1.02, (-.25 * ss(.8, 1.5, t), 0), .04 + blink(t, 1.6)); robbers(C, t, 3.35, 0., wink=ss(1.9, 2.0, t) * (1 - ss(2.35, 2.5, t)), yawA=-1.50, yawB=.80, tip=0, y=1.95); hug(C, t)
        nd = .30 * math.exp(-((t - 2.05) / .13) ** 2); stand(j, *P0["jack"], .15, mouth="flat", lid=0., brow=-.5, brang=.18, head=(nd, 0, 0), L=(.05, .30, .08) if 0 else (.24, -.04, .06), R=(-.24, -.04, .06), gl="fist", gr="fist")
        wv = math.sin(t * 8.5); c = pl; pk.pose(t, -4.8, pi / 2, 0., px=-6.6); w = shell_(c); c.pose(loc=(-2.82, -.15, Zs), rz=.22, fL=(w, 0, 0), fR=(-w, .02, 0), hz=-.012 - .02 * abs(wv) * J, mouth="smile", lid=.44 + blink(t, 1.2), brow=.2, head=(-.10, .05 * wv, .05), R=(-.52 + .05 * wv, -.10, lerp(.1, .71, J)), gr="wide", L=(.24, -.03, .02), gl="flat")
        for i, (e, t0) in enumerate(zip(TX_, (.16, .42, .74))): q = clamp((t - t0) / .34); s_ = max(.001, back(q)) if t > t0 else 0.; e.scale = (s_,) * 3; e.rotation_euler = (.35 * (1 - ss(0, 1, q)), 0, .02 * math.sin(t * 1.4 + i)); e.location.y = .6 + 1.4 * (1 - ss(0, 1, q))
        q = ss(-.25, 2.15, t); cam.at(lerp3((.75, -3.3, 1.75), (.15, -9.35, 4.42), q), lerp3((.55, 3., 2.05), (.05, 6., 6.10), q), None, t=t, shake=.05 * math.exp(-t * 6), lens=lerp(27, 25.5, q))
    f.pl, f.cam = pl, cam; return f
TALK = json.load(open(os.path.join(HERE, "../audio/talk.json"))); WORDS = json.load(open(os.path.join(HERE, "../audio/words.json")))
def s_world():
    """The pilot wishes a happy new year in five languages, Jack stands next to him and does not blink; then back to the whole square."""
    global BURST; b0 = BURST; BURST = b0 + [(t0 + 2.85 * k, *r) for k in (1, 2, 3) for t0, *r in b0 if t0 + 2.85 * k < 10.0]; fb = s_boom(True); BURST = b0; c, cam = fb.pl, fb.cam; T0 = dict((n, a) for n, a, _ in CUT)["world"]; light("AREA", (-3.6, -3.4, 2.6), 60, (1., .78, .54), 1.3, target=(-2.8, -.15, 1.5))
    st = [w["s"] - T0 for w in WORDS if w["t"] in ("¡Feliz", "С", "Frohes", "Bonne", "Buon")]; ed = [w["e"] - T0 for w in WORDS if w["t"] == "Anno!"][0]
    UP, DN = (.46, -.14, .72), (.25, -.04, .02); m_ = lambda p: (-p[0], p[1], p[2])
    PL = [(st[0], UP), (st[1], DN), (st[2], (.25, -.02, .04)), (st[3], (.42, -.26, .44)), (st[4], (.17, -.40, .36)), (ed + .15, DN)]; PR = [(st[0], m_(UP)), (st[1], (-.03, -.27, .27)), (st[2], (-.40, -.17, .80)), (st[3], (-.42, -.26, .44)), (st[4], (-.17, -.40, .40)), (ed + .15, (-.52, -.10, .71))]
    GL = ["wide", "open", "fist", "wide", "pinch", "flat"]; GR = ["wide", "flat", "flat", "wide", "pinch", "wide"]; HY = [.0, .10, -.02, .14, -.12, .05]; HX = [-.10, .06, -.06, -.04, -.02, -.08]
    def at_(K, t):  # each gesture is reached a little before its words
        v = K[0][1]
        for (a, p), (b, q) in zip(K, K[1:]): v = lerp3(v, q, ss(b - .20, b + .06, t))
        return v
    def f(t):
        fb(t + 2.6); k = max([0] + [i for i, x in enumerate(st + [ed + .15]) if t >= x - .07]); i = int(round((t + T0 - TALK["start"]) * 24)); E_ = TALK["env"]; e = E_[i] if 0 <= i < len(E_) else 0.; w = shell_(c); bt = .5 + .5 * math.sin(t * 9); L, R = at_(PL, t), at_(PR, t)
        if k == 5: R = (R[0] + .05 * math.sin(t * 8.5), R[1], R[2])
        if k == 4: L, R = (L[0], L[1], L[2] + .05 * math.sin(t * 15)), (R[0], R[1], R[2] + .05 * math.sin(t * 15))
        mth = "smile" if e < .13 else "o" if (i // 3) % 4 == 1 else "open"
        c.pose(loc=(-2.82, -.15, Zs), rz=.22, fL=(w, 0, 0), fR=(-w, .02, 0), hz=-.014 - .014 * e, lean=(.02, .03 * math.sin(t * 2.3), 0), mouth=mth, mo=clamp(.45 + .60 * e, .4, 1.), lid=.34 + blink(t, .95, 2.75, 4.35, 6.4), brow=.25 + .45 * e, head=(sum(HX[j] * (1 if j == k else 0) for j in range(6)) * .8 - .05 * e, .05 * math.sin(t * 3.1), at_([(x, (v, 0, 0)) for x, v in zip(st + [ed + .15], HY)], t)[0]), look=(0, 0), L=L, R=R, gl=GL[k], gr=GR[k], br=t * 2)
        q = ss(ed - .25, ed + 1.05, t); d = t / 6.; a, g = (-2.46 + .08 * d, -2.86 + .28 * d, 1.52), (-2.52 + .02 * d, 1.5, 1.66); cam.c.dof.use_dof = False; cam.at(lerp3(a, (.15, -9.35, 4.42), q), lerp3(g, (.05, 6., 6.10), q), None, t=t, lens=lerp(30, 25.5, q))
    return f
def s_wend():
    """Last 40 frames of the greeting: the flight back to the whole square, under a clear sky with fresh snow."""
    f0 = s_world(); hi = [Snow((-9, -7, 7), (9, 12, 21), 2600, .016, 1.0, 5, .30, 11, .35), Snow((-4, -8.4, 5.), (4, -5.4, 13.), 170, .010, 1.1, 3, .3, 12, .5, 12)]; T0 = 140 / 24
    def f(t): f0(t + T0); [h(t + T0 + 2.6) for h in hi]
    return f
def s_cover():
    """Group photo."""
    sq, cr = base_(crowd_all()); C = cr.C; pk = Parked(); wearhat(pk.c); lv = leverbox(); fw = Fireworks(); TX_ = words3d(); cam = Cam(27, 0); j = C["jack"]
    def f(t):
        t = 1.36; sq(t, 1.12, .02); fw(t); lv(-.30); cr(t, joy=1., at=(0, -8, 3), T=11., skip=("whale", "jack", "ken", "keeperA", "keeperB"), pos=dict(runner=(-27.5, 0), beaver0=(1.7, .2, 2.7), beaver1=(-6.4, -1.6, 3.0), beaver2=(-2.4, -.4, 2.3), cadet0=(-1.55, 3.35), cadet1=(-.72, 3.20), captain=(-1.12, 4.25), emu=(-3.55, 2.60), digger=(-4.25, 3.35)))
        C["whale"].pose(t, 1.02, (-.22, 0), .04); robbers(C, t, 2.72, 0., wink=1., yawA=-1.60, yawB=.85, tip=0, y=1.75); hug(C, t); stand(j, *P0["jack"], .15, mouth="flat", lid=0., brow=-.5, brang=.18, L=(.24, -.04, .06), R=(-.24, -.04, .06), gl="fist", gr="fist")
        c = pk.c; pk.pose(t, -1.9, pi / 2, 0., px=-7.6); w = shell_(c); c.pose(loc=(-2.42, .05, Zs), rz=.18, fL=(w, 0, 0), fR=(-w, .02, 0), mouth='smile', lid=.44, brow=.2, head=(-.06, .05, .05), R=(-.52, -.10, .71), gr='wide', L=(.24, -.03, .02), gl='flat'); [(setattr(e, 'location', (.12, .6, z)), setattr(e, 'scale', (1.02,) * 3)) for e, z in zip(TX_, (8.86, 7.62, 6.27))]; cam.at((.10, -8.7, 3.25), (.10, 6., 4.95), None, t=0, lens=27)
    return f
SHOTS = {n: ((a, b), globals()["s_" + n]) for n, a, b in CUT}; SHOTS["cover"] = ((0, .1), s_cover)
SHOTS["wend"] = ((0, 40 / 24), s_wend); MB["wend"] = .2
