"""Section 1: the poisoned champion, the three suspects, the title. 0 - 38.91 s"""
from shared import *
F = dict(expo=.3, haze=HAZE["finish"]); V = .52
def surround(m):
    """Fields, trees and hills past the edge of the stadium ground."""
    gr = m["grass"]; mesh("field", [(-160, -40, -.06), (160, -40, -.06), (160, 160, -.06), (-160, 160, -.06)], [(0, 1, 2, 3)], gr, False); mesh("cinder", [(-60, -40, -.03), (60, -40, -.03), (60, 7, -.03), (-60, 7, -.03)], [(0, 1, 2, 3)], m["dirt"], False)
    for i, (x, y) in enumerate(((22, 16), (27, 22), (33, 15), (40, 24), (47, 17), (56, 26), (-22, 17), (-29, 23), (-37, 16), (-46, 25), (30, 34), (19, 28), (-20, 30))): tree(m, (x, y, -.06), 6 + i % 4, i % 5, n=1300)
    hm = mat("hill", (.16, .22, .13), .95, vary=.5, vscale=.25); [lathe([(18, -1), (11, 2.4), (4, 4.6 + i % 3), (.1, 5.2 + i % 3)], hm, 24, loc=(-80 + i * 16, 95 + 6 * (i % 2), 0)) for i in range(11)]
def walkto(ch, t, v, f, lift=.09, ph=0., arms=False, run=False, lean=.06): return gait(ch, t, f, v / (4 * f * ch.root.scale.x), lift, ph, run, arms, lean)[0]
def trio(m):
    """Hicks carried by his trainers. Returns pose(t, y): y is where Hicks is, they come towards -Y."""
    h = Char(**HICKS); a = Char(**TR1); b = Char(**TR2); own("hicks", h.root); own("trainerA", a.root); own("trainerB", b.root); sweat(h, [(-.12, .23, .016), (.17, .21, .013), (.02, .26, .012), (-.25, .10, .013), (.26, .06, .014)])
    btl = bottle(m); own("bottle", btl); vial = bottle(m, "", .15, .024); vial.parent = b.tor; vial.location = b.front(-.135, .315, .034) + Vector((0, 0, -.045)); vial.rotation_euler = (0, .10, 0); patch(b.cloth, lambda u, v: b.front(-.135 + (u - .5) * .085, .27 + .07 * v, .004 + .066 * math.sin(clamp(u, .001, .999) * pi) ** .5), 16, 6, b.tor, .004); text("X", m["ink"], .03, vial, (0, -.0258, .048), (pi / 2, 0, 0), "rye.ttf", .0004)
    def pose(t, y, look=(.25, .30), roll=0.):
        kh, _ = gait(h, t, 1.9, .17, .10, 0, True, False); kh.update(hz=-.10, lean=(.10 + .03 * math.sin(t * 2.1), .10 + .04 * math.sin(t * 1.7), 0)); w = .05 * math.sin(t * 2.3)
        h.pose(loc=(0, y, .055), head=(-.16 + .07 * math.sin(t * 1.3), .28 + roll + .10 * math.sin(t * 1.05), .10 + .16 * math.sin(t * .8)), look=(look[0] * math.sin(t * 1.4 + .8), look[1] * (.6 + .4 * math.sin(t))), lid=max(.42 + .12 * math.sin(t * .9), blink(t, 2.1) * .95), brow=.6, brang=-.42, mouth="open", mo=.62 + .22 * math.sin(t * 2.6), hl=(0, -.75 + w, 0), hr=(0, .75 + w, 0), L=(.55, -.10, .46), R=(-.55, -.10, .52), pL=(.2, .3, -1), pR=(-.2, .3, -1), **kh); h.eyes["L"].rotation_euler = (.2 * math.sin(t * 1.1), 0, -.30 * math.cos(t * .9))
        ka = walkto(a, t, V, .92, ph=.1); ka.update(lean=(.12, .11, 0)); kb = walkto(b, t, V, .80, ph=.62); kb.update(lean=(.10, -.10, 0))
        a.pose(loc=(1.17, y + .06, 0), rz=-.34, head=(-.04, -.02, -.24 + .10 * math.sin(t * .9)), look=(-.35 + .3 * math.sin(t * 1.2), -.05), lid=blink(t, 3.1), brow=.7, brang=-.35, mouth="flat", **ka)
        b.pose(loc=(-1.03, y + .08, 0), rz=.26, head=(-.06, .04, -.10 + .22 * math.sin(t * .75)), look=(.15, .05), lid=max(.12, blink(t, 2.6, 1.3)), brow=.5, brang=-.12, mouth="grin", **kb)
        Y = Vector((0, y, 0)); p, d = seg(h, "L", 1, .30); grasp(a, "R", p, d, (-.1, -.25, 1), .053, pole=(-.2, .6, -1)); p, d = seg(h, "R", 1, .30); grasp(b, "L", p, d, (.1, -.25, 1), .053, pole=(.2, .6, -1))
        C = Vector((1.62, -.38, 1.02 + .02 * math.sin(t * 5.8))) + Y; ax = Vector((.12, -.10, 1)); put(btl, C, ax, .12); grasp(a, "L", C, ax, (-.55, -.6, 0), .046, pole=(.8, .5, -.6))
        palm(b, "R", Vector((-1.60 + .04 * math.sin(t * 7), -.16, 1.58)) + Y, (-.40 + .35 * math.sin(t * 7), -.05, 1), (.1, -1, 0), pole=(-1, .1, -.6))
    pose.h, pose.a, pose.b, pose.vial = h, a, b, vial; return pose
def s101():
    m = M(); set_stadium(m); surround(m); light_warm((0, .4, 1.2)); cam = Cam(50, 2.8); tr = trio(m); P = people(); cp = (0, -5, 1)
    dust(cp, ((-3, 3), (2.2, 3.6), (.0, .1)), 10, (.5, .8), 2, (.95, .66, .40), a=.30)
    def f(t): y = 2.1 - V * t; tr(t, y); cheer(t, P); k = ss(0, 6.8, t); cam.at((-1.2 + .75 * k, y - 5.3 + .75 * k, .75 + .25 * k), (0, y, 1.45), (0, y - .3, 1.55), t=t)
    return f
def s102():
    m = M(); set_stadium(m); light_warm((0, -1, 1.5)); cam = Cam(62, 2.4); tr = trio(m); P = people()
    def f(t): y = -.9 - V * t; tr(t + 6.8, y, roll=-.12); cheer(t, P); k = ss(0, 3.7, t); cam.at((.30 - .5 * k, y - 1.9 + .25 * k, 1.60), (.03, y - .1, 1.66), (.03, y - .35, 1.68), t=t, roll=.05 * math.sin(t * 1.3))
    return f
def s103():
    m = M(); set_stadium(m); surround(m); light_warm((0, -2, .8)); cam = Cam(44, 3); tr = trio(m); P = people(); pebbles(m["dirt"], 90, -2.5, 2.5, -7, -2, 8)
    def f(t): y = -2.7 - V * t; tr(t + 10.5, y); cheer(t, P); k = ss(.6, 4.1, t); cam.at((-1.0 + .5 * k, y - 2.7 - .9 * k, .30 + .55 * k), (0, y, .42 + .75 * k), (0, y - .1, .5), t=t)
    return f
def s104():
    m = M(); set_stadium(m, sign="FINISH"); surround(m); light_warm((0, 0, 1.2)); cam = Cam(36, 0); tr = trio(m); P = people()
    bd = mat("board", (.30, .025, .02), .55, vary=.35, vscale=3, coat=.2, bump=(20, .15)); box(bd, 11.5, .12, 1.75, loc=(0, 10.4, 8.15), bev=.03); [box(m["gold"], 11.7, .16, .10, loc=(0, 10.38, z)) for z in (7.26, 9.04)]; [box(m["white"], .14, .14, 1.5, loc=(x, 10.55, 6.9)) for x in (-5, 0, 5)]
    cr = mat("signcream", (.86, .74, .48), .5, emit=.12); text("OLYMPIC GAMES", cr, .72, None, (0, 10.31, 8.55), (pi / 2, 0, 0), "rye.ttf", .02); text("ST. LOUIS  1904", cr, .58, None, (0, 10.31, 7.78), (pi / 2, 0, 0), "rye.ttf", .02)
    r = random.Random(3); BL = [(anim(ball(mat("bal%d" % (i % 4), ((.5, .03, .03), (.05, .10, .40), (.75, .52, .10), (.75, .70, .6))[i % 4], .3, coat=.5), .22, None, None, None, (1, 1, 1.2), n=16)), r.uniform(-9, 9), r.uniform(6, 9.5), r.uniform(-7, 4), r.uniform(.9, 1.5)) for i in range(18)]
    def f(t):
        y = -.2 - V * t; tr(t + 14.6, y); cheer(t, P)
        for i, (o, x, yy, z, v) in enumerate(BL): o.location = (x + .3 * math.sin(t + i), yy, z + v * t * 1.6 + 1)
        k = ss(0, 4.4, t); cam.at((-5.5 + 2.5 * k, -12.5 + 1.5 * k, 7.6 - 4.6 * k), (0, 5 - 2.2 * k, 5.0 - 2.0 * k), 14, t=t)
    return f
WHITE = ((.74, .73, .69), (.12, .11, .10))
DOCS = [dict(tone=(.72, .45, .34), hair=(.62, .60, .56), eye=(.12, .2, .3), style="bald", beard="full", stache="walrus", coat="suit", cols=WHITE, tie=(.05, .06, .10), seed=41, specs=True, fat=1.2, drunk=.2, face=dict(w=1.02, l=.06, jaw=.2, chin=.06, ridge=.08), nshape="bulb", hs=.84, leg=1.15, sh=1.15, es=.8, browt=1.3),
        dict(tone=(.62, .37, .25), hair=(.03, .02, .015), eye=(.12, .07, .03), style="slick", stache="pencil", coat="suit", cols=WHITE, tie=(.30, .03, .03), seed=42, tall=1.10, drunk=.05, stub=.3, face=dict(w=.88, l=.18, jaw=.12, chin=.12, cheek=.1), nshape="hook", hs=.78, leg=1.36, sh=1.08, es=.8),
        dict(tone=(.76, .48, .35), hair=(.38, .15, .04), eye=(.10, .24, .16), style="short", beard="chops", coat="suit", cols=WHITE, tie=(.08, .12, .05), seed=43, tall=.96, drunk=.35, face=dict(w=1.08, l=.02, jaw=.32, chin=.05, jowl=.1), nshape="broad", hs=.86, leg=1.12, sh=1.22, es=.78, browt=1.3, fat=1.15),
        dict(tone=(.74, .48, .37), hair=(.10, .06, .035), eye=(.2, .2, .2), style="short", beard="goatee", stache="handlebar", coat="suit", cols=WHITE, tie=(.04, .04, .05), seed=44, tall=1.03, drunk=.1, specs=True, face=dict(w=.92, l=.12, jaw=.1, chin=.1), nshape="long", hs=.80, leg=1.26, sh=1.06, es=.8)]
def best_grasp(ch, side, C, ax, r, pole=None, near=None, n=16):
    """Grasp a bar from whichever side bends the wrist least. near: keep the angle chosen before, so the hand does not jump."""
    import io, contextlib; a = Vector(ax).normalized(); u = a.orthogonal().normalized(); v = a.cross(u); hd = ch.arms[side][2]; B = []
    with contextlib.redirect_stdout(io.StringIO()):
        for i in (range(n) if near is None else [near]):
            q = 2 * pi * i / n; N = u * math.cos(q) + v * math.sin(q); T = grasp(ch, side, C, ax, N, r, pole); B.append((hd.rotation_euler.to_quaternion().angle + 9 * max(0, (T - ch.arms[side][3]).length - .45), i))
        b = min(B); q = 2 * pi * b[1] / n; grasp(ch, side, C, ax, u * math.cos(q) + v * math.sin(q), r, pole)
    return b[1]
def s105():
    m = M(); set_stadium(m); surround(m); light_warm((0, -.6, 1.3)); cam = Cam(46, 3.2); P = people(); h = Char(**{**HICKS, "lids": .3}); own("hicks", h.root); D = [Char(**d) for d in DOCS]; [own("doc%d" % i, d.root) for i, d in enumerate(D)]
    st = own("stool", grp([cyl(m["woodx"], .155, .05, None, (0, 0, .37), n=28)] + [rod(m["wood"], (.11 * math.cos(a), .11 * math.sin(a), .375), (.19 * math.cos(a), .19 * math.sin(a), 0), .022) for a in (.8, 2.4, 4.0, 5.5)], None, (0, 0, 0)))
    def horn(nm):  # brass ear trumpet, unit length: bell at 0, ear end at 1
        e = own(nm, anim(empty())); grp([lathe(smoothprof([(.070, 0), (.062, .02), (.040, .08), (.026, .20), (.020, .5), (.017, .95), (.026, .985), (.026, 1.0)], 5), m["brass"], 32), lathe([(.074, 0), (.078, .008), (.072, .016)], m["gold"], 32, cap=False)] + [lathe([(.024, z), (.027, z + .01), (.024, z + .02)], m["gold"], 24, cap=False) for z in (.30, .78)], e); return e
    h1, h2 = horn("horn1"), horn("horn2")
    wt = anim(empty()); grp([cyl(m["gold"], .060, .020, None, (0, 0, -.01), n=32), cyl(mat("dial", (.85, .82, .74), .3, coat=.6), .050, .003, None, (0, 0, .0105), n=32), box(m["ink"], .004, .038, .002, loc=(0, .016, .0145), bev=0), box(m["ink"], .026, .004, .002, loc=(.012, 0, .0145), bev=0), ball(m["gold"], .014, None, (0, .070, 0), n=10)], wt); own("watch", wt)
    fn = anim(empty()); pl = mat("fanp", (.66, .55, .36), .8, bump=(40, .3)); grp([ball(pl, 1, None, (0, 0, .24), None, (.14, .006, .16), n=24), rod(m["wood"], (0, 0, -.10), (0, 0, .10), .013)], fn); own("fan", fn)
    HX = -.45; st.location = (HX, 0, 0)
    def listen(D_, hn, c, n, k=.60):  # bell on point c, thin end at the doctor's right ear, right hand round the pipe
        E = wmat(D_.head) @ Vector((-(D_.earx + .050), .015, -.015)); d = (E - c).normalized(); c = c + n * (.080 * math.sqrt(max(0, 1 - d.dot(n) ** 2)) + .012); d = E - c; put(hn, c, d, 0); hn.scale = (1, 1, d.length); D_.keep = best_grasp(D_, "R", c + d * k, d, .0215, (-.7, .5, -1), getattr(D_, "keep", None))
    for D_ in D: set_face(D_.face); D_.earx = side_x(-.015)
    def f(t):
        s = math.sin(t * 1.6); h.pose(loc=(HX, -.02, .42 + .196 * 1.04 - h.hipz * 1.04), lean=(-.02 + .03 * s, .05 * math.sin(t * 1.1), 0), head=(-.10, .30 * math.sin(t * 1.1 + .4), .2 * math.sin(t * .9)), look=(.35 * math.sin(t * 2.2), .2), lid=max(.45, blink(t, 1.7)), brow=.5, brang=-.4, mouth="wavy", L=(.34, -.10, .02), R=(-.34, -.10, .02), fL=(.17, -.40, .21), fR=(-.17, -.40, .21)); h.eyes["L"].rotation_euler = (.1, 0, -.35 * math.sin(t * 1.7))
        W = wmat(h.tor); n = (W.to_3x3() @ Vector((.30, -1, 0))).normalized(); c1 = W @ h.front(.11, .40, .016)
        D[0].pose(loc=(.42, -.24, 0), rz=-.95, lean=(.10 + .012 * s, 0, 0), head=(.02, -.16, .80), look=(-.35 * math.sin(t * 1.9), .1), lid=max(.2, blink(t, 2.9)), brow=.4, brang=-.1, mouth="flat", L=(.50, -.04, .08), fL=(.14, -.06, 0), fR=(-.14, .08, 0)); listen(D[0], h1, c1, n)
        D[3].pose(loc=(1.36, -.14, 0), rz=-.95, lean=(.12, 0, 0), head=(.02, -.18, .80), look=(-.2, .1), lid=max(.1, .95 * (ss(.4, .8, t) - ss(3.0, 3.3, t))), brow=.6, brang=-.1, mouth="smile", L=(.36, -.06, .04), fL=(.12, -.04, 0), fR=(-.12, .08, 0))
        W0 = wmat(D[0].tor); nb = (W0.to_3x3() @ Vector((.10, 1, 0))).normalized(); c2 = W0 @ D[0].front(.05, .36, .004, True); listen(D[3], h2, c2, nb)
        D[1].pose(loc=(-1.36, -.10, 0), rz=.95, lean=(.08, 0, 0), head=(.20, 0, .06), look=(.08, -.30), lid=max(.25, blink(t, 2.3, 1)), brow=.2, brang=.12, mouth="flat", R=(-.40, -.06, .04), fL=(.13, .06, 0), fR=(-.13, -.10, 0))
        TW = wmat(D[1].tor); C = TW @ Vector((.10, -.42, .27 + .01 * s)); ax = (TW.to_3x3() @ Vector((.15, 0, 1))).normalized(); N = TW.to_3x3() @ Vector((-1, -.15, 0)); N = (N - ax * N.dot(ax)).normalized(); grasp(D[1], "L", C, ax, N, .016, pole=(1, .4, .1), plate=True); X = N; Z = X.cross(ax); wt.rotation_mode = "QUATERNION"; Rm = Matrix((ax, -X, Z)).transposed(); Z = Rm.col[2]; wt.rotation_quaternion = Rm.to_quaternion(); wt.location = C + N * .058
        D[2].root.scale = (1.13,) * 3; D[2].pose(loc=(-.02, 1.02, 0), rz=.02, lean=(.06, 0, 0), head=(.06, .06 * s, .05), look=(.0, -.2), lid=blink(t, 2.0, .2), brow=.8, brang=-.4, mouth="o", mo=1, R=(-.42, -.06, .05), fL=(.13, 0, 0), fR=(-.13, 0, 0))
        a = .45 * math.sin(t * 9); C = wmat(D[2].tor) @ Vector((.46, -.20, .50)); ax = Vector((.10 + .5 * a, -.15, 1)).normalized(); fn.rotation_mode = "QUATERNION"; fn.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(ax); fn.location = C + ax * .02; grasp(D[2], "L", C, ax, (-.6, -.5, 0), .015, pole=(.9, .4, -.5))
        cheer(t, P, .04); k = ss(0, 4.2, t); cam.at((-.20 + .45 * k, -4.7 + .5 * k, 1.35), (-.02, 0, 1.12), (0, -.3, 1.4), t=t)
    return f
def set_vial(m, e):
    v = bottle(m, "", .34, .058); v.parent = e; sk = mat("skullw", (.80, .76, .66), .6); k = empty(v, (0, -.0600, .100)); ball(m["ink"], 1, k, (0, .001, 0), None, (.040, .003, .046), n=24)
    ball(sk, 1, k, (0, -.002, .008), None, (.023, .004, .021), n=18); box(sk, .022, .006, .014, k, (0, -.002, -.014), bev=.003); [ball(m["ink"], 1, k, (sd * .0085, -.0055, .007), None, (.0058, .002, .0066), n=10) for sd in (-1, 1)]; [ball(m["ink"], 1, k, (0, -.0055, -.003), None, (.002, .001, .003), n=8)]; [box(m["ink"], .0012, .001, .010, k, ((i - 1) * .0055, -.0055, -.015), bev=0) for i in range(3)]
    for a in (.62, -.62): box(sk, .066, .004, .0075, k, (0, -.0008, -.030), (0, a, 0), .002)
    return v
def s106():
    m = M(); set_desk(m); cam = Cam(55, 2.2); light("AREA", (.5, -1.2, .9), 5, (1, .75, .5), .5, target=(0, 0, .2)); e = own("vial", anim(empty(None, (0, 0, 0)))); set_vial(m, e); sp = own("spoon", grp([tube(m["steel"], [(-.05, 0, .012), (-.02, 0, .012), (.05, 0, .022), (.20, 0, .016), (.26, 0, .012)], .007, n=8), ball(m["steel"], 1, None, (-.085, 0, .012), None, (.045, .030, .010), n=16)], None, (.32, -.12, 0), (0, 0, .5)))
    pw = mat("powder", (.85, .83, .78), .95, bump=(90, .8)); own("powder", lathe([(.10, 0), (.085, .008), (.05, .028), (.02, .045), (.001, .05)], pw, 32, loc=(-.30, -.08, 0), fn=lambda p, a: p * (1 + .12 * math.sin(a * 5) * .6))); r = random.Random(2); [ball(pw, r.uniform(.002, .005), None, (-.30 + r.gauss(0, .11), -.08 + r.gauss(0, .08), .003), n=6) for _ in range(70)]
    wt = grp([cyl(m["gold"], .11, .025, n=40), cyl(mat("dial", (.85, .82, .74), .3, coat=.6), .095, .004, None, (0, 0, .025), n=40)] + [box(m["ink"], .004, .014, .001, loc=(.082 * math.sin(i * pi / 6), .082 * math.cos(i * pi / 6), .030), rot=(0, 0, -i * pi / 6), bev=0) for i in range(12)] + [ball(m["gold"], .018, None, (0, .125, .013), n=12)], None, (.66, .06, 0), (0, 0, -.4)); hd = [anim(empty(wt, (0, 0, .032))) for _ in range(2)]; box(m["ink"], .005, .075, .001, hd[0], (0, .034, 0), bev=0); box(m["ink"], .007, .05, .001, hd[1], (0, .02, .001), bev=0)
    Q = own("card", anim(empty())); box(m["paper"], .34, .46, .006, Q, (0, 0, .003), bev=.001); text("?", mat("stampred", (.45, .02, .02), .8), .42, Q, (0, 0, .0064), None, "rye.ttf", .0004); Q2 = own("card2", anim(empty())); box(m["paper"], .34, .46, .006, Q2, (0, 0, .003), bev=.001); text("?", MATS["stampred"], .42, Q2, (0, 0, .0064), None, "rye.ttf", .0004)
    def f(t):
        hd[0].rotation_euler = (0, 0, -t * .5); hd[1].rotation_euler = (0, 0, -t * .04 - 1); a = drop(t, 5.1, .9, .22); Q.location = (-.36, .34, a); Q.rotation_euler = (0, 0, .25); a = drop(t, 6.5, .9, .22); Q2.location = (.24, .52, a); Q2.rotation_euler = (0, 0, -.12)
        k = ss(0, 5, t); k2 = ss(4.4, 6.6, t); cam.at((lerp(lerp(-.75, -.18, k), -.10, k2), lerp(lerp(-1.05, -.80, k), -1.05, k2), lerp(lerp(.34, .20, k), .95, k2)), (lerp(0, -.06, k2), .08 * k2, lerp(.17, .12, k2)), (0, -.05, .15), t=t)
    return f
def s107():
    m = M(); set_desk(m, 1.15); cam = Cam(45, 3.5); d = [dossier(m, w, n, i + 1) for i, (w, n) in enumerate((("lorz", "FRED\nLORZ"), ("sullivan", "JAMES\nSULLIVAN"), ("felix_sleep", "FELIX\nCARVAJAL")))]; [own("file%d" % i, x) for i, x in enumerate(d)]
    def f(t):
        for i, e in enumerate(d): z = drop(t, .15 + i * .55, 1.3, .26); e.location = (-1.06 + i * 1.06, -.06 * (i % 2), .012 + z); e.rotation_euler = (.25 * min(1, z), 0, (.07, -.05, .06)[i])
        k = ss(1.7, 3.3, t); cam.at((lerp(0, .93, k), lerp(-1.25, -.55, k), lerp(2.55, 1.05, k)), (lerp(0, .93, k), lerp(0, .02, k), 0), t=t)
    return f
def s108():
    m = M(); set_desk(m, 1.2); cam = Cam(45, 3.5); e = own("case", anim(empty())); fo = mat("folder", (.46, .31, .15), .8, bump=(40, .2), vary=.3, vscale=4); join([box(fo, 2.05, 1.30, .012, loc=(0, 0, .006), bev=.004), box(fo, .55, .16, .010, loc=(-.68, .71, .005), bev=.004), box(m["paper"], 1.98, 1.23, .02, loc=(.03, -.02, -.012), bev=.002)]).parent = e
    ink = mat("titleink", (.045, .02, .012), .8); red = mat("stampred", (.45, .02, .02), .8); text("WHO POISONED", ink, .225, e, (0, .30, .0125), None, "rye.ttf", .0006); text("THE OLYMPIC", ink, .150, e, (0, .085, .0125), None, "rye.ttf", .0006); text("CHAMPION?", red, .27, e, (0, -.145, .0125), None, "rye.ttf", .0006); text("CASE 1904", ink, .085, e, (-.68, .705, .0115), None, "rye.ttf", .0004); s = stamp("TRUE STORY", size=.105, parent=e, loc=(.58, -.46, .0135), rz=.16)
    def f(t): z = drop(t, .05, 1.2, .25); e.location = (0, -.04, .024 + z); e.rotation_euler = (.2 * min(1, z), 0, .02); s.scale = (hit(t, 1.25),) * 3; k = ss(0, 3.3, t); cam.at((0, -1.0 + .12 * k, 2.25 - .22 * k), (0, -.02, 0), t=t)
    return f
SHOTS = {101: (0, 6.8, s101, F), 102: (6.8, 10.5, s102, F), 103: (10.5, 14.6, s103, F), 104: (14.6, 18.9, s104, F), 105: (18.9, 23.05, s105, F), 106: (23.05, 30.55, s106, {}), 107: (30.55, 35.6, s107, {}), 108: (35.6, 38.91, s108, {})}
