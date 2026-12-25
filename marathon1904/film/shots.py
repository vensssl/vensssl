"""Shots: name -> (length, build). build() returns fn(t). Objects registered in OWN are checked for clashes."""
from sets import *
OWN = {}
# ---------- the cast: every man has his own skull, build, nose, hair and beard ----------
HICKS = dict(tone=(.52, .55, .36), blush=(.42, .46, .24), drunk=.35, hair=(.055, .032, .018), eye=(.16, .20, .16), style="slick", coat="run", cols=((.72, .70, .64), (.68, .66, .60)), num="20", seed=21, lids=.30,
             face=dict(w=.90, l=.20, jaw=.10, chin=.13, ridge=.08, cheek=.13), nshape="long", nose=1.05, stub=.55, bags=.75, ear=1.15, hs=.80, leg=1.36, sh=1.08, es=.80, tall=1.04)
LORZ = dict(tone=(.74, .45, .31), hair=(.55, .33, .10), eye=(.10, .30, .46), style="slick", coat="run", cols=((.70, .68, .62), (.03, .05, .16)), num="31", seed=22, drunk=.10, tall=1.06,
            face=dict(w=1.0, l=.10, jaw=.42, chin=.16, ridge=.07, cheek=.02, cleft=1), nshape="straight", nose=1.0, stub=.10, ear=.92, hs=.80, leg=1.30, sh=1.32, es=.78, browt=1.05)
FELIX = dict(tone=(.47, .245, .13), hair=(.018, .011, .008), eye=(.15, .075, .03), style="crop", hat="beret", stache="handlebar", coat="felix", cols=((.70, .67, .60), (.16, .11, .07)), num="3", seed=23, tall=.88, drunk=.08, blush=(.50, .16, .09),
             face=dict(w=.96, l=.03, jaw=.14, chin=.10, ridge=.07, cheek=.08), nshape="hook", nose=1.12, stub=.75, ear=1.2, hs=.88, leg=1.06, sh=1.05, es=.90, browt=1.25)
SULL = dict(tone=(.70, .42, .31), hair=(.10, .075, .055), eye=(.13, .16, .18), style="short", hat="bowler", stache="walrus", coat="suit", cols=((.05, .055, .065), (.045, .045, .05)), tie=(.28, .02, .03), pat="pin", seed=24, fat=1.30, drunk=.15,
            face=dict(w=1.10, l=.06, jaw=.30, chin=.05, ridge=.10, jowl=.12), nshape="broad", nose=1.15, stub=.35, lids=.26, bags=.35, hs=.86, leg=1.16, sh=1.26, es=.74, browt=1.45)
TR1 = dict(tone=(.71, .39, .28), hair=(.26, .085, .025), eye=(.12, .20, .14), style="short", hat="bowler", stache="walrus", beard="chops", coat="suit", cols=((.17, .10, .055), (.13, .08, .05)), tie=(.05, .12, .08), pat="check", seed=25, tall=1.0, drunk=.38, blush=(.68, .17, .11), fat=1.42,
           face=dict(w=1.12, l=.02, jaw=.26, chin=.04, ridge=.09, jowl=.16), nshape="bulb", nose=1.10, stub=0, hs=.90, leg=1.10, sh=1.30, es=.76, browt=1.35)
TR2 = dict(tone=(.75, .50, .38), hair=(.13, .085, .05), eye=(.18, .24, .28), style="slick", hat="boater", stache="waxed", beard="goatee", coat="suit", cols=((.26, .25, .22), (.24, .23, .20)), tie=(.32, .03, .04), pat="windowpane", seed=26, tall=1.14, drunk=.06, specs=True,
           face=dict(w=.84, l=.24, jaw=.0, chin=.12, ridge=.05, cheek=.10), nshape="long", nose=1.0, stub=.15, hs=.76, leg=1.40, sh=1.02, es=.80, browt=.75)
DRIV = dict(tone=(.62, .36, .25), hair=(.30, .285, .27), eye=(.14, .10, .06), style="short", hat="cap", stache="walrus", beard="full", coat="suit", cols=((.36, .29, .20), (.10, .08, .06)), tie=(.06, .05, .05), pat="herring", seed=27, sit=True, drunk=.15,
            face=dict(w=1.05, l=.10, jaw=.28, chin=.08, ridge=.10), nshape="broad", nose=1.1, hs=.84, leg=1.24, sh=1.24, es=.74, browt=1.5, bags=.3)
RUN5 = dict(tone=(.76, .43, .31), hair=(.42, .125, .03), eye=(.14, .24, .14), style="bald", beard="full", stache="brush", coat="run", cols=((.40, .06, .05), (.60, .56, .48)), num="7", seed=28, drunk=.5, blush=(.74, .17, .11),
            face=dict(w=1.04, l=.05, jaw=.22, chin=.07, ridge=.09, top=-.03), nshape="broad", nose=1.0, hs=.84, leg=1.16, sh=1.26, es=.80, fat=1.12, browt=1.2)
def own(name, *o): OWN.setdefault(name, []).extend(o); return o[0]
def seg(ch, side, part, k):
    """Point and direction on a limb. part 0 upper, 1 fore; k along its length."""
    up, fo, hd, S = ch.arms[side]; o = (up, fo)[part]; M_ = wmat(o); L = (.23, .225)[part]; return M_ @ Vector((0, 0, -L * k)), (M_.to_3x3() @ Vector((0, 0, -1))).normalized()
def sweat(ch, pts):
    set_face(ch.face)
    d = mat("sweat", (.8, .92, 1), .03, spec=1, trans=.9, ior=1.33); [ball(d, 1, ch.head, on_face(x, z, .006), None, (r, r * .6, r * 1.45), n=12) for x, z, r in pts]
def bottle(m, label="BRANDY", h=.30, r=.045):
    e = anim(empty()); gl = mat("btl", (.12, .035, .008), .06, coat=1, spec=.9); L = [lathe(smoothprof([(r * .9, 0), (r, .008), (r, h * .52), (r * .8, h * .64), (r * .33, h * .74), (r * .31, h * .93), (r * .38, h * .95), (r * .36, h)], 4), gl, 32), cyl(mat("cork", (.42, .26, .13), .9), r * .27, h * .09, loc=(0, 0, h * .97)), lathe([(r * 1.012, h * .12), (r * 1.018, h * .13), (r * 1.018, h * .44), (r * 1.012, h * .45)], m["paper"], 32, cap=False)]; join(L).parent = e
    text(label, m["ink"], .022, e, (0, -r * 1.06, h * .29), (pi / 2, 0, 0), "rye.ttf", .0005); return e
def put(e, C, axis, up_off):
    """Place an object whose local Z runs along axis, with local height up_off at C."""
    a = Vector(axis).normalized(); q = Vector((0, 0, 1)).rotation_difference(a); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = q; e.location = Vector(C) - a * up_off
def dust(cam, area, n, r, seed=1, col=(.80, .55, .32), a=.4):
    rs = random.Random(seed); puffs([(rs.uniform(*area[0]), rs.uniform(*area[1]), rs.uniform(*area[2]), rs.uniform(*r)) for _ in range(n)], cam, puff_mat(col, a))

def s_finish():
    m = M(); S = Vector((1, .42, .52)); sky(S, strength=.9); sun(S, 9, (1, .68, .36)); cam = Cam(52, 2.8); cp = (-.40, -4.50, 1.0)
    ground(m["dirt"], 34, 30, (0, 4, 0), .035, 150, None, 1.6); pebbles(m["dirt"], 420, -3.5, 3.5, -3.8, 5, 3); g = ground(m["grass"], 60, 6, (0, 9.4, .03), .05, 60)
    line = mat("chalk", (.80, .77, .70), .95, vary=.5, vscale=14, col2=(.45, .30, .18)); patch(line, lambda u, v: Vector((lerp(-7, 7, u), 1.02 + .16 * (v - .5) + .01 * math.sin(u * 60), .047 + .02 * noise.noise(Vector((u * 9, v, 0))))), 80, 4)
    stand(m, -17, 17, 11.5, 7, 4)
    for x in (-3.6, 3.6): box(m["white"], .17, .17, 3.5, loc=(x, 1.1, 1.75)); ball(m["gold"], .13, None, (x, 1.1, 3.6)); [box(m["red"], .178, .178, .22, loc=(x, 1.1, .5 + i * .6)) for i in range(5)]
    patch(mat("banner", (.74, .69, .58), .85, bump=(50, .2), vary=.2, vscale=2), lambda u, v: Vector((lerp(-3.5, 3.5, u), 1.1 + .05 * math.sin(u * 14), 2.72 + .62 * v - .10 * math.sin(u * pi))), 60, 6); text("FINISH", mat("bred", (.36, .02, .02), .8), .50, None, (0, 1.02, 2.94), (pi / 2, 0, 0), "rye.ttf", .002)
    bunting(m, (-3.6, 1.1, 3.45), (-12, 10, 5.2), 12, .5, .5); bunting(m, (3.6, 1.1, 3.45), (12, 10, 5.2), 12, .5, .5)
    for i, x in enumerate((-15, -9, 9, 15)): flag(m, (x, 13.6, 6.6), 3.2, 2.1, i)
    rs = random.Random(5)
    for sd in (-1, 1):  # people at the rope
        for i in range(9): person(m, rs.randrange(14), (sd * (3.35 + .15 * rs.random() + i * .95), 4.2 + rs.uniform(-.25, .5) + i * .15, 0), sd * -.35 * -1 * .8, rs.choice([0, 1, 2, 3]), rs.uniform(.95, 1.05))
    h = Char(**HICKS); a = Char(**TR1); b = Char(**TR2); own("hicks", h.root); own("trainerA", a.root); own("trainerB", b.root); sweat(h, [(-.12, .23, .016), (.17, .21, .013), (.02, .26, .012), (-.25, .10, .013), (.26, .06, .014)])
    btl = bottle(m); own("bottle", btl); vial = bottle(m, "", .15, .024); own("vial", vial); vial.parent = b.tor; vial.location = b.front(-.135, .315, .034) + Vector((0, 0, -.045)); vial.rotation_euler = (.0, .10, 0); patch(b.cloth, lambda u, v: b.front(-.135 + (u - .5) * .085, .27 + .07 * v, .004 + .066 * math.sin(clamp(u, .001, .999) * pi) ** .5), 16, 6, b.tor, .004)
    sk = text("X", m["ink"], .03, vial, (0, -.0258, .048), (pi / 2, 0, 0), "rye.ttf", .0004)
    light("AREA", (-3.2, -4.5, 3.4), 170, (1, .84, .68), 3.2, target=(0, 0, 1.2)); light("AREA", (0, 4.5, 7), 900, (1, .80, .58), 9, target=(0, 14, 2.5)); light("AREA", (3.4, -2.6, 1.6), 40, (.62, .74, 1), 2.5, target=(0, 0, 1.2))
    dust(cp, ((-4.5, 4.5), (2.0, 3.6), (.0, .1)), 12, (.5, .8), 2, (.95, .66, .40), a=.30); dust(cp, ((-2.4, 2.4), (.95, 1.9), (.05, .2)), 12, (.4, .7), 4, (.95, .66, .40), a=.35)
    def f(t):
        h.pose(loc=(0, 0, .02), lean=(.10, .10, 0), hz=-.13, head=(-.16, .30, .10), look=(.25, .30), lid=.42, brow=.6, brang=-.42, mouth="open", mo=.72, hl=(.0, -.75, 0), hr=(0, .75, 0), L=(.55, -.10, .46), R=(-.55, -.10, .52), pL=(.2, .3, -1), pR=(-.2, .3, -1), fL=(.10, -.16, .0, -.1), fR=(-.10, .28, .0, .95)); h.eyes["L"].rotation_euler = (.22, 0, -.28)
        a.pose(loc=(1.17, .06, 0), rz=-.34, lean=(.14, .13, 0), head=(-.04, -.02, -.34), look=(-.35, -.05), brow=.7, brang=-.35, mouth="flat", fL=(.15, -.20, 0), fR=(-.14, .16, .0, .5), hz=-.03)
        b.pose(loc=(-1.03, .08, 0), rz=.26, lean=(.12, -.12, 0), head=(-.06, .04, -.10), look=(.15, .05), lid=.12, brow=.5, brang=-.12, mouth="grin", fL=(.12, .16, .0, .5), fR=(-.14, -.2, 0), hz=-.04)
        p, d = seg(h, "L", 1, .30); grasp(a, "R", p, d, (-.1, -.25, 1), .050, pole=(-.2, .6, -1))
        p, d = seg(h, "R", 1, .30); grasp(b, "L", p, d, (.1, -.25, 1), .050, pole=(.2, .6, -1))
        C = Vector((1.62, -.38, 1.02)); ax = Vector((.12, -.10, 1)); put(btl, C, ax, .12); grasp(a, "L", C, ax, (-.55, -.6, 0), .046, pole=(.8, .5, -.6))
        w = Vector((-1.60, -.16, 1.60)); palm(b, "R", w, (-.40, -.05, 1), (.1, -1, 0), pole=(-1, .1, -.6))
        cam.at(cp, (.0, 0, 1.36), (0, -.30, 1.6), t=t)
    return f

def s_car():
    m = M(); S = Vector((-.75, .75, .62)); sky(S, hor=(.95, .74, .48), mid=(.36, .56, .80), top=(.07, .22, .55), cloud=(1, .93, .82), amt=.9, strength=.85); sun(S, 9.5, (1, .78, .48)); cp = (1.95, -2.35, 2.26); cam = Cam(46, 2.4)
    rut = lambda x, y: -.05 * math.exp(-((abs(x) - .98) / .16) ** 2) + .02 * math.exp(-(x / .4) ** 2); ground(m["dirt"], 12, 70, (0, 22, 0), .05, 170, rut); pebbles(m["dirt"], 500, -3, 3, -3, 9, 6, (.01, .05))
    bank = lambda x, y: .22 * ss(3.2, 5, abs(x)) + .5 * noise.noise(Vector((x * .05, y * .05, 3))) * ss(6, 20, abs(x)); g = [ground(m["grass"], 44, 80, (sd * 25.2, 28, -.03), .08, 80, bank) for sd in (-1, 1)]
    for sd in (-1, 1):
        blades(m["grass"], 6000, (min(sd * 2.9, sd * 5.4), max(sd * 2.9, sd * 5.4), -2, 26), (.10, .34), 3 + sd, .012); blades(m["straw"], 2500, (min(sd * 3, sd * 5.2), max(sd * 3, sd * 5.2), -2, 26), (.15, .42), 9 + sd, .009)
        for i in range(17):  # rail fence
            y = -2 + i * 2.2; x = sd * 5.0; box(m["wood"], .13, .13, 1.25, loc=(x, y, .78), rot=(0, .04 * math.sin(i * 2), 0)); [rod(m["wood"], (x, y, .62 + k * .33 + .03 * math.sin(i)), (x, y + 2.2, .62 + k * .33 + .03 * math.sin(i + 1)), .045) for k in range(3)]
        cm = mat("cornl", (.17, .25, .045), .7, vary=.8, vscale=3, col2=(.33, .30, .08)); corn = once_("corn", lambda: blades(cm, 900, (-.9, .9, -.9, .9), (1.2, 2.3), 5, .035)); [inst(corn, None, (sd * (6.6 + i * 1.7), y * 1.8, .2), (0, 0, i * 1.57 + y)) for i in range(6) for y in range(0, 26)]
    for i, (x, y, h) in enumerate(((-7, 17, 7), (-13, 26, 9), (8.5, 21, 7.5), (15, 32, 10), (-9, 38, 9), (6.2, 44, 9), (21, 24, 8), (-22, 34, 10))): tree(m, (x, y, .2), h, i, n=2200)
    for i in range(6): y = 6 + i * 9; box(m["wood"], .16, .16, 6.4, loc=(-4.3, y, 3.2)); box(m["wood"], 1.3, .10, .12, loc=(-4.3, y, 5.9)); [tube(m["black"], [(-4.3 + dx, y + 9 * k, 6.0 - 1.4 * k * (1 - k)) for k in np.linspace(0, 1, 9)], .012, n=5) for dx in (-.55, .55)]
    hm = mat("hill", (.16, .22, .13), .95, vary=.5, vscale=.25)
    for i in range(11): lathe([(15, -1), (9.5, 2.0), (4, 4.0 + i % 3), (.1, 4.6 + i % 3)], hm, 24, loc=(-55 + i * 11, 78 + 5 * (i % 2), 0))
    c = car(m); own("car", c["root"]); piv = steer(m, c["root"], (-.42, -.50, 1.36), -1.0); box(m["woodx"], 1.5, .52, .03, c["root"], (0, -.56, .665)); own("steer", piv); piv.parent = None
    lz = Char(**LORZ); dr = Char(**DRIV); r1 = Char(**RUN5); r2 = Char(**HICKS); own("lorz", lz.root); own("driver", dr.root); own("runner7", r1.root); own("hicks", r2.root)
    gl = anim(empty()); lem = mat("lemon", (.80, .60, .16), .08, coat=1, spec=.8); join([lathe([(.030, 0), (.034, .004), (.040, .15), (.041, .152), (.036, .15), (.030, .012)], m["glass"], 28), lathe([(.027, .012), (.034, .118), (.001, .12)], lem, 24), rod(m["red"], (-.01, 0, .02), (.028, 0, .235), .005), ball(lem, 1, None, (-.040, 0, .150), None, (.007, .030, .030), n=14)]).parent = gl; own("lemonade", gl)
    wk = mat("wick", (.46, .27, .10), .6, vary=.6, vscale=20); rr = lambda a, k: Vector((.40 + .245 * k * math.copysign(abs(math.cos(a)) ** .35, math.cos(a)), -.08 + .165 * k * math.copysign(abs(math.sin(a)) ** .35, math.sin(a)), 0))
    bk = [join([box(m["dark"], .44, .28, .20, loc=(.40, -.08, .99), bev=.03)] + [tube(wk, [rr(a, .90 + .03 * i / 9 + .022 * math.sin(a * 24 + pi * i)) + Vector((0, 0, .892 + i * .0235)) for a in np.linspace(0, 2 * pi, 145)[:-1]], .0135, closed=True, n=6) for i in range(10)] + [tube(wk, [rr(a, 1.0) + Vector((0, 0, 1.128 + .006 * math.sin(a * 30))) for a in np.linspace(0, 2 * pi, 97)[:-1]], .019, closed=True, n=8)]),
        patch(mat("cloth", (.74, .70, .62), .85, sheen=.3, bump=(60, .3)), lambda u, v: Vector((.40 + (u - .5) * .60, -.08 + (v - .5) * .44, 1.180 + .022 * math.sin(u * 6 + 1) * math.sin(v * 5 + 1) ** 2 - .075 * max(abs(2 * u - 1), abs(2 * v - 1)) ** 14 * (1 + .3 * math.sin(u * 22 + v * 19)))), 40, 32, None, .007)]
    own("basket", *bk)
    light("AREA", (3.6, -4.2, 3.6), 210, (1, .84, .68), 3, target=(0, .9, 2)); light("AREA", (-3, -3.2, 2.4), 45, (.65, .78, 1), 2.5, target=(-.4, 0, 1.8))
    dust(cp, ((-3, 3), (4.2, 12), (.0, .8)), 24, (1.0, 2.1), 3, (.95, .70, .44), .45); dust(cp, ((-1.6, 1.7), (1.2, 2.6), (.05, .35)), 14, (.45, .8), 5, (.95, .70, .44), .45)
    def f(t):
        piv.location = (-.42, -.50, 1.36); nb = .012 * nz(t * 5, 2)
        lz.pose(loc=(.02, 1.12, .545 + nb), rz=.10, lean=(-.16, 0, 0), head=(.03, -.08, .30), look=(.16, -.02), lid=.40, brow=.05, brang=.12, brow2=1.0, mouth="grin", fL=(.13, -.40, .20, 1.0), fR=(-.13, -.41, .20, 1.0))
        dr.pose(loc=(-.42, -.02, .30 + nb), rz=0, lean=(.05, 0, 0), head=(-.02, 0, .06), look=(-.05, 0), lid=.15, brow=-.4, brang=.30, mouth="flat", fL=(.13, -.48, .39), fR=(-.13, -.48, .39))
        P = wmat(piv)
        for sd, q in ((1, -.3), (-1, pi + .3)):
            C = P @ Vector((.19 * math.cos(q), .19 * math.sin(q) * -1, 0)); ax = P.to_3x3() @ Vector((math.sin(q), math.cos(q), 0)); N = P.to_3x3() @ Vector((-math.cos(q), math.sin(q), 0)); grasp(dr, "L" if sd > 0 else "R", C, ax, N, .023, pole=(sd * .9, .3, -.7))
        C = Vector((.42, .80, 1.75)); put(gl, C, (.05, -.03, 1), .05); grasp(lz, "L", C, (.05, -.03, 1), (-.75, -.5, 0), .039, pole=(.8, .4, -.7))
        palm(lz, "R", (-.46, .98, 2.10), (-.22, -.06, 1), (.35, -1, 0), pole=(-1, .2, -.6))
        r1.pose(loc=(1.62, 3.3, .02), rz=.05, lean=(.16, .03, 0), head=(-.12, .10, .10), look=(-.45, .10), lid=.3, brow=.8, brang=-.45, mouth="open", L=(.34, -.26, .26), R=(-.36, .10, .02), fL=(.11, .26, .16, .9), fR=(-.11, -.2, 0), hz=-.05)
        r2.pose(loc=(2.65, 5.9, .02), rz=0, lean=(.12, -.04, 0), head=(-.08, -.12, -.10), look=(-.2, .1), lid=.4, brow=.5, brang=-.4, mouth="wavy", L=(.36, .08, .02), R=(-.34, -.26, .24), fL=(.11, -.2, 0), fR=(-.11, .26, .16, .9), hz=-.05)
        cam.at(cp, (.12, .75, 1.86), (.05, .78, 2.12), t=t)
    return f

def s_fair():
    m = M(); S = Vector((.85, .75, .34)); sky(S, hor=(1.0, .64, .36), mid=(.55, .56, .66), top=(.12, .22, .48), cloud=(1, .76, .58), amt=.85, strength=.8); sun(S, 9, (1, .68, .36)); cp = (.0, -3.55, 1.50); cam = Cam(35, 3.2)
    pv = stone_paving(); mesh("pave", [(-30, -8, 0), (30, -8, 0), (30, 6.4, 0), (-30, 6.4, 0)], [(0, 1, 2, 3)], pv, False); balustrade(m, (-22, 6.0, 0), (22, 6.0, 0), .58); water((0, 30, -1.0), 130, 48)
    palace(m, (-5, 52, -.8), 34, 8.5, 7, True, 0, 18); palace(m, (-34, 40, -.8), 24, 6.5, 6, False, .75, 12); palace(m, (30, 56, -.8), 26, 6.5, 6, False, -.35, 12); bigwheel(m, (22, 40, -.8), 10.5, .25)
    for i, (x, y) in enumerate(((-24, 50), (-14, 47), (6, 47), (13, 48), (-29, 46), (17, 50), (34, 50))): tree(m, (x, y, -.8), 6.5 + i % 3, i, n=1500)
    boat(m, (.6, 24, -.95), .22, (1, 2, 5)); boat(m, (9.5, 21, -.95), -.3, (4, 3, 7)); boat(m, (-13, 25, -.95), .1, (8, 10, 9))
    for x in (-17, -10.2, -3.4, 3.4, 10.2, 17): lamppost(m, (x, 5.35, 0), 3.4)
    for i, x in enumerate((-13.6, -6.8, 6.8, 13.6)): flag(m, (x, 5.6, 0), 6.0, 1.7, i, (None, "red", "blue", None)[i])
    rs = random.Random(8); pos = [(-6.2, 3.6), (-5.2, 3.9), (-4.0, 4.7), (-2.95, 4.6), (-.15, 4.6), (2.9, 4.3), (3.9, 4.0), (4.9, 4.5), (6.2, 3.8), (7.2, 4.4), (-7.6, 4.4), (-8.7, 3.8), (8.8, 4.0), (10, 4.6), (4.3, 2.4), (5.6, 2.1)]
    for i, (x, y) in enumerate(pos): away = i % 3 != 0; person(m, rs.randrange(14), (x, y, 0), pi + rs.uniform(-.5, .5) if away else rs.uniform(-.6, .6), rs.choice([0, 0, 0, 1]), rs.uniform(.94, 1.03))
    for i, (x, y, c_) in enumerate(((-4.45, 4.35, (.74, .68, .58)), (3.4, 4.05, (.62, .20, .20)), (7.75, 4.1, (.30, .42, .55)))): parasol(m, c_, (x, y, 1.98), (.12, .12, i))
    # sign: huge fair, tiny olympics
    e = own("sign", empty(None, (-1.42, .55, 0), (0, 0, .16))); bd = mat("board", (.30, .025, .02), .55, vary=.35, vscale=3, coat=.2, bump=(20, .15)); L = [box(m["white"], .13, .13, 2.75, loc=(x, .10, 1.375)) for x in (-.72, .72)] + [box(bd, 2.05, .07, 1.02, loc=(0, 0, 2.03), bev=.02)] + [box(m["gold"], 2.15, .10, .07, loc=(0, -.01, z)) for z in (1.50, 2.56)] + [box(m["gold"], .07, .10, 1.10, loc=(x, -.01, 2.03)) for x in (-1.04, 1.04)] + [ball(m["gold"], .10, None, (x, .10, 2.80), n=16) for x in (-.72, .72)]; join(L).parent = e
    n = 17
    for i in range(n): [ball(m["bulb"], .026, e, (-1.04 + 2.08 * i / (n - 1), -.075, z), n=10) for z in (1.50, 2.56)]
    for i in range(1, 8): [ball(m["bulb"], .026, e, (x, -.075, 1.50 + 1.06 * i / 8), n=10) for x in (-1.04, 1.04)]
    cr = mat("signcream", (.86, .74, .48), .5, emit=.12); text("WORLD'S", cr, .36, e, (0, -.05, 2.27), (pi / 2, 0, 0), "rye.ttf", .012); text("FAIR", cr, .50, e, (0, -.05, 1.83), (pi / 2, 0, 0), "rye.ttf", .012)
    ar = empty(e, (.12, -.02, 1.17), (0, .13, 0)); A = [(-.34, -.075), (.24, -.075), (.24, -.125), (.40, 0), (.24, .125), (.24, .075), (-.34, .075)]; mesh("arrow", [(x, y, z) for y in (-.0, .03) for x, z in A], [tuple(range(7)), tuple(range(13, 6, -1))] + [(i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7) for i in range(7)], mat("arrowc", (.80, .72, .55), .7, vary=.4, vscale=6, bump=(20, .2)), False, ar); ar.scale = (1.35,) * 3; text("olympics", m["ink"], .105, ar, (-.04, -.004, 0), (pi / 2, 0, 0), "rye.ttf", .0008); ball(m["iron"], .012, ar, (-.29, -.004, .03), n=8)
    box(m["white"], .05, .05, 1.5, e, (.12, .045, .75))
    fx = Char(**FELIX); own("felix", fx.root); cs = anim(empty()); lt = mat("case", (.20, .085, .035), .45, coat=.2, bump=(70, .25), vary=.3); hx = [(0, -.085, 0), (0, -.080, .045), (0, -.055, .062), (0, .055, .062), (0, .080, .045), (0, .085, 0)]
    join([box(lt, .16, .52, .34, loc=(0, 0, -.175), bev=.03, seg=4), tube(m["dark"], hx, .014, n=10)] + [box(m["dark"], .168, .035, .348, loc=(0, y, -.175), bev=.008) for y in (-.16, .16)] + [box(m["brass"], .175, .05, .04, loc=(0, y, -.07)) for y in (-.16, .16)]).parent = cs; own("suitcase", cs)
    lt_ = anim(empty()); join([box(m["paper"], .24, .16, .008, bev=.001), box(m["red"], .032, .04, .0095, loc=(.085, .045, 0), bev=.001)] + [box(m["ink"], .10, .005, .0092, loc=(-.02, -.01 - i * .022, 0), bev=0) for i in range(3)]).parent = lt_; own("letter", lt_)
    light("AREA", (-2.6, -4.6, 3.0), 170, (1, .82, .66), 2.8, target=(.8, 0, 1.3)); light("AREA", (3.6, -2.4, 1.6), 30, (.65, .75, 1), 2.2, target=(.9, 0, 1.2)); light("AREA", (-1.4, -1.2, 2.1), 10, (1, .62, .3), .8, target=(.9, 0, 1.4))
    def f(t):
        fx.pose(loc=(.98, .0, 0), rz=-.38, lean=(-.03, 0, 0), head=(-.10, .06, -.26), look=(-.42, .20), lid=.0, brow=.95, brang=-.22, mouth="o", mo=1.1, fL=(.13, -.06, 0), fR=(-.13, .05, 0))
        H = Vector((.55, -.05, .60)); r = Matrix.Rotation(-.38, 3, "Z"); cs.rotation_euler = (0, 0, -.38); cs.location = H - Vector((0, 0, .062)); grasp(fx, "R", H, r @ Vector((0, 1, 0)), r @ Vector((.35, 0, -1)), .015, pole=(-.8, .5, -.3))
        C = Vector((1.13, -.40, .98)); ax = r @ Vector((.25, 0, 1)); N = r @ Vector((-1, -.35, .25)); N = (N - ax * N.dot(ax.normalized())).normalized(); grasp(fx, "L", C, ax, N, .022, pole=(.8, .4, -.7), plate=True)
        ax.normalize(); X = -N; Z = X.cross(ax); lt_.rotation_mode = "QUATERNION"; lt_.rotation_quaternion = Matrix((X, ax, Z)).transposed().to_quaternion(); lt_.location = C + N * .105
        cam.at(cp, (.04, 0, 1.66), (.98, -.30, 1.35), t=t)
    return f
def stone_paving():
    m = mat("pave", (.42, .35, .27), .7); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; K = nt.links.new; t = N("ShaderNodeTexCoord"); k = N("ShaderNodeTexBrick"); k.inputs["Scale"].default_value = 1.; k.inputs["Color1"].default_value = (.46, .38, .29, 1); k.inputs["Color2"].default_value = (.36, .295, .225, 1); k.inputs["Mortar"].default_value = (.16, .12, .09, 1); k.inputs["Mortar Size"].default_value = .012; k.inputs["Brick Width"].default_value = .9; k.inputs["Row Height"].default_value = .55; K(t.outputs["Object"], k.inputs["Vector"]); K(k.outputs["Color"], b.inputs["Base Color"])
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3; K(t.outputs["Object"], n.inputs["Vector"]); g = N("ShaderNodeMapRange"); g.inputs[3].default_value = .28; g.inputs[4].default_value = .8; K(n.outputs[0], g.inputs[0]); K(g.outputs[0], b.inputs["Roughness"]); p = N("ShaderNodeBump"); p.inputs["Strength"].default_value = .4; p.inputs["Distance"].default_value = .02; p.invert = True; K(k.outputs["Fac"], p.inputs["Height"]); K(p.outputs[0], b.inputs["Normal"]); return m
def s_cast():
    m = M(); world((.55, .60, .70), .35); cam = Cam(52, 7); wl = mat("studio", (.34, .245, .165), .9, vary=.4, vscale=.5); patch(wl, lambda u, v: Vector(((u - .5) * 30, 1.6 + 5 * min(1, max(0, v - .35) * 4) ** 1 * 0 + (0 if v > .5 else (v - .5) * 24), max(0, v - .5) * 14)), 4, 40)
    order = [("driver", DRIV), ("trainer1", TR1), ("hicks", HICKS), ("trainer2", TR2), ("lorz", LORZ), ("felix", FELIX), ("sullivan", SULL), ("runner7", RUN5)]; C = [(n, Char(**{**c, "sit": False})) for n, c in order]; [own(n, c.root) for n, c in C]
    light("AREA", (-4, -5, 5), 520, (1, .86, .70), 3, target=(0, 0, 1.2)); light("AREA", (5, -3, 3), 130, (.62, .74, 1), 3, target=(0, 0, 1.2)); light("AREA", (0, 1.3, 4.6), 260, (1, .75, .5), 5, target=(0, -.4, 1.2))
    ex = dict(driver=dict(mouth="flat", brow=-.3, brang=.2), trainer1=dict(mouth="flat", brow=.1, brang=.12), hicks=dict(mouth="frown", brow=.4, brang=-.35, lid=.42), trainer2=dict(mouth="smile", brow=.5, brow2=.0, lid=.25), lorz=dict(mouth="grin", brow=.0, brow2=.7, lid=.25), felix=dict(mouth="smile", brow=.6), sullivan=dict(mouth="flat", brow=-.5, brang=.30), runner7=dict(mouth="open", mo=.7, brow=.5, brang=-.3))
    def f(t):
        for i, (n, c) in enumerate(C): c.pose(loc=((i - 3.5) * .98, 0, 0), rz=-(i - 3.5) * .04, look=(0, 0), L=(.36 + .42 * (c.fat - 1), -.06, .04 + .1 * (c.fat > 1.2)), R=(-.36 - .42 * (c.fat - 1), -.06, .04 + .1 * (c.fat > 1.2)), pL=(1, .15, .1 if c.fat > 1.2 else -.5), pR=(-1, .15, .1 if c.fat > 1.2 else -.5), **ex[n])
        cam.at((0, -6.75, 1.35), (0, 0, 1.12), 6.4, t=t)
    return f
SHOTS = dict(cast=(5, s_cast), finish=(5, s_finish), car=(5, s_car), fair=(5, s_fair))
EXPO = dict(finish=.30, car=.25, fair=.10)
HAZE = dict(finish=((1.0, .70, .42), 6, 40, .42), car=((.98, .78, .55), 7, 90, .55), fair=((1.0, .74, .55), 10, 110, .42))
