"""Section 3, "Suspect One: The Man in the Car": shots 301-309, film time 73.75-119.54."""
from sec2 import *
# ---------- Alice Roosevelt ----------
_AT = (.80, .55, .44)
ALICE = dict(tone=_AT, blush=(.80, .30, .24), drunk=.42, hair=(.20, .095, .035), eye=(.10, .26, .46), style="back", coat="lady", cols=((.10, .24, .50), (.08, .19, .42)), seed=51, tall=.98, browt=.55,
             face=dict(w=.92, l=.04, jaw=-.05, chin=.05, ridge=.0, cheek=.0, top=.02), nshape="pug", nose=.72, hs=.80, leg=1.22, sh=.92, es=.98, ear=.75)
def alice(m):
    """Young lady of 1904: blue high-neck dress with a full skirt, lace, pearls, a huge flowered hat."""
    MATS.pop("lip%s" % (_AT,), None); mat("lip%s" % (_AT,), (.55, .045, .06), .3, coat=.3); c = Char(**ALICE); T, H = c.tor, c.head; cl = c.cloth; lace = mat("lace2", (.84, .81, .74), .8, sheen=.4, bump=(130, .6)); B = []
    z0 = -c.hipz + .035
    def sk(p, a): k = .055 * ss(-.15, -.85, p.z); w = 1 + k * math.sin(a * 11) + k * .5 * math.sin(a * 5 + 1); return Vector((p.x * w, p.y * w * .96 + .05 * ss(-.2, -.8, p.z), p.z))
    skirt = lathe(smoothprof([(.196, .07), (.205, .0), (.245, -.12), (.285, -.32), (.335, -.55), (.40, z0 + .10), (.43, z0)], 6), cl, 72, parent=c.hips, cap=False, fn=sk); hem = lathe([(.408, z0 + .09), (.436, z0 + .005), (.446, z0 + .012), (.418, z0 + .10)], lace, 72, parent=c.hips, cap=False, fn=sk)
    B.append(lathe([(.200, .015), (.212, .02), (.212, .075), (.200, .08)], mat("sashw", (.86, .82, .72), .5, sheen=.5), 40, sy=.88, parent=T, cap=False))
    B += [patch(lace, lambda u, v: c.front((u - .5) * lerp(.10, .25, v), lerp(.22, .485, v) - .02 * abs(math.sin(u * 9)) * (1 - v), .010), 24, 10, T, .004), ball(mat("pin", (.75, .10, .14), .15, coat=1), .020, T, c.front(0, .49, .02), n=14)]
    B += [ball(mat("pearl", (.88, .84, .78), .15, coat=1), .013, T, (.143 * math.sin(a), -.140 * math.cos(a), .548 - .022 * math.cos(a)), n=10) for a in np.linspace(-1.9, 1.9, 19)]
    for sd in (-1, 1): B.append(ball(cl, 1, T, (sd * (.205 * c.sh - .005), 0, .432), (0, sd * .5, 0), (.092, .090, .085), n=22))
    join(B); hm = c.hair; set_face(c.face)
    L = [ball(hm, 1, None, (0, .10, .10), None, (.375, .33, .30), n=30, fn=lambda p: p * (1 + .035 * math.sin(math.atan2(p.x, p.y) * 13 + p.z * 9))), ball(hm, 1, None, (0, .40, .05), None, (.13, .10, .13), n=20)] + [ball(hm, 1, None, (sd * .30, -.05, .12), (0, sd * .3, 0), (.075, .14, .15), n=16) for sd in (-1, 1)] + [ball(mat("pearl", (.88, .84, .78), .15), .022, None, (sd * .335, .0, -.10), n=12) for sd in (-1, 1)]
    dk = m["black"]
    for sd in (-1, 1):  # lashes
        for a in (.35, .62, .90): x = sd * (.118 + .088 * math.sin(a * 1.35)); p = Vector((x, c.eyes["L"].location.y - .066, .055 + .088 * math.cos(a * 1.35))); L.append(tube(dk, [p, p + Vector((sd * .018, -.022, .020)), p + Vector((sd * .034, -.030, .044))], .0050, n=5, taper=lambda k: 1.1 - .8 * k))
    hc = mat("ahat", (.86, .80, .66), .7, sheen=.5, bump=(90, .4)); rb = mat("ahatr", (.10, .22, .48), .5, sheen=.5); w_ = lambda p, a: Vector((p.x, p.y, p.z + .045 * math.sin(2 * a + .6) + .04 * math.sin(a)))
    L += [lathe(smoothprof([(.30, .20), (.42, .205), (.56, .235), (.60, .262), (.605, .275), (.55, .255), (.42, .228), (.30, .222)], 4), hc, 60, cap=False, fn=w_), lathe(smoothprof([(.31, .20), (.315, .27), (.29, .37), (.18, .43), (.002, .44)], 4), hc, 44), lathe([(.318, .215), (.326, .22), (.324, .29), (.314, .295)], rb, 44, cap=False)]
    rs = random.Random(3); fl = [mat("afl%d" % i, k, .6, sheen=.4) for i, k in enumerate(((.72, .10, .16), (.86, .55, .60), (.86, .80, .66)))]
    for i in range(13):
        a = -1.1 + i * .22; q = Vector((.345 * math.sin(a), -.345 * math.cos(a), .285 + .03 * rs.random())); r = rs.uniform(.045, .072); L += [ball(fl[i % 3], r, None, q, None, (1, 1, .8), n=12, fn=lambda p: p * (1 + .14 * math.sin(9 * math.atan2(p.x, p.y))))]
    for k in range(3): L.append(patch(mat("plume", (.90, .87, .80), .9, sheen=.6), lambda u, v, k=k: Vector((.24 + .10 * u + (.05 + .045 * k) * (v - .5) * 2 * math.sin(pi * min(1, u * .9 + .1)), .05 + .42 * u + .02 * k, .32 + .26 * math.sin(u * 2.3) + .03 * math.sin(v * 30) * .3 + .02 * k)), 16, 8))
    join(L).parent = H; return c
def astand(c, t, ph=0.): s = idle(t, ph, .7); s.update(fL=(.09, -.03, 0), fR=(-.09, .02, 0)); s["hz"] = -.02 + .006 * math.sin(2 * t); return s
def laurel(m, R=.21):
    """Laurel wreath in its own XZ plane, facing -Y."""
    e = anim(empty()); lf = mat("laurel", (.10, .22, .045), .42, coat=.25, vary=.5, vscale=14, col2=(.20, .33, .08)); rs = random.Random(2); L = [tube(mat("vine", (.16, .11, .05), .7), [(R * math.cos(a), 0, R * math.sin(a)) for a in np.linspace(0, 2 * pi, 49)[:-1]], .017, closed=True, n=8)]
    for i in range(84):
        a = 2 * pi * i / 84; s = 1 if math.cos(a) > 0 else -1; d = Vector((-math.sin(a) * s, 0, math.cos(a) * s)); o = Vector((math.cos(a), 0, math.sin(a))) * (1 if i % 2 else -1) + Vector((0, (-.9, .0, .7)[i % 3], 0)); g = (d * .9 + o * .65).normalized(); w = g.cross(Vector((0, 1, 0)) if abs(g.y) < .8 else Vector((1, 0, 0))).normalized(); p = Vector((R * math.cos(a), 0, R * math.sin(a))); ln = rs.uniform(.075, .10); up = g.cross(w)
        if abs(math.sin(a)) < .60 and abs(math.cos(a)) > .5: continue                                              # room for the hands
        L.append(patch(lf, lambda u, v: p + g * ln * u + w * (v - .5) * .046 * math.sin(pi * min(.985, u * .92 + .06)) + up * .012 * math.sin(pi * u), 6, 4))
    L += [ball(mat("ribw", (.62, .04, .05), .4, sheen=.5), 1, None, (sd * .045, -.03, -R), (0, sd * .4, 0), (.052, .018, .030), n=14) for sd in (-1, 1)] + [ball(m["gold"], .018, None, (0, -.045, -R), n=12)]
    join(L).parent = e; return e
def confetti(n=170, seed=5, box_=(-3.2, 3.2, -3.2, 3.5), top=4.2):
    C = [(.75, .06, .05), (.90, .62, .10), (.10, .22, .60), (.86, .82, .74), (.16, .45, .22), (.80, .35, .45)]; rs = random.Random(seed); L = []
    for i in range(n): o = anim(mesh("puffc", [(-.026, -.017, 0), (.026, -.017, 0), (.026, .017, 0), (-.026, .017, 0)], [(0, 1, 2, 3)], mat("conf%d" % (i % 6), C[i % 6], .6, emit=.15), False)); L.append((o, rs.uniform(*box_[:2]), rs.uniform(*box_[2:]), rs.random(), rs.uniform(.8, 1.3), rs.uniform(0, 6.3)))
    def f(t, t0=0., c=(0, 0, 0)):
        for o, x, y, p, v, ph in L: z = (p * top - v * t) % top; o.location = (c[0] + x + .12 * math.sin(2.3 * t + ph), c[1] + y + .12 * math.cos(1.9 * t + ph), z + .02); o.rotation_euler = (5 * t * v + ph, 3 * t + ph, ph + t); s = 1.2 if t > t0 + (1 - z / top) * .8 else 0; o.scale = (s, s, s)
    return f
def hats(m, n=9, seed=4):
    rs = random.Random(seed); L = []; st = mat("straw", (.66, .47, .20), .6, bump=(38, .8), stretch=(1, 1, 9), vary=.35, vscale=30); b1 = mat("fbowl0", (.02, .018, .02), .7, sheen=.4)
    A = [join([lathe([(.265, 0), (.268, .16), (.001, .17)], st, 28), lathe([(.25, .01), (.41, .01), (.41, .025), (.25, .03)], st, 28, cap=False), lathe([(.271, .025), (.273, .08)], m["black"], 28, cap=False)]), join([lathe(smoothprof([(.27, 0), (.265, .13), (.19, .25), (.001, .28)], 4), b1, 28), lathe([(.25, .005), (.36, .02), (.385, .055), (.35, .035), (.25, .02)], b1, 28, cap=False)])]
    for q in A: q.location = (0, 900, 0)
    for i in range(n): L.append((anim(inst(A[i % 2])), rs.uniform(-5.5, 5.5), rs.uniform(9.4, 10.6), rs.uniform(0, 1.5), rs.uniform(6.2, 7.6), rs.uniform(-1, 1)))
    def f(t, t0):
        for o, x, y, d, v, s in L:
            q = (t - t0 - d) % 2.4 if t > t0 + d else -1; z = 2.3 + v * q - 4.9 * q * q
            if q < 0 or z < 2.0: o.scale = (0, 0, 0); continue
            o.scale = (1.1,) * 3; o.location = (x + s * q, y - 1.0 * q, z); o.rotation_euler = (7 * q * s, 5 * q, s)
    return f
def lemonade(m):
    gl = anim(empty()); lem = mat("lemon", (.80, .60, .16), .08, coat=1, spec=.8); join([lathe([(.030, 0), (.034, .004), (.040, .15), (.041, .152), (.036, .15), (.030, .012)], m["glass"], 28), lathe([(.027, .012), (.034, .118), (.001, .12)], lem, 24), rod(m["red"], (-.01, 0, .02), (.028, 0, .235), .005), ball(lem, 1, None, (-.040, 0, .150), None, (.007, .030, .030), n=14)]).parent = gl; return gl
def cupgold(m):
    e = anim(empty()); g = m["gold"]; join([lathe(smoothprof([(.10, .10), (.105, .115), (.05, .15), (.022, .20), (.032, .24), (.022, .27), (.07, .31), (.135, .40), (.15, .52), (.158, .60), (.166, .61), (.155, .605), (.14, .52), (.12, .41), (.02, .33)], 4), g, 48, cap=False), box(m["dark"], .26, .26, .10, loc=(0, 0, .05), bev=.015)] + [tube(g, [(sd * .145, 0, .55), (sd * .23, 0, .575), (sd * .25, 0, .50), (sd * .20, 0, .42), (sd * .10, 0, .365)], .014, n=10) for sd in (-1, 1)] + [ball(g, 1, None, (.151 * math.sin(a), -.151 * math.cos(a), .52), None, (.012, .012, .03), n=8) for a in np.linspace(0, 2 * pi, 15)[:-1]]).parent = e; return e
def stamper(m):
    """Rubber stamp tool; its rubber is at z=0."""
    e = anim(empty()); join([box(m["dark"], .74, .26, .05, loc=(0, 0, .045), bev=.012), box(mat("rub", (.30, .02, .02), .7), .70, .22, .022, loc=(0, 0, .011), bev=.004), lathe(smoothprof([(.055, .07), (.035, .12), (.030, .20), (.055, .27), (.068, .33), (.05, .385), (.002, .40)], 5), mat("handle", (.32, .10, .035), .25, coat=.8, vary=.4, vscale=8), 32), lathe([(.058, .068), (.064, .075), (.058, .092)], m["brass"], 32)]).parent = e; return e
def punch(e, st, t, t0, C, rz, up=(.35, -.5, .95)):
    """Stamper e comes down on C at t0, prints st and leaves."""
    a = clamp((t - t0 + .22) / .22) ** 2.2; b = ss(t0 + .10, t0 + .50, t); q = (1 - a) + b; e.location = Vector(C) + Vector(up) * q * 1.3 + Vector((0, 0, .001)); e.rotation_euler = (.35 * q, .25 * q, rz + .3 * q); e.scale = (0, 0, 0) if t < t0 - .25 or t > t0 + .55 else (1.25,) * 3; st.scale = (1, 1, .12) if t >= t0 else (0, 0, 0)
def jolt(t, t0): return .016 * math.exp(-9 * (t - t0)) * math.sin(60 * (t - t0)) if t > t0 else 0
# ---------- 301 ----------
def s301():
    m = M(); set_desk(m, 1.1); cam = Cam(45, 4); d = dossier(m, "lorz", "FRED\nLORZ", 1); own("file", d); cp = cupgold(m); own("cup", cp); light("AREA", (1.3, -1.6, 1.2), 9, (1, .82, .58), .7, target=(.75, 0, .3))
    h = anim(empty(None, (.82, -.06, .003))); k_ = anim(empty(h)); join([box(m["cream"], .44, .010, .55, loc=(0, 0, .275), bev=.002)]).parent = k_; p = picture(ASSET + "portraits/hicks.jpg", .38, .475, k_, (0, -.0062, .28), (pi / 2, 0, 0)); own("photo", h)
    dl = Smoke(9, (.55, .42, .30), .35, .9, 3)
    def f(t):
        d.location = (-.42, -.02 , .001 + drop(t, .12)); d.rotation_euler = (0, 0, .09 + .25 * clamp(1 - (t - .12) / .28)); q = ss(3.35, 3.55, t)                                     # the photo of Hicks stands, wobbles and falls flat
        w = .06 * math.sin(26 * t) * ss(3.7, 4.0, t); a = clamp((t - 4.2) / .34) ** 2; b = .05 * abs(math.sin((t - 4.54) * 22)) * math.exp(-10 * (t - 4.54)) if t > 4.54 else 0; k_.location = (0, 0, .004 + .010 * a); k_.rotation_euler = (-.12 * (1 - a) - (pi / 2) * a + b, w * (1 - a), 0); h.rotation_euler = (0, 0, -.22)
        c = 1 - (1 - clamp((t - 5.55) / .55)) ** 3; cp.location = (lerp(2.6, .24, c), lerp(-.95, .74, c), .001); cp.rotation_euler = (0, 0, -.5 + 2.4 * (1 - c) + .15 * t)
        dl.at(t, cam, lambda te, i: (-.42 + .55 * math.cos(i * .7), .42 * math.sin(i * .7), .05) if .36 < te < .62 else None, (0, 0, .15), (.06, .22), .06)
        P = kf(t, (0, (.05, -1.45, 2.15)), (1.5, (-.10, -1.20, 1.75)), (2.35, (-.60, -1.16, .84)), (3.0, (-.60, -1.10, .80)), (3.8, (.22, -1.35, 1.35)), (5.3, (.22, -1.35, 1.30)), (7.2, (.05, -1.02, .98))); g = kf(t, (0, (-.02, 0, 0)), (1.5, (-.20, .02, 0)), (2.35, (-.64, .02, 0)), (3.0, (-.64, .02, 0)), (3.8, (.22, .10, .12)), (5.3, (.20, .12, .12)), (7.2, (.02, .28, .20)))
        cam.at(P, g, t=t, roll=jolt(t, .40) + jolt(t, 4.54) * .5, lens=kf(t, (1.5, 45), (2.35, 66), (3.0, 68), (3.8, 45)))
    return f
# ---------- 302 ----------
def s302():
    m = M(); set_stadium(m); cam = Cam(42, 4); P = people(); c = Char(**LORZ); own("lorz", c.root); cf = confetti(); ht = hats(m); light_warm((0, -.6, 1.3), 1.15); D = Smoke(12, (.95, .68, .42), .45, 1.6, 3); [anim(o) for o, *_ in P]; RZ = {o.name: o.rotation_euler.z for o, *_ in P}
    def f(t):
        cheer(t, P, .05 + .13 * ss(2.2, 3.0, t), 1.9)
        for o, z, ph in P: tgt = math.atan2(0 - o.location.x, o.location.y + 1.); o.rotation_euler.z = lerp(RZ[o.name], -tgt * .0 + math.atan2(-(o.location.x), o.location.y - 1.) * 1., ss(.2 + .1 * (ph % 3), 1.0 + .1 * (ph % 3), t))
        T1 = 3.0; k, v = gait(c, min(t, T1), f=1.75, st=.27, lean=.04); y = 5.75 - v * min(t, T1); fl = .05 * math.sin(7 * t); up = ss(.7, 1.3, t); k.update(L=(lerp(.42, .56, up), -.08, lerp(.22, .52 + fl, up)), R=(-lerp(.42, .56, up), -.08, lerp(.22, .52 - fl, up)), pL=(.5, .3, -1), pR=(-.5, .3, -1), hl=(0, -.3, 0), hr=(0, .3, 0))
        j = abs(math.sin(2 * pi * 1.15 * (t - T1))); s = dict(hz=-.03 - .07 * (1 - j), lean=(-.06, .05 * math.sin(5 * t), 0), fL=(.17, -.03, 0, .5 * j), fR=(-.17, .03, 0, .5 * j), L=(.36, -.10, .84), R=(-.36, -.10, .84), pL=(1, .2, 0), pR=(-1, .2, 0)); q = ss(T1, T1 + .25, t); k = mix(k, s, q)
        c.pose(loc=(-.10, y, .20 * j * q), rz=-.05, **k, head=(-.12, .08 * math.sin(4 * t), .10), look=(.05, .1), lid=blink(t, 1.9), brow=.8, mouth="grin", mo=1.1); cf(t, 1.6, (0, -.4, 0)); ht(t, 2.3)
        cam.at(kf(t, (0, (1.5, -3.9, .95)), (3.3, (.85, -4.0, 1.15)), (5.5, (.45, -4.15, 1.0))), kf(t, (0, (-.15, 3, 1.55)), (3.0, (-.05, 0, 1.30)), (5.5, (-.05, -.4, 1.48))), (0, y, 1.3), t=t); D.at(t, cam, lambda te, i: (-.1, 5.85 - v * te, .05) if te < T1 else None, (0, .3, .2), (.15, .7), .15)
    return f
# ---------- 303 ----------
def star(m):
    e = anim(empty()); n = 8; A = [((1 if i % 2 == 0 else .13) * (1 if i % 4 == 0 else .62) * math.cos(pi * i / n * 1.), (1 if i % 2 == 0 else .13) * (1 if i % 4 == 0 else .62) * math.sin(pi * i / n * 1.)) for i in range(2 * n)]; mesh("puffstar", [(0, 0, 0)] + [(x, 0, z) for x, z in A], [(0, i + 1, (i + 1) % (2 * n) + 1) for i in range(2 * n)], mat("starm", (1, .95, .80), emit=9), False, e); return e
def holdwreath(a, w, C, ax, R=.21, z=0., out=(0, 0, 0), tilt=0.):
    """Both hands of a on the wreath w: centre C, wreath normal faces direction -ax of the horizontal, sides at +-R."""
    rz = math.atan2(ax[0], -ax[1]); w.location = C; w.rotation_euler = (tilt, 0, rz); W = Matrix.Translation(Vector(C)) @ Euler((tilt, 0, rz)).to_matrix().to_4x4(); M3 = W.to_3x3()
    for sd in (1, -1): grasp(a, "L" if sd > 0 else "R", W @ Vector((sd * R, 0, 0)), M3 @ Vector((0, 0, 1)), M3 @ Vector((-sd * .8, -.6, 0)), .019, pole=(sd * 1, .4, -.7))
def s303():
    m = M(); set_stadium(m); cam = Cam(46, 3); P = people(); c = Char(**LORZ); a = alice(m); own("lorz", c.root); own("alice", a.root); w = laurel(m); own("wreath", w); light_warm((0, 0, 1.4), 1.05); light("AREA", (.4, -2.8, 2.0), 22, (1, .86, .70), 1.2, target=(.4, 0, 1.6)); cf = confetti(70, 7, (-2.6, 2.6, -1.0, 3.5)); st = star(m)
    A0 = Vector((-.66, .10, 0)); L0 = Vector((.50, .0, 0)); ra = .78
    def f(t):
        cheer(t, P, .06); cf(t); of = ss(.6, 1.6, t); dbt = ss(5.7, 6.3, t); sm = ss(2.6, 3.2, t); s = astand(a, t, .4); s.update(lean=(.06 * of - .10 * dbt, .02 * math.sin(1.1 * t), 0), head=(-.10 + .02 * math.sin(2 * t), .10 * math.sin(.9 * t) * (1 - dbt) - .10 * dbt, .10 - .25 * dbt), look=(.22 + .1 * dbt, .22), brow=.75 - .6 * dbt, brow2=.8 + .2 * dbt, brang=-.1, lid=max(.05 + .30 * dbt, blink(t, 2.4)), mouth="smile" if t < 5.9 else "flat"); a.pose(loc=tuple(A0), rz=ra, **s)
        d = Matrix.Rotation(ra, 3, "Z") @ Vector((0, -1, 0)); C = A0 + d * (.42 + .05 * of - .03 * dbt) + Vector((0, 0, 1.03 + .06 * of + .008 * math.sin(2.2 * t) - .05 * dbt)); holdwreath(a, w, C, d, tilt=-.15)
        s = idle(t, 1.2, .8); L = (.33, -.10, .03); R = (-.33, -.08, .03); hl = ss(4.2, 4.6, t); s.update(rz=-.42 + .30 * hl, fL=(.13, -.05, 0), fR=(-.13, .05, 0), lean=(-.05 - .03 * hl, .05 * math.sin(1.3 * t), 0), head=(-.08, .09 * math.sin(1.2 * t), -.30 * (1 - hl) + .02), look=(-.25 * (1 - hl), .02), lid=max(.24 + .14 * dbt, blink(t, 3.1, .2)), brow=.25, brow2=.4 + .6 * hl, brang=.05, mouth="grin", mo=1 + .12 * dbt)
        s.update(L=(.35, -.05, .02), R=(-.35, -.05, .02)); c.pose(loc=tuple(L0), **s)
        f_ = wmat(c.head) @ Vector((-.045, -.36, -.150)); tw = max(0, 1 - abs(t - 6.75) / .42); st.location = f_ + (cam.o.location - f_).normalized() * .05; st.rotation_euler = (0, .9 * (t - 6.75), math.atan2(-(cam.o.location - f_).x, (cam.o.location - f_).y) + pi); st.scale = (.15 * tw,) * 3
        hd = wmat(c.head) @ Vector((0, -.2, -.02)); q = ss(2.4, 7.2, t); p0 = Vector((.34 - .15 * min(t, 4), -3.42 + .11 * min(t, 4), 1.45)); p1 = hd + Vector((-.16, -1.30, -.02)); cam.at(p0.lerp(p1, q), Vector((-.08, 0, 1.40)).lerp(hd + Vector((-.10 * (1 - q) - .05, 0, -.02)), q), hd, t=t)
        st.location = f_ + (cam.o.location - f_).normalized() * .06
    return f
# ---------- 304 ----------
def milestone(m, n="9"):
    e = anim(empty()); st = mat("stone", (.50, .47, .41), .9, vary=.4, vscale=5, bump=(25, .5)); join([box(st, .52, .16, .74, loc=(0, 0, .37), bev=.05, seg=3), lathe([(.26, -.079), (.26, .079)], st, 32, rot=(pi / 2, 0, 0), loc=(0, 0, .72))]).parent = e; text("MILE", m["ink"], .15, e, (0, -.083, .74), (pi / 2, 0, 0), "rye.ttf", .001); text(n, m["ink"], .42, e, (0, -.083, .43), (pi / 2, 0, 0), "rye.ttf", .001); return e
def s304():
    m = M(); set_road(m); light_warm((0, 0, 1.2)); cam = Cam(45, 3.6); c = Char(**LORZ); own("lorz", c.root); r = Char(**TAU); own("no35", r.root); e = milestone(m); own("stone", e); e.location = (1.55, .9, .02); e.rotation_euler = (0, 0, -.12); D = Smoke(14, (.93, .70, .44), .5, 1.8, 5)
    def f(t):
        k = go(r, t, (-1.55, 3.2, .02), 0, f=1.6, st=.26); r.pose(**{**k, "head": (0, 0, .30), "look": (.4, 0), "brow": .5, "brang": -.3, "mouth": "open", "mo": .5})
        T0 = .35; k, v = gait(c, min(t, T0), f=1.5, st=.24); y = .55 - v * min(t, T0); q = ss(T0, T0 + .25, t); h = abs(math.sin(2 * pi * 1.55 * (t - T0))) if t > T0 else 0; hp = -.30 * ss(.6, 2.8, t)
        s = dict(hz=-.05 - .05 * (1 - h), lean=(.42, .04 * math.sin(6 * t), 0), fL=(.09, .0, 0, 0), twist=.32, fR=(-.15, -.38, .69 + .010 * math.sin(20 * t), .5), L=(.52, -.06, .42 + .14 * math.sin(11 * t)), R=(-.46, -.22, .12), pL=(.5, .4, -.9), hl=(0, -.4, 0)); k = mix(k, s, q)
        c.pose(loc=(.10 + hp, y + .10 * math.sin(3 * t) * q, .02 + .13 * h * q), rz=.14, **k, head=(-.34 * q, .12 * math.sin(7 * t) * q, .06 - .3 * q), look=(.0, -.12 * q), lid=.55 if q > .5 else .15, brow=.5 * q, brang=-.55 * q, mouth="grin" if t < T0 else ("o" if (t * 2.3) % 1 < .5 else "wavy"), mo=1.5)
        if q >= 1:                                                                              # one hand holds the shin, the other arm flails for balance
            sh = wmat(c.legs["R"][1]); a = (sh.to_3x3() @ Vector((0, 0, -1))).normalized(); s0 = Matrix.Rotation(.14, 3, "Z")
            for sd, z in (("R", -.10),): n_ = s0 @ Vector((.8, .55, .1)); n_ = (n_ - a * n_.dot(a)).normalized(); C = sh @ Vector((0, .006, z)) - n_ * .16 * (1 - ss(T0 + .25, T0 + .45, t)); grasp(c, sd, C, a, n_, .066, pole=(1 if sd == "L" else -1, -.1, -.4))
        cam.at((.55 - .2 * t / 3, -3.35 + .15 * t, 1.15), (.22 - .10 * t / 3, 0, 1.15), t=t); D.at(t, cam, lambda te, i: (-1.55, 3.2 - 1.75 * te, .1) if i % 2 else (.1 + hp, .0, .05), (.1, .3, .25), (.15, .6), .15)
    return f
# ---------- 305, 309: he rides ----------
def ride(mo, lz, gl, t, O, nb, V, sip=0., wv=1., swap=False):
    mo.at(O, nb, V * t, lid=max(.15, blink(t, 3, .7)), head=(-.02, 0, .06 + .10 * math.sin(.7 * t))); O = Vector(O); s = .5 + .5 * math.sin(2 * t)
    lz.pose(loc=tuple(O + Vector((.02, 1.12, .545 + nb))), rz=.10, lean=(-.16 + .015 * math.sin(2.3 * t), 0, 0), head=(.03 + .05 * sip, -.08 + .05 * math.sin(1.7 * t), .30 - .20 * sip), look=(.16 + .25 * math.sin(1.1 * t), -.02), lid=max(.40 + .3 * sip, blink(t, 2.6)), brow=.05, brang=.12, brow2=1.0, mouth="grin" if sip < .35 else "o", mo=1 if sip < .35 else .7, fL=(.13, -.40, .20, 1.0), fR=(-.13, -.41, .20, 1.0))
    a = .42 * math.sin(2 * pi * 1.35 * t) * wv
    if swap:                                                                                      # mirrored: he waves with the hand the driver does not hide
        C = O + Vector((-.36, .80, 1.75 + nb)); put(gl, C, (-.05, -.03, 1), .05); grasp(lz, "R", C, (-.05, -.03, 1), (.75, -.5, 0), .039, pole=(-.8, .4, -.7)); palm(lz, "L", O + Vector((.52 + .10 * a, .98, 2.10 + nb - .02 * abs(a))), (.10 + .75 * a, -.06, 1), (-.35, -1, 0), pole=(1, .2, -.6)); return
    ax = Vector((.05, -.03, 1)).lerp(Vector((-.30, .42, 1)), sip).normalized(); mt = wmat(lz.head) @ Vector((0, -.385, -.170)); C = (O + Vector((.42, .80, 1.75 + nb))).lerp(mt - ax * .19, sip); put(gl, C, ax, .05); grasp(lz, "L", C, ax, (-.75, -.5, 0), .039, pole=(.8, .4, -.7))
    palm(lz, "R", O + Vector((-.46 + .10 * a, .98, 2.10 + nb - .02 * abs(a))), (-.10 - .75 * a, -.06, 1), (.35, -1, 0), pole=(-1, .2, -.6))
def s305():
    m = M(); set_road(m); cam = Cam(46, 2.8); mo = Motor(m); lz = Char(**LORZ); own("lorz", lz.root); gl = lemonade(m); own("lemonade", gl); R = [("no7", RUN5, 1.48, 1.3, 0.), ("hicks", HICKS0, 2.25, 2.9, .3), ("no13", GREEK, 1.62, 5.0, .6), ("no12", SLIM, 2.3, 6.6, .1)]; C = []
    for n, s, x, y, ph in R: c = Char(**s); own(n, c.root); C.append(c); sweat(c, [(-.13, .22, .014), (.14, .20, .013)])
    K = [light("AREA", (0, 0, 0), 210, (1, .84, .68), 3), light("AREA", (0, 0, 0), 45, (.65, .78, 1), 2.5)]; D = Smoke(30, (.95, .70, .44), .55, 2.4, 5); D2 = Smoke(14, (.95, .70, .44), .5, 1.6, 6); V = 2.7; Y0 = 12.5
    def f(t):
        y = Y0 - V * t; nb = .004 * nz(t * 5, 2); O = Vector((-.55, y, .012 * nz(t * 4, 3) + .012)); ride(mo, lz, gl, t, O, nb, V, ss(1.75, 2.1, t) * (1 - ss(2.75, 3.1, t)))
        for (n, s, x, dy, ph), c in zip(R, C): vr = 1.45; k = go(c, t, (x, Y0 + dy, .02), 0, f=1.45, st=vr / (4 * 1.45 * c.root.scale.x), ph=ph, lean=.17); q = cough(t, 1.0, ph) * (t > .8); c.pose(**{**k, "head": (.0 + .2 * q, .05 * math.sin(3 * t + ph), -.20), "look": (-.45, .10), "lid": max(.3, min(1, q), blink(t)), "brow": .8, "brang": -.45, "mouth": "open", "mo": .8})
        p = Vector((1.95 + .15 * math.sin(.5 * t), -2.35 - .10 * t, 2.26)); cam.at(O + p, O + Vector((.42, .75, 1.86)), O + Vector((.05, .78, 2.12)), t=t)
        for l, a, g in zip(K, ((3.6, -4.2, 3.6), (-3, -3.2, 2.4)), ((0, .9, 2), (-.4, 0, 1.8))): l.location = O + Vector(a); l.rotation_euler = (Vector(g) - Vector(a)).to_track_quat("-Z", "Y").to_euler()
        D.at(t, cam, lambda te, i: ((-1.5, .45)[i % 2], Y0 - V * te + 2.1, .2), (.10, .5, .30), (.35, 1.5), .3); D2.at(t, cam, lambda te, i: ((-1.5, .4)[i % 2], Y0 - V * te + .9, .1), (.05, .3, .12), (.15, .5), .12)
    return f
# ---------- 306 ----------
def s306():
    m = M(); set_road(m); cam = Cam(40, 4); mo = Motor(m); lz = Char(**LORZ); own("lorz", lz.root); light_warm((0, 0, 1.5), 1.25); D = Smoke(16, (.86, .86, .88), .55, 1.2, 5); D2 = Smoke(12, (.93, .70, .44), .5, 1.6, 6); X = -.95; T1 = .95
    def f(t):
        q = clamp(t / T1); s = 1.35 * (1 - (1 - q) ** 2); y = 1.35 - s; sh = math.exp(-2.2 * max(0, t - .5)) * (t > .35); nb = 0; O = Vector((X, y, .012 + .012 * abs(math.sin(19 * t)) * sh)); shr = ss(1.25, 1.55, t) * (1 - ss(2.6, 3.0, t)); hd = shr > .001
        mo.at(O, nb, s, hands=not hd, tilt=0, head=(-.02 - .06 * shr, .16 * shr, .06 + .30 * shr), look=(.15 * shr, 0), brow=-.4 + 1.3 * shr, brang=.30 - .5 * shr, lid=max(.15, blink(t, 2, .3)), **(dict(L=(.44, -.20, .30 + .07 * shr), R=(-.40, -.22, .30 + .07 * shr), pL=(.6, .4, -.8), pR=(-.6, .4, -.8)) if hd else {}))
        if hd:
            for sd in (1, -1):                                                                  # palms leave the wheel and turn up
                P = wmat(mo.piv); qa = -.3 if sd > 0 else pi + .3; w0 = P @ Vector((.19 * math.cos(qa) + sd * .075, .19 * math.sin(qa) * -1 , .10)); w1 = O + Vector((-.42 + sd * .47, -.26, 1.50)); w = w0.lerp(w1, shr); palm(mo.dr, "L" if sd > 0 else "R", w, (sd * .75, -.75, .15), (0, -.2, 1), pole=(sd * .6, .5, -.8))
        S0 = O + Vector((.02, 1.12, .545 + nb)); J = [(1.55, S0), (1.80, S0 + Vector((.02, -.02, .62))), (2.12, S0 + Vector((.75, -.25, 1.22))), (2.60, Vector((X + 2.05, y + .35, .02)))]; run = t > 2.72
        sit = dict(lean=(-.16, 0, 0), hz=0, L=(.46, -.12, .22), R=(-.46, -.12, .22), fL=(.13, -.40, .20, 1.0), fR=(-.13, -.41, .20, 1.0)); fly = dict(lean=(.10, .0, 0), hz=0, L=(.52, -.10, .62), R=(-.52, -.10, .62), fL=(.12, -.30, .36, .3), fR=(-.12, -.22, .30, .5)); lnd = dict(lean=(.16, 0, 0), hz=-.20, L=(.48, -.15, .30), R=(-.48, -.15, .30), fL=(.13, -.06, 0), fR=(-.13, .06, 0)); ph = 0
        if t < 1.55: lp, k = S0, sit
        elif not run:
            for (a, p), (b, r) in zip(J, J[1:]):
                if t <= b or b == 2.60: u = clamp((t - a) / (b - a)); lp = p.lerp(r, u if a > 1.6 else u * u); lp.z = lerp(p.z, r.z, 1 - (1 - u) ** 2 if b == 2.12 else (u * u if b == 2.60 else u)); break
            k = mix(sit, fly, ss(1.55, 1.82, t)); k = mix(k, lnd, ss(2.42, 2.62, t))
        else:
            g, v = gait(lz, t - 2.72, f=1.7, st=.26, lean=.10); k = mix(lnd, g, ss(2.72, 2.95, t)); u = t - 2.72; lp = J[-1][1] + heading(-.0) * v * max(0, u - .10)
        lz.pose(loc=tuple(lp), rz=lerp(.10, .0, ss(2.1, 2.6, t)), **k, head=(-.04, .05 * math.sin(3 * t), (.10 - .40 * ss(.9, 1.1, t) * (1 - ss(1.45, 1.6, t)))), look=(0, 0), lid=max(.2, blink(t)), brow=.3 if t < .5 or t > 1.4 else .9, brow2=.9, mouth="o" if .5 < t < 1.4 else "grin")
        r = Vector((X, 1.35 - 1.35, .9)); D.at(t, cam, lambda te, i: (O.x + .25 * math.sin(i * 2.1), O.y - 2.0, 1.15) if te > .35 else None, (-.55, -.25, .95), (.10, .46), .08); D2.at(t, cam, lambda te, i: (X + (-.95, .95)[i % 2], y + 1.3, .1) if te < .9 else ((X + 2.05, y + .3, .05) if 2.55 < te < 2.85 else None), (.05, .1, .2), (.2, .7), .2)
        z = ss(2.2, 3.0, t); up = Vector((.1, 0, .22)) * ss(1.5, 1.95, t) * (1 - ss(2.2, 2.7, t)); cam.at(Vector((1.75, -4.6, 1.75)).lerp(Vector((1.95, -4.9, 1.45)), z), Vector((-.38, .1, 1.42)).lerp(Vector((.42, -.2, 1.22)), z) + up, 4.9, shake=.010 * sh, t=t)
    return f
# ---------- 307 ----------
WIT = dict(tone=(.71, .40, .29), hair=(.34, .13, .04), eye=(.12, .20, .12), style="short", hat="cap", stache="brush", coat="suit", cols=((.30, .20, .11), (.12, .10, .08)), tie=(.10, .22, .30), pat="check", seed=52, tall=.98, fat=1.16, drunk=.6,
           face=dict(w=1.06, l=.05, jaw=.20, chin=.06, ridge=.10, jowl=.08), nshape="bulb", nose=1.3, stub=.4, hs=.86, leg=1.14, sh=1.16, es=.84, browt=1.4)
def pointer(c, side):
    """Hand with a stretched index finger, added to the character's hands as "point"."""
    hd = c.arms[side][2]; sd = 1 if side == "L" else -1; m = c.skin; L = [ball(m, 1, hd, (0, 0, -.035), None, (.036, .048, .05), n=16)]
    for i in range(4):
        y = -.036 + i * .024; p = [(0, y, -.055), (-sd * .002, y, -.10), (-sd * .004, y, -.155)] if i == 0 else [(sd * .006, y, -.058), (-sd * .006, y, -.090), (-sd * .036, y, -.088), (-sd * .044, y, -.058)]; L += [tube(m, p, .0150, hd, n=8), ball(m, .0150, hd, p[-1], n=8)]
    p = [(0, -.035, -.02), (-sd * .028, -.052, -.045), (-sd * .050, -.030, -.070)]; L += [tube(m, p, .0165, hd, n=8), ball(m, .0165, hd, p[-1], n=8)]; c.hands[side]["point"] = anim(join(L))
def s307():
    m = M(); set_stadium(m, people=False); cam = Cam(42, 3.2); P = people(); [anim(o) for o, *_ in P]; RZ = {o.name: o.rotation_euler.z for o, *_ in P}; c = Char(**LORZ); a = alice(m); g = Char(**WIT); b = Char(**GENT); own("lorz", c.root); own("alice", a.root); own("witness", g.root); own("gent", b.root); w = laurel(m); own("wreath", w); light_warm((0, 0, 1.4)); cf = confetti(80, 9, (-2.6, 2.6, -2, 3.5))
    B = own("step", empty(None, (.56, .82, 0), (0, 0, -.52))); join([box(m["white"], .78, .74, .94, loc=(0, 0, .47), bev=.02), box(m["red"], .84, .80, .06, loc=(0, 0, .92), bev=.01)]).parent = B
    light("AREA", (-3.4, -3.6, 2.3), 60, (1, .85, .70), 1.6, target=(-2.2, -1.6, 1.5)); sw = anim(ball(drops(), 1, c.head, None, None, (.014, .010, .024), n=12)); set_face(c.face); SP = [on_face(.20, z, .008) for z in np.linspace(.17, -.12, 8)]; G0 = Vector((-2.25, -1.45, 0)); pointer(g, "L")
    def f(t):
        stop = ss(1.75, 2.05, t); 
        for o, z, ph in P: o.location.z = z + .11 * max(0, math.sin(2 * pi * 1.9 * min(t, 1.8) + ph)) ** 1.5 * (1 - stop); o.rotation_euler.z = lerp(RZ[o.name], math.atan2(-o.location.x, o.location.y), ss(1.7 + .12 * (ph % 3), 2.0 + .12 * (ph % 3), t))
        cf(min(t, 2.0) + max(0, t - 2.0) * .35)
        # the witness: looks, frowns, points
        pt = ss(.75, 1.05, t); s = idle(t, .3, .6); W = .47; rz = .95; H = G0 + Vector((.30, -.12, 1.32)); s.update(head=(-.05, .05 * math.sin(2 * t), .10 + .15 * pt * math.sin(3.2 * t) * .4), look=(.2, .05), brow=-.3 + 1.0 * pt, brang=.25 - .2 * pt, lid=max(.05, blink(t)), mouth="flat" if t < .7 else ("open" if (t * 3.4) % 1 < .62 and t < 3.9 else "o"), mo=.9, L=(W, -.06, .02), R=(-W, -.10, .02), fL=(.13, -.08, 0), fR=(-.13, .06, 0), lean=(.03 + .10 * pt, 0, 0)); g.pose(loc=tuple(G0), rz=rz, **s)
        r = Matrix.Rotation(rz, 3, "Z"); sh = wmat(g.tor) @ g.arms["L"][3]; d = (Vector((-.1, -.05, 1.55)) - sh).normalized(); w0 = g.root.location + r @ Vector((.44, -.12, .80)); w1 = sh + d * .425 + Vector((0, 0, .010 * math.sin(16 * t))); palm(g, "L", w0.lerp(w1, pt), Vector((0, 0, -1)).lerp(d, pt), (r @ Vector((-1, 0, 0))).lerp(Vector((0, 0, -1)), pt), pole=(.7, .3, -.8)); [setattr(o, "scale", (1.12,) * 3 if n == ("point" if pt > .3 else "open") else (0, 0, 0)) for n, o in g.hands["L"].items()]
        s = idle(t, 2.1, .5); s.update(head=(-.02, 0, .55 * ss(1.0, 1.4, t)), look=(.4, 0), brow=.8 * ss(1.0, 1.3, t), mouth="flat" if t < 1.2 else "o", L=(.36, -.06, .02), R=(-.36, -.06, .02)); b.pose(loc=(-3.10, -.80, 0), rz=.75, **s)
        # Lorz: triumph, freeze, awkward grin
        jk = ss(4.1, 4.5, t); hp = (1 - stop); s = idle(t, 1., .8 * hp + .25); up = .74 + .03 * math.sin(8 * t) * hp; aw = .5 + .5 * math.sin(2 * pi * .9 * t); s.update(lean=(-.04 + .03 * jk, .05 * math.sin(5 * t) * hp + .05 * jk * math.sin(3 * t), 0), hz=-.04 - .03 * jk, fL=(.15, -.03, 0), fR=(-.15, .03, 0), head=(-.05 + .04 * jk, .14 * jk, -.10 - .28 * ss(2.0, 2.3, t) * (1 - jk) + .02), look=(-.42 * ss(2.0, 2.2, t) * (1 - ss(4.0, 4.2, t)) + .30 * math.sin(4.2 * t) * jk, 0), lid=.02 if 2.0 < t < 4.0 and blink(t) < .5 else max(.10, blink(t)), brow=.4 + .5 * stop, brang=-.45 * stop, mouth="grin" if t < 1.9 or t > 4.15 else "flat", mo=1 + .15 * jk)
        A0 = dict(L=(.50, -.12, .50), R=(-.50, -.12, .50)); A1 = dict(L=(.52, -.14, .28), R=(-.52, -.14, .28)); A2 = dict(L=(.48, -.24, .24 + .05 * aw), R=(-.48, -.24, .24 + .05 * aw)); k = mix(A0, A1, ss(2.0, 2.6, t)); k = mix(k, A2, jk); c.pose(loc=(0, 0, 0), rz=-.05, **{**s, **k, "pL": (.6, .4, -.8), "pR": (-.6, .4, -.8), "hl": (0, -.9 * jk, .8 * jk), "hr": (0, .9 * jk, -.8 * jk)})
        if t > 2.2: x = clamp((t - 2.2) / 2.6) * 6.99; i = int(x); sw.location = SP[i].lerp(SP[min(7, i + 1)], x - i); sw.scale = (.014, .010, .024)
        else: sw.scale = (0, 0, 0)
        # Alice stands on the step behind him, wreath over his head; stops, then takes it back
        bk = ss(4.6, 5.6, t); s = astand(a, t, .7); s.update(lean=(.05 - .08 * bk, 0, 0), head=(-.28, -.05, -.02 - .10 * bk), look=(-.10, -.30 * (1 - stop) - .15), brow=.6, brow2=.6 + .4 * bk, brang=-.1 * stop, lid=max(.05 + .28 * bk, blink(t, 2.2)), mouth="smile" if t < 2.0 else ("o" if t < 4.4 else "flat"), mo=.8); a.pose(loc=(.50, .70, .970), rz=-.52, **s)
        d = Vector((-.497, -.868, 0)); C = Vector((.50, .70, 2.27 - .04 * ss(0, 1.7, min(t, 1.75)))) + d * (.44 - .04 * bk) + Vector((0, 0, -.10)) * bk; holdwreath(a, w, C, d)
        Q = kf(t, (0, (-1.02, -3.55, 1.52)), (1.65, (-1.05, -3.40, 1.55)), (2.15, (-.42, -3.35, 1.62)), (4.0, (-.20, -2.95, 1.66)), (6.2, (-.05, -2.35, 1.72))); T = kf(t, (0, (-1.88, -1.3, 1.45)), (1.65, (-1.78, -1.2, 1.46)), (2.15, (.10, 0, 1.62)), (4.0, (.16, 0, 1.68)), (6.2, (.14, 0, 1.76))); cam.at(Q, T, kf(t, (1.65, 2.3), (2.15, 3.25), (6.2, 2.25)), t=t)
    return f
# ---------- 308 ----------
def s308():
    m = M(); set_desk(m, 1.15); cam = Cam(45, 4); d = dossier(m, "lorz", "FRED\nLORZ", 1); own("file", d); d.location = (0, 0, .001); d.rotation_euler = (0, 0, .05); s1 = stamp("BANNED", parent=d, loc=(-.175, -.225, .0225), rz=.09, size=.135); s2 = stamp("NOT A\nKILLER", (.02, .20, .07), .10, d, (.285, -.12, .0225), -.07); st = stamper(m); st2 = stamper(m); own("stamper", st); own("stamper2", st2); light("AREA", (-.5, -1.8, 1.5), 8, (1, .82, .60), .8, target=(0, 0, 0)); cp = cupgold(m); own("cup", cp); W = lambda x, y: tuple(Euler((0, 0, .05)).to_matrix() @ Vector((x, y, 0)) + Vector((0, 0, .025)))
    def f(t):
        punch(st, s1, t, .62, W(-.175, -.225), .14); punch(st2, s2, t, 2.28, W(.285, -.12), -.02); d.location.z = .001; j = jolt(t, .62) + jolt(t, 2.28); u = ss(1.0, 1.9, t); cp.location = (lerp(.80, 2.4, u), .34 + .3 * u, .001); cp.rotation_euler = (0, 0, .4 + 2 * u)          # the cup is taken away
        cam.at(kf(t, (0, (.12, -1.12, 1.35)), (1.6, (.06, -.98, 1.18)), (3.1, (.08, -.82, .98))), kf(t, (0, (.05, .02, 0)), (3.1, (.05, -.02, 0))), t=t, roll=j, shake=abs(j) * .8)
    return f
# ---------- 309 ----------
def s309():
    m = M(); set_road(m); cam = Cam(60, 5); mo = Motor(m); lz = Char(**LORZ); own("lorz", lz.root); gl = lemonade(m); own("lemonade", gl); K = [light("AREA", (0, 0, 0), 230, (1, .84, .68), 3), light("AREA", (0, 0, 0), 50, (.65, .78, 1), 2.5)]; D = Smoke(30, (.95, .70, .44), .55, 2.6, 5); V = 1.6; Y0 = 38.; e = milestone(m, "20"); own("stone", e); e.location = (2.35, 5.5, .02); e.rotation_euler = (0, 0, -.2)
    def f(t):
        y = Y0 - V * t; nb = .004 * nz(t * 5, 2); O = Vector((-.35, y, .012 * nz(t * 4, 3) + .012)); ride(mo, lz, gl, t, O, nb, V, 0, 1.15, True); q = ss(1.1, 2.75, t); c = Vector((.75, -2.6, 2.3)); h = O + Vector((.50, .98, 2.17)); g = Vector((.0, 16, 1.55)).lerp(h, ss(.7, 2.2, t)); ln = 46 * (1350 / 46) ** q
        cam.at(c, g + Vector((-.13, 0, -.04)) * q, (h - c).length, t=t * (1 - q) * .3, lens=ln); cam.c.dof.aperture_fstop = lerp(6, 11, q)
        for l, a, b in zip(K, ((3.0, -4.2, 3.6), (-3, -3.2, 2.4)), ((0, .9, 2), (-.4, 0, 1.8))): l.location = O + Vector(a); l.rotation_euler = (Vector(b) - Vector(a)).to_track_quat("-Z", "Y").to_euler()
        D.at(t, cam, lambda te, i: ((-1.3, .6)[i % 2], Y0 - V * te + 2.2, .2), (.10, .5, .30), (.35, 1.5), .3)
    return f
NN = {}
SHOTS = {301: (73.75, 81.0, s301, NN), 302: (81.0, 86.5, s302, ST), 303: (86.5, 94.4, s303, ST), 304: (94.4, 97.2, s304, RD), 305: (97.2, 101.9, s305, RD), 306: (101.9, 105.8, s306, RD), 307: (105.8, 112.0, s307, ST), 308: (112.0, 115.1, s308, NN), 309: (115.1, 119.54, s309, dict(expo=.25, haze=((.98, .78, .55), 20, 110, .45)))}
