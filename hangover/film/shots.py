"""The hangover film, shot by shot: build() returns f(t), t in seconds inside the shot."""
from stage import *
from rome import *
FPS = 24
CUT = [("wake", 0., 5.), ("egg", 5., 9.), ("forum", 9., 15.), ("nest", 15., 20.), ("plop", 20., 26.), ("eel", 26., 31.), ("home", 31., 40.)]
MB, PROPS = {}, []
STILL = dict(wake=3.4, egg=3.2, forum=4.2, nest=3.2, plop=4.5, eel=1.22, home=4.4)
EXPO = dict(wake=.10, egg=.10, forum=-.34, nest=.14, plop=.20, eel=.20, home=.10)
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
# ---------------------------------------------------------------- 1  the alarm
def s_wake():
    mo = living(); sofa2(0, .10, 0, (0, 1)); g = guy(); lying(g, z=.592); press([(-.66, -.24, .27, .30, .045), (.12, -.30, .52, .26, .040)]); sidetable(-.80, -1.10, .40); waterglass(-.845, -1.045, .401); ph = phone_(); ph.scale = (1.12,) * 3; cam = Cam(30, 3.6); key2((-1.35, -1.45, 1.65), (-.66, -.30, .65), 17, (1., .82, .62), .35)
    def f(t):
        wind(t); mo(t); bz = (1 if (t * 1.25) % 1. < .62 else 0); op = ss(1.9, 2.5, t); j = .004 * bz * math.sin(t * 190); ph.location = (-.775 + j, -1.135 + .002 * bz * math.sin(t * 230), .503 + .002 * bz * abs(math.sin(t * 170))); ph.rotation_euler = (1.20, .03 * bz * math.sin(t * 210), -.06 + j * 4)
        k = dict(loc=(0, 0, 0), head=(-.10, .10, 1.36), nod=(0, .088, .015), lid=1., lidl=1 - .74 * op, brow=-.3, brow2=.7 * op, brang=-.10, look=(.05 * op, -.10 * op), mouth="wavy" if t < 1.2 else "frown", L=(.38, -.362, .48), gl="open", pL=(1, .2, .1), pR=(-1., .1, .7), fL=(.10, .30, .30, 1.2), fR=(-.13, .22, .22, 1.2), kn=((.1, -.4, 1), (-.1, -.4, 1)), br=t * 2); hold(g, dict(R=(V3((-.640, -.420, .508)), (-.22, -1., -.10), (0, -.1, -1.), "flat", V3((0, 0, -.055)))), **k); hatwob(g, t, .03 * bz)
        q = ss(0, 4.5, t); cam.at(lerp3((-.46, -2.25, 1.02), (-.50, -2.00, .96), q), lerp3((-.50, -.15, .74), (-.54, -.22, .735), q), V3((-.72, -.44, .72)), t=t, shake=.003 * bz)
    return f
# ---------------------------------------------------------------- 2  not water
def s_egg():
    mo = living(); sofa2(0, .10, 0, (1, 0)); g = guy(); Toon.grips = dict(egg=.0455); p = pliny(); Toon.grips = {}; o = Owl(1.2); eg = egg(1.34); nightstand(.30, -1.00); cam = Cam(30, 4.5); key2((-1.3, -2.3, 2.1), (0, -.3, 1.1), 26, size=.45); key2((1.9, .6, 2.2), (.6, -.4, 1.6), 34, (1., .72, .42), .5); press([(-.27, -.20, .24, .26, .050)])
    def f(t):
        wind(t); mo(t); give = ss(1.5, 2.3, t); E_ = V3((.215, -.70, .885)) + V3((.16, .02, .16)) * (1 - give); look = ss(1.6, 2.2, t); N = lambda *a: V3(a)
        hold(p, dict(R=(E_, N(-.93, -.22, -.30), N(-.16, -.97, -.12), "egg")), loc=(.66, -.66, 0), rz=-.74, lean=(.13, -.03, 0), head=(.10, .02, .06), look=(-.24, -.14), brow=-.1, brow2=.7, mouth="smirk", lid=.10, br=t * 1.6, pR=(-.7, .5, -.6), L=(p.wide - .02, -.10, .02)); eg.location = E_; eg.rotation_euler = (.06, -.16, .4)
        H = E_ + N(-.012, .004, -.078 - .05 * (1 - give)); k = dict(**sit(g, -.27, -.12, .16, hip=.585, slump=.33), head=(-.20, .06, .34), look=(.16, lerp(-.02, .10, look)), lid=.22 + blink(t, 2.4), brow=.7, brow2=.1, brang=-.15, gape=(.030, .012, .030, .014), br=t * 2); hold(g, {**laps(g, "R", k), "L": (H, N(.80, -.58, .02), N(-.06, .02, 1.), "hold", V3((0, 0, -.070)))}, pL=(.9, .3, -.7), **k); hatwob(g, t)
        o.pose((.10, .475, 1.005), -.02, head=(.10, .05, .06), look=(.02, -.10), rage=1., puff=.2 + .1 * math.sin(t * 2))
        q = ss(.6, 2.2, t); cam.at(lerp3((.28, -1.95, 1.0), (.17, -2.86, 1.36), q), lerp3((.22, -.70, .88), (.20, -.20, 1.12), q), lerp3((.22, -.80, .88), (.05, -.60, 1.2), q), t=t)
    return f
# ---------------------------------------------------------------- 3  the Forum
def s_forum():
    forum(); sofa2(-.10, .45, 0, (1, 0)); press([(-.42, -.18, .24, .26, .050)]); g, p = guy(), pliny(); o = Owl(); sc, sheet_ = scroll_(.60); ROLL = V3((.60, -1.02, 1.50)); sheet_(ROLL.z, run=1.00); W_ = {n: CAST[n]() for n in ("kid", "baker", "matron", "soldier", "elder", "merchant2")}; FAR = [CAST[n]() for n in ("matron", "merchant2", "baker", "soldier", "elder")]; cam = Cam(27, 6.5); key2((-2.2, -3.0, 2.2), (0, -.4, 1.2), 46, (1., .84, .62), 1.2); mo = Motes(40, (-1.6, -2, .3), (1.8, 2.5, 2.6), .0024, (1., .84, .56), 1.)
    PL = dict(kid=(-.98, 1.35, .35), baker=(-1.42, 2.2, .45), matron=(.30, 2.05, -.15), soldier=(2.25, 2.6, -.60), elder=(-.55, 2.75, .10), merchant2=(2.75, 3.6, -.6)); FP = ((-1.9, 6.2, 1.2), (2.3, 7.2, -1.3), (.2, 8.2, .4), (-.9, 9.6, 2.6), (.35, 5.4, -.8))
    def f(t):
        wind(t); mo(t); sc.location = ROLL; sc.rotation_euler = (0, .01 * math.sin(t * 2), 0); up = V3((0, 0, 1)); hw = .305
        hold(p, dict(L=(ROLL + V3((hw, .0, 0)), (.05, -.35, 1.), (-.25, -1., .1), "hold", V3((-.030, 0, -.075))), R=(ROLL + V3((-hw, .0, 0)), (-.05, -.35, 1.), (.25, -1., .1), "hold", V3((.030, 0, -.075)))), loc=(.60, -.52, 0), rz=-.02, head=(-.14, .0, -.12), look=(-.05, .02), lid=.22, brow=.25, brang=.10, mouth="smile", br=t * 1.5, pL=(1, .3, -.6), pR=(-1, .3, -.6))
        k = dict(**sit(g, -.52, .20, .06, hip=.585, slump=.20), head=(-.06, .12, .30), look=(.24, .08), lid=.10 + blink(t, 1.2, 3.1), brow=1.0, brang=-.20, gape=(.034, .014, .040, .020), br=t * 2); hold(g, laps(g, "LR", k), **k); hatwob(g, t); o.pose((-.02, .825, 1.005), -.12, head=(.10, -.05, .20), look=(.10, -.10), rage=1., puff=.3)
        for i, (n, (x, y, rz)) in enumerate(PL.items()): stare(W_[n], (x, y, 0), (-.25, .2, 1.2), t, i, 1., mouth=("o", "flat", "o", "frown", "flat", "smile")[i], brow=(.9, .4, .9, -.1, .7, .5)[i], mo=.6)
        for i, (c, (x, y, rz)) in enumerate(zip(FAR, FP)): w_, sw = walkp(c, t * .8 + i, .20, .06); d = fdir(rz) * (t - 4.) * .55; c.pose(loc=(x + d.x, y + d.y, 0), rz=rz, br=t + i, **w_, **swing(c, sw))
        q = ss(0, 4., t); cam.at(lerp3((-.40, -4.25, 1.62), (-.06, -3.72, 1.88), q), (.16, .2, 1.24), V3((.1, -.6, 1.3)), t=t)
    return f
# ---------------------------------------------------------------- 4  the nest
def s_nest():
    N_ = nestset(); g = guy(); o = Owl(1.15); eg = [egg(1.02) for _ in range(3)]; cam = Cam(33, 5.); key2((-1.3, -2.1, 1.5), (-.5, -.2, .8), 52, (1., .82, .60), .8); key2((.9, -1.5, .5), (-.3, -.2, .7), 16, (.66, .80, 1.), 1.)
    for e, (x, y, rx, rz) in zip(eg, ((.120, -.165, .5, .3), (.195, -.105, .9, 1.2), (.045, -.190, .8, -.7))): e.location = N_ + V3((x, y, .158)); e.rotation_euler = (rx, 0, rz)
    def f(t):
        wind(t); rise = ss(.2, 1.5, t); B_ = V3((-.80, -.26, -1.045 - .42 * (1 - rise))); HR_ = V3((-.705, -.595, .238)); HL = V3((-.445, -.232, .246))
        hold(g, dict(R=(HR_, (.80, -.56, -.25), (-.1, .1, -1.), "hold", V3((.0, 0, -.06))), L=(HL, (.80, -.56, -.25), (-.1, .1, -1.), "hold", V3((-.0, 0, -.06)))), pL=(.9, .3, -.5), pR=(-.9, .3, -.5), loc=tuple(B_), rz=.95, lean=(.05, 0, 0), head=(.04, -.04, -.12), look=(.36, -.05), lid=0, lidl=None, brow=1.3, brang=-.30, mouth="press" if t < 2.4 else "wavy", br=t * 3); g.lidbase = .02; hatwob(g, t)
        o.pose(N_ + V3((-.075, -.03, .045)), -.85, head=(.05, .0, .12), look=(-.30, .02), rage=1., puff=.5 + .1 * math.sin(t * 3)); q = ss(1., 4., t); cam.at(lerp3((-.44, -2.25, 1.0), (-.42, -2.0, .96), q), (-.42, -.06, .80), V3((-.45, -.14, .78)), t=t)
    return f
# ---------------------------------------------------------------- 5  in wine
def s_plop():
    mo = tavern(); g, p = guy(), pliny(); o = Owl(); gb, sf = goblet_(1.18); eg = egg(1.22); G0 = V3((.03, -.34, TABLE)); gb.location = G0; cam = Cam(36, 3.4); key2((-.9, -1.4, 1.75), (0, .3, 1.35), 9, (1., .80, .56), .4)
    rip = [anim(tube(mat("winerim", (.13, .05, .035), .12, coat=1.), [(math.cos(a), math.sin(a), 0) for a in np.linspace(0, 6.283, 49)[:-1]], .035, closed=True, n=6)) for _ in range(2)]; top = G0.z + .262 * 1.18; dr = Drops(12, lambda j, t: (lambda u: (G0 + V3((.03 + math.cos(j * 2.4) * (.05 + .16 * u), .01 + math.sin(j * 2.4) * (.05 + .14 * u), .312 + (1.25 + .25 * (j % 3)) * u - 4.9 * u * u)), 1.) if 0 < u < .42 else None)(t - 1.24), .008, mat("winedrop", (.14, .02, .03), .08, coat=1.))
    def f(t):
        wind(t); mo(t); fall = clamp((t - .9) / .32); z = lerp(top + .62, top + .012, fall ** 2) if t < 1.22 else top + .012 + .010 * math.exp(-(t - 1.22) * 1.2) * math.sin((t - 1.22) * 9); eg.location = (G0.x + .020, G0.y - .018, z); eg.rotation_euler = (.5, .35, .2 + .1 * math.sin(t)); dr(t)
        for i, r in enumerate(rip): u = clamp((t - 1.24 - .22 * i) / .9); k = lerp(.055, .140, u) if 0 < u < 1 else .062; r.location = (G0.x + .02 * (1 - u), G0.y - .018 * (1 - u), top + .0025); r.scale = (k, k, .14 if 0 < u < 1 or i == 0 else 0)
        lk = ss(3.0, 4.2, t); hold(g, {q: (V3((-.05 + sd * .335, .135, TABLE + .042)), (-sd * .22, -1., -.05), (0, 0, -1.), "flat", V3((0, 0, -.055))) for q, sd in (("L", 1), ("R", -1))}, **sit(g, -.06, .64, .02, hip=.64, slump=.17), head=(lerp(.26, .02, lk), .03, lerp(.03, .01, lk)), look=(0, lerp(-.28, -.02, lk)), lid=lerp(.20, .34, lk) + blink(t, 4.9), brow=lerp(.8, -.25, lk), brow2=lerp(.8, .55, lk), brang=-.08, mouth="press", obst=((-1.3, 1.3, -.62, .34, TABLE),), br=t * 1.5); hatwob(g, t, .01)
        p.pose(loc=(.55, 1.30, 0), rz=-.30, head=(.08, .04, -.10), look=(-.10, -.10), lid=.32, brow=.4, mouth="smile", br=t * 1.5, R=(-.13, -.37, .26), L=(.15, -.39, .21), gr="fist", gl="hold"); o.pose((-.72, 1.33, .936), .30, head=(.04, 0, .1), look=(.10, 0), rage=1., puff=.3); q = ss(2.6, 5.4, t); cam.at(lerp3((.05, -1.72, 1.66), (.03, -1.44, 1.58), q), lerp3((.01, .02, 1.24), (-.01, .15, 1.29), q), lerp3(tuple(G0 + V3((0, 0, .3))), (-.05, .45, 1.45), ss(2.6, 3.8, t)), t=t); cam.c.dof.aperture_fstop = 6.
    return f
# ---------------------------------------------------------------- 6  plan B
def s_eel():
    mo = tavern(); g = guy(); o = Owl(); gb, sf = goblet_(1.18); G0 = V3((.30, -.26, TABLE)); gb.location = G0; E = Eel(.047); cam = Cam(35, 5.); key2((-.9, -1.5, 1.8), (-.1, .2, 1.35), 8, (1., .80, .56), .4); key2((1.3, .3, 1.9), (.25, -.2, 1.4), 16, (1., .70, .40), .3); top = G0.z + .262 * 1.18
    md = mat("winedrop", (.14, .02, .03), .08, coat=1.); dr = Drops(30, lambda j, t: (lambda u, a, v: (V3((G0.x, G0.y, top)) + V3((math.cos(a) * (.05 + v * u), math.sin(a) * (.05 + v * u), (1.5 + .9 * ((j * 7) % 5) / 5) * u - 4.9 * u * u)), .7 + .6 * ((j * 3) % 4) / 4) if 0 < u < .5 else None)((t - .42) % .62, j * 2.399, .28 + .22 * ((j * 5) % 3)), .0095, md)
    def f(t):
        wind(t); mo(t); u = spring(t - .40, 1.7, 3.2); up = clamp(u, 0, 1.3); w = .035 * math.sin(t * 9); c = V3((G0.x, G0.y, top)); h = lerp(-.12, .56, up); P_ = [c + V3((.03, .02, -.16)), c + V3((.015, .01, -.02)), c + V3((.055 + w, .01, h * .32)), c + V3((.030 - w, .015, h * .66)), c + V3((-.055, .03, h * .93)), c + V3((-.150, .05, h))]; E.set(P_, (-1., .22, -.10), (-.1, 0, 1), .55 + .35 * math.sin(t * 11), t); dr(t); scr = ss(.5, .7, t); tr = .012 * math.sin(t * 47) * scr
        g.lidbase = lerp(.20, -.25, scr); g.pose(**sit(g, -.30 - .05 * scr, .62 + .10 * scr, .30, hip=.66, slump=lerp(.10, -.20, scr)), head=(-.10 * scr + tr, -.08 * scr, .20), look=(.16, .02), lid=0, brow=lerp(.2, .75, scr), brang=-.55 * scr, mouth="press", gape=(lerp(.036, .060, scr), .022 * scr, lerp(.008, .102, scr) + tr * .4, .066 * scr) if scr > .05 else None, L=(.34, -.42 * scr - .1, lerp(.20, .52, scr)), R=(-.36, -.30, lerp(.18, .70, scr)), gl="wide", gr="wide", hl=(-1.15, 0, .2), hr=(-.9, 0, -.2), pL=(1, .2, -.6), pR=(-1, .2, -.6), br=t * 4); hatwob(g, t, .05 * scr)
        gb.rotation_euler = (.02 * math.sin(t * 31), .03 * math.sin(t * 27), 0); o.pose((-.10, 1.36, .936), .05, head=(.04, .06, .1), look=(.16, 0), rage=1., puff=.3); cam.at((.03, -1.86, 1.60), (-.02, .05, 1.42), V3((.05, .0, 1.4)), t=t, shake=.010 * scr)
    return f
# ---------------------------------------------------------------- 7  just a dream
def s_home():
    mo = living(); sofa2(0, .10, 0, (1, 0)); Toon.grips = dict(glass=.0440); g = guy(); Toon.grips = {}; o = Owl(1.2); sidetable(.34, -1.00); wg = waterglass(0, 0, 0, .66); wg.scale = (1.22, 1.22, 1.45); ph = phone_(.30, -.98, .441, .4); cam = Cam(30, 5.); key2((-1.3, -2.2, 2.0), (-.3, -.3, 1.0), 24, (1., .84, .64), .45); press([(-.30, -.20, .24, .26, .050)])
    def f(t):
        wind(t); mo(t); dk = ss(1.0, 1.8, t) - ss(3.2, 3.9, t); ex = ss(3.7, 4.3, t) * (1 - ss(5.2, 6., t)); k = dict(**sit(g, -.30, -.12, .05, hip=.585, slump=lerp(.06, -.04, dk)), head=(-.14 * dk + .05 * ex, 0, -.03), look=(0, -.02), lid=lerp(.26, .92, max(dk, ex)), brow=.5, brang=-.22, mouth="press" if dk > .5 else "smile", br=t * 2); HR = laps(g, "R", k); g.pose(**k); M = headm(g); R = M.to_3x3(); tl = -.95 * dk - .04; rot = Euler((tl, 0, 0)).to_matrix(); lips_ = M @ V3((.0, -g.D - .030, g.MZ - .006)); rim = rot @ V3((0, .036 * 1.22, .118 * 1.45)); P1 = lips_ - rim; P0 = V3((-.055, -.60, .93)); P_ = P0.lerp(P1, dk); C_ = P_ + rot @ V3((0, 0, .060))
        hold(g, dict(**HR, L=(C_, rot @ V3((-.42, -.88, .10)), rot @ V3((-.90, .42, .0)), "glass")), pL=(1, .1, -.8), **k); wg.rotation_euler = (tl, 0, 0); wg.location = P_; hatwob(g, t)
        o.pose((.24, .475, 1.005), -.05, head=(.08, .0, lerp(.10, -.34, ss(4.6, 5.2, t))), look=(-.12, -.06), rage=1., puff=.25 + .1 * math.sin(t * 2)); q = ss(2.6, 4.2, t); cam.at(lerp3((-.34, -1.95, 1.34), (-.14, -2.90, 1.30), q), lerp3((-.32, -.1, 1.20), (-.10, -.12, 1.08), q), lerp3((-.30, -.4, 1.3), (-.15, -.4, 1.2), q), t=t)
    return f
SHOTS = {n: ((a, b), globals()["s_" + n]) for n, a, b in CUT}
