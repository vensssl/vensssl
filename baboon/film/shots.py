"""Every shot: build() returns f(t), t in seconds from the start of that shot.  CUT = the edit, taken from the real narration (source seconds / TEMPO)."""
from stage import *
FPS, TEMPO = 24, 1.08
SRC = [("hook", 0), ("station", 4.30), ("market", 10.20), ("whis", 12.44), ("ear", 13.84), ("pull", 14.50), ("roll", 15.70), ("lady", 16.96), ("glass", 18.40), ("moan", 20.42), ("boss", 21.92), ("capfix", 23.86), ("w1", 24.52), ("l1", 25.30), ("w2", 26.08), ("l2", 26.90), ("peach", 27.62), ("stare", 29.32), ("shake", 30.76), ("coins", 31.88), ("beer", 33.14), ("stamp", 34.46), ("years", 35.16), ("zero", 38.50), ("octo", 39.98), ("end", 44.45)]
_f = [round(x / TEMPO * FPS) / FPS for _, x in SRC]; CUT = [(n, a, b) for (n, _), a, b in zip(SRC, _f, _f[1:])]
MB = dict(hook=.5, whis=.4, roll=.22, years=.4)
straight = lambda s: (0., s)
def bounce(loc, tgt, e=40, col=(1, .84, .64), size=1.6): return light("AREA", loc, e, col, size, target=tgt)
def s_hook():
    S = Station((-.78, -.56, .40)); k = jackb(); gale = Gale(k); tr = fulltrain(straight, 3); V = 7.6; TA = 1.17
    Sf = lambda t: (3.3 - V * t) if t < TA else (3.0 - 8.4 * (t - 1.92)); s1 = Smoke_(tr, lambda b: 3.3 - V * b, .55, 24, 60, ((-.5, .9),)); s2 = Smoke_(tr, lambda b: 3.0 - 8.4 * (b - 1.92), .60, 19, 46, (), seed=30); cam = Cam(22, 5.); bounce((-4.6, -1.0, 2.0), (-2, 0, 1.4), 34); wake = Steam(26, lambda b: (Vector((-.9, random.Random(int(b * 97)).uniform(-2., 3.), .35)), (-1.4, -3.5, .5)), 22, 1.1, .12, 1.0, .4, (-.4, -1.5, 0), 1.6, .30, tint=(1., .86, .70), seed=77, wisp=True, on=lambda b: 1. if b > 2.1 else 0.)
    def f(t):
        wind(t); S.motes(t); A = t < TA; tr.at(Sf(t), t); th = pullk(t, 1.62, 1.86); S.setpoints(ss(1.86, 1.98, t)); g = ss(2.05, 2.35, t) * (1 - .25 * ss(3.4, 3.98, t)); atpost(k, S, th, lean=(.02 - .05 * math.sin(clamp((t - 1.6) / .3) * pi), 0, 0), head=(-.03 + .012 * g * math.sin(t * 31), .02, .10), look=(.05, .01), lid=.30, brow=-.12, br=t * 1.6); gale(g * .95, (.10, -1., .12), t); [setattr(e, "rotation_euler", (.10 * g * math.sin(t * 40 + i), 0, -.35 * g)) for i, e in enumerate(k.ears_)]
        if A:
            w = ss(TA - .13, TA + .06, t); g0 = lerp(4.5, 2.05, ss(-.25, 1.15, t)); c0 = Vector((.34, Sf(t) - g0, lerp(.80, .92, t))); d = Euler((0, 0, w * 1.5)).to_matrix() @ Vector((-.075, 1, lerp(.215, .30, t))); cam.at(c0, c0 + d * 4, g0 + .2, .05, .020, t, 20)
        else:
            u = t - TA; w = 1 - ss(0, .20, u); q = ss(.55, 1.9, u); H = Vector((-2.17, .0, 1.40)); c0 = H + Vector(lerp3((-.86, -.20, .03), (-1.62, -.52, .10), q)); g_ = H + Vector(lerp3((0, 0, .02), (.1, .16, -.06), q)); d = Euler((0, 0, -w * 1.25)).to_matrix() @ (g_ - c0); cam.at(c0, c0 + d, (H + Vector((-.25, 0, 0)) - c0).length, 0, .010 * g, t, lerp(27, 27, q)); cam.c.dof.aperture_fstop = lerp(3.2, 5., q)
        (s1 if A else s2)(t, cam); [setattr(o, "scale", (0, 0, 0)) for st in (s2 if A else s1).c for o in st.o]; wake(t, cam)
    return f
def chair(x, y, z, rz):
    e = empty(None, (x, y, z), (0, 0, rz)); wd, wx = varnish((.27, .125, .055), 2, .4), varnish((.27, .125, .055), 0, .4); L = [box(wx, .52, .46, .045, None, (0, 0, .40), None, .016), box(wx, .50, .05, .12, None, (0, .235, .86), None, .02), box(wx, .50, .05, .09, None, (0, .225, .66), None, .02)] + [tube(wd, [(q * .22, .20, .40), (q * .235, .235, .95)], .022, n=10) for q in (-1, 1)] + [tube(wd, [(q * .20, a, .39), (q * .22, a * 1.12, .02)], .022, n=10) for q in (-1, 1) for a in (-.18, .18)] + [tube(wd, [(q * .21, -.19, .18), (q * .21, .19, .18)], .013, n=8) for q in (-1, 1)]; j = join(L); j.parent = e; return e
def s_station():
    S = Station((-.92, -.20, .22), 6.4, col=(1., .66, .36)); S.sm = signalman(); m = S.sm; X, Y = LEV.x + .12, LEV.y - .34; chair(X + .02, Y, .30, -pi / 2); tr = fulltrain(straight, 2, drv=False); sm = Smoke_(tr, lambda b: 24., .60, 7, 24, (), False, r1=2.2, a=.7); cam = Cam(26, 7); bounce((-5., -1.5, 1.8), (-2.2, 0, 1.2), 26); [S.pull(i, OUT) for i in range(5)]
    def f(t):
        wind(t); S.motes(t); tr.at(24., t, bump=0); tr_ = ss(2.0, 2.9, t) - .55 * ss(3.55, 3.85, t) + .62 * ss(4.0, 4.5, t); sh = .008 * math.sin(t * 46) * ss(2.7, 3.0, t); P1 = LP(0, OUT, .90) + Vector((.055, -.075, -.01)); P0 = Vector((X - .42, Y + .30, 1.02)); P_ = Vector(P0).lerp(P1, tr_) + Vector((sh, sh, sh * .5)); st = seat(m, .605, .34); hold(m, dict(R=(P_, (-.70, .70, .12), (0.1, -.2, -1), "wide", Vector((0, 0, -.13))), L=(Vector((X - .32, Y - .26, .30 + .575)), (-1, 0, -.15), (0, 0, -1), "flat", Vector((0, 0, -.05)))), loc=(X, Y, .30), rz=-pi / 2, lean=(.10 + .16 * tr_, -.10 - .22 * tr_, 0), head=(.0, .10 * tr_, -.30 - .25 * tr_), look=(-.28, .02), brow=-.35 * tr_, brang=.20 * tr_, lid=.15 + .28 * tr_ + blink(t, 1.1, 3.7), mouth="grin" if 2.5 < t < 3.6 or t > 4.25 else "press", mo=.7, br=t * 3, **st)
        q = kf(t, (0, 0.), (3.1, .86), (5.5, 1.)); a = Vector((-9.6, -8.4, 7.6)); b = Vector((-4.55, -1.62, 1.62)); p = a.lerp(b, q) + Vector((-.6, .5, 0)) * math.sin(q * pi); cam.at(p, lerp3((-1.2, 5.5, .8), (X - .02, Y + .30, 1.24), ss(0, .95, q)), Vector((X, Y, 1.4)), t=t, lens=lerp(24, 31, q)); sm(t, cam)
    return f
def s_market():
    mo, hens = market(); k = jackb(); m = signalman(); ox = Ox(1.02); ct = anim(empty()); Wc = oxcart(ct); rp = Rope(); C = {n: XTRA[n]() for n in ("boy", "girl", "merchant", "xhosa", "boer", "fez", "redcoat", "granny")}; cam = Cam(30, 4.5); bounce((-1.8, -2.4, 2.4), (0, 1, 1.1), 30); V = 1.05
    PLACE = dict(boy=(-.36, .78, -1.02, 1.22), girl=(.30, .66, 1.10, 1.28), xhosa=(-.52, 1.42, -1.10, 2.22), boer=(.46, 1.62, 1.02, 2.72), redcoat=(-1.34, 2.55, -1.42, 3.20), fez=(1.02, 3.05, 1.32, 3.50), granny=(-1.06, .30, -1.24, .50)); FACE = dict(boy=dict(mouth="o", brow=.9), girl=dict(mouth="open", brow=.8), xhosa=dict(mouth="smile", brow=.6), boer=dict(mouth="o", brow=.7), redcoat=dict(mouth="flat", brow=.9), fez=dict(mouth="o", brow=.7), granny=dict(mouth="o", mo=.7, brow=.8))
    def f(t):
        wind(t); mo(t); [h(t + 3) for h in hens]; jy = 3.55 - V * t + .0; d = V * t; w, sw = walkp(k, d + .3, .17, .06); nod = .30 * math.sin(clamp((t - 1.42) / .42) * pi); oy = jy + 2.05; ox.e.location = (.04, oy, 0); ox.walk(d, t); ct.location = (.04, oy + 1.86, 0); [setattr(a, "rotation_euler", (-d / r, 0, 0)) for a, r in Wc]
        hp = Vector((.26, jy + .16, .62)); hold(k, dict(L=(hp, (.25, .2, -1.), (-1, .1, 0), "bar")), loc=(0, jy, 0), rz=0, head=(nod * .9 - .02, 0, .0), look=(0, 0), lid=.25 + blink(t, .8) + .25 * (nod > .1), mouth="flat", br=t * 2, R=(-(k.wide - .01), -.05 + .12 * sw, k.shz - .50), **w); rp(hp, wm(ox.h) @ Vector((0, -.33, -.18)), .07)
        for i, (n, (x0, y0, x1, y1)) in enumerate(PLACE.items()): q = ss(.02 + .05 * i, .55 + .05 * i, t); p = (lerp(x0, x1, q), lerp(y0, y1, q), 0); ww = {} if q in (0, 1) else walkp(C[n], q * .8, .16)[0]; stare(C[n], p, (0, jy, 0), t, i, 1. if y1 > 1.8 else .85, **{**FACE[n], **{a: b for a, b in ww.items() if a in ("fL", "fR")}})
        C["merchant"].pose(loc=(2.12, 3.05, 0), rz=-.9, mouth="laugh" if t > .5 else "smile", brow=.6, head=(0, 0, -.2), br=t * 2); jw = ss(.45, .72, t); m.pose(loc=(.90, .30, 0), rz=-2.05, head=(-.06 * jw, 0, .25), look=(.12, 0), lid=0, brow=.2 + 1.0 * jw, mouth="press" if jw < .3 else "open", mo=.6 + .75 * jw, br=t * 2, lean=(-.05 * jw, 0, 0))
        q = ss(.80, 1.75, t); cam.at(lerp3((-.22, -2.50, 1.38), (-.10, .10, 1.13), q), lerp3((.10, .9, 1.20), (0, jy, 1.05), ss(.5, 1.4, t)), lerp((Vector((.5, 0, 1.5)) - Vector((-.12, -2.35, 1.42))).length, max(.6, jy - .30 - .10), ss(.62, 1.15, t)), t=t, lens=lerp(27, 33, q))
    return f
def s_whis():
    S = Station((.80, -.52, .40)); tr = fulltrain(straight, 3, (("fez", 0, 1, 1), ("granny", 0, 3, 1), ("boer", 1, 2, 1))); V = 7.; Sf = lambda t: 8.2 - V * t; sm = Smoke_(tr, Sf, .55, 19, 48, ((.10, 1.05),), side=1); cam = Cam(28, 5.6)
    def f(t):
        wind(t); y = Sf(t); tr.at(y, t); S.setpoints(1); q = ss(0, 1.3, t); cam.at((lerp(2.75, 2.15, q), y - lerp(1.5, 3.4, q), lerp(2.85, .80, q)), lerp3((.1, y + 2.4, 2.72), (.05, y + 1.5, 1.85), q), (0, y + 1.2, 2), t=t, shake=.014, lens=lerp(33, 25, q)); sm(t, cam)
    return f
def s_ear():
    S = Station(); k = jackb(); cam = Cam(44, 2.6); bounce((-3.8, -1.4, 1.9), (-2.1, 0, 1.4), 26)
    def f(t):
        wind(t); S.motes(t); tw = lambda a: math.exp(-max(0, t - a) * 9) * math.sin(max(0, t - a) * 46) * (t > a); atpost(k, S, OUT, head=(0, 0, .06 + .10 * ss(.25, .42, t)), look=(lerp(0, .30, ss(.24, .34, t)), .02), lid=.30, brow=-.1 + .35 * ss(.2, .3, t), br=t * 2); k.ears_[1].rotation_euler = (.5 * tw(.12), 0, .55 * tw(.12)); k.ears_[0].rotation_euler = (.5 * tw(.14), 0, -.55 * tw(.14)); H = headm(k) @ Vector((0, -.05, .03)); cam.at(H + Vector((-.90, -.86 + .05 * t, .10)), H + Vector((-.10, .02, .02)), H + Vector((-.12, -.10, 0)), t=t)
    return f
def s_pull():
    S = Station(); k = jackb(); cam = Cam(40, 3.2); bounce((-4.2, 1.6, 1.9), (-2.3, .5, 1.1), 24); T0 = .42
    def f(t):
        wind(t); S.motes(t); r = ss(.02, .22, t); th = pullk(t, T0, T0 + .20); g = LP(0, th); S.pull(0, th); S.setpoints(ss(T0 + .16, T0 + .26, t)); P_ = Vector((-2.38, .30, .98)).lerp(g, r); hold(k, dict(R=(P_, GF(th), MED, "hold" if t < .24 else "bar", gc(k, -1, "bar"))), loc=tuple(LEV), rz=-pi / 2, head=(.0, 0, .05), look=(.05, 0), lid=.3, mouth="flat", pR=(-1, .25, -.45), lean=(-.06 * math.sin(clamp((t - T0) / .3) * pi), 0, 0), br=t * 2); q = ss(.0, 1.1, t); cam.at(lerp3((-3.42, 1.02, 1.36), (-3.55, 1.12, 1.46), q), lerp3((-2.36, .44, 1.08), (-2.25, .30, 1.12), q), g, t=t, shake=.010 * (abs(t - T0 - .2) < .08))
    return f
def s_roll():
    S = Station((.80, -.52, .40), near=7); tr = fulltrain(straight, 2, drv=False); V = 6.4; Sf = lambda t: 5.5 - V * t; sm = Smoke_(tr, Sf, .6, 8, 14, (), False); cam = Cam(26, 5.); bounce((3., 1.4, .9), (.5, 3.6, .3), 28)
    def f(t):
        wind(t); y = Sf(t); tr.at(y, t); S.setpoints(ss(.05, .13, t)); cam.at((1.62, 2.05 - .1 * t, .40), (.22, 3.95 - .35 * t, .47), (.6, 3.4, .4), t=t, shake=.012 * ss(.1, .3, t)); sm(t, cam)
    return f
def ladyseat(c, t, **k): a = dict(loc=(.40, .50, 0), rz=.16, hz=.70 - c.hipz, br=t * 2); a.update(k); return a
def s_lady():
    go = compartment(); c = lady(); og = operaglass(); cam = Cam(36, 3.); light("AREA", (-.5, -1.1, 1.9), 9, (1., .86, .70), .6, target=(.45, .5, 1.6))
    def f(t):
        wind(t); go(t); u = ss(.35, .82, t); j = .006 * math.sin(t * 17); a = ladyseat(c, t, head=(-.03 - .05 * u, .02 + j, .22), look=(.18 * (1 - u), .02), lid=.42 - .2 * u, brow=.5 + .3 * u, R=(-.17, -.27, .20), mouth="press", lean=(.02 + .05 * u, 0, 0)); c.pose(**a); M = headm(c); ez = c.eyes["L"].location.z; E_ = M @ Vector((0, -c.D - .105, ez)); Dn = Vector((.42, -.06, 1.10)); G = Dn.lerp(E_, u); R = M.to_3x3(); hold(c, dict(L=(G + R @ Vector((.050, .0, -.012)), R @ Vector((-.18, -.15, 1.)), R @ Vector((-1., 0, -.1)), "hold", Vector((-.030, 0, -.075)))), pL=(.7, .2, -.9), **a); og.rotation_mode = "QUATERNION"; og.rotation_quaternion = R.to_quaternion(); og.location = G; [setattr(p, "rotation_euler", (.62 + .03 * math.sin(t * 6 + i), .03 * math.sin(t * 5 + i), p.rotation_euler.z)) for i, p in enumerate(c.plumes)]; anim(og)
        q = ss(0, 1.35, t); cam.at(lerp3((.02, -1.42, 1.62), (.05, -1.24, 1.64), q), (.44, .42, 1.74), M @ Vector((0, -.15, 0)), t=t)
    return f
def noneck(k):
    """He looks right round over his back: sink the bare neck peg into the shoulders so the ruff closes over it."""
    for o in k.root.children_recursive:
        if o.type != "MESH" or len(o.data.vertices) != 4144: continue
        V = o.data.vertices; z = min(v.co.z for v in V[4032:])
        for v in V[4032:]: v.co.z = z - .02
def s_glass():
    S = Station((-.55, .62, .42), crates=False); k = jackb(); m = signalman(); chair(-2.9, -.95, .30, -pi / 2 + .3); noneck(k); cam = Cam(70, 5.); bounce((.6, -1.6, 2.2), (-2, 0, 1.2), 90, (1., .82, .60), 1.4)
    def f(t):
        wind(t); S.motes(t); q = ss(.55, 1.25, t); m.pose(loc=(-2.88, -.95, .30), rz=-pi / 2 + .3, head=(.05, 0, .1), mouth="smile", br=t * 2, **seat(m, .605, .34)); S.pull(0, OUT); rz = -pi / 2 + .62 * q; hold(k, dict(R=(LP(0, OUT), GF(OUT), MED, "bar")), loc=tuple(LEV), rz=rz, twist=0., head=(-.02, 0, 0), lid=.3 + blink(t, .8), mouth="flat", br=t * 2); hd = lerp(0, 2.12, q); k.head.rotation_euler = (.02, 0, hd); [setattr(k.eyes[e], "rotation_euler", (0, 0, .10 * q)) for e in "LR"]; y = -1.5 + .16 * t; cam.at((2.25, y + .012 * math.sin(t * 9), 1.72 + .008 * math.sin(t * 13)), (-2.05, -.16, 1.20 + .02 * q), (-1.95, 0, 1.3), t=t, lens=lerp(62, 78, ss(.9, 1.7, t)))
    return f
def s_moan():
    go = compartment(); c = lady(); cam = Cam(46, 2.4); light("AREA", (-.3, -.8, 1.95), 7, (1., .84, .68), .5, target=(.45, .5, 1.6)); fe = feather(furm((.62, .10, .26), 1.25), .30, .034, .8, 5)
    def f(t):
        wind(t); go(t + 1); u = ss(.02, .20, t); a = ladyseat(c, t, rz=.10, head=(-.06 * u, .015 * math.sin(t * 26) * u, -.10), look=(.10, .0), lid=0, brow=.3 + 1.5 * u, brang=-.12 * u, mouth="o" if t < .55 else "open", mo=.8 + .5 * ss(.5, .7, t), lean=(-.04 * u, 0, 0), L=(.17, -.27, .20), R=(-.17, -.27, .20)); c.pose(**a); c.hatr.rotation_euler = (-.10 + .02 * math.sin(t * 24) * u, .10, 0); M = headm(c); c.lidbase = lerp(.34, -.12, u); z0 = M @ Vector((.085, -.34, .30)); q = max(0, t - .20); fe.location = z0 + Vector((.075 * math.sin(q * 5.2), -.02, -.34 * q - .05 * math.sin(q * 10.4) ** 2)); fe.rotation_euler = (1.35 + .3 * math.sin(q * 5), 1.2 + .8 * math.cos(q * 5.2), .3); cam.at(M @ Vector((-.06, -1.02 + .10 * ss(0, 1.4, t), .06)), M @ Vector((0, 0, .055)), M @ Vector((0, -.22, .03)), t=t)
    return f
def bosses(): return bossA(), bossB(), bossC()
def s_boss():
    S = Station((-.36, -.90, .26), 7.4, crates=False, col=(1., .68, .36)); A, B, C_ = bosses(); tr = fulltrain(straight, 2, drv=False); cam = Cam(27, 5.6); st = [Steam(30, lambda b, x=x, y=y: (Vector((x, y, .45)), (vx, .8, .25)), 13, 2.3, .22, 1.25, .30, (-.15, .35, 0), 1.6, .52, seed=i * 11, wisp=i % 2 == 0, tint=(1.05, .92, .78)) for i, (x, y, vx) in enumerate(((-1.2, -5.2, -1.5), (-1.2, -3.8, -1.2), (-4.9, -5.8, 1.2), (-3.0, -6.6, 0.)))]; bounce((-3.6, 1.2, 1.4), (-2.8, -2.5, 1.2), 90, (1., .80, .58)); V = .84; mp = clipboard(); wt = watch()
    def f(t):
        wind(t); tr.at(-9.5, 0, bump=0)
        for c, x, y0, h, sp in ((A, -2.80, -3.55, .20, 1.), (B, -3.64, -4.05, .28, 1.02), (C_, -1.86, -3.95, .15, 1.)):
            d = V * sp * min(t, 1.55); w, sw = walkp(c, d + .2 * h, h, .06); k = 1 - ss(1.45, 1.6, t); a = dict(loc=(x, y0 + d, .30), rz=pi, br=t * 2, **w); y = y0 + d
            if c is A: hold(c, dict(L=(Vector((x - .33, y + .52, 1.06)), (.5, .75, .1), (.2, 0, 1), "hold", Vector((-.03, 0, -.07)))), head=(.05, 0, .0), mouth="flat", brow=-.4, brang=.25, lid=.35, look=(0, .02), R=(-A.wide, -.02 + .1 * sw, .05), **a); wt.location = Vector((x - .33, y + .56, 1.10))
            elif c is B: P_ = Vector((x + .02, y + .27, 1.62)); hold(c, dict(L=(P_ + Vector((-.13, 0, -.06)), (.35, .1, 1), (1, 0, 0), "hold", Vector((-.03, 0, -.07)))), head=(.22, 0, 0), mouth="frown", brow=.4, look=(0, -.10), R=(-.12, -.27, .42), **a); mp.location = P_
            else: c.pose(head=(-.10, .03 * math.sin(t * 22), 0), mouth="wavy", brow=.7, brang=-.3, lid=0, **swing(c, sw), **a)
        cam.at((-2.74, .12 - .10 * t, .52), (-2.76, -3.2, 1.50 - .06 * t), Vector((-2.7, -3.2 + t, 1.3)), t=t, lens=25.5); [s(t, cam) for s in st]
    return f
def clipboard():
    e = anim(empty()); j = join([box(varnish((.30, .14, .06), 2, .4), .24, .014, .33, None, None, None, .006), box(mat("pap3", (.84, .79, .66), .85, vary=.3), .205, .006, .28, None, (0, .010, -.012), None, .001), box(bright(), .09, .022, .035, None, (0, .008, .155), None, .006)] + [box(mat("inkt", (.05, .035, .05), .8), .14, .001, .004, None, (0, .0135, .08 - i * .026), None, 0) for i in range(7)]); j.parent = e; e.rotation_euler = (-.35, 0, 0); return e
def watch(): e = anim(empty()); br = bright(); j = join([lathe(smoothprof([(.0005, -.010), (.040, -.009), (.046, 0), (.040, .009), (.0005, .009)], 4), br, 36), cyl(mat("dialw", (.90, .86, .74), .4, emit=.12), .037, .002, None, (0, 0, .0095), n=32), tube(mat("dialh", (.02, .02, .02), .5), [(0, 0, .013), (.012, .024, .013)], .002, n=5), tube(br, [(.012 * math.cos(a), .058 + .012 * math.sin(a), 0) for a in np.linspace(0, 6.283, 17)[:-1]], .003, closed=True, n=6)]); j.parent = e; e.rotation_euler = (-.9, 0, pi); return e
def s_capfix():
    S = Station(); k = jackb(); cam = Cam(36, 3.2); bounce((-4., -1.3, 1.9), (-2.1, 0, 1.4), 30)
    def f(t):
        wind(t); S.motes(t); u = ss(0, .14, t); tug = math.sin(clamp((t - .22) / .2) * pi); kw = dict(head=(.06 * tug - .02, 0, .0), look=(.0, .01), lid=.34, brow=-.2, br=t * 2, pL=(1, .2, -.4)); atpost(k, S, OUT, **kw); M = headm(k); P_ = M @ Vector((.130, -.278, .120)); R = M.to_3x3(); atpost(k, S, OUT, H=dict(L=(P_, R @ Vector((-.35, .1, 1.)), R @ Vector((-.6, .75, 0)), "hold", Vector((-.030, 0, -.085)))), **kw); k.hat.rotation_euler = (-.08 + .06 * tug, 0, 0); H = headm(k) @ Vector((0, -.12, .05)); cam.at(H + Vector((-1.02, -.10, -.10)), H + Vector((.0, .02, -.02)), H + Vector((-.15, 0, 0)), t=t)
    return f
def crewbehind(t, A, B, C_, n, look=None):
    """The bosses hang over his shoulder, closer each time (n = 0..1)."""
    p = LEV; tgt = look or (-2.2, .35, 1.3); e = lerp(.0, 1., n); ka = dict(br=t * 2)
    A.pose(loc=(-1.46 - .02 * e, -.95 + .02 * e, .30), rz=-1.25 - .15 * e, lean=(.05 + .20 * e, -.06 * e, 0), head=(.05, .03, -.10), look=(-.15, -.10), brow=-.2 + .5 * e, lid=.25 - .2 * e, mouth="flat" if n < .5 else "o", mo=.6, **ka)
    B.pose(loc=(-1.44 - .02 * e, .32, .30), rz=-1.70, lean=(.10 + .26 * e, 0, 0), head=(.30, 0, .10), look=(.05, -.22), brow=.3 + .5 * e, mouth="press" if n < .8 else "o", **ka)
    C_.pose(loc=(-2.42 + .02 * e, -1.50 + .04 * e, .30), rz=-2.35 + .5, lean=(.05 + .18 * e, 0, 0), head=(-.08, .02 * math.sin(t * 24), -.35), look=(-.25, .10), brow=.6 + .4 * e, brang=-.3, lid=0, mouth="wavy" if n < .6 else "o", mo=.8, **ka)
def lev_shot(n, i, T0, cx_, food=False):
    S = Station(crates=False); k = jackb(); A, B, C_ = bosses(); cam = Cam(27, 5.); bounce((-4.8, -1.0, 2.2), (-2., 0, 1.3), 55)
    if food: pc = peach()
    fall = Drops(7, lambda j, t: (lambda u: (HD @ Vector((.13 * (-1) ** j, -.25, .02 - .10 * u)) + Vector((0, 0, -1.6 * u * u)), 1.) if 0 < u < 1 else None)((t * 1.6 + j * .143) % 1.), .008, mat("sweatd", (.80, .90, .95), .05, trans=.6, coat=1)); HD = Matrix.Identity(4)
    def f(t):
        nonlocal HD
        wind(t); S.motes(t); th = pullk(t, T0, T0 + .16); S.setpoints(ss(T0 + .12, T0 + .2, t)); n_ = n + .12 * ss(T0, T0 + .3, t); crewbehind(t, A, B, C_, n_); kw = dict(head=(0, 0, .05), look=(.02, 0), lid=.32 + 0, br=t * 2)
        if food:
            ch = math.sin(t * 15) if t > .55 else 0; bite = math.sin(clamp((t - .30) / .3) * pi); kw.update(head=(.05 * bite, 0, .02), mouth="open" if .28 < t < .50 else ("press" if ch > 0 else "flat")); atpost(k, S, th, i, **kw); M = headm(k); P_ = M @ Vector((.20, -.30, -.36)).lerp(Vector((.055, -.500, -.205)), bite); atpost(k, S, th, i, H=dict(L=(P_, (-.30, .95, .10), (.15, .05, 1.), "peach")), pL=(1, .1, -.6), **kw); pc.location = P_
        else: atpost(k, S, th, i, **kw)
        HD = headm(C_); fall(t); q = ss(0, .8, t); cam.at(lerp3((-5.62 + .22 * n + cx_, -.84, 1.52), (-5.45 + .22 * n + cx_, -.80, 1.52), q), (-1.95, -.52, 1.42), (-2.2, 0, 1.4), t=t, shake=.010 * (abs(t - T0 - .16) < .07))
    return f
def peach():
    g = NG("peachm", .55, sheen=.8, sss=.15); c = g.mix(g.r(g.noise(2.6, 4), .38, .62), (.95, .36, .05), (.78, .06, .03)); g.bump(g.noise(120, 2), .1, .002); m = g.done(c); return anim(ball(m, .058, None, n=36, fn=lambda p: p * (1 - .10 * math.exp(-((p.x) / .010) ** 2) * (p.y < 0) - .22 * math.exp(-(p.x ** 2 + p.y ** 2) / .0003) * (p.z > 0))))
def s_l1(): return lev_shot(.15, 0, .16, 0)
def s_l2(): return lev_shot(.55, 0, .12, 0)
def s_peach(): Toon.grips = dict(peach=.054); return _peach()
def _peach():
    global grips; g0 = grips; import stage; gg = lambda **k: Toon.__dict__ and setattr(Toon, "grips", dict(peach=.054)); stage.grips = gg
    try: return lev_shot(1., 0, .42, .15, True)
    finally: stage.grips = g0; Toon.grips = {}
def s_w1():
    S = Station(); tr = fulltrain(straight, 1); V = 2.; Sf = lambda t: 1.2 - V * t; sm = Smoke_(tr, Sf, .55, 10, 26, ((.02, .62),), False, near=.72); cam = Cam(38, 4.)
    def f(t): wind(t); y = Sf(t); tr.at(y, t); w = Vector((.17, y + 2.72, 2.62)); cam.at(w + Vector((-1.75, -1.55, .28)), w + Vector((0, 0, .22)), w, t=t, shake=.012 * (t < .6)); sm(t, cam)
    return f
def s_w2():
    S = Station((.80, -.52, .40)); tr = fulltrain(straight, 2); V = 3.; Sf = lambda t: 2.2 - V * t; sm = Smoke_(tr, Sf, .55, 14, 34, ((.02, .62),), wind_=(-1.6, .2, 0)); cam = Cam(22, 5.)
    def f(t): wind(t); y = Sf(t); tr.at(y, t); cam.at((1.50, y - 1.9, .60), (.10, y + 1.7, 2.25), (0, y, 1.8), -.06, .014 * (t < .6), t); sm(t, cam)
    return f
def s_stare():
    S = Station(crates=False); k = jackb(); A, B, C_ = bosses(); cam = Cam(30, 5.); bounce((-4.8, -1.0, 2.2), (-2., 0, 1.3), 55)
    def f(t):
        wind(t); S.motes(t); a = kf(t, (0, 0.), (.25, 0.), (.45, 1.), (.85, 1.), (1.0, 0.)); b = kf(t, (0, 0.), (.45, 0.), (.65, 1.), (1.3, 1.)); ka = dict(br=t * 2); A.pose(loc=(-1.46, -.95, .30), rz=-1.45, head=(-.12 * a, 0, .62 * a), look=(.30 * a, .10 * a), brow=.2, lid=.15 + blink(t, .75), mouth="flat", **ka); B.pose(loc=(-1.44, .32, .30), rz=-1.62, head=(.22, 0, -.70 * b), look=(-.30 * b, -.15), brow=.5, mouth="flat", lid=.2 + blink(t, 1.0), **ka); C_.pose(loc=(-2.42, -1.50, .30), rz=-1.75, head=(-.22, 0, .30 * a), look=(.15, .16), brow=.8, brang=-.3, lid=blink(t, .3, .95), mouth="wavy", **ka); atpost(k, S, IN, head=(0, 0, .03), look=(0, 0), lid=.32 + blink(t, .9), br=t * 1.6, mouth="flat"); q = ss(0, 1.3, t); cam.at(lerp3((-5.5, -.70, 1.60), (-5.3, -.68, 1.60), q), (-1.8, -.55, 1.44), (-1.9, -.2, 1.5), t=t)
    return f
def s_shake():
    S = Station((-.62, -.70, .40), crates=False); k = jackb(); A, B, C_ = bosses(); cam = Cam(34, 4.); bounce((-4.6, -.6, 2.0), (-2.2, 0, 1.2), 50)
    def f(t):
        wind(t); S.motes(t); sh = .045 * math.sin(t * 2 * pi * 2.4) * ss(.12, .25, t); X = Vector((-2.02, -.67, 1.03 + sh)); k.pose; hold(k, dict(R=(X + Vector((0, .031, 0)), (.05, -1, .05), (1., 0, .0), "hold", Vector((.032, 0, -.062)))), loc=(-1.98, -.15, .30), rz=0, head=(-.16, 0, .05), look=(0, .12), lid=.30 + blink(t, .6), mouth="flat", brow=0, br=t * 2); hold(A, dict(R=(X - Vector((0, .031, 0)), (-.05, 1, -.05), (-1., 0, 0), "hold", Vector((.032, 0, -.062)))), loc=(-2.22, -1.39, .30), rz=pi + .45, lean=(.20 + .03 * sh, 0, 0), head=(.12, 0, -.05), look=(0, -.10), lid=.30, brow=-.1, brang=-.15, mouth="press", br=t * 2, L=(A.wide, -.05, .02)); B.pose(loc=(-1.50, -1.15, .30), rz=-1.35, head=(.28, 0, -.1), look=(0, -.2), brow=.5, mouth="smile", br=t * 2, L=(.09, .24, .12), R=(-.09, .24, .12)); C_.pose(loc=(-1.42, 1.9, .30), rz=-1.9, head=(-.05, 0, 0), brow=.9, lid=blink(t, .4), mouth="beam", br=t * 2); q = ss(0, 1., t); cam.at(lerp3((-5.35, -.76, 1.42), (-5.1, -.74, 1.40), q), (-2.1, -.72, 1.24), (-2.2, -.6, 1.3), t=t)
    return f
PO = (Vector((-3.95, -2.6, 1.24)), -pi / 2)
def pay():
    Toon.grips = dict(bott=.0405); import stage; g0 = stage.grips; stage.grips = lambda **k: setattr(Toon, "grips", dict(bott=.0405)); k = jackb(); stage.grips = g0; Toon.grips = {}
    S = Station((-.40, .70, .46)); o = empty(None, tuple(PO[0]), (0, 0, PO[1])); slip = paywindow(o); W = lambda x, y, z=0.: PO[0] + Euler((0, 0, PO[1])).to_matrix() @ Vector((x, y, z)); crate(*W(0, .62)[:2], .30, .6, .5, .36); light("SPOT", tuple(W(-.5, -1.3, 1.7)), 170, (1., .74, .46), .16, target=tuple(W(.0, .15, .1)), spread=1.15); light("AREA", tuple(W(.9, -1.3, .9)), 26, (1., .84, .66), .7, target=tuple(W(0, .5, .5))); lantern(*W(.98, -.18, 1.22), on=8., k=.9); R = Euler((0, 0, PO[1])).to_matrix(); J = dict(loc=tuple(W(0, .66)[:2]) + (.70,), rz=PO[1]); return S, k, o, W, R, J, slip
def clerkhand(b, W, R, x, y, t): hold(b, dict(R=(W(x, y, .028), R @ Vector((.12, 1, -.06)), R @ Vector((0, -.05, -1)), "flat", Vector((0, 0, -.125)))), loc=tuple(W(-.62, -.98)[:2]) + (.30,), rz=PO[1] + pi, lean=(.35, 0, 0), hz=-.48, head=(.2, 0, 0), pR=(1., .2, .6))
def s_coins():
    S, k, o, W, R, J, slip = pay(); b = bossB(); c = [coin(), coin()]; cam = Cam(34, 3.4)
    def f(t):
        wind(t); S.motes(t); s1, s2 = ss(.12, .48, t), ss(.52, .88, t); y1, y2 = lerp(-.24, .11, s1), lerp(-.24, -.01, s2); x2 = lerp(.0, -.123, ss(0, .4, s2)); hx = -.103 if t < .50 else lerp(-.103, x2 + .02, ss(.48, .54, t)); hy = y1 if t < .48 else (lerp(.11, -.24, ss(.48, .54, t)) if t < .54 else y2); clerkhand(b, W, R, hx - .02, hy - .055 - .22 * ss(.92, 1.1, t), t); c[0].location = W(-.123, y1, .0078); c[1].location = W(x2, y2, .0078); [setattr(q, "rotation_euler", (0, 0, PO[1] + .3 * i)) for i, q in enumerate(c)]; lk = ss(.2, .5, t); k.pose(head=(.24 * lk, 0, -.05), look=(-.05, -.20 * lk), lid=.22 + blink(t, .55), mouth="flat", brow=.1, br=t * 2, L=(.42, -.10, .10), R=(-.42, -.10, .10), **J); q = ss(0, 1.15, t); cam.at(W(*lerp3((.20, -1.42, .56), (.14, -1.24, .50), q)), W(-.02, .26, .25), W(0, .16, .2), t=t); cam.c.dof.aperture_fstop = 6.
    return f
def s_beer():
    S, k, o, W, R, J, slip = pay(); b = bossB(); bt = halfbeer(); c = [coin(), coin()]; cam = Cam(36, 4.4); [setattr(q, "location", W(-.123, y, .0078)) for q, y in zip(c, (.11, -.01))]
    def f(t):
        wind(t); S.motes(t); s1 = ss(.0, .24, t); g = ss(.26, .42, t); up = ss(.44, .76, t); y = lerp(-.22, .10, s1); P0 = Vector((.12, y, .109)); P1 = Vector((.06, -.01, .60)); tl = .22 * math.sin(clamp((t - .74) / .45) * 2 * pi); P_ = P0.lerp(P1, up); wp = W(*P_); kw = dict(head=(lerp(.24, -.02, up), .10 * tl * 2, .10 * up), look=(.08 * up, lerp(-.2, .02, up)), lid=lerp(.22, .46, up), brow=-.2 * up, brow2=.8 * up, mouth="flat", br=t * 2, R=(-.42, -.10, .10), pL=(1, .1, -.7)); hw = W(*Vector((.30, .30, .14)).lerp(P_ + Vector((0, 0, -.068)), g)); hold(k, dict(L=(hw, R @ Vector((-.15, -1, .05)), R @ Vector((-1, .15, 0)), "bott" if t > .38 else "hold", gc(k, 1, "bott"))), **kw, **J); clerkhand(b, W, R, .02, y - .16 - .4 * ss(.26, .5, t), t); bt.rotation_mode = "QUATERNION"; bt.rotation_quaternion = (Euler((0, tl, 0)).to_matrix().to_quaternion()) if 0 else (R @ Euler((0, tl, 0)).to_matrix()).to_quaternion(); bt.location = wp; q = ss(0, 1.2, t); cam.at(W(*lerp3((.16, -1.28, .52), (.12, -1.05, .60), q)), W(.0, .34, lerp(.36, .50, q)), W(.04, .2, .4), t=t)
    return f
def s_stamp():
    S, k, o, W, R, J, slip = pay(); bt = halfbeer(); bt.location = W(.30, .12, .109); bt.rotation_euler = (0, 0, PO[1] + .2); tp = thumbprint(); anim(tp); c = [coin(), coin()]; [setattr(q, "location", W(-.123, y, .0078)) for q, y in zip(c, (.11, -.01))]; cam = Cam(40, 4.4)
    def f(t):
        wind(t); d = ss(.05, .20, t) - ss(.34, .5, t); P_ = Vector((.10, .20, .16)).lerp(Vector((.080, .035, .070)), d); hold(k, dict(R=(W(*P_), R @ Vector((.55, -.80, -.30)), R @ Vector((.35, .15, -1.)), "fist", Vector((.028, -.052, -.075)))), head=(.30, 0, -.04), look=(-.03, -.22), lid=.25, mouth="press", br=t * 2, L=(.42, -.08, .06), pR=(-1, .3, .3), **J); on = t > .20; tp.location = W(.080, .035, .0085) if on else (0, 0, -9); tp.rotation_euler = (0, 0, PO[1] + .3); cam.at(W(.10, -.92 + .06 * t, .66), W(.03, .12, .14), W(.08, -.02, .02), t=t, shake=.008 * (abs(t - .2) < .05)); cam.c.dof.aperture_fstop = 5.6
    return f
PROPS = []
def bench2(x, y, rz=-pi / 2): e = empty(None, (x, y, .30), (0, 0, rz)); wx, wd = peel((.10, .20, .19), axis=0), oily((.05, .045, .045), .5, 0, .2); j = join([box(wx, 1.1, .11, .035, None, (0, (i - 1.5) * .118, .42), None, .010) for i in range(4)] + [box(wx, 1.1, .035, .12, None, (0, .25 + .02 * i, .58 + .15 * i), (-.12, 0, 0), .010) for i in range(2)] + [tube(wd, [(q * .46, -.20, 0), (q * .46, -.19, .40), (q * .46, .22, .40), (q * .46, .29, .84)], .020, n=8) for q in (-1, 1)] + [tube(wd, [(q * .46, .20, .40), (q * .46, .26, 0)], .020, n=8) for q in (-1, 1)]); j.parent = e; return e
def s_years():
    S = Station((-.72, -.58, .46), crates=False); K = [jackb()]; grips(); Toon.barr = .0178; K.append(jack("old", .35)); Toon.barr = .018; M_ = [signalman(0.), signalman(1.)]; tr = fulltrain(straight, 3, (("xhosa", 0, 1, -1), ("redcoat", 0, 3, -1))); Sf = lambda t: 9. - 13. * t if t < 1.95 else 12. - 13. * (t - 1.95); sm = [Smoke_(tr, lambda b: 9. - 13. * b, .55, 17, 40, (), False), Smoke_(tr, lambda b: 12. - 13. * (b - 1.95), .55, 17, 40, (), False, seed=50)]; cam = Cam(27, 6.); bounce((-5.4, -.6, 2.2), (-2., -.4, 1.2), 34); bench2(-2.05, -1.0); wd = peel((.30, .10, .06)); posts = [box(wd, .10, .31, 3.4, None, (-4.95, -.105, 1.8), None, .03)]; sun = S.sun.data; w = bpy.context.scene.world.node_tree.nodes; bg = next(n for n in w if n.type == "BACKGROUND").inputs[1]; PROPS[:] = [(sun, "energy"), (sun, "color"), (bg, "default_value")]; snow = Motes(260, (-3.7, -2.4, .3), (-.2, 2.2, 2.8), .0085, (.95, .97, 1.), .7, 3); leaf = Motes(60, (-3.8, -2.4, .3), (-.4, 2.4, 2.6), .016, (.70, .26, .05), .15, 5)
    L_ = [(0, 6.8, (1., .74, .46), .62), (.62, 6.4, (1., .62, .30), .55), (1.15, 2.3, (.66, .78, 1.), .85), (1.85, 2.5, (.70, .80, 1.), .85), (2.35, 7.0, (1., .84, .60), .72), (3.1, 6.2, (1., .62, .34), .60)]
    def f(t):
        wind(t * 2); S.motes(t); q = t / 3.09; y = lerp(1.25, -1.35, ss(-.15, 1.12, q)); tr.at(Sf(t), t); new = t < 1.55
        for i in range(2):
            on = new == (i == 0); VIS[K[i].root] = on; VIS[M_[i].root] = on; th = pullk(t % .78, .18, .34, .5); (atpost if on else (lambda *a, **k: None))(K[i], S, th, head=(0, 0, .04), look=(0, 0), lid=.32 + blink(t, .6, 1.4, 2.5), br=t * 3); M_[i].pose(loc=(-2.10, -1.0, .30), rz=-pi / 2, head=(.04, .04 * math.sin(t * 2), .10), look=(.05, 0), lid=.15 + blink(t, 1., 2.2), mouth="smile", brow=.2, L=(.36, -.30, .10), R=(-.30, -.36, .06), br=t * 3, **seat(M_[i], .612, .34))
        e = L_; k = [(a, (b, *c, d)) for a, b, c, d in e]; v = kf(t, *k); sun.energy = v[0]; sun.color = v[1:4]; bg.default_value = v[4]; sn = 1.05 < t < 2.1; snow(t * 9 if sn else 0); [setattr(o, "scale", (1, 1, 1) if sn else (0, 0, 0)) for o, *_ in snow.p]; [setattr(o, "location", (o.location.x, o.location.y, .3 + (b[2] - .3 - 1.5 * t) % 2.5)) for o, b, *_ in snow.p] if sn else None; lf = t < 1.1; [setattr(o, "location", (b[0] + .5 * t + .1 * math.sin(t * 5 + p), b[1] - 1.6 * t, .3 + (b[2] - .3 - .7 * t) % 2.3)) or setattr(o, "scale", (1.4, 1.4, .25) if lf else (0, 0, 0)) or setattr(o, "rotation_euler", (t * 5 + p, t * 4, p)) for o, b, v_, p in leaf.p]
        cam.at((-5.30, y, 1.52), (-2.0, lerp(.10, -.42, q), 1.18), (-2.1, 0, 1.3), t=t); one = t < 1.95; sm[0 if one else 1](t, cam); [setattr(o, "scale", (0, 0, 0)) for st in sm[1 if one else 0].c for o in st.o]
    return f
def s_zero():
    S = Station((.93, .16, .115), 8.5, crates=False, col=(1., .50, .20), hor=(1.25, .46, .13), mid=(.72, .36, .24), zen=(.12, .14, .34), amb=.75); grips(); Toon.barr = .0178; k = jack("old", .35); Toon.barr = .018; m = signalman(1.); bench2(-2.05, -.95); crate(-1.96, 0., .30, .46, .34, .27, .0); cam = Cam(31, 5.); light("AREA", (-4.6, -.9, 1.5), 42, (1., .70, .46), 1.8, target=(-2., -.4, 1.2)); tr = fulltrain(straight, 2, drv=False); sm = Smoke_(tr, lambda b: 30. - 2 * b, .7, 8, 26, (), False, r1=2.2, a=.6)
    def f(t):
        wind(t); S.motes(t); tr.at(30. - 2 * t, t); th = max(-.08, pullk(t, .22, .38)); S.setpoints(ss(.34, .44, t)); S.pull(0, th); s_ = ss(.75, 1.25, t); hold(k, dict(R=(LP(0, th), GF(th), MED, "bar")), loc=(-2.10, 0, .30), rz=-pi / 2, pR=(-1, .25, -.45), head=(0, 0, -.18 - .20 * s_), look=(-.08, .02), lid=.34 + blink(t, .95), mouth="flat", br=t * 1.5, L=(.33, -.22, .02), **seat(k, .525, .34)); m.pose(loc=(-2.10, -.95, .30), rz=-pi / 2, head=(.02, .06 * s_, .12 + .35 * s_), look=(.12 * s_, -.03), lid=.22 + blink(t, .6), mouth="smile", brow=.3, brang=-.12, L=(.36, -.30, .10), R=(-.30, -.36, .06), br=t * 2, **seat(m, .605, .34)); q = ss(-.2, 1.5, t); cam.at(lerp3((-5.45, -.34, 1.26), (-5.2, -.34, 1.26), q), (-1.9, -.32, 1.24), (-2.15, -.3, 1.3), t=t); sm(t, cam)
    return f
def s_octo():
    aquarium(); o = Octopus(); cam = Cam(30, 3.6); mo = Motes(30, (-.8, -.5, .05), (.9, 1.6, 1.2), .0016, (.5, .85, 1.), .8)
    def f(t): o(t, 4.14); mo(t); q = ss(0, 3.7, t); cam.at(lerp3((-.62, -1.62, .74), (.05, -.98, .43), q), lerp3((.22, .62, .30), (.0, .03, .055), ss(0, .8, q)), lerp3((.45, .60, .12), (0, 0, .05), ss(.1, .8, q)), t=t, lens=lerp(27, 36, q))
    return f
SHOTS = {n: ((a, b), globals()["s_" + n]) for n, a, b in CUT}
