"""Section 6: the reveal (shots 601-610). Helpers here are reused by sec7."""
from shared import *
FIN = dict(expo=.3, haze=HAZE["finish"]); ROAD = dict(expo=.25, haze=HAZE["car"]); FAR = Vector((0, 900, 0))
# ---------- helpers ----------
def Rz(a): return Matrix.Rotation(a, 3, "Z")
def T(ch, p): return wmat(ch.tor) @ Vector(p)                      # torso space -> world
import kit; kit.print = lambda *a, **k: None                       # kit prints every hand pose; hold() below reports only real problems
WARN = set()
def hold(ch, side, obj, C, ax, r, off=.05, N=None, pole=None, plate=False):
    """Object (local Z along ax, local height off) in a real grip at world point C. The point is pulled within
    arm's reach and the palm is turned round the bar to the least bent wrist, so object and hand never part. Returns C."""
    sd = 1 if side == "L" else -1; R = Rz(ch.root.rotation_euler.z); ax = Vector(ax).normalized(); C = Vector(C); N = R @ Vector(N or (-sd * .75, -.5, 0)); pole = R @ Vector(pole or (sd * .8, .5, -.7)); S = ch.arms[side][3]; TW = wmat(ch.tor); best = None
    bend = lambda: math.degrees(math.acos(clamp((ch.arms[side][2].rotation_euler.to_quaternion() @ Vector((0, 0, 1))).z, -1, 1)))
    def go(n):
        c = C.copy()
        for _ in range(4):
            q = grasp(ch, side, c, ax, n, r, pole=pole, plate=plate) - S
            if q.length <= .4505: break
            c -= TW.to_3x3() @ (q * (1 - .449 / q.length))
        return c, bend()
    for d in range(-75, 76, 15):
        n = Quaternion(ax, math.radians(d)) @ N; c, w = go(n); k = w + .25 * abs(d) + 200 * (c - C).length
        if best is None or k < best[0]: best = (k, n, d)
    c, w = go(best[1])
    if obj: put(obj, c, ax, off)
    if w > 80 or (c - C).length > .04:
        k = "%s fat%.2f moved %.0f mm, wrist %.0f" % (side, ch.fat, round((c - C).length * 50) * 20, round(w / 10) * 10)
        if k not in WARN: WARN.add(k); print("HOLD", k, flush=True)
    return c
def openhand(ch, side, W, fingers, down, pole=None):
    sd = 1 if side == "L" else -1; R = Rz(ch.root.rotation_euler.z); return palm(ch, side, W, R @ Vector(fingers), R @ Vector(down), R @ Vector(pole or (sd * .8, .4, -.7)))
def show(o, on): o.scale = (1.,) * 3 if on else (0, 0, 0)
def tumbler(m, col=(.42, .62, .74), h=.13, r=.036, fill=.75):
    """Glass with liquid. Returns (empty, liquid object to scale in z)."""
    e = anim(empty()); lathe([(r * .82, 0), (r * .9, .003), (r, h), (r * 1.03, h + .001), (r * .92, h), (r * .80, .010), (.001, .009)], mat("clearglass", (.85, .92, .97), .04, spec=.9, alpha=.20, coat=.5), 28, cap=False).parent = e
    q = anim(lathe([(r * .77, 0), (r * .88, h * fill - .001), (r * .86, h * fill), (.001, h * fill)], mat("liq%s" % (col,), col, .06, coat=1, spec=.8, emit=.05), 24)); q.parent = e; q.location = (0, 0, .010); return e, q
def vial_(m):
    v = bottle(m, "", .20, .027); text("X", m["ink"], .040, v, (0, -.0290, .056), (pi / 2, 0, 0), "rye.ttf", .0004); return v
def rat(m, s=1.):
    """Small grey rat, about .34 long with the tail, faces -Y, feet at z=0. Returns dict(root, body, head, tail, legs)."""
    fur = mat("ratfur", (.20, .165, .145), .9, sheen=.5, bump=(130, .5), vary=.4, vscale=14); pk = mat("ratpink", (.62, .30, .27), .6); bk = mat("rateye", (.01, .008, .01), .05, coat=1, spec=1); wh = mat("ratwh", (.72, .68, .58), .5)
    e = anim(empty()); e.scale = (s,) * 3; bd = anim(empty(e, (0, .02, .055))); j = join([ball(fur, 1, None, (0, .02, 0), (.10, 0, 0), (.050, .082, .050), n=28), ball(fur, 1, None, (0, -.045, .012), None, (.036, .046, .038), n=20), ball(mat("ratbelly", (.42, .36, .31), .9, sheen=.5), 1, None, (0, -.012, -.010), (.1, 0, 0), (.040, .072, .043), n=20)]); j.parent = bd
    hd = anim(empty(bd, (0, -.082, .034))); L = [ball(fur, 1, None, (0, -.012, 0), (.12, 0, 0), (.031, .048, .030), n=24), ball(fur, 1, None, (0, -.050, -.008), None, (.017, .024, .016), n=16), ball(pk, .0075, None, (0, -.074, -.006), n=12), box(wh, .009, .003, .010, loc=(0, -.062, -.026), bev=.001)]
    for sd in (-1, 1): L += [ball(fur, 1, None, (sd * .027, .010, .030), (0, sd * .45, sd * .35), (.020, .006, .022), n=18), ball(pk, 1, None, (sd * .0272, .0055, .030), (0, sd * .45, sd * .35), (.015, .004, .017), n=16), ball(bk, .0088, None, (sd * .0205, -.034, .013), n=14), ball(wh, .0022, None, (sd * .0235, -.0415, .0165), n=8)] + [tube(m["black"], [(sd * .012, -.060, -.008), (sd * .045, -.062, -.004 + k * .010 - .010)], .0006, n=4) for k in range(3)]
    join(L).parent = hd; tl = anim(empty(bd, (0, .095, -.012))); tube(pk, [(0, 0, 0), (.012, .05, -.022), (.030, .095, -.030), (.022, .14, -.028), (-.006, .175, -.024)], .0065, tl, n=8, taper=lambda k: 1.1 - .8 * k); lg = []
    for sd in (-1, 1):
        for y in (-.040, .050): p = anim(empty(e, (sd * .030, y, .034))); join([ball(fur, 1, None, (0, 0, -.004), None, (.013, .017 if y < 0 else .024, .022), n=12), ball(pk, 1, None, (0, -.012, -.029), None, (.008, .016, .005), n=12)]).parent = p; lg.append(p)
    return dict(root=e, body=bd, head=hd, tail=tl, legs=lg)
def rat_pose(r, t, walk=0., yaw=0., nod=0., sniff=1.):
    """walk = phase (cycles); walk phase 0 is standing."""
    for i, p in enumerate(r["legs"]): p.rotation_euler = (.55 * math.sin(2 * pi * walk + (0, pi, pi, 0)[i]) if walk else 0, 0, 0)
    r["body"].location.z = .055 + .003 * abs(math.sin(2 * pi * walk)); r["head"].rotation_euler = (nod + sniff * .10 * math.sin(t * 21) * (.5 + .5 * math.sin(t * 2.3)), 0, yaw); r["tail"].rotation_euler = (.0, 0, .30 * math.sin(t * 2.6))
def stand_(ch, x, y, z=0, rz=0., t=0, ph=0., **k):
    """A standing man who breathes and shifts his weight."""
    a = .5 + ph; w = .018 * math.sin(2 * pi * .23 * t + ph * 5); q = dict(loc=(x, y, z), rz=rz, hz=-.035 + bob(t, .006, .45, ph), lean=(.03 + bob(t, .012, .3, ph), w * 1.3, 0), lid=blink(t, 2.6 + ph, ph), fL=(.13, -.03, 0), fR=(-.13, .03, 0)); q.update(k); ch.pose(**q)
def world_shift(skip):
    """Everything without a parent that is not in skip, with its y, to scroll the landscape past a car."""
    return [(anim(o), o.location.y) for o in bpy.data.objects if o.parent is None and o.type == "MESH" and o not in skip and abs(o.location.y) < 500]
def flymotes(n, area, seed=3, col=(1, .86, .6), r=.004):
    rs = random.Random(seed); q = mat("mote", col, .6, emit=1.2); L = [ball(q, r * rs.uniform(.5, 1.3), None, tuple(rs.uniform(*a) for a in area), n=5) for _ in range(n)]; return join(L)
def confetti(m, n, area, seed=1):
    rs = random.Random(seed); C = [m["red"], m["cream"], m["blue"], m["gold"]]; r = []
    for i in range(n): o = anim(mesh("puffc", [(-.022, -.014, 0), (.022, -.014, .004), (.022, .014, 0), (-.022, .014, .004)], [(0, 1, 2, 3)], C[i % 4], False)); r.append((o, tuple(rs.uniform(*a) for a in area), rs.uniform(0, 6.3), rs.uniform(.5, 1.1)))
    def f(t):
        for o, (x, y, z), p, v in r: h = area[2][1] - .02; zz = (z - v * t) % h + .02; o.location = (x + .12 * math.sin(t * 1.7 + p), y + .08 * math.cos(t * 1.3 + p), zz); o.rotation_euler = (t * 3 * v + p, t * 2.2 + p * 2, p)
    return f
# ---------- 601: three files, no poisoner ----------
def s601():
    m = M(); set_desk(m); cam = Cam(45, 4); D = [dossier(m, w, n, i + 1) for i, (w, n) in enumerate((("lorz", "FRED\nLORZ"), ("sullivan", "JAMES\nSULLIVAN"), ("felix", "FELIX\nCARVAJAL")))]; [own("file%d" % i, e) for i, e in enumerate(D)]
    S = [stamp(w, parent=D[i], loc=(.12, -.19, .026), rz=r, size=z) for i, (w, r, z) in enumerate((("CHEATER", .20, .15), ("NO POISON", -.16, .125), ("ASLEEP", .22, .16)))]
    ph = anim(empty(None, (0, -.02, .013), (0, 0, -.04))); box(m["paper"], 1.34, .80, .006, ph, (0, 0, .003), bev=.001); pc = picture(ASSET + "finish.jpg", 1.26, .71, ph, (0, 0, .0066), rough=.95); b_ = pc.data.materials[0].node_tree.nodes["Principled BSDF"].inputs; b_["Coat Weight"].default_value = 0; b_["Specular IOR Level"].default_value = .1
    A = [(-1.04, .03, .10), (0, -.05, -.05), (1.04, .02, .07)]
    def f(t):
        for i, e in enumerate(D):
            t0 = 1.85 + .55 * i; k = clamp((t - t0) / .55); k = k * k * (2 - k); x, y, r = A[i]; d = ((-2.6, .5), (-.5, -2.6), (2.5, -1.1))[i]; jig = .012 * math.exp(-max(0, t - .3 - .3 * i) * 9) * (t > .3 + .3 * i)
            e.location = (x + d[0] * k, y + d[1] * k, .024 + .22 * ss(0, .25, k) + .02 * i * (k > 0) + jig); e.rotation_euler = (0, 0, r + (1.3, -.9, -1.5)[i] * k); S[i].scale = (hit(t, .3 + .3 * i),) * 3
        p = kf(t, (0, (0, -1.42, 2.72)), (2.2, (.03, -1.30, 2.50)), (4.38, (.01, -.62, 1.28))); cam.at(p, kf(t, (0, (0, .02, 0)), (2.6, (0, 0, 0)), (4.38, (.0, .02, 0))), t=t, shake=.02 * sum(math.exp(-max(0, t - .3 - .3 * i) * 14) * (t > .3 + .3 * i) for i in range(3)))
    return f
# ---------- 602: back to the finish, time stops ----------
def s602():
    f0 = s_finish(); m = M(); cam = Cam(52, 2.8); P = people(); b = CHARS[-1]; vial = OWN["vial"][0]; puff = [anim(o) for o in bpy.data.objects if o.name.startswith("puff")]; cf = confetti(m, 110, ((-3.4, 3.4), (.75, 2.6), (0, 3.4)), 4)
    ha = [anim(join([ball(m["black"], .001, None, (0, 0, 0), n=6), lathe(smoothprof([(.15, .0), (.15, .07), (.12, .12), (.001, .135)], 4), mat("fbowl0", (.02, .018, .02), .7), 24), lathe([(.14, 0), (.21, .012), (.215, .03), (.14, .012)], MATS["fbowl0"], 24, cap=False)])), anim(join([lathe([(.14, 0), (.14, .09), (.001, .095)], MATS["straw"], 24), lathe([(.13, 0), (.23, 0), (.23, .012), (.13, .012)], MATS["straw"], 24, cap=False)]))]
    light("AREA", (-1.25, -1.5, 1.95), 5, (1, .82, .6), .5, target=(-1.1, -.2, 1.45))
    def f(t):
        q = min(t, 1.0); q = q - .5 * q * q if q < 1 else .5  # time slows to a stop at 1.0
        f0(0); cheer(q, P); cf(2 + q); ha[0].location = (-2.75, 2.1, 1.75 + 1.6 * q - 1.2 * q * q); ha[0].rotation_euler = (.5 + 2 * q, .4, 0); ha[1].location = (2.55, 1.9, 1.75 + 1.4 * q - 1.1 * q * q); ha[1].rotation_euler = (.2 + .8 * q, -.5, 1)
        V = wmat(b.tor) @ (vial.location + Vector((0, 0, .075)))
        p = kf(t, (0, (-.40, -4.5, 1.0)), (2.5, (.02, -2.35, 1.62)), (3.3, (.02, -2.2, 1.62)), (4.6, (.55, -2.7, 1.45)), (5.9, (-.75, -1.95, 1.60)), (7.4, (V.x + .10, V.y - .62, V.z + .05)), (8, (V.x + .09, V.y - .58, V.z + .05))); g = kf(t, (0, (0, 0, 1.36)), (2.5, (0, -.1, 1.62)), (3.3, (.02, -.1, 1.60)), (4.6, (1.0, 0, 1.45)), (5.9, (-1.02, -.1, 1.72)), (7.4, tuple(V)), (8, tuple(V)))
        cam.at(p, g, kf(t, (0, (0, -.3, 1.6)), (3.3, (0, -.3, 1.6)), (4.6, (1.05, -.3, 1.5)), (5.9, (-1.03, -.3, 1.8)), (7.2, tuple(V)), (8, tuple(V))), t=t)
        for o in puff: o.rotation_euler = (Vector(p) - o.location).to_track_quat("Z", "Y").to_euler()
    return f
# ---------- 603: he begs for water ----------
def s603():
    m = M(); set_road(m); light_warm((0, 0, 1.2)); cam = Cam(44, 3.2); h = Char(**HICKS); a = Char(**TR1); b = Char(**TR2); own("hicks", h.root); own("trainerA", a.root); own("trainerB", b.root); sweat(h, [(-.12, .23, .016), (.17, .21, .013), (.02, .26, .012), (-.25, .10, .013), (.26, .06, .014)])
    g, liq = tumbler(m, (.30, .55, .72), .19, .044, .82); own("glass", g); wt = mat("waterstream", (.45, .68, .82), .05, coat=1, spec=1, emit=.12); st = anim(empty()); lathe([(.010, 0), (.013, -.5), (.017, -1.)], wt, 12, parent=st); pd = anim(lathe([(.001, .012), (.8, .012), (.97, .008), (1, .0)], mat("wetmud", (.10, .055, .028), .06, coat=1), 40, cap=False, fn=lambda p, a_: Vector((p.x * (1 + .10 * math.sin(a_ * 3)), p.y * (1 + .10 * math.sin(a_ * 3 + 1)), p.z))))
    cl = own("watch", anim(empty())); join([lathe([(.001, -.008), (.034, -.008), (.038, 0), (.034, .008), (.001, .008)], m["gold"], 28), lathe([(.001, .0085), (.030, .0085)], m["cream"], 24, cap=False), ball(m["gold"], .009, None, (0, .044, 0), n=10)]).parent = cl
    def f(t):
        pull = ss(2.75, 3.1, t); pour = ss(3.3, 3.62, t); beg = math.sin(t * 7.5) * (1 - .7 * pull); az = lerp(-.42, -.20, pull)
        stand_(a, .78, .02, rz=az, t=t, ph=.3, head=(-.03, 0, lerp(-.30, -.34, pull)), look=(-.28, -.05 + .10 * pull), brow=.45, brang=.30 * pull, mouth="flat", lid=max(blink(t, 3.1), .30 * pull))
        C = T(a, (-.40, -.27, .40)).lerp(T(a, (-.47, -.12, .62)), pull) + Vector((.0, 0, .015 * math.sin(t * 4))) * (1 - pull); R = Rz(az); tilt = 2.0 * pour; ax = R @ Vector((-math.sin(tilt), -.12, math.cos(tilt)))
        C = hold(a, "R", g, C, ax, .044, .055, N=(.35, -.9, 0) if 0 else (-.35, -.8, 0), pole=(-.6, .6, -.8)); liq.scale = (1, 1, max(.02, 1 - ss(3.45, 4.15, t)))
        stand_L = T(a, (.60, -.10, .06)); openhand(a, "L", stand_L, (.25, -.35, -.85), (-.7, -.3, -.2))
        lip = C + ax.normalized() * .135; on = 3.5 < t; k0 = ss(3.5, 3.68, t); st.location = lip + R @ Vector((-.02, 0, -.01)); st.scale = (1, 1, max(.01, (lip.z - .02) * k0)) if on else (0, 0, 0); pd.location = (st.location.x, st.location.y, -.004); rr = .30 * ss(3.62, 4.3, t) + .001; pd.scale = (rr, rr * .8, 1.6)
        h.pose(loc=(-.46, -.02, .0), rz=.80, lean=(.16 + .02 * beg, 0, 0), hz=-.15 + .012 * beg, head=(-.16 + .03 * beg - .10 * pull, .08 * math.sin(t * 2), .10), look=(.12, lerp(.0, .22, pull * (1 - pour)) - .35 * pour), lid=max(.25, blink(t, 2.2)), brow=.9, brang=-.5, mouth="open" if t < 3.3 else "frown", mo=.75 + .2 * beg, fL=(.12, -.10, 0), fR=(-.12, .14, 0, .3))
        for sd in "LR": q = 1 if sd == "L" else -1; openhand(h, sd, T(h, (q * .16, -.34, .24 + .02 * beg)), (-q * .12, -1, .35), (-q * .35, 0, 1), pole=(q * .8, .3, -.8))
        stand_(b, -1.38, .55, rz=.36, t=t, ph=.8, head=(-.02, .03, .10 + .22 * math.sin(t * 9) * ss(3.0, 3.2, t) * (1 - ss(3.9, 4.2, t))), look=(.30, 0) if t > 1.4 else (.05, -.35), brow=.4, mouth="flat" if t < 3.1 else "smile", lid=max(.12, blink(t, 3.3, 1)))
        W2 = T(b, (.12, -.36, .30)); W2 = hold(b, "L", None, W2, Rz(.3) @ Vector((.3, .2, 1)), .012, pole=(.8, .2, -.8), plate=True); cl.location = W2 + Vector((0, 0, .066)); cl.rotation_euler = (pi / 2 - .5, 0, .3)
        openhand(b, "R", T(b, (-.33, -.04, .02)), (-.1, -.1, -1), (1, 0, 0))
        cam.at(kf(t, (0, (.10, -3.35, 1.25)), (2.6, (.08, -2.75, 1.38)), (4.2, (.10, -2.60, 1.24))), kf(t, (0, (-.08, 0, 1.34)), (2.6, (.02, 0, 1.40)), (3.2, (.08, 0, 1.40)), (4.2, (.10, 0, 1.20))), (0, -.2, 1.5), t=t)
    return f
# ---------- 604: the cooking show ----------
def apron(m, c, z1=.12):
    return patch(m["cream"], lambda u, v: c.front((u - .5) * lerp(.36, .26, v) * (1 + .5 * (c.fat - 1)), lerp(-.27, z1, v), .016 + .004 * math.sin(u * 22) * (1 - v)), 30, 14, c.tor, .005)
def eggs(m):
    es = mat("eggsh", (.80, .66, .50), .45, coat=.2); jag = lambda a: .0055 * math.sin(a * 7) ; hf = lambda s_: lathe([(.001, s_ * .058), (.016, s_ * .054), (.030, s_ * .043), (.039, s_ * .025), (.0435, s_ * .005), (.0425, s_ * .003)], es, 28, cap=False, fn=lambda p, a: Vector((p.x, p.y, p.z + (jag(a) if abs(p.z) < .006 else 0))))
    e = anim(empty()); s_ = 1.3; A_ = anim(hf(1)); B_ = anim(hf(-1)); A_.parent = e; return e, A_, B_, es
def s604():
    m = M(); set_road(m); light_warm((0, -.2, 1.2)); light("AREA", (0, -3.2, 3.2), 60, (1, .92, .8), 1.5, target=(0, -.4, 1)); cam = Cam(44, 3.2); a = Char(**TR1); b = Char(**TR2); own("trainerA", a.root); own("trainerB", b.root); apron(m, a); apron(m, b)
    c = car(m); c["root"].location = (.5, 2.9, 0); c["root"].rotation_euler = (0, 0, -pi / 2); own("car", c["root"]); TZ = .80
    tb = own("table", empty()); ck = mat("check1", (.62, .06, .05), .85, sheen=.3, bump=(60, .3)); L = [box(m["wood"], 2.3, .62, .05, loc=(0, -.76, TZ - .029))] + [box(m["wood"], .07, .07, TZ - .05, loc=(x, y, (TZ - .05) / 2)) for x in (-1.05, 1.05) for y in (-.50, -1.02)]; join(L).parent = tb
    patch(mat("linen", (.50, .46, .38), .9, sheen=.3, bump=(60, .3)), lambda u, v: Vector(((u - .5) * 1.7, *((lerp(-.47, -1.075, v / .7), TZ - .001) if v < .7 else (-1.078 - .012 * math.sin(u * 40) * (v - .7) * 3, TZ - .004 - (v - .7) / .3 * .24))) if 1 else (0, 0, 0)), 60, 40, tb, .003); [patch(ck, lambda u, v, i=i: Vector((-.85 + (i * 2 + .5 + u) * .085 * 1.0 + .0, -1.086 - .012 * math.sin(((i * 2 + .5 + u) * .05) * 40) * v * .9, TZ - .01 - v * .225)), 6, 10, tb, .002) for i in range(10)]
    g, liq = tumbler(m, (.72, .60, .34), .17, .048, .8); G = Vector((0, -.62, TZ + .003)); g.location = G; own("glass", g); yolk = anim(ball(mat("yolk", (.90, .42, .03), .15, coat=1), 1, None, None, None, None, n=20)); wh = anim(ball(mat("eggwh", (.80, .80, .70), .08, coat=1, alpha=.55), 1, n=16))
    eg, eA, eB, es = eggs(m); own("egg", eg, eB); sp = anim(empty()); join([rod(m["steel"], (0, 0, 0), (0, 0, .27), .0065), ball(m["steel"], 1, None, (0, 0, -.012), None, (.017, .006, .026), n=16), ball(m["steel"], 1, None, (0, 0, .272), None, (.010, .005, .016), n=10)]).parent = sp; own("spoon", sp)
    vial = vial_(m); own("vial", vial); br = bottle(m); own("brandy", br); dm = mat("dropm", (.16, .05, .015), .05, coat=1); dr = [anim(ball(dm, 1, n=12)) for _ in range(5)]; strm = anim(empty()); lathe([(.0065, 0), (.007, -.5), (.009, -1)], mat("brandyst", (.42, .16, .03), .05, coat=1, emit=.05), 12, parent=strm)
    r = rat(m, 1.05); own("rat", r["root"]); r["root"].location = (-.42, -.80, TZ + .002)
    bk = own("eggbasket", empty(None, (.60, -.83, TZ + .003))); wk = mat("wick", (.46, .27, .10), .6, vary=.6, vscale=20); join([tube(wk, [(.115 * (1 + .025 * i) * math.cos(a_), .095 * (1 + .025 * i) * math.sin(a_), .008 + i * .014 + .002 * math.sin(a_ * 14 + pi * i)) for a_ in np.linspace(0, 2 * pi, 61)[:-1]], .0085, closed=True, n=6) for i in range(6)] + [cyl(wk, .10, .012)] + [ball(es, 1, None, (.055 * math.cos(i * 1.9) * (i > 0), .045 * math.sin(i * 1.9) * (i > 0), .075 + .02 * (i == 0)), (.4 * i, .3, 0), (.033, .033, .042), n=16) for i in range(5)]).parent = bk
    pl = own("towel", empty(None, (.98, -.72, TZ + .004), (0, 0, .3))); join([box(m["red"], .20, .15, .012, loc=(0, 0, .006)), box(m["cream"], .19, .145, .012, loc=(.003, 0, .019))]).parent = pl
    fl = own("flowers", empty(None, (-.92, -.70, TZ + .003))); pj = posy(m); pj.parent = fl; pj.location = (0, 0, .07); pj.scale = (.62,) * 3; lathe([(.05, 0), (.065, .05), (.05, .10), (.055, .12)], m["blue"], 24, parent=fl)
    def f(t):
        B_ = 2.95 <= t < 4.0; C_ = 4.0 <= t < 5.95; D_ = t >= 5.95; A_ = t < 2.95
        # faces
        stand_(a, .43, .0, rz=-.10, t=t, ph=.3, lean=(.21, 0, 0), head=(.0 + bob(t, .03, .6), .03, -.24), look=(-.18, -.35) if (A_ and t > .3) or D_ else (-.35, .10 if C_ and t < 5 else -.3), brow=.5, mouth="smile" if not D_ else "flat")
        stand_(b, -.45, .02, rz=.10, t=t, ph=.8, lean=(.20, 0, 0), head=(.06 + bob(t, .03, .5), -.03, .16), look=(.12, -.02) if A_ and t < 1.1 else (.22, -.32), brow=.7 if t > 4 else .4, mouth="grin" if t < 1.3 or t > 5 else "smile", lid=max(.08, blink(t, 2.4)))
        # vial: first exactly one drop, then a lot
        tilt = 0; Cv = Vector((-.20, -.50, 1.17))
        if A_: k = ss(1.35, 1.7, t) * (1 - ss(2.5, 2.8, t)); tilt = 2.05 * k; Cv = Cv.lerp(Vector((-.150, -.565, 1.12)), k)
        if B_: Cv = Vector((-.24, -.60, .955 + .008 * math.sin(t * 5)))
        if C_: k = ss(4.1, 4.4, t) * (1 - ss(5.7, 5.95, t) * .0); tilt = 2.25 * k + .10 * math.sin(t * 17) * k; Cv = Cv.lerp(Vector((-.150, -.565, 1.14)), k)
        if D_: Cv = Vector((-.24, -.50, 1.17))
        av = Vector((math.sin(tilt), -.05, math.cos(tilt))); Cv = hold(b, "L", vial, Cv, av, .027, .045, N=(-.35, -.8, 0) if tilt < .1 else (-.2, -.9, -.2), pole=(.7, .5, -.6)); tipv = Cv + av.normalized() * .155
        T0 = [1.85] if A_ else [4.35 + .16 * i for i in range(9)] if C_ else []; top = G.z + .13
        for i, d in enumerate(dr):
            q = [t - x for j, x in enumerate(T0) if j % 5 == i and 0 <= t - x < .30]; z = tipv.z - .01 - 4.9 * q[0] ** 2 if q else 0; show(d, 0); 
            if q and z > top: d.location = (tipv.x + .004, tipv.y, z); d.scale = (.0085, .0085, .012)
        # his right hand presents the dish
        openhand(b, "R", T(b, (-.40, -.24 - .02 * math.sin(t * 2), .30)), (-.55, -.8, .15), (.1, 0, 1)) if not B_ else openhand(b, "R", T(b, (-.36, -.05, .05)), (-.1, -.1, -1), (1, 0, 0))
        # egg, spoon, brandy in the other man's right hand
        crack = 1.0; tap = .75; show(eg, A_); show(eB, A_); show(sp, 0); show(strm, 0); show(yolk, 0); show(wh, 0); br.rotation_mode = "XYZ"; put(br, (.30, -.86, TZ + .002), (0, 0, 1), 0)
        if A_:
            Ce = Vector(kf(t, (0, (.12, -.52, 1.13)), (.45, (.10, -.54, 1.12)), (tap, (.085, -.60, 1.075)), (crack, (.045, -.61, 1.10)), (1.35, (.05, -.60, 1.11)), (1.7, (.24, -.48, 1.08)), (9, (.24, -.48, 1.08)))); al = Vector((.22, -.1, 1)) if t > crack else Vector((.0, -.05, 1)); Ce = hold(a, "R", eg, Ce + Vector((0, 0, .030)), al, .038, .030, N=(-.35, -.8, 0), pole=(-.5, .5, -.8), plate=True) - Vector((0, 0, .030))
            if t < crack: put(eB, Ce + Vector((0, 0, .030)), al, .030)
            else: q = t - crack; z = max(TZ + .062, 1.10 - 4.9 * q * q); eB.rotation_mode = "XYZ"; eB.location = (lerp(.05, .175, min(1, q / .25)), -.63 - .10 * min(1, q / .25), z); eB.rotation_euler = (0, .3 * min(1, q * 4), 0)
            q = t - crack
            if 0 < q: z = Ce.z - .02 - 3.2 * q * q; ld = z < G.z + .055; z = max(z, G.z + .055); yolk.location = (.0 if ld else .02, G.y, z); yolk.scale = (.021, .021, .017) if ld else (.016, .016, .021); wh.location = (yolk.location.x, G.y, z + .012); wh.scale = (0, 0, 0) if ld else (.020, .020, .045)
            liq.scale = (1, 1, .02 + .42 * ss(1.15, 1.4, t))
        if B_: hold(a, "R", None, T(a, (-.30, -.30, .30)), (0, -.3, 1), .02)
        if C_ or B_:
            show(yolk, 0); liq.scale = (1, 1, .5 + .1 * ss(4.4, 5.6, t))
        if C_:
            show(sp, 1); w = t * 9; bt = Vector((.018 * math.cos(w), G.y + .018 * math.sin(w), G.z + .045)); tp = Vector((.085 + .010 * math.cos(w), G.y + .035 + .010 * math.sin(w), G.z + .285)); ax = tp - bt; hold(a, "R", sp, bt + ax * .84, ax, .0085, ax.length * .84, N=(-.45, -.8, 0), pole=(-.5, .5, -.8), plate=True)
        if D_:
            k = ss(5.95, 6.35, t) * (1 - ss(7.15, 7.4, t) * .4); tl = 1.95 * k; Cb = Vector((.27, -.53, 1.08)).lerp(Vector((.205, -.575, 1.10)), k); ab = Vector((-math.sin(tl), -.12, math.cos(tl))); Cb = hold(a, "R", br, Cb, ab, .046, .10, N=(-.3, -.9, -.1), pole=(-.5, .6, -.7)); tb_ = Cb + ab.normalized() * .20
            lv = .6 + .36 * ss(6.4, 7.3, t); liq.scale = (1, 1, lv); h_ = tb_.z - (G.z + .01 + .136 * lv)
            if 6.36 < t: strm.location = tb_; strm.scale = (1, 1, max(.01, h_ * ss(6.36, 6.46, t)))
        openhand(a, "L", T(a, (.52, -.20, .30 + .02 * math.sin(t * 2.2))), (.55, -.8, .15), (-.1, 0, 1), pole=(.8, .3, -.8))
        yes = ss(3.05, 3.2, t) * (1 - ss(3.95, 4.1, t)); rat_pose(r, t, yaw=lerp(.55, 0, yes) + .55 * math.sin((t - 3.05) * 17) * yes, nod=-.18 * (1 - yes)); r["root"].rotation_euler = (0, 0, .25)
        if A_: cam.at(kf(t, (0, (.10, -3.05, 1.52)), (2.95, (.02, -2.45, 1.45))), kf(t, (0, (0, -.2, 1.26)), (2.95, (0, -.3, 1.24))), (0, -.4, 1.2), t=t, lens=44)
        elif B_: cam.at((-.30 + .03 * (t - 3), -1.42, 1.02), (-.36, -.75, .905), (-.42, -.86, .88), t=t, lens=50)
        elif C_: cam.at(kf(t, (4, (-.30, -2.35, 1.50)), (5.95, (-.12, -2.12, 1.48))), (0, -.4, 1.36), (0, -.5, 1.1), t=t, lens=44)
        else: cam.at(kf(t, (5.95, (.05, -1.75, 1.25)), (7.4, (.0, -2.35, 1.42))), kf(t, (5.95, (.06, -.5, 1.13)), (7.4, (0, -.4, 1.36))), (0, -.6, 1.0), t=t, lens=44)
    return f
# ---------- 605: a tiny bit wakes up the body ----------
def spiky(ch):
    """Returns fn(k): 0 = combed, 1 = every hair stands on end."""
    o = [q for q in ch.head.children if q.type == "CURVES"][0]; A_ = o.data.attributes["position"].data; n = len(A_); P = np.zeros(n * 3, np.float32); A_.foreach_get("vector", P); P0 = P.reshape(-1, 8, 3).copy(); r0 = P0[:, 0]; n_ = r0 / np.linalg.norm(r0, axis=1, keepdims=True); rs = np.random.RandomState(3)
    d = n_ * np.array([.9, .7, .6]) + np.array([0, 0, .9]) * (n_[:, 2:3] > .25) + rs.normal(0, .10, r0.shape); d /= np.linalg.norm(d, axis=1, keepdims=True); L = (.10 + .24 * np.clip(n_[:, 2:3], 0, 1)) * rs.uniform(.8, 1.15, (len(r0), 1)); P1 = r0[:, None] + (d * L)[:, None] * np.linspace(0, 1, 8)[None, :, None]; last = [None]
    def f(k):
        if last[0] == k: return
        last[0] = k; A_.foreach_set("vector", (P0 * (1 - k) + P1 * k).astype(np.float32).ravel()); o.data.update_tag()
    return f
def clap(ch, t, f=3.4, z=.40, y=-.42, amp=.14, ph=0):
    g = .052 + amp * (.5 + .5 * math.cos(2 * pi * f * t + ph)); [openhand(ch, sd, T(ch, (q * g, y, z)), (-q * .12, -.45, .9), (-q, -.1, 0), pole=(q * .9, .3, -.7)) for sd, q in (("L", 1), ("R", -1))]
def s605():
    m = M(); set_road(m); light_warm((0, 0, 1.2)); cam = Cam(44, 3.2); h = Char(**HICKS); a = Char(**TR1); b = Char(**TR2); own("hicks", h.root); own("trainerA", a.root); own("trainerB", b.root); hair = spiky(h); g, liq = tumbler(m, (.72, .45, .14), .17, .044, .85); own("glass", g)
    rs = random.Random(2); pm = puff_mat((.95, .70, .44), .55); pf = [(anim(mesh("puff", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], pm, False)), rs.uniform(-1, 1), rs.uniform(0, 1), rs.uniform(.6, 1.2)) for _ in range(16)]; [setattr(p[0], "visible_shadow", False) for p in pf]; GO = 6.35; F, ST = 3.2, .30
    def f(t):
        dr = ss(.5, 1.0, t) * (1 - ss(2.7, 3.2, t)); wide = ss(3.75, 3.85, t); buzz = ss(4.6, 6.2, t) if t < GO else 1; hs_ = spring(t - 5.0, 3.2, 4.5) if t > 5 else 0; hair(round(hs_, 4)); shk = .010 * buzz * math.sin(t * 60); gone = t >= GO
        h.lidbase = .30 * (1 - wide); lk = (.25 * math.sin(t * 14), .1 * math.cos(t * 11)) if t > 5.0 else (0, 0)
        if not gone:
            cr = ss(5.95, 6.3, t); h.pose(loc=(.0, -.10, 0), rz=-.05, lean=(-.06 * dr + .16 * cr + bob(t, .02) + shk, .03 * math.sin(t * 1.3) * (1 - buzz), 0), hz=-.04 - .13 * cr + shk, head=((.16 - .30 * ss(1.0, 2.2, t)) * dr + .04 * (1 - dr) - .16 * hs_, shk * 3, .04), look=lk if t > 5 else (0, -.1 + .3 * dr), lid=max(.0, .75 * dr if t < 3.4 else 0, blink(t, 2.3) * (t < 3.7)), brow=1.0 * wide + .25, brang=-.35 * (1 - wide), mouth="flat" if t < .5 or 3.2 < t < 3.75 else "o" if t < 5 else "grin", mo=1. if t < 5 else 1.25, fL=(.13, -.12, 0), fR=(-.13, .12, 0, .5 * cr)); X = Vector((0, 0, 0))
        else:
            q = t - GO; k, v = gait(h, q, f=F, st=ST, lift=.16, lean=.30); rz = -.30; D = Rz(rz) @ Vector((0, -v * q, 0)); h.pose(loc=(D.x, D.y - .10, 0), rz=rz, head=(-.30, 0, 0), look=lk, brow=1.2, mouth="grin", mo=1.3, **k)
        # drinks from the glass, then keeps it in his hand
        lo, hi = (-.24, -.30, .24), (-.06, -.41, .57); C = T(h, vl(lo, hi, dr)) if not gone else T(h, (-.34, -.22, .30)); ti = (.55 + .75 * ss(1.0, 2.2, t)) * dr; R = Rz(h.root.rotation_euler.z); ax = R @ Vector((.10 * dr, .92 * math.sin(ti), math.cos(ti))); hold(h, "R", g, C, ax, .044, .055, N=(.6, -.6, 0), pole=(-.8, .3, -.7)); liq.scale = (1, 1, max(.02, 1 - ss(1.2, 2.7, t))) ; show(liq, 0) if t > 2.7 else None
        if not gone: openhand(h, "L", T(h, (.36, -.10 - .12 * buzz, .02 + .22 * buzz + shk)), (.1, -.3 - buzz, -.8 + .8 * buzz), (-1, 0, 0) if buzz < .5 else (-.5, 0, -.8))
        hx = h.root.location; ap = t > 6.7
        stand_(a, 1.10, .22, rz=-.42, t=t, ph=.3, lean=(.10 + .05 * dr, 0, 0), head=(-.02, 0, -.16 + (.30 if ap else 0) * 0), look=(-.30, -.02) if not ap else (-.25, -.05), brow=.6 + .4 * wide, mouth="flat" if not ap else "flat", lid=blink(t, 2.9))
        stand_(b, -1.05, .22, rz=.42, t=t, ph=.8, lean=(.10 + .05 * dr, 0, 0), head=(.02, 0, .16), look=(.28, -.06) if not ap else (.1, -.08), brow=.6, mouth="smile" if t < 5 else "grin", lid=max(.05, blink(t, 2.4)))
        if ap: clap(a, t, 3.2, .42, -.40, .12); clap(b, t, 3.5, .36, -.36, .13, 1)
        else:
            cx = ss(4.9, 5.2, t)
            for c_, z in ((a, .30), (b, .26)):
                q = 1.0; w = .10 if c_ is b else .13; [openhand(c_, sd, T(c_, (s_ * (w + .03 * math.sin(t * 6) + .15 * cx), -.40, z + .10 * cx)), (-s_ * .5 * (1 - cx), -.5, .8), (-s_, -.1, 0), pole=(s_ * .9, .3, -.7)) for sd, s_ in (("L", 1), ("R", -1))]
        for i, (o, x, y, r) in enumerate(pf):
            q = t - GO - .03 * i; on = 0 < q < 1.6; cp = cam.o.location; o.location = (x * .5 - .30 * .5 * i / 6 * q, -.1 - i * .16 + .1 * q, .14 + .25 * q); o.scale = ((.25 + .55 * q ** .5) * r * 1.3, (.25 + .55 * q ** .5) * r, 1) if on else (0, 0, 0); o.rotation_euler = (Vector((.2, -3.4, 1.4)) - o.location).to_track_quat("Z", "Y").to_euler()
        cam.at(kf(t, (0, (.18, -3.5, 1.42)), (3.6, (.08, -2.35, 1.55)), (5.9, (.04, -2.05, 1.60)), (6.3, (.40, -3.4, 1.25)), (7.6, (.50, -3.55, 1.25))), kf(t, (0, (0, 0, 1.36)), (3.6, (0, 0, 1.58)), (5.9, (0, 0, 1.68)), (6.3, (0, 0, 1.36)), (7.6, (.02, 0, 1.34))), (0, -.3, 1.6), t=t, shake=.05 * math.exp(-max(0, t - GO) * 4) * (t > GO))
    return f
# ---------- 606: and nobody was counting ----------
def s606():
    m = M(); set_road(m); light_warm((0, 0, 1.2)); cam = Cam(46, 3.2); H = {**HICKS, "tone": (.44, .56, .27), "blush": (.30, .44, .16), "bags": 1.0}; h = Char(**H); a = Char(**TR1); b = Char(**TR2); own("hicks", h.root); own("trainerA", a.root); own("trainerB", b.root); spiky(h)(.38); sweat(h, [(-.12, .23, .016), (.17, .21, .013), (.02, .26, .012), (-.25, .10, .013), (.26, .06, .014)])
    g, liq = tumbler(m, (.72, .45, .14), .17, .044, .85); own("glass", g); vial = vial_(m); own("vial", vial); dm = mat("dropm", (.16, .05, .015), .05, coat=1); dr = [anim(ball(dm, 1, n=12)) for _ in range(6)]; gl = light("AREA", (.1, -1.1, 1.0), 0, (.35, 1, .15), .5, target=(0, 0, 1.6)); bn = own("banana", anim(empty())); join([lathe([(.001, -.09), (.034, -.088), (.040, -.05), (.040, .06), (.030, .085), (.001, .09)], mat("bun", (.50, .27, .09), .6, vary=.4), 20), box(m["cream"], .070, .070, .020, loc=(0, 0, .01), bev=.004)]).parent = bn
    def f(t):
        sw = 2 * pi * .42 * t; k = ss(0, 1.2, t); gl.data.energy = 1 + 4.5 * ss(0, 3.5, t)
        h.pose(loc=(.0, -.05, 0), rz=.04 + .06 * math.sin(sw), lean=(.05 + .05 * math.cos(sw * .7), .09 * math.sin(sw), 0), hz=-.07 + .012 * math.sin(sw * 2), head=(-.05 + .08 * math.cos(sw * .7), .16 * math.sin(sw + .6), .10 * math.sin(sw * .8)), look=(.3 * math.sin(sw * 1.6), .2 * math.cos(sw * 1.6)), lid=max(.42, blink(t, 1.9)), brow=.5, brang=-.45, mouth="wavy", fL=(.15, -.10, 0), fR=(-.15, .06, 0)); h.eyes["L"].rotation_euler = (-.2 * math.sin(sw * 1.6), 0, -.3 * math.sin(sw * 1.6))
        Cg = T(h, (-.33, -.36, .20)); ax = Rz(.04) @ Vector((-.05, -.05, 1)); Cg = hold(h, "R", g, Cg, ax, .044, .055, N=(.6, -.6, 0), pole=(-.8, .3, -.8)); openhand(h, "L", T(h, (.38, -.06, .04 + .03 * math.sin(sw))), (.3, -.2, -1), (-1, 0, 0))
        lk = 1 - ss(.9, 1.1, t); shr = ss(1.2, 1.45, t) * (1 - ss(1.95, 2.2, t)); po = ss(2.35, 2.65, t) * (1 - ss(4.45, 4.75, t)); topg = Cg + ax * .125
        stand_(b, -1.02, .06, rz=.38, t=t, ph=.8, lean=(.12, .03, 0), hz=-.035 + .03 * shr, head=(.06, .16 * shr, .05), look=(.16, -.22) if lk > .5 or t > 2.2 else (.0, .02), brow=.5 + .6 * shr, mouth="smile" if t < 1.1 or t > 3 else "flat", lid=max(.08, blink(t, 2.4)))
        Cv = T(b, (.20, -.40, .32)).lerp(topg + Vector((-.15, .02, .17)), po); tl = 2.2 * po + .16 * math.sin(t * 16) * po; av = Vector((math.sin(tl), -.05, math.cos(tl))); Cv = hold(b, "L", vial, Cv, av, .027, .045, N=(-.35, -.8, 0), pole=(.8, .4, -.7)); tip = Cv + av.normalized() * .155
        for i, d in enumerate(dr):
            show(d, 0)
            for j in range(18):
                q = t - 2.7 - .1 * j
                if j % 6 == i and 0 <= q < .35:
                    z = tip.z - .008 - 4.9 * q * q
                    if z > topg.z - .05: d.location = (lerp(tip.x, topg.x, min(1, q * 5)), lerp(tip.y, topg.y, min(1, q * 5)), z); d.scale = (.0085, .0085, .012)
        liq.scale = (1, 1, .30 + .55 * ss(2.8, 4.6, t))
        openhand(b, "R", T(b, vl((-.34, -.10, .02), (-.46, -.20, .30), shr)), vl((-.1, -.2, -1), (-.8, -.5, .2), shr), vl((1, 0, 0), (0, 0, 1), shr) if shr < .5 else (.1, 0, 1))
        # the round one is busy with lunch and looks away
        ch = .012 * math.sin(t * 11); bite = ss(.3, .7, t) * (1 - ss(1.1, 1.5, t)) + ss(3.0, 3.4, t) * (1 - ss(3.9, 4.3, t)); stand_(a, .96, .16, rz=.02, t=t, ph=.3, head=(.02 + ch, 0, .24), look=(.25, .10), brow=.3, mouth="flat", lid=max(.15, blink(t, 2.6))); Cb = T(a, vl((.20, -.44, .28), (.10, -.45, .44), bite)); hold(a, "L", bn, Cb, Rz(.1) @ Vector((-1, -.2, .25)), .040, .03, N=(0, -.3, 1), pole=(.8, .3, -.8)); openhand(a, "R", T(a, (-.52, -.14, .06)), (-.15, -.2, -1), (1, 0, 0))
        cam.at(kf(t, (0, (.10, -3.0, 1.36)), (5, (-.22, -2.25, 1.50))), kf(t, (0, (.0, 0, 1.42)), (5, (-.22, 0, 1.46))), (0, -.3, 1.6), t=t, roll=.035 * math.sin(sw * .7))
    return f
SHOTS = {601: (205.22, 209.6, s601, {}), 602: (209.6, 217.6, s602, dict(expo=.3, haze=HAZE['finish'])), 603: (217.6, 221.8, s603, ROAD), 604: (221.8, 229.2, s604, ROAD),
         605: (229.2, 236.8, s605, ROAD), 606: (236.8, 241.8, s606, ROAD)}
