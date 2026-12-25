"""Section 7: case closed (shots 701-705)."""
from sec6 import *
GOLDEN = dict(expo=.55, haze=((1.0, .76, .45), 6, 60, .5))
COP = dict(tone=(.75, .44, .33), hair=(.32, .12, .04), eye=(.10, .24, .40), style="short", hat="bowler", stache="walrus", coat="suit", cols=((.020, .032, .075), (.018, .028, .062)), tie=(.02, .03, .07), seed=51, tall=1.08, drunk=.45, fat=1.22, blush=(.74, .20, .13), face=dict(w=1.04, l=.12, jaw=.38, chin=.12, ridge=.09), nshape="bulb", nose=1.05, stub=.2, hs=.80, leg=1.26, sh=1.24, es=.76, browt=1.3)
def cup_(m):
    """Trophy, stem at local z .07."""
    e = anim(empty()); g = m["gold"]; L = [lathe(smoothprof([(.062, 0), (.064, .012), (.040, .024), (.0135, .036), (.0135, .168), (.030, .183), (.070, .208), (.088, .258), (.094, .333), (.100, .348)], 4), g, 40, cap=False), lathe(smoothprof([(.096, .348), (.084, .258), (.060, .208), (.001, .190)], 4), g, 40, cap=False)] + [tube(g, [(sd * x, 0, z) for x, z in ((.090, .323), (.135, .333), (.150, .293), (.125, .248), (.078, .233))], .0085, n=8) for sd in (-1, 1)]; join(L).parent = e; return e
def medal(m, ch, col=None):
    g = col or m["gold"]; [patch(m["red" if sd > 0 else "blue"], lambda u, v, sd=sd: ch.front(sd * lerp(.012, .085, v) + (u - .5) * .026, lerp(.375, .50, v), .024 - .006 * v), 4, 10, ch.tor, .003) for sd in (-1, 1)]; c = ch.front(0, .345, .034); lathe([(.001, .006), (.036, .006), (.042, .009), (.046, .004), (.046, -.003), (.001, -.004)], g, 36, parent=ch.tor, loc=c, rot=(pi / 2, 0, 0)); text("1", m["ink"], .055, ch.tor, c + Vector((0, -.0068, 0)), (pi / 2, 0, 0), "rye.ttf", .0004)
def podium(m, y=.2):
    e = own("podium", empty(None, (0, y, 0))); L = []
    for x, w, h_, n in ((0, 1.02, .56, "1"), (-1.16, 1.24, .30, "2"), (1.20, 1.32, .20, "3")): L += [box(m["white"], w, .98, h_ - .03, loc=(x, 0, (h_ - .03) / 2)), box(m["red"], w + .03, 1.01, .045, loc=(x, 0, h_ - .0225))]
    join(L).parent = e; [text(n, mat("bred", (.36, .02, .02), .8), z, e, (x, -.4925, zz), (pi / 2, 0, 0), "rye.ttf", .002) for n, x, z, zz in (("1", 0, .36, .26), ("2", -1.16, .20, .125), ("3", 1.20, .13, .078))]; return y
def champion(m, cop=False):
    """Podium scene: returns fn(t) that poses everybody."""
    y0 = podium(m); h = Char(**HICKS); a = Char(**TR1); b = Char(**TR2); own("hicks", h.root); own("trainerA", a.root); own("trainerB", b.root); medal(m, h); sweat(h, [(-.12, .23, .016), (.17, .21, .013), (-.25, .10, .013), (.26, .06, .014)])
    c = own("cup", cup_(m)); br = own("broom", anim(empty())); st = mat("strawf", (.50, .38, .13), .9); join([rod(m["wood"], (0, 0, .24), (0, 0, 1.42), .0145, 12), lathe(smoothprof([(.095, 0), (.10, .02), (.075, .16), (.028, .25), (.020, .27)], 4), mat("bristle", (.52, .38, .14), .95, vary=.8, vscale=30, stretch=(1, 1, .1), bump=(70, 1)), 28, sy=.45)] + [tube(m["red"], [(r_ * math.cos(q), .45 * r_ * math.sin(q), z) for q in np.linspace(0, 2 * pi, 25)[:-1]], .006, closed=True, n=6) for r_, z in ((.075, .165), (.055, .20))]).parent = br
    def f(t, tired=0.):
        sw = 2 * pi * .36 * t; h.pose(loc=(.02, y0 + .02, .56), rz=0, lean=(.07 + .03 * math.sin(sw * .7), -.08 + .06 * math.sin(sw), 0), hz=-.10 + .012 * math.sin(sw * 2), head=(.02 + .10 * math.sin(sw * .7 + 1) + .12 * tired, -.10 + .20 * math.sin(sw + .5), .05), look=(.22 * math.sin(sw * 1.5), .10 * math.cos(sw * 1.5)), lid=max(.45 + .15 * tired, blink(t, 1.9)), brow=.5, brang=-.42, mouth="wavy" if (t % 6) < 4.4 else "smile", fL=(.15, -.08, 0), fR=(-.15, .06, 0)); h.eyes["L"].rotation_euler = (.15 * math.sin(sw * 1.5), 0, -.26 * math.cos(sw * 1.5))
        B = Vector((-.40, y0 - .30, .562)); H = T(h, (-.33, -.30, .30)); ax = (H - B).normalized(); H = hold(h, "R", None, H, ax, .0165, N=(.4, -.8, 0), pole=(-.9, .3, -.6)); ax = (H - B).normalized(); put(br, B, ax, 0); hold(h, "R", None, B + ax * (H - B).length, ax, .0165, N=(.4, -.8, 0), pole=(-.9, .3, -.6))
        hold(h, "L", c, T(h, (.27, -.30, .17)), Vector((.10 + .10 * math.sin(sw), -.06, 1)), .0165, .094, N=(-.75, -.5, 0), pole=(.8, .3, -.8))
        wv = .30 * math.sin(t * 8.5); stand_(a, 1.22, y0 + .02, .20, rz=-.10, t=t, ph=.3, flat=True, head=(-.04 + bob(t, .04, .8), 0, -.10 + .15 * math.sin(t * .8)), look=(.1 * math.sin(t), 0), brow=.7, mouth="flat"); openhand(a, "L", T(a, (.50, -.16, .62)), (.30 + wv, -.05, 1), (-.1, -1, 0), pole=(1, .1, -.6)); openhand(a, "R", T(a, (-.52, -.14, .06)), (-.1, -.2, -1), (1, 0, 0))
        wv = .30 * math.sin(t * 9 + 1); stand_(b, -1.17, y0 + .02, .30, rz=.10, t=t, ph=.8, flat=True, head=(-.05 + bob(t, .04, .7), 0, .08 + .15 * math.sin(t * .9 + 1)), look=(.1 * math.sin(t + 1), 0), brow=.7, mouth="grin", lid=max(.08, blink(t, 2.4))); openhand(b, "R", T(b, (-.48, -.16, .62)), (-.30 + wv, -.05, 1), (.1, -1, 0), pole=(-1, .1, -.6)); openhand(b, "L", T(b, (.36, -.06, .04)), (.1, -.2, -1), (-1, 0, 0))
    return f, h, a, b
# ---------- 701 ----------
def s701():
    m = M(); set_stadium(m, sign="WINNER"); light_warm((0, 0, 1.5)); light("AREA", (-1.5, -4.2, 3.2), 90, (1, .88, .74), 2, target=(0, 0, 1.8)); cam = Cam(46, 3.2); f7, h, a, b = champion(m); P = people(); cf = confetti(m, 110, ((-3.4, 3.4), (1.0, 3), (0, 4)), 5); p = Char(**COP); tophat(p, col=(.016, .026, .066), band=(.02, .02, .03), kind="cop"); own("policeman", p.root)
    [ball(MATS["brass"], .017, p.tor, p.front(sd * .085, z, .010), n=12) for sd in (-1, 1) for z in (.40, .28, .16, .04, -.08)]; bt_ = sec6._bt(p); ring = lambda z, off: [(lambda h: h[0] + Vector((math.cos(q), math.sin(q), 0)) * off)(bt_.ray_cast(Vector((2 * math.cos(q), 2 * math.sin(q), z)), Vector((-math.cos(q), -math.sin(q), 0)))) for q in np.linspace(0, 2 * pi, 65)[:-1]]
    RR = [ring(z, o_) for z, o_ in ((.150, .002), (.150, .010), (.200, .010), (.200, .002))]; mesh("belt", sum(RR, []), grid_faces(64, 4), mat("copbelt", (.015, .012, .011), .35, coat=.4), True, p.tor); box(MATS["brass"], .055, .010, .050, p.tor, p.front(0, .175, .014), None, .004)
    def f(t):
        f7(t); cheer(t, P, .13); cf(t); k, v = gait(p, t, f=1.05, st=.215, lift=.07, run=False, arms=False, lean=.03); x = -4.35 + v * t; sal = ss(2.35, 2.65, t) * (1 - ss(4.1, 4.5, t)); act(p, loc=(x, -1.55, 0), rz=pi / 2, head=(-.03, 0, -1.0 * ss(1.6, 2.2, t) * (1 - ss(4.6, 5.2, t)) * (1 if x < 9 else 0)), look=(-.25 * sal, .08), brow=.5, mouth="flat", lid=blink(t, 2.7), **k); c_ = math.sin(2 * pi * 1.05 * t)
        R = Rz(pi / 2); D = T(p, (-.47, -.05 - .07 * c_, .05)); U = wmat(p.head) @ Vector((-.50, -.19, .02)); openhand(p, "R", D.lerp(U, sal), vl((-.05, -.25, -1), (.62, -.05, .75), sal), vl((1, 0, 0), (.3, -.7, -.5), sal), pole=vl((-.8, .5, -.7), (-1, .3, -.4), sal)); openhand(p, "L", T(p, (.50, -.10 + .05 * c_, .07)), (.05, -.25, -1), (-1, 0, 0))
        cam.at(kf(t, (0, (-.35, -5.0, 1.55)), (5.3, (.05, -4.7, 1.62)), (7.1, (.10, -2.35, 1.95)), (9.06, (.06, -2.0, 2.08))), kf(t, (0, (-.05, 0, 1.38)), (5.3, (0, 0, 1.40)), (7.0, (.02, .1, 1.86)), (9.06, (.02, .1, 2.06))), kf(t, (0, (0, -.4, 1.6)), (9, (0, -.2, 2.0))), t=t)
    return f
# ---------- 702: Boston, on his own legs ----------
def s702():
    m = M(); set_stadium(m, sign="BOSTON 1905"); light_warm((0, 0, 1.2)); cam = Cam(46, 3.2); c = Char(**LORZ); own("lorz", c.root); P = people(); cf = confetti(m, 120, ((-3.4, 3.4), (1.7, 3.6), (0, 4)), 8); tm = mat("tape", (.74, .06, .05), .6, sheen=.3); N_ = 40; TP = []
    for sd in (-1, 1): o = own("tape", anim(patch(tm, lambda u, v: Vector((u, 0, v)), N_, 2, None, .003))); TP.append((sd, o))
    F, ST, TS = 1.6, .25, 2.75
    def f(t):
        k, v = gait(c, t, f=F, st=ST, lift=.13, lean=.10); y1 = lambda q: 4.55 - v * q; q = t - TS; s_ = ss(0, .35, q); y = y1(t) if q < 0 else y1(TS) - v * .175 * (1 - (1 - min(1, q / .35)) ** 2); pt = ss(3.55, 3.85, t); kick = ss(4.05, 4.3, t) * (1 - ss(4.8, 5.05, t)); lk = ss(3.5, 3.75, t) * (1 - ss(4.75, 5.0, t))
        S_ = dict(fL=(.13, -.05 - .34 * kick, .22 * kick, -.30 * kick), fR=(-.13, .04, 0, 0), hz=-.045 + bob(t, .008, .8), lean=(.02 + .12 * pt * (1 - kick) - .05 * kick, .03 * kick, 0)); K = {n: tuple(lerp(*z, s_) for z in zip(tuple(k[n]) + (0,) * (len(S_[n]) - len(k[n])), S_[n])) if isinstance(S_[n], tuple) else lerp(k[n], S_[n], s_) for n in S_}; up = ss(1.75, 2.1, t) * (1 - ss(3.3, 3.6, t))
        act(c, loc=(0, y, 0), rz=0, head=(-.04 + .26 * lk + bob(t, .03, 1.2), .05 * math.sin(t * 3), .12 * lk), look=(.05, -.28 * lk), brow=.55, brow2=.9, mouth="grin", mo=1.1, lid=blink(t, 2.3), **K)
        for sd, q_ in (("L", 1), ("R", -1)):
            g = k[sd]; A_ = Vector(g); B_ = Vector((q_ * .44, -.12, .78 + .03 * math.sin(t * 9))); C_ = Vector((q_ * .33, -.31, .02 + .04 * math.sin(t * 13) * pt)); w = A_.lerp(B_, up).lerp(C_, pt); fi = Vector((0, -.4, -.9)).lerp(Vector((q_ * .2, 0, 1)), up).lerp(Vector((-q_ * .55, -.15, -.85)), pt) if t > 1.7 else Vector((-q_ * .1, -.8, .5)); openhand(c, sd, T(c, w), fi, (-q_, -.2, 0) if pt < .5 else (-q_, .1, 0), pole=(q_ * .9, .5, -.5))
        tc = (4.55 - .985 - .335) / v; q = t - tc  # chest meets the tape
        for sd, o in TP:
            L = 3.45
            for i in range(N_):
                u = i / (N_ - 1)
                for j in (0, 1):
                    if q < 0: p = Vector((sd * (3.5 - 3.5 * u), .975, 1.12 + .03 * math.sin(t * 3 + u * 5) * math.sin(u * pi) - .02 * u + .07 * (j - .5)))
                    else: sn = .46 * ss(0, .06, q); a_ = 1.40 * ss(0, .75, q); r_ = u * (3.5 - sn - .75 * ss(.1, .7, q)); w = .10 * math.sin(u * 14 - t * 13) * u * math.exp(-q * .9) * ss(0, .1, q); p = Vector((sd * (3.5 - r_ * math.cos(a_ * u ** .6)), .975 - .25 * u * ss(0, .3, q) * (1 - ss(.6, 1.4, q)) + w, max(.055 + .07 * j, 1.12 - r_ * math.sin(a_ * u ** .6) * .9 + w + .07 * (j - .5))))
                    o.data.vertices[j * N_ + i].co = p
            o.data.update()
        cheer(t, P, .16); cf(t) if t > tc else [setattr(o_[0] if isinstance(o_, tuple) else o_, "location", (0, 0, -5)) for o_ in bpy.data.objects if o_.name.startswith("puffc")]
        cam.at(kf(t, (0, (-1.15, -2.9, .85)), (2.4, (-.55, -3.5, 1.15)), (3.4, (.35, -3.9, 1.05)), (4.1, (.45, -3.35, .92)), (5.6, (.40, -3.15, .90))), kf(t, (0, (0, 2.4, 1.05)), (2.4, (0, .3, 1.22)), (3.4, (.0, -.6, 1.06)), (4.1, (0, -.6, 1.0)), (5.6, (0, -.6, 1.0))), (0, y - .2, 1.4), t=t)
    return f
# ---------- orchard ----------
def apples(m, at, n, r, z, seed=1):
    rs = random.Random(seed); a_ = mat("applec", (.52, .045, .03), .22, coat=.8, vary=.5, vscale=5, col2=(.62, .40, .08)); L = []
    for _ in range(n): q = rs.uniform(0, 6.3); w = r * math.sqrt(rs.uniform(.2, 1)); p = Vector((at[0] + w * math.cos(q), at[1] + w * math.sin(q), rs.uniform(*z))); L += [ball(a_, .052, None, p, None, (1, 1, .9), n=12), rod(m["dark"], p + Vector((0, 0, .035)), p + Vector((.01, 0, .075)), .005, 5)]
    return join(L)
def orchard(m):
    S = Vector((-.8, .62, .34)); sky(S, hor=(1.0, .66, .32), mid=(.62, .56, .52), top=(.16, .26, .46), cloud=(1, .80, .52), amt=.8, strength=.85); sun(S, 9, (1, .68, .34)); light("AREA", (2.6, -4.2, 2.6), 170, (1, .84, .66), 3, target=(0, 0, .6)); light("AREA", (-3, -2.5, 1.4), 48, (.65, .76, 1), 2.4, target=(0, 0, .6))
    ground(m["grass"], 60, 60, (0, 16, 0), .10, 130, lambda x, y: .5 * noise.noise(Vector((x * .06, y * .06, 2))) * ss(4, 14, math.hypot(x, y)), 2.4); fr = lambda x, y: math.hypot(x * .8, y) < 1.15 or (y < -.2 and abs(y + 1.15) < .30)
    blades(m["grass"], 9000, (-6, 6, -2.2, 10), (.06, .20), 3, .010, fr); blades(m["straw"], 1800, (-6, 6, -2.2, 10), (.08, .24), 5, .008, fr); blades(m["grass"], 1500, (-2.2, 2.2, -1.4, 1.6), (.025, .06), 8, .008)
    k = 0
    for i, (x, y, h_) in enumerate(((.95, 1.75, 5.2), (-3.4, 3.4, 5.0), (4.6, 4.0, 5.2), (-6.4, 7.4, 5.4), (-1.4, 7.0, 5.0), (3.2, 8.6, 5.3), (7.8, 8.8, 5.4), (-9.5, 12, 5.6), (-4.2, 12.5, 5.2), (1.2, 13.5, 5.4), (6, 14, 5.4), (-1.5, 18, 5.6), (10.5, 16, 5.6))): tree(m, (x, y, 0), h_, i + 1, n=2000); apples(m, (x, y), 26, 1.5, (1.95, 3.6), i)
    apples(m, (.8, 1.2), 9, 1.3, (.045, .046), 77) if 0 else None; rs = random.Random(5); a_ = MATS["applec"]
    for x, y in ((1.75, .95), (1.45, .35), (1.95, .25), (-1.65, .75), (.15, 1.35), (-1.35, 1.5), (2.3, 1.2)): ball(a_, .052, None, (x, y, .048), (rs.random(), rs.random(), 0), (1, 1, .9), n=16)
    hm = mat("hill", (.20, .24, .11), .95, vary=.5, vscale=.25); [lathe([(15, -1), (9.5, 2.0), (4, 4.0 + i % 3), (.1, 4.6 + i % 3)], hm, 24, loc=(-44 + i * 11, 52 + 5 * (i % 2), 0)) for i in range(9)]
def snail(m, s=1.):
    """Snail heading -X. Returns (root, head)."""
    e = anim(empty()); e.scale = (s,) * 3; sk = mat("snailsk", (.42, .33, .19), .35, coat=.5, bump=(60, .4)); sh = mat("snailsh", (.44, .20, .07), .3, coat=.7, vary=.7, vscale=7, col2=(.70, .50, .26)); L = [ball(sk, 1, None, (0, 0, .013), None, (.085, .024, .014), n=22)]; c = Vector((.018, 0, .062))
    P = [(c.x + r_ * math.cos(q), .004 * (q / 12), c.z + r_ * math.sin(q)) for q in np.linspace(0, 4.6 * pi, 70) for r_ in (.036 * (1 - q / 15.5),)]; L.append(tube(sh, P, .021, n=14, taper=lambda k: 1.15 - .72 * k)); L.append(ball(sh, 1, None, c, None, (.038, .017, .038), n=20)); join(L).parent = e
    hd = anim(empty(e, (-.072, 0, .016))); L = [tube(sk, [(.02, 0, -.004), (-.008, 0, .014), (-.022, 0, .034)], .0145, n=12, taper=lambda k: 1.1 - .15 * k), ball(sk, .0155, None, (-.024, 0, .037), n=14)] + [q for sd in (-1, 1) for q in (tube(sk, [(-.022, sd * .006, .046), (-.034, sd * .014, .078)], .0030, n=6), ball(mat("white", (.8, .78, .74), .2, coat=1), .0088, None, (-.035, sd * .0145, .082), n=12), ball(m["black"], .0042, None, (-.0425, sd * .0155, .083), n=8))]; join(L).parent = hd; return e, hd
def beret_pillow(m):
    fe = mat("berp", (.03, .09, .34), .75, sheen=.45, bump=(150, .3)); e = anim(empty()); join([ball(fe, 1, None, (0, 0, .017), None, (.28, .26, .017), n=36, fn=lambda p: p * (1 + .05 * noise.noise(p * 3))), tube(fe, [(.24, .0, .024), (.29, .0, .034), (.32, .01, .03)], .010)]).parent = e; return e
def felix_down(fx, bp, t, x, y, rz, up=0., stretch=0., snore=1., look_=(0, 0), eyes=1., head=0., mouth="o"):
    """Felix on his back (up=0) to sitting (up=1). Feet point where rz points."""
    s_ = fx.root.scale.x; br = .5 + .5 * math.sin(2 * pi * .32 * t); gz = ground_z(x, y); an = lerp(-1.42, -.10 - .10 * stretch, up); hp = lerp(.215, .20, up); z0 = gz + s_ * (hp - fx.hipz); gr = (gz - z0) / s_; F = lambda sd, q: (sd * .16, -.62 + q, gr + .075, -1.15)
    fx.pose(loc=(x, y, z0), rz=rz, lean=(an, 0, 0), head=(lerp(.34, 0, up) - .20 * stretch, .10 * (1 - up) + head * .1, head), look=look_, lid=eyes, brow=.3 + .6 * stretch, mouth=mouth, mo=.55 + .35 * br * snore, fL=F(1, .0), fR=F(-1, .05)); lie = 1 - up
    for sd, q in (("L", 1), ("R", -1)):
        A_ = Vector((q * .15, -.325 - .014 * br, .10 + .07 * (q > 0))); B_ = Vector((q * .40, -.06, .10)); C_ = Vector((q * .44, -.10, .80 + .03 * math.sin(t * 7))); w = A_.lerp(B_, ss(0, .7, up)).lerp(C_, stretch); f_ = Vector((-q * .95, -.12, .10)).lerp(Vector((q * .1, -.2, -1)), ss(.2, .8, up)).lerp(Vector((q * .25, 0, 1)), stretch); d_ = Vector((0, 1, 0)).lerp(Vector((-q, 0, 0)), max(up, stretch)); TR = wmat(fx.tor).to_3x3(); sg = T(fx, w); S = fx.arms[sd][3]; v = wmat(fx.tor).inverted() @ sg - S
        if v.length > .45: sg = T(fx, S + v * (.45 / v.length))
        pl = TR @ Vector((q * .9, .1 + .2 * up, -.5)); _elb(fx, sd, sg, TR @ f_, TR @ d_, pl)
    H = [o for o in fx.head.children if o.type == "EMPTY" and any(c.type == "MESH" for c in o.children) and o not in [z[0] for z in fx.brow.values()] and o not in fx.mouth.values()][-1]; show_hat(H, fx, up > .97 and stretch < 0)
    return H
def _elb(ch, side, W, f_, d_, pole): sec6._elbow(ch, side, lambda p: palm(ch, side, W, f_, d_, p), pole)
def show_hat(E, ch, on): E.scale = (.93 * ch.face.get("w", 1), .99, .96) if on else (0, 0, 0)
import sec6
# ---------- 703: he woke up, stretched, finished ----------
def s703():
    m = M(); orchard(m); cam = Cam(42, 3.); fx = Char(**FELIX); own("felix", fx.root); bp = beret_pillow(m); own("beret", bp); sn, sh = snail(m, 1.25); own("snail", sn); mt = flymotes(90, ((-3, 3), (-1.5, 4), (.2, 2.6)), 3); anim(mt); RZ = -pi / 2 + .55; X, Y = .10, .0; hd = Rz(RZ) @ Vector((0, 1, 0)); bz = lathe([(.001, .001), (.004, 0)], m["black"], 6)
    def f(t):
        mt.location = (.2 * math.sin(t * .5), 0, .10 * math.sin(t * .7)); A_ = t < 3.5
        if A_:
            up = ss(1.75, 2.35, t); stt = ss(2.4, 2.75, t) * (1 - ss(3.25, 3.5, t)) ; ey = 1 if t < 1.3 else max(blink(t, .55, .1) if t < 1.8 else 0, .0 + .8 * stt); felix_down(fx, bp, t, X, Y, RZ, up, stt, snore=1 - ss(1.2, 1.4, t), look_=(.25 * math.sin((t - 1.3) * 9) if 1.3 < t < 2 else 0, .1), eyes=ey, head=-.45 * ss(1.9, 2.3, t) - .25 * math.sin((t - 3.1) * 8) * (t > 3.1), mouth="o" if t < 1.6 else "open" if stt > .3 else "smile")
            h_ = Vector((X, Y, 0)) + hd * 1.10; bp.location = (h_.x, h_.y, ground_z(h_.x, h_.y) + .002); bp.rotation_euler = (0, 0, RZ); show(bp, 1); sn.location = (-1.02 - .02 * t, -.62, ground_z(-1.02, -.62) - .002)
            cam.at(kf(t, (0, (-.15, -2.55, .95)), (1.7, (-.05, -2.35, .92)), (2.5, (-.1, -2.75, 1.05)), (3.5, (-.1, -2.65, 1.05))), kf(t, (0, (.25, 0, .42)), (1.7, (.25, 0, .46)), (2.5, (.12, 0, .74)), (3.5, (.12, 0, .78))), (.2, -.2, .5), t=t, lens=42)
        else:
            q = t - 3.5; k, v = gait(fx, q, f=2.1, st=.22, lift=.12, lean=.12); x = 1.55 - v * q; act(fx, loc=(x, -.62, 0), rz=-pi / 2, head=(-.03, 0, .55 * ss(.25, .6, q)), look=(.2, -.05), brow=.6, mouth="grin", lid=blink(t, 2.1), **k); show_hat([o for o in fx.head.children if o.type == "EMPTY" and any(c.type == "MESH" for c in o.children) and o not in [z[0] for z in fx.brow.values()] and o not in fx.mouth.values()][-1], fx, True); show(bp, 0)
            sn.location = (-.10 - .012 * q, -1.22, ground_z(-.1, -1.22) - .002); sh.rotation_euler = (0, -.25 * ss(.7, .95, q), .5 * ss(.1, .5, q) - .7 * ss(.6, .9, q)); cam.at((-.42 - .10 * q, -2.35, .30), (-.10 - .12 * q, -.7, .62), (-.12, -1.0, .1) if 0 else (-.1, -1.05, .5), t=t, lens=34)
    return f
def s703b():
    m = M(); set_stadium(m); light_warm((0, 0, 1.2)); cam = Cam(48, 3.2); fx = Char(**FELIX); j = Char(**JUDGE[2]); tophat(j, h=.36); own("felix", fx.root); own("judge", j.root); P = people(); cf = confetti(m, 70, ((-3, 3), (.8, 3), (0, 4)), 3); pd = own("card", anim(empty())); join([rod(m["wood"], (0, 0, 0), (0, 0, .44), .0125, 12), box(m["cream"], .40, .016, .28, loc=(0, 0, .52), bev=.004), box(m["red"], .43, .012, .31, loc=(0, .004, .52), bev=.004)]).parent = pd; text("4th", mat("bred", (.36, .02, .02), .8), .22, pd, (0, -.011, .515), (pi / 2, 0, 0), "rye.ttf", .001)
    def f(t):
        tk = ss(.55, .62, t); up = ss(.68, 1.05, t); hp = .05 * abs(math.sin(t * 9)) * up
        act(fx, loc=(-.42, 0, hp), flat=hp > 0, rz=.30 - .25 * up, lean=(.04, .04 * math.sin(t * 6), 0), hz=-.05 + .012 * math.sin(t * 9), head=(-.12 + .05 * up, .06 * math.sin(t * 7), .30 - .25 * up), look=(.20 * (1 - up), .10), lid=blink(t, 2.2), brow=.8, mouth="grin", mo=1.1, fL=(.13, -.05, 0), fR=(-.13, .05, 0)); fz = ground_z(-.42, 0)
        stand_(j, .74, .12, rz=-.45, t=t, ph=.2, lean=(.10 - .06 * up, 0, 0), head=(.12 - .05 * up, 0, -.12), look=(-.12, -.12), brow=.7, mouth="smile"); J0 = Vector((.20, -.38, .62)); ax = Vector((0, -.05, 1)); U = T(fx, (.57, -.18, .20))
        J_ = hold(j, "R", pd if tk < 1 else None, J0, ax, .0145, .06, N=(-.3, -.8, 0), pole=(-.8, .4, -.7)) if up < .02 else None; base = (J_ or J0) + ax * .15
        if up >= .02: openhand(j, "R", J0.lerp(T(j, (-.40, -.22, .30)), up), (-.45, -.85, .2), (.2, .2, 1) if up > .5 else (.8, 0, .5), pole=(-.8, .4, -.7))
        hand = T(fx, (.42, -.22, .20)).lerp(base, ss(.15, .5, t)) if up < .02 else base.lerp(U, up); 
        if t < .5: openhand(fx, "L", hand - Vector((.06, 0, 0)) * ss(.15, .5, t), (.3, -.7, .5), (.9, -.2, 0), pole=(.8, .4, -.7))
        else: C = hold(fx, "L", pd if up >= .02 else None, hand, ax if up < .02 else Vector((.10 * math.sin(t * 9) * up, -.05, 1)), .0145, .21 - .10 * up * 0, N=(-.5, -.8, 0), pole=(.8, .4, -.7))
        openhand(fx, "R", T(fx, vl((-.36, -.08, .05), (-.40, -.12, .74), up)), vl((-.1, -.3, -1), (-.2, 0, 1), up), vl((1, 0, 0), (.2, -1, 0), up)); cheer(t, P, .13); cf(t + 1)
        cam.at(kf(t, (0, (.05, -3.2, 1.30)), (1.75, (.02, -2.75, 1.34))), (.12, 0, 1.32), (0, -.3, 1.4), t=t)
    return f
# ---------- 704: three quick pictures ----------
def s704():
    m = M(); set_stadium(m, sign="WINNER"); light_warm((0, 0, 1.7)); light("AREA", (-1.5, -4.2, 3.2), 90, (1, .88, .74), 2, target=(0, 0, 1.8)); cam = Cam(50, 3.); f7, h, a, b = champion(m); P = people(); gl = light("AREA", (.1, -1.0, 1.6), 1.5, (.35, 1, .15), .5, target=(0, .1, 2.2), spread=1.4)
    def f(t): f7(t + 2.4, 1.); cheer(t, P, .13); cam.at(kf(t, (0, (-.35, -2.6, 1.62)), (1.9, (-.12, -1.95, 1.95))), kf(t, (0, (0, .1, 1.92)), (1.9, (.02, .1, 2.08))), (0, 0, 2.1), t=t, roll=.03 * math.sin(t * 2))
    return f
def s704b():
    before = set(bpy.data.objects); f0 = s_car(); f0(0); lz, dr, r1, r2 = CHARS; car_ = OWN["car"][0]; keep = {c.root for c in CHARS} | {car_} | set(sum(OWN.values(), [])); W = [(anim(o), o.location.y) for o in bpy.data.objects if o.parent is None and o not in keep and o.type in ("MESH", "EMPTY") and abs(o.location.y) < 500 and not o.name.startswith("puff")]; pf = [(anim(o), o.location.y, o.location.z) for o in bpy.data.objects if o.name.startswith("puff")]; cam = Cam(46, 2.4); wh = [o for o in car_.children if abs(o.location.z - .46) < .01 and abs(abs(o.location.x) - .98) < .02]; V = 2.6; gl = OWN["lemonade"][0]
    def f(t):
        f0(t); s_ = V * (t - 2.5); [setattr(o.location, "y", y + s_) for o, y in W]; [setattr(o.location, "y", y + .5 * math.sin(t * 2 + i)) for i, (o, y, z) in enumerate(pf)]; nb = .010 * math.sin(t * 17) + .006 * math.sin(t * 29); [setattr(o, "rotation_euler", (V * t / .46, 0, 0)) for o in wh]
        wv = .40 * math.sin(t * 8); lz.root.location.z += .004 + abs(nb) * .4; lz.head.rotation_euler = (.03 + .03 * math.sin(t * 5), -.08 + .05 * math.sin(t * 3), .30 - .10 * math.sin(t * 2)); openhand_w(lz, "R", (-.46, .98, 2.10), (-.22 + wv, -.06, 1), (.35, -1, 0), (-1, .2, -.6)); C = Vector((.42, .80, 1.75)); put(gl, C, (.05, -.03, 1), .05); grasp(lz, "L", C, (.05, -.03, 1), (-.75, -.5, 0), .039, pole=(.8, .4, -.7))
        for c, x, y, ph in ((r1, 1.72, 3.5, .0), (r2, 2.75, 6.1, .4)): k, v = gait(c, t, f=1.75, st=.20, ph=ph, lean=.16); c.pose(loc=(x, y + .15 * math.sin(t + ph), .03), rz=0, head=(-.12 + .06 * math.sin(t * 9), .10 * math.sin(t * 4 + ph), -.05), look=(-.35, .10), lid=.35, brow=.8, brang=-.45, mouth="open", mo=.7 + .3 * math.sin(t * 9), **k)
        cam.at(kf(t, (0, (1.95, -2.35, 2.22)), (2.5, (1.55, -1.75, 2.22))), kf(t, (0, (.16, .75, 1.88)), (2.5, (.16, .85, 2.0))), (.05, .78, 2.12), t=t, shake=.010)
    return f
def openhand_w(ch, side, W, f_, d_, pole): palm(ch, side, W, f_, d_, pole)
def s704c():
    m = M(); orchard(m); cam = Cam(46, 3.); fx = Char(**FELIX); own("felix", fx.root); bp = beret_pillow(m); own("beret", bp); mt = flymotes(90, ((-3, 3), (-1.5, 4), (.2, 2.6)), 3); anim(mt); RZ = -pi / 2 + .55; hd = Rz(RZ) @ Vector((0, 1, 0)); md = own("medal", anim(empty())); bz = mat("bronze", (.62, .30, .10), .28, 1); join([lathe([(.001, .012), (.098, .012), (.112, .017), (.125, .010), (.125, -.010), (.112, -.017), (.098, -.012), (.001, -.012)], bz, 56, rot=(pi / 2, 0, 0))]).parent = md; [text("3", m["ink"], .16, md, (0, -s_ * .0135, 0), (pi / 2, 0, 0 if s_ > 0 else pi), "rye.ttf", .0006) for s_ in (1, -1)]
    bf = anim(empty()); wg = [anim(patch(mat("bfly", (.92, .55, .10), .6, sheen=.4), lambda u, v, sd=sd: Vector((sd * .055 * u, -.03 + .06 * v + .012 * math.sin(u * 3), 0)), 5, 5, bf, .001)) for sd in (-1, 1)]; ball(m["black"], 1, bf, None, None, (.004, .028, .004), n=8)
    def f(t):
        mt.location = (.2 * math.sin(t * .5), 0, .10 * math.sin(t * .7)); felix_down(fx, bp, t, .10, 0, RZ, 0, 0, eyes=1., head=.18, mouth="o"); h_ = Vector((.10, 0, 0)) + hd * 1.10; bp.location = (h_.x, h_.y, ground_z(h_.x, h_.y) + .002); bp.rotation_euler = (0, 0, RZ)
        x = kf(t, (0, -1.75), (2.0, .15), (2.9, .52)); x = -1.75 + 1.05 * t; md.location = (x, -.72, ground_z(x, -.72) + .126); md.rotation_euler = (.04 * math.sin(t * 5), x / .125, .06 * math.sin(t * 3)); no = wmat(fx.head) @ Vector((0, -.46, -.08)); no += Vector((0, 0, .035 + .5 * (1 - ss(.0, 1.3, t)))) + Vector((.25 * math.sin(t * 5), .1 * math.cos(t * 4), 0)) * (1 - ss(.0, 1.3, t)); bf.location = no; bf.rotation_euler = (0, 0, .6); fl = .25 + .9 * abs(math.sin(t * (22 if t < 1.3 else 4))); wg[0].rotation_euler = (0, fl, 0); wg[1].rotation_euler = (0, -fl, 0)
        cam.at(kf(t, (0, (-.25, -2.35, 1.05)), (2.9, (.10, -2.0, .98))), kf(t, (0, (.10, 0, .38)), (2.9, (.32, 0, .42))), (.5, -.2, .4), t=t)
    return f
# ---------- 705: which bottle would you trust ----------
def waterbottle(m, label, col=(.34, .60, .78), s=1.85, sick=False):
    e = anim(empty()); e.scale = (s,) * 3; h, r = .30, .050; pr = smoothprof([(r * .9, 0), (r, .008), (r, h * .55), (r * .80, h * .68), (r * .34, h * .78), (r * .32, h * .92), (r * .40, h * .93), (r * .38, h * .97)], 4); L = [lathe(pr, mat("bottleglass", (.80, .90, .95), .04, coat=1, alpha=.28, spec=1), 36), lathe([(q[0] * .90, max(.006, q[1])) for q in pr if q[1] < h * .66] + [(.001, h * .66)], mat("bw%s" % (col,), col, .05, coat=1, emit=.10), 32), cyl(mat("cork", (.42, .26, .13), .9), r * .30, h * .10, loc=(0, 0, h * .93)), patch(m["paper"], lambda u, v: Vector((r * 1.035 * math.sin((u - .5) * 2.7), -r * 1.035 * math.cos((u - .5) * 2.7), h * (.17 + .34 * v))), 24, 4)]; join(L).parent = e
    n = label.split("\n"); o = text(label, m["ink"], .0235 if len(n) > 1 else .030, None, None, None, "rye.ttf", 0, space=.9); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); wd = max(abs(p.co.x) for p in me.vertices); k = min(1, .056 / wd); mesh("lab", [Vector((r * 1.05 * math.sin(p.co.x * k / r), -r * 1.05 * math.cos(p.co.x * k / r), h * .34 + p.co.y * k)) for p in me.vertices], [tuple(q.vertices) for q in me.polygons], m["ink"], False, e); return e
def s705():
    m = M(); set_desk(m); light("AREA", (-1.2, -2.0, 1.5), 16, (1, .76, .50), 1.0, target=(0, .1, .3)); light("AREA", (.4, 1.9, 1.3), 18, (1, .60, .28), 1.0, target=(0, .2, .3)); cam = Cam(45, 4); Bx = [-.62, 0, .62]; B = [waterbottle(m, n, c) for n, c in (("LORZ", (.34, .60, .78)), ("HICKS'S\nTRAINERS", (.40, .62, .26)), ("FELIX", (.34, .60, .78)))]; [own("bottle%d" % i, b) for i, b in enumerate(B)]
    # the detective's board, far behind in the dark
    bo = mat("cork", (.30, .17, .08), .95, vary=.6, vscale=30); box(mat("nightwall", (.035, .055, .05), .9), 12, .05, 5, loc=(0, 3.3, 1.5), bev=0); box(bo, 3.9, .05, 1.9, loc=(0, 3.18, .90)); join([box(m["wood"], 4.05, .09, .09, loc=(0, 3.16, .90 + q * .97)) for q in (-1, 1)] + [box(m["wood"], .09, .09, 2.0, loc=(q * 1.99, 3.16, .90)) for q in (-1, 1)]); PN = []
    for (x, z, w, n) in ((-1.45, 1.35, .50, "portraits/lorz.jpg"), (-.70, 1.02, .46, "portraits/sullivan.jpg"), (.72, 1.05, .46, "portraits/felix.jpg"), (1.45, 1.38, .50, "portraits/trainer2.jpg"), (0, 1.50, .95, "finish.jpg")): h_ = w * (.5625 if "fin" in n else 1.25); box(m["paper"], w + .06, .01, h_ + .06, loc=(x, 3.145, z - .35)); picture(ASSET + n, w, h_, None, (x, 3.135, z - .35), (pi / 2, 0, 0), .9); ball(m["red"], .025, None, (x, 3.12, z - .35 + h_ / 2), n=10); PN.append(Vector((x, 3.115, z - .35 + h_ / 2)))
    [tube(m["red"], [PN[i_], PN[4]], .008, n=5) for i_ in range(4)]; light("AREA", (0, 1.6, 2.6), 30, (1, .66, .36), 1.6, target=(0, 3.2, 1.2))
    r = rat(m, 1.5); own("rat", r["root"]); FY = -.66; fo = mat("folder", (.46, .31, .15), .8, bump=(40, .2), vary=.3, vscale=4); fl = own("file", empty(None, (.0, FY, .004), (0, 0, -.03))); W_, H_ = 1.16, .74; join([box(fo, W_, H_, .010, loc=(0, 0, .005), bev=.003), box(m["paper"], W_ - .10, H_ - .08, .005, loc=(0, 0, .0135), bev=.001)]).parent = fl; pc = picture(ASSET + "finish.jpg", .74, .416, fl, (-.12, .05, .0168), (0, 0, .05), .95); pc.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0
    [box(m["ink"], (.20, .16, .22, .14, .19)[i], .007, .0006, fl, (.40, .16 - i * .05, .0165), bev=0) for i in range(5)]; cv = own("cover", anim(empty(None, (0, 0, 0)))); fc = mat("foldercov", (.50, .34, .17), .8, bump=(40, .2), vary=.3, vscale=4); join([box(fc, W_, H_, .010, loc=(W_ / 2, 0, .0), bev=.003), box(fc, .32, .09, .008, loc=(W_ - .24, H_ / 2 + .035, 0), bev=.003)]).parent = cv
    text("HICKS, T.", m["ink"], .085, cv, (W_ / 2, .24, .0055), None, "rye.ttf", .0003); st = stamp("CASE CLOSED", parent=cv, loc=(W_ / 2, -.04, .012), rz=.12, size=.135)
    def f(t):
        # walk along the bottles: Lorz, trainers, Felix
        XS = [(0, -1.75), (.85, -.90), (1.35, -.90), (1.85, -.29), (2.65, -.29), (3.2, .33), (9, .33)]; x = kf(t, *XS); xp = kf(t - .02, *XS); sp = (x - xp) / .02; r["root"].location = (x, -.06, .002); shk = ss(2.05, 2.15, t) * (1 - ss(2.6, 2.7, t)); ok = ss(3.35, 3.5, t); hug = ss(3.45, 3.75, t)
        sn_ = lambda a_, b_: ss(a_, a_ + .12, t) * (1 - ss(b_ - .1, b_, t)); s1, s2, s3 = sn_(.9, 1.35), sn_(1.85, 2.65), sn_(3.15, 3.5); rat_pose(r, t, walk=x * 5.5 if abs(sp) > .02 else 0, yaw=1.15 * 0 + .55 * (s1 + s2 + s3) + .75 * math.sin((t - 2.05) * 20) * shk - 1.3 * hug * ss(4.2, 4.5, t), nod=-.15 * (s1 + s2 + s3) - .10 * hug + .28 * math.sin((t - 3.5) * 14) * (3.5 < t < 4.0), sniff=1.2 * (1 - shk)); hd_ = pi / 2 - .15
        r["root"].rotation_euler = (0, 0, hd_ + .15 + .62 * ss(3.2, 3.5, t)); lean_ = -.35 * hug; r["body"].rotation_euler = (lean_ * .0, 0, 0)
        for i, b in enumerate(B): b.location = (Bx[i], .20, .001); b.rotation_euler = (0, 0, -.16 * (1 - i) * -1 * 1.)
        q = clamp((t - 3.72) / .44); a_ = pi * (1 - q * q * (3 - 2 * q)); R = Rz(-.03); hg = Vector((0, FY, 0)) + R @ Vector((-W_ / 2 - .004, 0, .014)); cv.location = hg + Vector((0, 0, .012)) if 0 else hg + Vector((0, 0, .010 * (1 - q) * 0 + .012)); cv.rotation_mode = "XYZ"; cv.rotation_euler = (0, -a_, -.03); st.scale = (hit(t, 4.3),) * 3
        cam.at(kf(t, (0, (-.12, -1.80, .74)), (2.6, (.02, -1.66, .76)), (3.6, (.10, -1.78, .92)), (4.35, (.0, -2.35, 1.62)), (7.43, (.0, -2.12, 1.52))), kf(t, (0, (-.08, .1, .25)), (2.6, (.02, .1, .25)), (3.6, (.08, .05, .22)), (4.35, (0, -.28, .05)), (7.43, (0, -.30, .05))), kf(t, (0, (0, .05, .2)), (3.6, (.1, 0, .2)), (4.35, (0, FY + .1, 0)), (7, (0, FY + .1, 0))), t=t, shake=.05 * math.exp(-max(0, t - 4.3) * 13) * (t > 4.3))
    return f
SHOTS = {701: (268.74, 277.8, s701, FIN), 702: (277.8, 283.4, s702, FIN), 703: (283.4, 288.15, s703, GOLDEN), "703b": (288.15, 289.9, s703b, FIN), 704: (289.9, 291.78, s704, FIN), "704b": (291.78, 294.19, s704b, ROAD), "704c": (294.19, 297.1, s704c, GOLDEN), 705: (297.1, 304.53, s705, {})}
