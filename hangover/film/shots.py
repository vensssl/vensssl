"""The hangover film, shot by shot: build() returns f(t), t in seconds inside the shot."""
from stage import *
from rome import *
FPS = 24
_c = [0., 5.90, 10.70, 15.58, 19.52, 27.50, 35.30, 43.10, 44.10]; _f = [round(x * FPS) / FPS for x in _c]
CUT = list(zip(("wake", "egg", "forum", "nest", "plop", "eel", "home", "again"), _f, _f[1:]))
MB, PROPS = dict(egg=.5, forum=.5), []
STILL = dict(wake=3.4, egg=3.9, forum=3.9, nest=3.0, plop=6.2, eel=3.45, home=5.2, again=.5, cover=0.)
EXPO = dict(cover=.12, again=.10, wake=.10, egg=.10, forum=-.34, nest=.14, plop=.20, eel=.20, home=.10)
V3 = Vector
# ---------------------------------------------------------------- staging
def lying(c, x0=1.00, y=-.20, z=.632):
    """Face down along the sofa, head to the left: a frame that turns the standing body onto its belly."""
    e = empty(None, (x0, y, z)); e.rotation_euler = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))).to_euler(); c.root.parent = e; return e
def sit(c, x, y=-.14, rz=0., fwd=.40, hip=.60, slump=.12, **k):
    w = abs(c.legs["L"][3].x) + .05; a = dict(loc=(x, y, 0), rz=rz, hz=hip - c.hipz, lean=(slump, 0, 0), fL=(w, -fwd, 0, 0), fR=(-w, -fwd, 0, 0), kn=((.18, -1, .5), (-.18, -1, .5))); a.update(k); return a
def laps(c, qs, k, f=.80, out=.016):
    """Hands resting on top of the thighs, wherever this pose puts the legs."""
    c.pose(**k); H = {}; d = fdir(k.get("rz", 0.))
    for q in qs: t_, s_ = c.legs[q][:2]; sd = 1 if q == "L" else -1; p = wm(c.root) @ t_.location.lerp(s_.location, f); H[q] = (p + V3((sd * out, 0, lerp(c.thr[0], c.thr[1], f) + .044)), (d.x - sd * .12, d.y, -.16), (0, 0, -1.), "flat", V3((0, 0, -.055)))
    return H
def hatwob(c, t, a=.02): e = c.phat; b = c.phat0; e.rotation_euler = (b[0] + a * math.sin(t * 5), b[1] + a * math.sin(t * 4 + 1), 0)
def key2(loc, tgt, e, col=(1., .84, .64), size=.7): l = light("AREA", loc, e, col, size, target=tgt); return l
def nightstand(x, y, glass=True, fill=.72):
    sidetable(x, y); return waterglass(x, y, .441, fill) if glass else None
def whip(p, g, a):
    """Camera target swung round the camera by angle a."""
    p, g = V3(p), V3(g); return p + Euler((0, 0, a)).to_matrix() @ (g - p)
# ---------------------------------------------------------------- 1  the alarm
def s_wake(again=False):
    mo = living(); sofa2(0, .10, 0, (0, 1)); g = guy(); lying(g, z=.592); press([(-.66, -.24, .27, .30, .045), (.12, -.30, .52, .26, .040)]); sidetable(-.80, -1.10, .40); waterglass(-.845, -1.045, .401); ph = phone_(); ph.scale = (1.12,) * 3; o = Owl(1.2) if again else None; cam = Cam(30, 3.6); key2((-1.35, -1.45, 1.65), (-.66, -.30, .65), 17, (1., .82, .62), .35)
    def f(t):
        wind(t); mo(t); bz = (1 if (t * 1.25) % 1. < .62 else 0); op = (ss(1.75, 2.15, t) - .55 * ss(2.9, 3.05, t) + .55 * ss(3.2, 3.5, t) - .35 * ss(5.0, 5.4, t)) if not again else 0.; gr_ = math.sin(clamp((t - 2.5) / .9) * pi) + .7 * math.sin(clamp((t - 4.4) / 1.1) * pi) if not again else 0.; j = .004 * bz * math.sin(t * 190); ph.location = (-.775 + j, -1.135 + .002 * bz * math.sin(t * 230), .503 + .002 * bz * abs(math.sin(t * 170))); ph.rotation_euler = (1.20, .03 * bz * math.sin(t * 210), -.06 + j * 4)
        k = dict(loc=(0, 0, 0), head=(-.10 + .03 * gr_, .10, 1.36 - .05 * gr_), nod=(0, .088 + .006 * gr_, .015), lid=1., lidl=1 - .74 * op, brow=-.3, brow2=.7 * op, brang=-.10, look=(.05 * op, -.10 * op), mouth="flat" if op < .1 else "wavy" if gr_ > .3 else "frown", L=(.38, -.362 + .035 * abs(gr_), .48 + .03 * gr_), gl="open", pL=(1, .2, .1), pR=(-1., .1, .7), fL=(.10, .30, .30, 1.2), fR=(-.13, .22, .22, 1.2), kn=((.1, -.4, 1), (-.1, -.4, 1)), br=t * 2); hold(g, dict(R=(V3((-.640, -.420, .508)), (-.22, -1., -.10), (0, -.1, -1.), "flat", V3((0, 0, -.055)))), **k); hatwob(g, t, .03 * bz)
        o and o.pose((.02, .475, 1.005), -.25, head=(.14, 0, -.22), look=(-.12, -.14), rage=1., puff=.3 + .1 * math.sin(t * 3)); q = ss(0, 5.6, t) if not again else 0.; cam.at(lerp3((-.46, -2.25, 1.02), (-.545, -1.98, .96), q), lerp3((-.50, -.15, .74), (-.54, -.22, .735), q), V3((-.72, -.44, .72)), t=t, shake=.003 * bz)
    return f
def s_again(): return s_wake(True)
# ---------------------------------------------------------------- 2  not water
def s_egg():
    mo = living(); sofa2(0, .10, 0, (1, 0)); g = guy(); Toon.grips = dict(egg=.0455); p = pliny(); Toon.grips = {}; o = Owl(1.2); eg = egg(1.34); sidetable(.30, -1.00); waterglass(.20, -.915, .441); cam = Cam(30, 4.5); key2((-1.3, -2.3, 2.1), (0, -.3, 1.1), 26, size=.45); key2((1.9, .6, 2.2), (.6, -.4, 1.6), 34, (1., .72, .42), .5); press([(-.27, -.20, .24, .26, .050)])
    def f(t):
        wind(t); mo(t); give = ss(1.75, 2.45, t); inn = ss(.62, 1.30, t); E_ = V3((.215, -.70, .885)) + V3((.10, .02, .10)) * (1 - give) + V3((.95, .10, .0)) * (1 - inn); look = ss(1.2, 1.7, t); tp = ss(1.35, 1.9, t); N = lambda *a: V3(a)
        hold(p, dict(R=(E_, N(-.93, -.22, -.30), N(-.16, -.97, -.12), "egg")), loc=(.66 + .95 * (1 - inn), -.56 - .10 * inn, .020 * abs(math.sin(inn * 2 * pi))), rz=-.74, lean=(.13, -.03, 0), head=(.10, .02, .06), look=(-.24, -.14), brow=-.1, brow2=.7, mouth="smirk", lid=.10, br=t * 1.6, pR=(-.7, .5, -.6), L=(p.wide - .02, -.10, .02)); eg.location = E_; eg.rotation_euler = (.06, -.16, .4)
        reach = N(.085 + .03 * ss(0, .7, t) - .02 * ss(.9, 1.1, t), -.745 - .03 * ss(0, .7, t), .70); H = reach.lerp(N(.203, -.696, .807) - N(0, 0, .05) * (1 - give), tp); k = dict(**sit(g, -.27, -.12, .16, hip=.585, slump=.33), head=(-.20, .06, .34), look=(.16, lerp(-.02, .10, look)), lid=.22 + blink(t, 2.4), brow=.7, brow2=.1, brang=-.15, gape=(.030, .012, .030 * (.5 + .5 * look), .014) if t > 1.15 else None, mouth="wavy", br=t * 2); hold(g, {**laps(g, "R", k), "L": (H, N(.55, -.80, -.05).lerp(N(.80, -.58, .02), tp), N(.30, .10, -1.).lerp(N(-.06, .02, 1.), tp) if tp not in (0., 1.) and abs(tp - .5) > .02 else (N(-.06, .02, 1.) if tp >= .5 else N(.30, .10, -1.)), "hold", V3((0, 0, -.070)))}, pL=(.9, .3, -.7), **k); hatwob(g, t)
        o.pose((.10, .475, 1.005), -.02, head=(.10, .05, .06), look=(.02, -.10), rage=1., puff=.2 + .1 * math.sin(t * 2))
        q = ss(1.1, 2.5, t); w_ = ss(4.52, 4.82, t) ** 1.5; p_ = lerp3((.16, -1.98, 1.02), (.17, -2.86, 1.36), q); cam.at(p_, whip(p_, lerp3((.10, -.60, .86), (.20, -.20, 1.12), q), -1.5 * w_), lerp3((.22, -.80, .88), (.05, -.60, 1.2), q), t=t)
    return f
# ---------------------------------------------------------------- 3  the Forum
def s_forum():
    forum(); sofa2(-.10, .45, 0, (1, 0)); press([(-.42, -.18, .24, .26, .050)]); g, p = guy(), pliny(); o = Owl(); sc, sheet_ = scroll_(.60); ROLL = V3((.60, -1.02, 1.50)); unroll = sheet_(ROLL.z, run=1.00); W_ = {n: CAST[n]() for n in ("kid", "baker", "matron", "soldier", "elder", "merchant2")}; FAR = [CAST[n]() for n in ("matron", "merchant2", "baker", "soldier", "elder")]; cam = Cam(27, 6.5); key2((-2.2, -3.0, 2.2), (0, -.4, 1.2), 46, (1., .84, .62), 1.2); mo = Motes(40, (-1.6, -2, .3), (1.8, 2.5, 2.6), .0024, (1., .84, .56), 1.)
    PL = dict(kid=(-.98, 1.35, .35), baker=(-1.42, 2.2, .45), matron=(.30, 2.05, -.15), soldier=(2.25, 2.6, -.60), elder=(-.55, 2.75, .10), merchant2=(2.75, 3.6, -.6)); FP = ((-1.9, 6.2, 1.2), (2.3, 7.2, -1.3), (.2, 8.2, .4), (-.9, 9.6, 2.6), (.35, 5.4, -.8))
    def f(t):
        wind(t); mo(t); ur = ss(.55, 1.75, t); unroll(ur); sc.location = ROLL; sc.rotation_euler = (0, .01 * math.sin(t * 2), 0); up = V3((0, 0, 1)); hw = .305
        hold(p, dict(L=(ROLL + V3((hw, .0, 0)), (.05, -.35, 1.), (-.25, -1., .1), "hold", V3((-.030, 0, -.075))), R=(ROLL + V3((-hw, .0, 0)), (-.05, -.35, 1.), (.25, -1., .1), "hold", V3((.030, 0, -.075)))), loc=(.60, -.52, 0), rz=-.02, head=(-.14, .0, -.12), look=(-.05, .02), lid=.22, brow=.25, brang=.10, mouth="smile", br=t * 1.5, pL=(1, .3, -.6), pR=(-1, .3, -.6))
        k = dict(**sit(g, -.52, .20, .06, hip=.585, slump=.20), head=(-.06, .12, .30), look=(.24, .08), lid=.10 + blink(t, 1.2, 3.1), brow=1.0, brang=-.20, gape=(.034, .014, .040 * ss(.2, .6, t) + .004, .020) if t > .2 else None, mouth="press", br=t * 2); hold(g, laps(g, "LR", k), **k); hatwob(g, t); o.pose((-.02, .825, 1.005), -.12, head=(.10, -.05, .20), look=(.10, -.10), rage=1., puff=.3)
        for i, (n, (x, y, rz)) in enumerate(PL.items()): stare(W_[n], (x, y, 0), (-.25, .2, 1.2), t, i, 1., mouth=("o", "flat", "o", "frown", "flat", "smile")[i], brow=(.9, .4, .9, -.1, .7, .5)[i], mo=.6)
        for i, (c, (x, y, rz)) in enumerate(zip(FAR, FP)): w_, sw = walkp(c, t * .8 + i, .20, .06); d = fdir(rz) * (t - 4.) * .55; c.pose(loc=(x + d.x, y + d.y, 0), rz=rz, br=t + i, **w_, **swing(c, sw))
        q = ss(.1, 4.6, t); w_ = (1 - ss(-.05, .34, t)) ** 1.5; p_ = lerp3((-.34, -4.45, 1.70), (-.06, -3.66, 1.88), q); cam.at(p_, whip(p_, (.16, .2, 1.24), 1.5 * w_), V3((.1, -.6, 1.3)), t=t)
    return f
# ---------------------------------------------------------------- 4  the nest
def s_nest():
    N_ = nestset(); g = guy(); o = Owl(1.15); eg = [egg(1.02) for _ in range(3)]; cam = Cam(33, 5.); key2((-1.3, -2.1, 1.5), (-.5, -.2, .8), 52, (1., .82, .60), .8); key2((.9, -1.5, .5), (-.3, -.2, .7), 16, (.66, .80, 1.), 1.)
    for e, (x, y, rx, rz) in zip(eg, ((.120, -.165, .5, .3), (.195, -.105, .9, 1.2), (.045, -.190, .8, -.7))): e.location = N_ + V3((x, y, .158)); e.rotation_euler = (rx, 0, rz)
    def f(t):
        wind(t); rise = ss(.15, 1.15, t); ey = ss(2.55, 2.75, t) - ss(3.25, 3.4, t); lean_ = ss(3.1, 3.5, t); B_ = V3((-.80, -.26, -1.045 - .15 * (1 - rise))); HR_ = V3((-.705, -.595, .238)); HL = V3((-.445, -.232, .246))
        hold(g, dict(R=(HR_, (.80, -.56, -.25), (-.1, .1, -1.), "hold", V3((.0, 0, -.06))), L=(HL, (.80, -.56, -.25), (-.1, .1, -1.), "hold", V3((-.0, 0, -.06)))), pL=(.9, .3, -.5), pR=(-.9, .3, -.5), loc=tuple(B_), rz=.95, lean=(.05, 0, 0), head=(.04, -.04, -.12), look=(.36 + .10 * ey, -.05 - .10 * ey), lid=0, lidl=None, brow=1.3, brang=-.30, mouth="press" if t < 2.2 else "wavy", br=t * 3); g.lidbase = .02; hatwob(g, t)
        o.pose(N_ + V3((-.075, -.03, .045)), -.85, lean=(.10 * lean_, 0, 0), head=(.05 + .10 * lean_, .0, .12 - .5 * (1 - ss(1.2, 1.75, t))), look=(-.30, .02), rage=1., puff=.5 + .1 * math.sin(t * 3)); q = ss(1., 4., t); cam.at(lerp3((-.44, -2.25, 1.0), (-.42, -2.0, .96), q), (-.42, -.06, .80), V3((-.45, -.14, .78)), t=t)
    return f
# ---------------------------------------------------------------- 5  in wine
def s_plop():
    IMP = 3.62; mo = tavern(); g, p = guy(), pliny(); o = Owl(); gb, sf = goblet_(1.18); eg = egg(1.22); G0 = V3((.03, -.34, TABLE)); gb.location = G0; cam = Cam(36, 3.4); key2((-.9, -1.4, 1.75), (0, .3, 1.35), 9, (1., .80, .56), .4)
    rip = [anim(tube(mat("winerim", (.13, .05, .035), .12, coat=1.), [(math.cos(a), math.sin(a), 0) for a in np.linspace(0, 6.283, 49)[:-1]], .035, closed=True, n=6)) for _ in range(2)]; top = G0.z + .262 * 1.18; dr = Drops(12, lambda j, t: (lambda u: (G0 + V3((.03 + math.cos(j * 2.4) * (.05 + .16 * u), .01 + math.sin(j * 2.4) * (.05 + .14 * u), .312 + (1.25 + .25 * (j % 3)) * u - 4.9 * u * u)), 1.) if 0 < u < .42 else None)(t - IMP), .008, mat("winedrop", (.14, .02, .03), .08, coat=1.))
    def f(t):
        wind(t); mo(t); fall = clamp((t - IMP + .40) / .40); z = lerp(top + .98, top + .012, fall ** 2) if t < IMP else top + .012 - .05 * math.exp(-(t - IMP) * 6) * math.sin((t - IMP) * 12) + .005 * math.sin(t * 2.2); eg.location = (G0.x + .020, G0.y - .018, z); eg.rotation_euler = (.5, .35, .2 + .1 * math.sin(t)); dr(t)
        for i, r in enumerate(rip): u = clamp((t - IMP - .22 * i) / .9); k = lerp(.055, .140, u) if 0 < u < 1 else .062; r.location = (G0.x + .02 * (1 - u), G0.y - .018 * (1 - u), top + .0025); r.scale = (k, k, .14 if 0 < u < 1 or (i == 0 and t > IMP) else 0)
        lk = ss(4.45, 5.35, t); fl = math.exp(-max(0, t - IMP) * 7) * (t > IMP); hold(g, {q: (V3((-.05 + sd * .335, .135, TABLE + .042)), (-sd * .22, -1., -.05), (0, 0, -1.), "flat", V3((0, 0, -.055))) for q, sd in (("L", 1), ("R", -1))}, **sit(g, -.06, .64, .02, hip=.64, slump=.17), head=(lerp(.26, .02, lk) - .08 * fl, .03, lerp(.03, .01, lk)), look=(0, lerp(-.28, -.02, lk)), lid=lerp(.20, .34, lk) + .5 * fl + blink(t, 1.6, 6.9), brow=lerp(.8, -.25, lk), brow2=lerp(.8, .55, lk), brang=-.08, mouth="press", obst=((-1.3, 1.3, -.62, .34, TABLE),), br=t * 1.5); hatwob(g, t, .01)
        p.pose(loc=(.55, 1.30, 0), rz=-.30, head=(.08, .04, -.10), look=(-.10, -.10), lid=.32, brow=.4, mouth="smile", br=t * 1.5, R=(-.13, -.37, .26), L=(.15, -.39, .21), gr="fist", gl="hold"); o.pose((-.72, 1.33, .936), .30, head=(.04, 0, .1), look=(.10, 0), rage=1., puff=.3); q = ss(4.3, 7.6, t); cam.at(lerp3((.05, -1.72, 1.66), (.03, -1.40, 1.57), q), lerp3((.01, .02, 1.24), (-.01, .15, 1.29), q), lerp3(tuple(G0 + V3((0, 0, .3))), (-.05, .45, 1.45), ss(4.4, 5.2, t)), t=t); cam.c.dof.aperture_fstop = 6.
    return f
# ---------------------------------------------------------------- 6  plan B
def s_eel():
    mo = tavern(); g = guy(); o = Owl(); gb, sf = goblet_(1.18); G0 = V3((.30, -.26, TABLE)); gb.location = G0; E = Eel(.047); cam = Cam(35, 5.); key2((-.9, -1.5, 1.8), (-.1, .2, 1.35), 8, (1., .80, .56), .4); key2((1.3, .3, 1.9), (.25, -.2, 1.4), 16, (1., .70, .40), .3); top = G0.z + .262 * 1.18
    md = mat("winedrop", (.14, .02, .03), .08, coat=1.); dr = Drops(30, lambda j, t: (lambda u, a, v: (V3((G0.x, G0.y, top)) + V3((math.cos(a) * (.05 + v * u), math.sin(a) * (.05 + v * u), (1.5 + .9 * ((j * 7) % 5) / 5) * u - 4.9 * u * u)), .7 + .6 * ((j * 3) % 4) / 4) if 0 < u < .5 else None)(t - .42, j * 2.399, .28 + .22 * ((j * 5) % 3)), .0095, md)
    POP = 2.62
    def f(t):
        wind(t); mo(t); gone = ss(5.15, 5.55, t); u = spring(t - POP, 1.7, 3.2) * (1 - gone); up = clamp(u, 0, 1.3); w = .035 * math.sin(t * 9) * up; push = ss(6.25, 6.95, t) ** .8; G = G0 + V3((.30 * push, .02 * push, 0)); pr = ss(5.75, 6.15, t); c = V3((G.x, G.y, top)); h = lerp(-.12, .56, up); P_ = [c + V3((.03, .02, -.16)), c + V3((.015, .01, -.02 if h > 0 else -.15)), c + V3((.055 + w, .01, h * .32)), c + V3((.030 - w, .015, h * .66)), c + V3((-.055 * up, .03, h * .93)), c + V3((-.150 * up, .05 * up, h))]; on_ = up > .06; E.set(P_, (-1., .22, -.10), (-.1, 0, 1), .55 + .35 * math.sin(t * 11), t); [setattr(x, "scale", (1, 1, 1) if on_ else (0, 0, 0)) for x in (E.o, E.fin)]; E.e.scale = (1.38,) * 3 if on_ else (0, 0, 0)
        dr(t - POP + .42 if POP < t < 4. else t - 5.38 + .42 if t > 5.38 else -9.); scr = ss(POP + .06, POP + .20, t) * (1 - ss(5.25, 5.65, t)); tr = .012 * math.sin(t * 47) * scr; yk = ss(5.5, 5.9, t); hs = ss(POP, POP + .16, t); g.lidbase = lerp(.20, -.25, scr); k = dict(**sit(g, -.30 - .05 * scr, .62 + .10 * scr - .14 * pr, .30 - .05 * yk, hip=.66, slump=lerp(.12, -.20, scr) + .34 * pr), head=(-.10 * scr + tr + .16 * (1 - scr) - .30 * pr, -.08 * scr, .20 + .1 * yk), look=(.16, .02 - .22 * (1 - scr)), lid=.34 * yk + blink(t, 1.1), brow=lerp(.2, .75, scr), brang=-.55 * scr + .30 * yk, mouth="wavy" if yk > .2 else "press", gape=(lerp(.036, .060, scr), .022 * scr, lerp(.008, .102, scr) + tr * .4, .066 * scr) if scr > .05 else None, br=t * 4, pR=(-1, .2, -.6))
        TBL = {q: (V3((-.30 + sd * .30, .10, TABLE + .042)), (-sd * .2, -1., -.05), (0, 0, -1.), "flat", V3((0, 0, -.055))) for q, sd in (("L", 1), ("R", -1))}; rest = 1 - ss(POP, POP + .18, t); side = G0 + V3((-.165 + .09 * ss(6.25, 6.6, t), .03, .235))
        if t < POP: hold(g, TBL, pL=(1, .2, -.6), **k)
        elif t < 5.55: g.pose(L=(.34, -.42 * hs - .1, lerp(.30, .52, hs)), R=(-.36, -.34, lerp(.32, .70, hs)), gl="wide", gr="wide", hl=(-1.15, 0, .2), hr=(-.9, 0, -.2), pL=(1, .2, -.6), **k)
        else: rk = ss(5.55, 6.0, t); hold(g, dict(R=(V3((-.70, .30, 1.34)).lerp(V3((-.62, -.02, 1.05)), min(1, rk * 2)).lerp(TBL["R"][0], max(0, rk * 2 - 1)),) + TBL["R"][1:], L=(V3((-.01, .18, 1.18)).lerp(side, pr), (.30, -.75, .60), (1., .25, 0), "flat", V3((0, 0, -.06)))), pL=(.7, .4, -.8), **k)
        hatwob(g, t, .05 * scr); gb.location = G; gb.rotation_euler = (.02 * math.sin(t * 31) * up, .03 * math.sin(t * 27) * up + .05 * math.sin(push * pi), 0); o.pose((-.10, 1.36, .936), .05, head=(.04, .06, .1 + .3 * yk), look=(.16, 0), rage=1., puff=.3); cam.at((.03, -1.86, 1.60), (-.02, .05, 1.42), V3((.05, .0, 1.4)), t=t, shake=.010 * scr)
    return f
# ---------------------------------------------------------------- 7  just a dream
def s_home():
    mo = living(); sofa2(0, .10, 0, (1, 0)); Toon.grips = dict(glass=.0440); g = guy(); Toon.grips = {}; o = Owl(1.2); sidetable(.34, -1.00); wg = waterglass(0, 0, 0, .66); wg.scale = (1.22, 1.22, 1.72); ph = phone_(.30, -.98, .441, .4); cam = Cam(30, 5.); key2((-1.3, -2.2, 2.0), (-.3, -.3, 1.0), 24, (1., .84, .64), .45); press([(-.30, -.20, .24, .26, .050)])
    def f(t):
        wind(t); mo(t); dk = ss(.5, 1.2, t) - ss(2.9, 3.6, t); ex = ss(3.4, 4.0, t) * (1 - ss(5.9, 6.2, t)); sus = ss(6.3, 6.6, t); k = dict(**sit(g, -.30, -.12, .05, hip=.585, slump=lerp(.06, .05, dk)), head=(-.14 * dk + .05 * ex, 0, -.03 - .20 * dk), twist=-.42 * dk, nod=(0, -.012 * dk, -.02 * dk), look=(.42 * sus, -.02), lid=lerp(lerp(.26, .05, sus), .92, max(dk, ex)), brow=.5, brang=-.22, mouth="press" if dk > .5 or sus > .5 else "smile", br=t * 2); HR = laps(g, "R", k); g.pose(**k); M = headm(g); R = M.to_3x3(); tl = -1.12 * dk - .04; hz_ = .05 - .03 - .62 * dk; rot = Euler((tl, 0, hz_ * dk), "XYZ").to_matrix(); lips_ = M @ V3((.0, -g.D - .030, g.MZ - .006)); rim = rot @ V3((0, .036 * 1.22, .118 * 1.72)); P1 = lips_ - rim; P0 = V3((-.055, -.60, .93)); P_ = P0.lerp(P1, dk); C_ = P_ + rot @ V3((0, 0, lerp(.066, .050, dk)))
        hold(g, dict(**HR, L=(C_, rot @ V3((lerp(-.42, -.80, dk), lerp(-.88, -.60, dk), .10)), rot @ V3((lerp(-.90, -.60, dk), lerp(.42, .80, dk), .0)), "glass")), pL=(1, .1, -.8), **k); wg.rotation_euler = (tl, 0, hz_ * dk); wg.location = P_; hatwob(g, t)
        o.pose((.40, .475, 1.005), -.12, head=(.08, .0, lerp(.10, -.38, ss(5.2, 5.7, t))), look=(-.12, -.06), rage=1., puff=.25 + .1 * math.sin(t * 2)); q = ss(2.8, 4.8, t); cam.at(lerp3((-.52, -1.95, 1.34), (-.08, -2.95, 1.30), q), lerp3((-.50, -.1, 1.20), (-.03, -.12, 1.08), q), lerp3((-.30, -.4, 1.3), (-.15, -.4, 1.2), q), t=t)
    return f
# ---------------------------------------------------------------- cover: an egg, and the owner of the egg
def s_cover():
    mo = living(); sofa2(0, .10, 0, (1, 0)); Toon.grips = dict(egg=.056); g = guy(); Toon.grips = {}; o = Owl(1.5); eg = egg(1.66); cam = Cam(36, 5.6); key2((-1.2, -2.2, 1.9), (-.1, -.2, 1.2), 34, (1., .84, .64), .7); key2((1.5, -.6, 1.9), (.25, .2, 1.3), 22, (1., .62, .34), .5)
    def f(t):
        wind(t); mo(t); E_ = V3((-.01, -.67, 1.045)); k = dict(**sit(g, -.27, -.10, .10, hip=.585, slump=.10), head=(-.02, .10, .16), look=(.30, -.16), lid=.02, brow=1.05, brang=-.25, gape=(.036, .012, .034, .018), br=0.)
        hold(g, {**laps(g, "R", k), "L": (E_, (-.34, -.30, .89), (-.10, -.98, .16), "egg")}, pL=(.9, .2, -.7), **k); eg.location = E_; eg.rotation_euler = (.06, .14, .4)
        o.pose((.36, .44, 1.005), -.42, lean=(.10, 0, 0), head=(.14, .04, -.16), look=(-.16, -.10), rage=1., puff=.6); cam.at((.05, -2.42, 1.30), (.02, -.10, 1.455), (-.16, -.45, 1.25), t=0)
    return f
SHOTS = {n: ((a, b), globals()["s_" + n]) for n, a, b in CUT}
SHOTS["cover"] = ((0., 1 / 24), s_cover)
