"""Section 6: the reveal (shots 601-610). Helpers here are reused by sec7."""
from shared import *
FIN = dict(expo=.3, haze=HAZE["finish"]); ROAD = dict(expo=.25, haze=HAZE["car"]); FAR = Vector((0, 900, 0))
# ---------- helpers ----------
def Rz(a): return Matrix.Rotation(a, 3, "Z")
def T(ch, p): return wmat(ch.tor) @ Vector(p)                      # torso space -> world
import kit; kit.print = lambda *a, **k: None                       # kit prints every hand pose; hold() below reports only real problems
WARN = set(); GR = {}
def ground_z(x, y):
    """Highest ground under a shoe-sized spot (the dirt is not flat)."""
    if CHARS:
        o = [q for q in bpy.data.objects if q.name.startswith(("ground", "pave"))]; key = tuple(q.name for q in o) + (len(bpy.data.objects) // 10 ** 6, id(CHARS[0]) if CHARS else 0)
        if GR.get("key") != key: GR["key"] = key; GR["t"] = [BVHTree.FromPolygons([q.matrix_basis @ v.co for v in q.data.vertices], [tuple(p.vertices) for p in q.data.polygons]) for q in o]
    z = [h[0].z for t_ in GR["t"] for dx, dy in ((0, 0), (.08, .08), (-.08, .08), (.08, -.08), (-.08, -.08), (0, -.18), (0, .1), (.15, 0), (-.15, 0)) for h in (t_.ray_cast(Vector((x + dx, y + dy, 5)), Vector((0, 0, -1))),) if h[0]]; return max(z) if z else 0.
def act(ch, loc=(0, 0, 0), rz=0., fL=(.12, 0, 0), fR=(-.12, 0, 0), flat=False, **k):
    """pose() with both shoes set on the real ground."""
    s_ = ch.root.scale.x; q = []
    for F in (fL, fR): w = Vector(loc) + Rz(rz) @ (Vector((F[0], F[1], 0)) * s_); q.append((F[0], F[1], F[2] + (0 if flat else max(0, ground_z(w.x, w.y) - loc[2]) / s_), *F[3:]))
    ch.pose(loc=loc, rz=rz, fL=q[0], fR=q[1], **k)
def _bt(ch): return next(c.cell_contents for c in ch.front.__closure__ if isinstance(c.cell_contents, BVHTree))
def soft(cost, A, tau):
    """Smooth argmin: the answer moves smoothly with time, so nothing jitters."""
    c = np.array(cost); w = np.exp(-(c - c.min()) / tau); return float((w * np.array(A)).sum() / w.sum())
def _bend(ch, side): return math.degrees(math.acos(clamp((ch.arms[side][2].rotation_euler.to_quaternion() @ Vector((0, 0, 1))).z, -1, 1)))
def _elbow(ch, side, go, pole):
    """Swing the elbow round the shoulder-wrist line until the forearm is clear of the body."""
    S = ch.arms[side][3]; bt = _bt(ch); A = list(range(-80, 81, 16)); cost = []; TW = wmat(ch.tor).to_3x3(); T_ = go(pole); n = (TW @ (T_ - S)).normalized(); r = .052 if ch.key.startswith("run") else .078 + .018 * (ch.fat > 1.2)
    for d in A:
        p = Quaternion(n, math.radians(d)) @ pole; H = go(p); E = Vector(ch.arms[side][1].location); pen = 0
        for k in (.0, .2, .4, .6, .8, 1.):
            q = E.lerp(H, k); h = bt.find_nearest(q); s_ = (q - h[0]).dot(h[1]); dd = h[3] if s_ > 0 else -h[3]; pen = max(pen, r - dd)
        cost.append(pen * 1400 + .12 * abs(d) + .10 * _bend(ch, side))
    go(Quaternion(n, math.radians(soft(cost, A, 4))) @ pole)
def hold(ch, side, obj, C, ax, r, off=.05, N=None, pole=None, plate=False):
    """Object (local Z along ax, local height off) in a real grip at world point C. The point is pulled within
    arm's reach, the palm is turned round the bar to the least bent wrist, the elbow kept off the body. Returns C."""
    sd = 1 if side == "L" else -1; R = Rz(ch.root.rotation_euler.z); ax = Vector(ax).normalized(); C = Vector(C); N = R @ Vector(N or (-sd * .75, -.5, 0)); pole = R @ Vector(pole or (sd * .8, .5, -.7)); S = ch.arms[side][3]; TW = wmat(ch.tor)
    def go(n, p=pole):
        c = C.copy()
        for _ in range(5):
            q = grasp(ch, side, c, ax, n, r, pole=p, plate=plate) - S
            if q.length <= .4505: break
            c -= TW.to_3x3() @ (q * (1 - .449 / q.length))
        return c
    A = list(range(-75, 76, 15)); cost = []
    for d in A: c = go(Quaternion(ax, math.radians(d)) @ N); cost.append(_bend(ch, side) + .3 * abs(d) + 200 * (c - C).length)
    n = Quaternion(ax, math.radians(soft(cost, A, 3))) @ N; c = go(n); _elbow(ch, side, lambda p: grasp(ch, side, c, ax, n, r, pole=p, plate=plate), pole); w = _bend(ch, side)
    if obj: put(obj, c, ax, off)
    if w > 80 or (c - C).length > .04:
        k = "%s fat%.2f moved %.0f mm, wrist %.0f" % (side, ch.fat, round((c - C).length * 50) * 20, round(w / 10) * 10)
        if k not in WARN: WARN.add(k); print("HOLD", k, flush=True)
    return c
def openhand(ch, side, W, fingers, down, pole=None):
    sd = 1 if side == "L" else -1; R = Rz(ch.root.rotation_euler.z); S = ch.arms[side][3]; TW = wmat(ch.tor); q = TW.inverted() @ Vector(W) - S
    if q.length > .45: W = TW @ (S + q * (.45 / q.length))
    _elbow(ch, side, lambda p: palm(ch, side, W, R @ Vector(fingers), R @ Vector(down), p), R @ Vector(pole or (sd * .8, .4, -.7)))
def show(o, on): o.scale = (1.,) * 3 if on else (0, 0, 0)
def tumbler(m, col=(.42, .62, .74), h=.13, r=.036, fill=.75):
    """Glass with liquid. Returns (empty, liquid object to scale in z)."""
    e = anim(empty()); lathe([(r * .82, 0), (r * .9, .003), (r, h), (r * 1.03, h + .001), (r * .92, h), (r * .80, .010), (.001, .009)], mat("clearglass", (.85, .92, .97), .04, spec=.9, alpha=.20, coat=.5), 28, cap=False).parent = e; rg_ = mat("glassrim", (.86, .92, .95), .05, spec=1, coat=1); tube(rg_, [(r * math.cos(a_), r * math.sin(a_), h) for a_ in np.linspace(0, 2 * pi, 29)[:-1]], .0022, e, closed=True, n=6); lathe([(.001, .001), (r * .86, .001), (r * .90, .004), (r * .84, .011), (.001, .010)], rg_, 28, parent=e)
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
    a = .5 + ph; w = .018 * math.sin(2 * pi * .23 * t + ph * 5); q = dict(loc=(x, y, z), rz=rz, hz=-.035 + bob(t, .006, .45, ph), lean=(.03 + bob(t, .012, .3, ph), w * 1.3, 0), lid=blink(t, 2.6 + ph, ph), fL=(.13, -.03, 0), fR=(-.13, .03, 0)); q.update(k); act(ch, **q)
def world_shift(skip):
    """Everything without a parent that is not in skip, with its y, to scroll the landscape past a car."""
    return [(anim(o), o.location.y) for o in bpy.data.objects if o.parent is None and o.type == "MESH" and o not in skip and abs(o.location.y) < 500]
def flymotes(n, area, seed=3, col=(1, .86, .6), r=.004):
    rs = random.Random(seed); q = mat("mote", col, .6, emit=1.2); L = [ball(q, r * rs.uniform(.5, 1.3), None, tuple(rs.uniform(*a) for a in area), n=5) for _ in range(n)]; return join(L)
def confetti(m, n, area, seed=1, gap=None):
    """gap=(y0, y1): no pieces between these depths, where people stand (a piece must not cut into a coat)."""
    yy = lambda y: y if not gap or not gap[0] < y < gap[1] else (gap[0] - .5 * (y - gap[0]) / (gap[1] - gap[0]) if y < (gap[0] + gap[1]) / 2 else gap[1] + (gap[1] - y))
    rs = random.Random(seed); C = [m["red"], m["cream"], m["blue"], m["gold"]]; r = []
    for i in range(n): o = anim(mesh("puffc", [(-.022, -.014, 0), (.022, -.014, .004), (.022, .014, 0), (-.022, .014, .004)], [(0, 1, 2, 3)], C[i % 4], False)); r.append((o, tuple(rs.uniform(*a) for a in area), rs.uniform(0, 6.3), rs.uniform(.5, 1.1)))
    def f(t):
        for o, (x, y, z), p, v in r: y = yy(y); h = area[2][1] - .02; zz = (z - v * t) % h + .02; o.location = (x + .12 * math.sin(t * 1.7 + p), y + .08 * math.cos(t * 1.3 + p), zz); o.rotation_euler = (t * 3 * v + p, t * 2.2 + p * 2, p)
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
        act(h, loc=(-.46, -.02, .0), rz=.80, lean=(.16 + .02 * beg, 0, 0), hz=-.15 + .012 * beg, head=(-.16 + .03 * beg - .10 * pull, .08 * math.sin(t * 2), .10), look=(.12, lerp(.0, .22, pull * (1 - pour)) - .35 * pour), lid=max(.25, blink(t, 2.2)), brow=.9, brang=-.5, mouth="open" if t < 3.3 else "frown", mo=.75 + .2 * beg, fL=(.12, -.10, 0), fR=(-.12, .14, 0, .3))
        for sd in "LR": q = 1 if sd == "L" else -1; openhand(h, sd, T(h, (q * .16, -.34, .24 + .02 * beg)), (-q * .12, -1, .35), (-q * .35, 0, 1), pole=(q * .8, .3, -.8))
        stand_(b, -1.38, .55, rz=.36, t=t, ph=.8, head=(-.02, .03, .10 + .22 * math.sin(t * 9) * ss(3.0, 3.2, t) * (1 - ss(3.9, 4.2, t))), look=(.30, 0) if t > 1.4 else (.05, -.35), brow=.4, mouth="flat" if t < 3.1 else "smile", lid=max(.12, blink(t, 3.3, 1)))
        W2 = T(b, (.12, -.33, .24)); openhand(b, "L", W2, (-.25, -1, .05), (-.1, .0, 1), pole=(.8, .3, -.8)); cl.location = W2 + Rz(b.root.rotation_euler.z) @ Vector((-.022, -.085, .048)); cl.rotation_euler = (.10, 0, .3)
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
    eg, eA, eB, es = eggs(m); own("egg", eg, eB); sp = anim(empty()); join([rod(m["steel"], (0, 0, 0), (0, 0, .27), .0065), ball(m["steel"], 1, None, (0, 0, -.010), None, (.014, .005, .021), n=16), ball(m["steel"], 1, None, (0, 0, .272), None, (.010, .005, .016), n=10)]).parent = sp; own("spoon", sp)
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
        if B_: Cv = Vector((-.27, -.62, 1.03 + .008 * math.sin(t * 5)))
        if C_: k = ss(4.1, 4.4, t) * (1 - ss(5.7, 5.95, t) * .0); tilt = 1.85 * k + .10 * math.sin(t * 17) * k; Cv = Cv.lerp(Vector((-.150, -.565, 1.14)), k)
        if D_: Cv = Vector((-.24, -.50, 1.17))
        av = Vector((math.sin(tilt), -.05, math.cos(tilt))); Cv = hold(b, "L", vial, Cv, av, .027, .160 if B_ else .045, N=(-.35, -.8, 0) if tilt < .1 else (-.2, -.9, -.2), pole=(.7, .5, -.6)); tipv = Cv + av.normalized() * .155
        T0 = [1.85] if A_ else [4.35 + .16 * i for i in range(9)] if C_ else []; top = G.z + .13
        for i, d in enumerate(dr):
            q = [t - x for j, x in enumerate(T0) if j % 5 == i and 0 <= t - x < .30]; z = tipv.z - .01 - 4.9 * q[0] ** 2 if q else 0; show(d, 0); 
            if q and z > top: d.location = (tipv.x + .004, tipv.y, z); d.scale = (.0085, .0085, .012)
        # his right hand presents the dish
        openhand(b, "R", T(b, (-.40, -.24 - .02 * math.sin(t * 2), .30)), (-.55, -.8, .15), (.1, 0, 1)) if not B_ else openhand(b, "R", T(b, (-.36, -.05, .05)), (-.1, -.1, -1), (1, 0, 0))
        # egg, spoon, brandy in the other man's right hand
        crack = 1.0; tap = .75; show(eg, A_); show(eB, A_); show(sp, 0); show(strm, 0); show(yolk, 0); show(wh, 0); br.rotation_mode = "XYZ"; put(br, (.30, -.86, TZ + .002), (0, 0, 1), 0)
        if A_:
            Ce = Vector(kf(t, (0, (.12, -.52, 1.13)), (.45, (.10, -.54, 1.12)), (tap, (.085, -.60, 1.075)), (crack, (.045, -.61, 1.10)), (1.35, (.05, -.60, 1.11)), (1.7, (.24, -.48, 1.08)), (9, (.24, -.48, 1.08)))); al = Vector((.22, -.1, 1)) if t > crack else Vector((.0, -.05, 1)); Ce = hold(a, "R", eg, Ce + Vector((0, 0, .030)), al, .045, .030, N=(-.35, -.8, 0), pole=(-.5, .5, -.8), plate=True) - Vector((0, 0, .030))
            if t < crack: put(eB, Ce + Vector((0, 0, .030)), al, .030)
            else: q = t - crack; z = max(TZ + .062, 1.10 - 4.9 * q * q); eB.rotation_mode = "XYZ"; eB.location = (lerp(.05, .175, min(1, q / .25)), -.63 - .10 * min(1, q / .25), z); eB.rotation_euler = (0, .3 * min(1, q * 4), 0)
            q = t - crack
            if 0 < q: z = Ce.z - .02 - 3.2 * q * q; ld = z < G.z + .040; z = max(z, G.z + .040); yolk.location = (.0 if ld else .02, G.y, z); yolk.scale = (.021, .021, .017) if ld else (.016, .016, .021); wh.location = (yolk.location.x, G.y, z + .012); wh.scale = (0, 0, 0) if ld else (.020, .020, .045)
            liq.scale = (1, 1, .02 + .26 * ss(1.15, 1.4, t))
        if B_: hold(a, "R", None, T(a, (-.30, -.30, .30)), (0, -.3, 1), .02)
        if C_ or B_:
            show(yolk, 0); liq.scale = (1, 1, .28)
        if C_:
            show(sp, 1); w = t * 9; bt = Vector((-.004 + .009 * math.cos(w), G.y + .009 * math.sin(w), G.z + .072)); tp = Vector((.050 + .010 * math.cos(w), G.y + .012 + .010 * math.sin(w), G.z + .285)); ax = tp - bt; hold(a, "R", sp, bt + ax * .84, ax, .0085, ax.length * .84, N=(-.45, -.8, 0), pole=(-.5, .5, -.8), plate=True)
        if D_:
            k = ss(5.95, 6.35, t) * (1 - ss(7.15, 7.4, t) * .4); tl = 1.95 * k; Cb = Vector((.27, -.53, 1.08)).lerp(Vector((.150, -.585, 1.10)), k); ab = Vector((-math.sin(tl), -.12, math.cos(tl))); Cb = hold(a, "R", br, Cb, ab, .0505, .152, N=(-.3, -.9, -.1), pole=(-.5, .6, -.7)); tb_ = Cb + ab.normalized() * .148
            lv = .28 + .62 * ss(6.4, 7.3, t); liq.scale = (1, 1, lv); h_ = tb_.z - (G.z + .01 + .136 * lv)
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
def clap(ch, t, f=3.4, z=.40, y=-.42, amp=.14, ph=0, gap=.052):
    g = gap + amp * (.5 + .5 * math.cos(2 * pi * f * t + ph)); [openhand(ch, sd, T(ch, (q * g, y, z)), (-q * .12, -.45, .9), (-q, -.1, 0), pole=(q * .9, .3, -.7)) for sd, q in (("L", 1), ("R", -1))]
def s605():
    m = M(); set_road(m); light_warm((0, 0, 1.2)); cam = Cam(44, 3.2); h = Char(**HICKS); a = Char(**TR1); b = Char(**TR2); own("hicks", h.root); own("trainerA", a.root); own("trainerB", b.root); hair = spiky(h); g, liq = tumbler(m, (.72, .45, .14), .17, .044, .85); own("glass", g)
    rs = random.Random(2); pm = puff_mat((.95, .70, .44), .55); pf = [(anim(mesh("puff", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], pm, False)), rs.uniform(-1, 1), rs.uniform(0, 1), rs.uniform(.6, 1.2)) for _ in range(16)]; [setattr(p[0], "visible_shadow", False) for p in pf]; GO = 6.35; F, ST = 3.2, .30
    def f(t):
        dr = ss(.5, 1.0, t) * (1 - ss(2.7, 3.2, t)); wide = ss(3.75, 3.85, t); buzz = ss(4.6, 6.2, t) if t < GO else 1; hs_ = spring(t - 5.0, 3.2, 4.5) if t > 5 else 0; hair(round(hs_, 4)); shk = .010 * buzz * math.sin(t * 60); gone = t >= GO
        h.lidbase = .30 * (1 - wide); lk = (.25 * math.sin(t * 14), .1 * math.cos(t * 11)) if t > 5.0 else (0, 0)
        if not gone:
            cr = ss(5.95, 6.3, t); act(h, loc=(.0, -.10, 0), rz=-.05, lean=(-.06 * dr + .16 * cr + bob(t, .02) + shk, .03 * math.sin(t * 1.3) * (1 - buzz), 0), hz=-.04 - .13 * cr + shk, head=((.17 - .20 * ss(1.0, 2.2, t)) * dr + .04 * (1 - dr) - .16 * hs_, shk * 3, .04), look=lk if t > 5 else (0, -.1 + .3 * dr), lid=max(.0, .75 * dr if t < 3.4 else 0, blink(t, 2.3) * (t < 3.7)), brow=1.0 * wide + .25, brang=-.35 * (1 - wide), mouth="flat" if t < .5 or 3.2 < t < 3.75 else "o" if t < 5 else "grin", mo=1. if t < 5 else 1.25, fL=(.13, -.12, 0), fR=(-.13, .12, 0, .5 * cr)); X = Vector((0, 0, 0))
        else:
            q = t - GO; k, v = gait(h, q, f=F, st=ST, lift=.16, lean=.30); rz = -.30; D = Rz(rz) @ Vector((0, -v * q, 0)); act(h, loc=(D.x, D.y - .10, 0), rz=rz, head=(-.30, 0, 0), look=lk, brow=1.2, mouth="grin", mo=1.3, **k)
        # drinks from the glass, then keeps it in his hand
        lo, hi = (-.24, -.30, .24), (-.03, -.43, .625); C = T(h, vl(lo, hi, dr)) if not gone else T(h, (-.34, -.22, .30)); ti = (.45 + .50 * ss(1.0, 2.2, t)) * dr; R = Rz(h.root.rotation_euler.z); ax = R @ Vector((.10 * dr, .92 * math.sin(ti), math.cos(ti))); hold(h, "R", g, C, ax, .044, .055, N=(.6, -.6, 0), pole=(-.8, .3, -.7)); liq.scale = (1, 1, max(.02, 1 - ss(1.2, 2.7, t))) ; show(liq, 0) if t > 2.7 else None
        if not gone: openhand(h, "L", T(h, (.36, -.10 - .12 * buzz, .02 + .22 * buzz + shk)), (.1, -.3 - buzz, -.8 + .8 * buzz), (-1, 0, 0) if buzz < .5 else (-.5, 0, -.8))
        hx = h.root.location; ap = t > 6.7
        stand_(a, 1.10, .22, rz=-.42, t=t, ph=.3, lean=(.10 + .05 * dr, 0, 0), head=(-.02, 0, -.16 + (.30 if ap else 0) * 0), look=(-.30, -.02) if not ap else (-.25, -.05), brow=.6 + .4 * wide, mouth="flat" if not ap else "flat", lid=blink(t, 2.9))
        stand_(b, -1.05, .22, rz=.42, t=t, ph=.8, lean=(.10 + .05 * dr, 0, 0), head=(.02, 0, .16), look=(.28, -.06) if not ap else (.1, -.08), brow=.6, mouth="smile" if t < 5 else "grin", lid=max(.05, blink(t, 2.4)))
        if ap: clap(a, t, 3.2, .45, -.47, .10, gap=.075); clap(b, t, 3.5, .36, -.36, .13, 1)
        else:
            cx = ss(4.9, 5.2, t)
            for c_, z in ((a, .36), (b, .30)):
                q = 1.0; w = .13 if c_ is b else .17; [openhand(c_, sd, T(c_, (s_ * (w + .03 * math.sin(t * 6) + .15 * cx), -.40, z + .10 * cx)), (-s_ * .5 * (1 - cx), -.5, .8), (-s_, -.1, 0), pole=(s_ * .9, .3, -.7)) for sd, s_ in (("L", 1), ("R", -1))]
        for i, (o, x, y, r) in enumerate(pf):
            q = t - GO - .03 * i; on = 0 < q < 1.6; cp = cam.o.location; o.location = (x * .5 - .30 * .5 * i / 6 * q, -.1 - i * .16 + .1 * q, .14 + .25 * q); o.scale = ((.25 + .55 * q ** .5) * r * 1.3, (.25 + .55 * q ** .5) * r, 1) if on else (0, 0, 0); o.rotation_euler = (Vector((.2, -3.4, 1.4)) - o.location).to_track_quat("Z", "Y").to_euler()
        cam.at(kf(t, (0, (.18, -3.5, 1.42)), (3.6, (.08, -2.35, 1.55)), (5.9, (.04, -2.05, 1.60)), (6.3, (.40, -3.4, 1.25)), (7.6, (.50, -3.55, 1.25))), kf(t, (0, (0, 0, 1.36)), (3.6, (0, 0, 1.58)), (5.9, (0, 0, 1.68)), (6.3, (0, 0, 1.36)), (7.6, (.02, 0, 1.34))), (0, -.3, 1.6), t=t, shake=.05 * math.exp(-max(0, t - GO) * 4) * (t > GO))
    return f
# ---------- 606: and nobody was counting ----------
def s606():
    m = M(); set_road(m); light_warm((0, 0, 1.2)); cam = Cam(46, 3.2); H = {**HICKS, "tone": (.44, .56, .27), "blush": (.30, .44, .16), "bags": 1.0}; h = Char(**H); a = Char(**TR1); b = Char(**TR2); own("hicks", h.root); own("trainerA", a.root); own("trainerB", b.root); spiky(h)(.38); sweat(h, [(-.12, .23, .016), (.17, .21, .013), (.02, .26, .012), (-.25, .10, .013), (.26, .06, .014)])
    g, liq = tumbler(m, (.72, .45, .14), .17, .044, .85); own("glass", g); vial = vial_(m); own("vial", vial); dm = mat("dropm", (.16, .05, .015), .05, coat=1); dr = [anim(ball(dm, 1, n=12)) for _ in range(6)]; gl = light("AREA", (.1, -1.1, 1.0), 0, (.35, 1, .15), .5, target=(0, 0, 1.6)); bn = own("banana", anim(empty())); join([lathe([(.001, -.09), (.034, -.088), (.040, -.05), (.040, .06), (.030, .085), (.001, .09)], mat("bun", (.50, .27, .09), .6, vary=.4), 20), box(m["cream"], .052, .052, .020, loc=(0, 0, .01), bev=.004)]).parent = bn
    def f(t):
        sw = 2 * pi * .42 * t; k = ss(0, 1.2, t); gl.data.energy = 1 + 4.5 * ss(0, 3.5, t)
        act(h, loc=(.0, -.05, 0), rz=.04 + .06 * math.sin(sw), lean=(.05 + .05 * math.cos(sw * .7), .09 * math.sin(sw), 0), hz=-.07 + .012 * math.sin(sw * 2), head=(-.05 + .08 * math.cos(sw * .7), .16 * math.sin(sw + .6), .10 * math.sin(sw * .8)), look=(.3 * math.sin(sw * 1.6), .2 * math.cos(sw * 1.6)), lid=max(.42, blink(t, 1.9)), brow=.5, brang=-.45, mouth="wavy", fL=(.15, -.10, 0), fR=(-.15, .06, 0)); h.eyes["L"].rotation_euler = (-.2 * math.sin(sw * 1.6), 0, -.3 * math.sin(sw * 1.6))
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
        ch = .012 * math.sin(t * 11); bite = ss(.3, .7, t) * (1 - ss(1.1, 1.5, t)) + ss(3.0, 3.4, t) * (1 - ss(3.9, 4.3, t)); stand_(a, 1.03, .18, rz=.0, t=t, ph=.3, head=(.02 + ch, 0, .24), look=(.25, .10), brow=.3, mouth="flat", lid=max(.15, blink(t, 2.6))); Cb = T(a, vl((.24, -.47, .33), (.19, -.47, .45), bite)); hold(a, "L", bn, Cb, Rz(.1) @ Vector((-1, -.2, .25)), .040, .03, N=(0, -.3, 1), pole=(.8, .3, -.8)); openhand(a, "R", T(a, (-.52, -.14, .06)), (-.15, -.2, -1), (1, 0, 0))
        cam.at(kf(t, (0, (.10, -3.0, 1.36)), (5, (-.08, -2.45, 1.50))), kf(t, (0, (.0, 0, 1.42)), (5, (-.08, 0, 1.46))), (0, -.3, 1.6), t=t, roll=.035 * math.sin(sw * .7))
    return f
# ---------- the three of them on the finish line (609, 610, sec7) ----------
def trio(m, vial=True):
    h = Char(**HICKS); a = Char(**TR1); b = Char(**TR2); own("hicks", h.root); own("trainerA", a.root); own("trainerB", b.root); sweat(h, [(-.12, .23, .016), (.17, .21, .013), (.02, .26, .012), (-.25, .10, .013), (.26, .06, .014)])
    btl = bottle(m); own("bottle", btl); v = bottle(m, "", .15, .024); own("vial", v); v.parent = b.tor; v.location = b.front(-.135, .315, .034) + Vector((0, 0, -.045)); v.rotation_euler = (0, .10, 0); patch(b.cloth, lambda u, w: b.front(-.135 + (u - .5) * .085, .27 + .07 * w, .004 + .066 * math.sin(clamp(u, .001, .999) * pi) ** .5), 16, 6, b.tor, .004)
    def f(t, x=0, y=0, walk=0., lift=0., rz=0., mood=0., wave=True):
        """walk: ground speed (0 = standing). lift: Hicks's height above the ground."""
        F = 1.25; R = Rz(rz); O = Vector((x, y, 0)); at = lambda p: O + R @ Vector(p); sw = 2 * pi * .5 * t
        def legs(c, ph):
            if walk: k, _ = gait(c, t, f=F, st=walk / (4 * F * c.root.scale.x), lift=.07, run=False, arms=False, ph=ph, lean=.10); return k
            return dict(hz=-.045 + bob(t, .006), lean=(.10, 0, 0), fL=(.13, -.08, 0), fR=(-.13, .06, 0))
        kr, _ = gait(h, t, f=2.7, st=.20, lift=.16, arms=False); air = ss(.02, .10, lift); fl = lambda A_, B_: tuple(lerp(p, q, air) for p, q in zip(A_, B_)); lo = at((0, 0, 0))
        act(h, loc=(lo.x, lo.y, lift + .004 * math.sin(sw * 3)), rz=rz, flat=lift > .05, lean=(.10 + .02 * math.sin(sw), .07 * math.sin(sw * .8), 0), hz=lerp(-.10, -.05, air), head=(-.14 + .06 * math.sin(sw), .22 * math.sin(sw * .8 + .5), .08), look=(.25 * math.sin(sw * 1.4), .22 + .12 * math.cos(sw * 1.4)), lid=max(.40, blink(t, 1.9)), brow=.6, brang=-.42, mouth="open", mo=.6 + .15 * math.sin(sw * 2), fL=fl((.13, -.10, 0, 0), kr["fL"]), fR=fl((-.13, .08, 0, 0), kr["fR"]), L=(.55, -.10, .46), R=(-.55, -.10, .52), pL=(.2, .3, -1), pR=(-.2, .3, -1), hl=(0, -.75, 0), hr=(0, .75, 0)); h.eyes["L"].rotation_euler = (.2 * math.sin(sw), 0, -.28 * math.cos(sw))
        q = legs(a, 0); q["lean"] = (q["lean"][0], .07, 0); A_ = at((1.17, .06, 0)); act(a, loc=A_, rz=rz - .16, head=(-.03 + bob(t, .03, .7), -.02, -.20 + .5 * mood), look=(-.30 + .5 * mood, 0), brow=.7, brang=-.25, mouth="flat", lid=blink(t, 2.8), **q)
        q = legs(b, 0); q["lean"] = (q["lean"][0], -.07, 0); B_ = at((-1.05, .08, 0)); act(b, loc=B_, rz=rz + .14, head=(-.04 + bob(t, .03, .6), .04, -.04 - .3 * mood), look=(.12, .03), brow=.5, mouth="grin", lid=max(.08, blink(t, 2.5)), **q)
        p, d = seg(h, "L", 1, .30); grasp(a, "R", p, d, R @ Vector((-.1, -.25, 1)), .050, pole=R @ Vector((-.2, .6, -1))); p, d = seg(h, "R", 1, .30); grasp(b, "L", p, d, R @ Vector((.1, -.25, 1)), .050, pole=R @ Vector((.2, .6, -1)))
        C = T(a, (.50, -.28, .33)); hold(a, "L", btl, C, R @ Vector((.12, -.10, 1)), .0505, .12, N=(-.55, -.6, 0), pole=(.8, .5, -.6))
        w_ = .35 * math.sin(t * 9); openhand(b, "R", T(b, (-.50, -.16, .62)), (-.35 + w_, -.05, 1), (.1, -1, 0), pole=(-1, .1, -.6)) if wave else openhand(b, "R", T(b, (-.36, -.05, .04)), (-.1, -.2, -1), (1, 0, 0))
    return f, h, a, b
def tophat(ch, col=(.012, .012, .015), band=(.10, .10, .11), h=.36, kind="top"):
    """Swap a bowler for a top hat (or a policeman's helmet)."""
    E = [o for o in ch.head.children if o.type == "EMPTY" and any(c.type == "MESH" for c in o.children) and o not in [q[0] for q in ch.brow.values()] and o not in ch.mouth.values()][-1]; [bpy.data.objects.remove(c) for c in list(E.children)]; fe = mat("silk%s" % (col,), col, .32, sheen=.4, coat=.35); bd = mat("hband%s" % (band,), band, .6, sheen=.3); br = mat("brass", (.83, .55, .18), .25, 1)
    if kind == "top": g = [lathe(smoothprof([(.318, .165), (.312, .165 + h * .5), (.335, .165 + h * .97), (.325, .165 + h), (.002, .165 + h + .004)], 5), fe, 56, sy=1.05), lathe(smoothprof([(.31, .160), (.38, .162), (.43, .185), (.445, .215), (.452, .212), (.436, .176), (.385, .150), (.31, .150)], 4), fe, 56, sy=1.06, cap=False), lathe([(.324, .165), (.329, .17), (.325, .235), (.320, .24)], bd, 56, sy=1.05, cap=False)]
    else: g = [lathe(smoothprof([(.322, .15), (.325, .24), (.30, .38), (.22, .50), (.10, .565), (.002, .575)], 5), fe, 56, sy=1.06), lathe([(.31, .15), (.36, .135), (.385, .125), (.385, .135), (.36, .150), (.31, .165)], fe, 56, sy=1.12, cap=False), lathe([(.327, .165), (.332, .17), (.331, .20), (.326, .205)], bd, 56, sy=1.06, cap=False), ball(br, .030, None, (0, 0, .59), n=16), ball(br, 1, None, (0, -.335, .33), (-.25, 0, 0), (.060, .014, .072), n=20)] + [tube(br, [(.075 * math.cos(q), -.330 + .0, .33 + .085 * math.sin(q)) for q in (a_, a_ + .3)], .010, n=6) for a_ in np.linspace(0, 2 * pi, 9)[:-1]]
    join(g).parent = E
JUDGE = [dict(tone=(.74, .47, .36), hair=(.62, .60, .56), eye=(.14, .22, .34), style="short", hat="bowler", stache="walrus", beard="full", coat="suit", cols=((.020, .020, .026), (.05, .05, .055)), tie=(.55, .52, .46), seed=41, tall=1.12, drunk=.2, face=dict(w=.92, l=.16, jaw=.12, chin=.10, ridge=.10, cheek=.08), nshape="hook", nose=1.2, stub=0, bags=.4, hs=.78, leg=1.36, sh=1.06, es=.74, browt=1.6),
         dict(tone=(.76, .42, .31), hair=(.05, .035, .028), eye=(.16, .10, .05), style="short", hat="bowler", stache="handlebar", coat="suit", cols=((.030, .024, .024), (.06, .055, .05)), tie=(.40, .03, .04), seed=42, tall=.96, drunk=.5, fat=1.45, blush=(.72, .17, .12), face=dict(w=1.16, l=.0, jaw=.30, chin=.03, ridge=.06, jowl=.20), nshape="bulb", nose=1.15, stub=.25, hs=.90, leg=1.08, sh=1.24, es=.72, browt=1.2),
         dict(tone=(.60, .35, .24), hair=(.30, .15, .06), eye=(.10, .24, .16), style="slick", hat="bowler", beard="chops", coat="suit", cols=((.018, .024, .032), (.045, .05, .055)), tie=(.08, .14, .30), seed=43, tall=1.0, drunk=.15, specs=True, face=dict(w=.88, l=.12, jaw=.20, chin=.16, ridge=.06, cheek=.10), nshape="long", nose=1.1, stub=.1, hs=.80, leg=1.22, sh=1.06, es=.80, browt=.9)]
# ---------- 607: he wrote it all down ----------
def s607():
    m = M(); world((.03, .045, .09), .5); cam = Cam(42, 2.6); b = Char(**{**TR2, "sit": True}); own("lucas", b.root); wp = mat("wallp", (.055, .10, .075), .85, vary=.3, vscale=2, bump=(30, .1))
    box(wp, 9, .1, 4, loc=(0, 1.75, 2), bev=0); box(m["dark"], 9, .06, .9, loc=(0, 1.68, .45), bev=.01); box(m["wood"], 9, .10, .06, loc=(0, 1.66, .92)); box(m["dark"], 9, 6, .05, loc=(0, -.4, -.03), bev=0); [box(mat("wallstripe", (.075, .13, .10), .8), .05, .012, 3, loc=(-4 + i * .33, 1.695, 2.4), bev=0) for i in range(25)]
    rs = random.Random(3); BC = [mat("bk%d" % i, c, .55, coat=.1) for i, c in enumerate(((.28, .05, .04), (.05, .10, .20), (.10, .17, .08), (.32, .20, .08), (.09, .05, .04), (.45, .36, .22)))]; L = []
    for x0 in (1.05,):  # bookcase
        L += [box(m["dark"], .06, .34, 2.5, loc=(x0 + dx, 1.50, 1.25)) for dx in (0, 1.7)] + [box(m["dark"], 1.7, .34, .05, loc=(x0 + .85, 1.50, z)) for z in (.05, .62, 1.12, 1.62, 2.12, 2.5)]
        for z in (.645, 1.145, 1.645, 2.145):
            x = x0 + .06
            while x < x0 + 1.55: w, h_ = rs.uniform(.035, .08), rs.uniform(.24, .36); L.append(box(rs.choice(BC), w, .22, h_, loc=(x + w / 2, 1.47, z + h_ / 2), rot=(0, 0, 0) if rs.random() < .88 else (0, .12, 0), bev=.006)); x += w + .004 + (.12 if rs.random() < .08 else 0)
    join(L); nt = mat("nightw", (.02, .05, .14), .6, emit=.9); box(nt, 1.15, .02, 1.5, loc=(-1.75, 1.70, 1.85), bev=0); ball(mat("moon", (.95, .92, .78), .8, emit=3.2), 1, None, (-1.52, 1.685, 2.25), None, (.13, .012, .13), n=28); [ball(MATS["moon"], .007, None, (-2.25 + rs.random() * 1.0, 1.685, 1.3 + rs.random() * 1.2), n=6) for _ in range(16)]
    join([box(m["wood"], .07, .10, 1.6, loc=(-1.75 + dx, 1.66, 1.85)) for dx in (-.58, 0, .58)] + [box(m["wood"], 1.24, .10, .07, loc=(-1.75, 1.66, z)) for z in (1.08, 1.85, 2.62)]); [patch(m["red"], lambda u, v, sd=sd: Vector((-1.75 + sd * (.62 + .30 * u * (1 - .55 * math.sin(v * pi) * (v < .5))), 1.58 + .03 * math.sin(u * 22), .7 + 2.1 * v)), 30, 12, None, .01) for sd in (-1, 1)]
    for x, z, w, p in ((-.38, 2.12, .62, "finish.jpg"), (.42, 2.05, .34, "portraits/hicks.jpg")):
        hh = w * (.5625 if "fin" in p else 1.25); box(m["gold"], w + .08, .04, hh + .08, loc=(x, 1.67, z)); picture(ASSET + p, w, hh, None, (x, 1.645, z), (pi / 2, 0, 0), .9)
    light("AREA", (-1.75, 1.3, 2.0), 14, (.45, .62, 1), 1.2, target=(-.4, 0, 1.2)); light("AREA", (-1.7, -2.2, 2.0), 46, (1, .76, .52), 1.4, target=(0, 0, 1.4)); light("AREA", (2.4, -1.2, 2.0), 12, (.45, .60, 1), 1.4, target=(0, 0, 1.3)); light("POINT", (1.8, 1.0, 2.9), 25, (1, .6, .3), .2)
    TZ = .80; tb = own("desk", empty()); join([box(m["woodx"], 2.1, .82, .05, loc=(0, -.70, TZ - .026)), box(m["dark"], 2.0, .04, .66, loc=(0, -1.03, .42)), box(m["leather"], 1.0, .56, .004, loc=(-.02, -.66, TZ - .0005), bev=.001)] + [box(m["dark"], .06, .74, .74, loc=(x, -.70, .38)) for x in (-.98, .98)]).parent = tb
    join([box(m["dark"], .70, .60, .08, loc=(0, .06, .49)), box(m["leather"], .66, .10, .95, loc=(0, .40, .95), rot=(-.08, 0, 0), bev=.04, seg=4)] + [box(m["dark"], .05, .05, .42, loc=(x, y, .21)) for x in (-.3, .3) for y in (-.2, .32)])
    lp = own("lamp", empty(None, (.66, -.62, TZ))); join([cyl(m["brass"], .10, .03), tube(m["brass"], [(0, 0, .02), (.02, .0, .22), (0, 0, .38), (-.10, 0, .46)], .013), lathe([(.03, .10), (.06, .085), (.16, 0), (.155, -.005)], mat("lampgreen", (.02, .16, .08), .2, coat=1), 32, loc=(-.12, 0, .38), cap=False), ball(m["bulb"], .035, None, (-.12, 0, .41), n=14)]).parent = lp; light("SPOT", (.54, -.62, TZ + .40), 26, (1, .70, .36), .05, target=(.10, -.55, TZ), spread=2.3); light("POINT", (.50, -.66, TZ + .33), 5, (1, .68, .36), .06)
    BY = -.53; bk = own("book", empty(None, (0, BY, TZ + .003))); pg = mat("page", (.80, .73, .58), .9, vary=.12, vscale=3); join([box(mat("bookc", (.20, .03, .03), .5, coat=.2), .62, .40, .010, loc=(0, 0, .005), bev=.004)] + [box(pg, .292, .372, .016, loc=(sd * .148, 0, .018), bev=.004) for sd in (-1, 1)]).parent = bk; PZ = .0265
    ink = m["ink"]; tx = lambda s_, z, x, y: text(s_, ink, z, bk, (x, y, PZ), (0, 0, pi), "serif.ttf", .0002); tx("THE RECIPE", .036, .148, -.130); [tx(w, .034, .148, -.055 + i * .060) for i, w in enumerate(("egg whites", "strychnine", "brandy"))]; [box(ink, .20, .0012, .0004, bk, (.148, -.030 + i * .060, PZ), bev=0) for i in range(3)]; tx("St. Louis, 1904", .024, -.148, -.140)
    LN = [box(ink, .22, .0022, .0004, bk, (-.148, -.095 + i * .026, PZ), bev=0) for i in range(4)]; [anim(o) for o in LN]
    def star(): v = [Vector(((.024 if i % 2 == 0 else .0105) * math.sin(i * pi / 5), (.024 if i % 2 == 0 else .0105) * math.cos(i * pi / 5), 0)) for i in range(10)]; o = mesh("star", v + [Vector((0, 0, .005))], [(i, 10, (i + 1) % 10) for i in range(10)], mat("goldink", (.95, .60, .08), .25, .7, emit=.25), False, bk); return anim(o)
    ST_ = [star() for _ in range(5)]; SX = [-.054 - i * .047 for i in range(5)]; [setattr(o, "location", (x, .075, PZ)) for o, x in zip(ST_, SX)]; [setattr(o, "rotation_euler", (0, 0, pi)) for o in ST_]
    qu = own("quill", anim(empty())); join([rod(m["cream"], (0, 0, .006), (0, 0, .29), .0040), lathe([(.0004, 0), (.0035, .012)], m["ink"], 10, cap=False), patch(mat("feather", (.78, .76, .70), .8, sheen=.6), lambda u, v: Vector(((u - .5) * (.080 + .012 * math.sin(v * 60)) * math.sin(clamp(v * .80 + .18) * pi) ** .6 + .09 * v * v, .006 * math.sin(u * 30), .235 + .21 * v)), 14, 16, None, .002)]).parent = qu
    iw = own("inkwell", empty(None, (-.44, -.62, TZ + .001))); join([lathe(smoothprof([(.045, 0), (.05, .02), (.04, .05), (.022, .06), (.026, .07)], 4), mat("inkgl", (.02, .03, .08), .08, coat=1), 24)]).parent = iw; v2 = vial_(m); own("vial", v2); put(v2, (.36, -.88, TZ + .001), (0, 0, 1), 0); r = rat(m, 1.0); own("rat", r["root"]); r["root"].location = (-.70, -.72, TZ + .002)
    def f(t):
        ins = t >= 6.55; pr_ = ss(2.95, 3.25, t) * (1 - ss(4.0, 4.4, t)); bl = ss(4.9, 5.3, t) * (1 - ss(6.2, 6.5, t)); wr = 1 - max(pr_, bl); li = (t * .55) % 1; tw = math.sin(t * 9)
        act(b, loc=(.10 * ins, .10, -.23 + .03 * ins), flat=True, lean=(.20 - .24 * pr_ + .06 * bl - .04 * ins, 0, 0), head=(.16 - .22 * pr_ + .05 * bl + bob(t, .015, .5), .03 * math.sin(t), -.05 + .10 * math.sin(t * .9) * pr_), look=(-.10 * wr, -.36 * (1 - pr_) + .02), lid=max(.12 + .30 * pr_ * (t > 3.5), blink(t, 2.9)), brow=.3 + .6 * pr_, mouth="smile" if pr_ > .3 else "o" if bl > .3 else "smile", mo=.8, fL=(.13, -.40, .202), fR=(-.13, -.40, .202))
        # pen: writes, lifts, writes
        L0 = Vector((-.05 - .20 * li, BY - .095 + .026 * min(3, int(t * .55)), TZ + .003 + PZ + .001 + .004 * abs(tw)))
        if ins:
            q = t - 8.12; i = clamp(q / .14, 0, 4.99); L0 = Vector((SX[int(i)] + .012 * math.cos(t * 30), BY + .075 + .012 * math.sin(t * 30), TZ + .003 + PZ + .006)) if q > 0 else Vector(kf(t, (6.55, (.02, BY + .02, TZ + .06)), (7.5, (-.02, BY + .06, TZ + .06)), (8.12, (SX[0], BY + .075, TZ + .035))))
        up = Vector(T(b, (-.36, -.30, .52))); ti = L0.lerp(up, max(pr_, bl * .55)); ax = Vector((-.36, .25, 1)) if not ins else Vector((-.75, .55, .8)); ti2 = hold(b, "R", None, ti + ax.normalized() * .127, ax, .0074, N=(.5, -.6, -.2), pole=(-.9, .3, -.1), plate=True); put(qu, ti2, ax, .127)
        for i, o in enumerate(LN): k = clamp(t * .55 - i, .001, 1) if not ins else 1; o.scale = (k, 1, 1); o.location.x = -.038 - .11 * k
        for i, o in enumerate(ST_): o.scale = (max(0, spring(t - 8.14 - .14 * i, 3, 9)),) * 3 if t > 8.14 + .14 * i else (0, 0, 0)
        # left hand: rests on the desk, then twirls the moustache
        P0 = Vector((.41, -.52, TZ + .055)); mo_ = wmat(b.head) @ Vector((.135, -.42, -.135)) + Vector((.012 * math.cos(t * 12), -.02, .012 * math.sin(t * 12))); k = ss(3.0, 3.3, t) * (1 - ss(4.05, 4.4, t))
        if k < .02: openhand(b, "L", P0, (-.10, -.95, -.06), (0, 0, -1), pole=(.9, .4, .0))
        else: openhand(b, "L", P0.lerp(mo_ + Vector((.075, -.03, -.05)), k), vl((-.10, -.95, -.06), (-.75, .1, .6), k), vl((0, 0, -1), (-.3, .9, .2), k), pole=(.9, .2, -.5))
        rat_pose(r, t, yaw=.9 + .1 * math.sin(t * 2) + (.5 * math.sin(t * 15) if 4.4 < t < 4.95 else 0), nod=-.1); r["root"].rotation_euler = (0, 0, .5)
        if not ins: cam.at(kf(t, (0, (-.42, -2.75, 1.52)), (2.9, (-.22, -2.05, 1.44)), (4.4, (-.18, -1.95, 1.46)), (6.55, (.0, -1.62, 1.36))), kf(t, (0, (.05, 0, 1.36)), (2.9, (.02, 0, 1.42)), (6.55, (0, -.1, 1.36))), (0, -.25, 1.55), t=t, lens=42)
        else: cam.at(kf(t, (6.55, (.13, -.46, 1.52)), (8.1, (-.06, -.40, 1.42)), (9.3, (-.10, -.39, 1.36))), kf(t, (6.55, (.13, -.535, .82)), (7.6, (.10, -.53, .82)), (8.15, (-.08, -.52, .82)), (9.3, (-.11, -.51, .82))), t=t, lens=42)
    return f
# ---------- 608: what Hicks sees ----------
def s608():
    m = M(); set_road(m); S = Vector((-.75, .75, .62)); sky(S, hor=(1.0, .50, .42), mid=(.62, .36, .66), top=(.16, .10, .46), cloud=(.98, .78, .42), amt=1., strength=.9); cam = Cam(36, 3.2); h = Char(**HICKS); own("hicks", h.root); hills = [anim(o) for o in bpy.data.objects if o.name.startswith("lathe") and o.location.y > 70]; trees = [anim(o) for o in bpy.data.objects if o.type == "EMPTY" and o.children and o.children[0].name.startswith("joined") and o.location.y > 15]; light("AREA", (2.5, -3.5, 3), 120, (1, .70, .72), 3, target=(0, 0, 1.3))
    for o, hh in zip(hills, range(20)): o.location.y -= 22
    e = own("sign", anim(empty())); bd = anim(empty(e, (0, 0, 1.55))); wb = mat("signw", (.76, .70, .56), .7, vary=.3, vscale=4, bump=(20, .2)); join([box(wb, 1.75, .09, 1.02, bev=.02), box(m["red"], 1.86, .12, .09, loc=(0, 0, .53)), box(m["red"], 1.86, .12, .09, loc=(0, 0, -.53))] + [box(m["red"], .09, .12, 1.14, loc=(x, 0, 0)) for x in (-.91, .91)]).parent = bd
    text("FINISH", mat("bred", (.36, .02, .02), .8), .42, bd, (0, -.052, .22), (pi / 2, 0, 0), "rye.ttf", .004); text("20 MILES", m["ink"], .31, bd, (0, -.052, -.22), (pi / 2, 0, 0), "rye.ttf", .004); st = mat("stocking", (.60, .06, .05), .85, sheen=.4); LG = []
    for sd in (-1, 1): th = anim(join([rod(st if i % 2 else m["cream"], (0, 0, -.07 * i), (0, 0, -.07 * i - .072), .055, 14) for i in range(8)])); sh = anim(join([rod(m["cream"] if i % 2 else st, (0, 0, -.07 * i), (0, 0, -.07 * i - .072), .050, 14) for i in range(7)])); ft = anim(join([ball(m["black"], 1, None, (0, -.07, .055), None, (.085, .16, .07), n=18), cyl(m["black"], .066, .14, loc=(0, 0, .03))])); [setattr(o, "parent", e) for o in (th, sh, ft)]; th.rotation_mode = sh.rotation_mode = "QUATERNION"; LG.append((sd, th, sh, ft))
    def f(t):
        k, v = gait(h, t, f=1.5, st=.20, lift=.10, lean=.16); y = -.6 + v * t; sw = math.sin(t * 2.6); act(h, loc=(-.62 + .10 * math.sin(t * 1.9), y, .0), rz=pi + .10 * sw, head=(-.10, .14 * sw, -.10), brow=.8, brang=-.4, mouth="open", lid=.3, **{**k, "lean": (.16, .07 * sw, 0)}); [openhand(h, s_, T(h, (q * .24, -.36, .40 + .04 * math.sin(t * 6 + q))), (-q * .1, -1, .35), (0, -.2, -1), pole=(q * .9, .2, -.6)) for s_, q in (("L", 1), ("R", -1))]
        # the sign: stands still, notices him, runs for it
        q = max(0, t - .85); F = 2.3; sp = 3.3; dist = 0 if q == 0 else sp * (q - .35 * (1 - math.exp(-q / .35))); hop = .32 * math.sin(clamp((t - .5) / .32) * pi) if t < .85 else 0; Y = 3.0 + dist; e.location = (.62 + .55 * math.sin(q * 1.6), Y, ground_z(.62, min(Y, 50)) - .0 + hop); e.rotation_euler = (0, 0, .10 * math.sin(q * 2)); amp = ss(0, .3, q)
        bd.location.z = 1.55 + .05 * abs(math.sin(2 * pi * F * q)) - .06 * ss(.3, .5, t) * (t < .5); bd.rotation_euler = (.10 * amp, .07 * math.sin(2 * pi * F * q) * amp + (.12 * math.sin(t * 22) * ss(.5, .6, t) * (t < .9)), 0)
        for sd, th, sh, ft in LG:
            p = (F * q + (.5 if sd > 0 else 0)) % 1; st_ = .30 * amp; fy, fz = (-(-st_ + 4 * st_ * p), 0) if p < .5 else (-(st_ - 2 * st_ * (p - .5) * 2), .26 * math.sin(pi * (p - .5) * 2) * amp); H = Vector((sd * .42, 0, bd.location.z - .52)); A_ = Vector((sd * .42, fy, fz + .10)); E, An = ik(H, A_, .53, .47, Vector((0, 1, 0))); th.location = H; th.rotation_quaternion = aim(E - H, sd); sh.location = E; sh.rotation_quaternion = aim(An - E, sd); ft.location = An - Vector((0, 0, .10)); ft.rotation_euler = (-.6 * (fz > .02) * min(1, fz * 6), 0, sd * .1)
        for i, o in enumerate(hills): o.scale = (1 + .16 * math.sin(t * 2.2 + i * 1.3), 1, 1.5 + .75 * math.sin(t * 2.7 + i * 1.9)); o.rotation_euler = (0, .16 * math.sin(t * 2 + i), 0)
        for i, o in enumerate(trees): o.rotation_euler = (0, .16 * math.sin(t * 2.8 + i * 1.7), 0); o.scale = (1, 1, 1 + .16 * math.sin(t * 3.3 + i))
        cam.at((.38 + .15 * math.sin(t * 1.3), y - 2.75, 1.62 + .08 * math.sin(t * 2.1)), (.10 + .1 * math.sin(t * 1.7), y + 3, 1.42), (.62, Y, 1.5), t=t, roll=.09 * math.sin(t * 1.9), lens=36 + 5 * math.sin(t * 2.3))
    return f
# ---------- 609: over the line ----------
def s609():
    m = M(); set_stadium(m); light_warm((0, .5, 1.2)); cam = Cam(48, 3.); f3, h, a, b = trio(m); P = people(); cf = confetti(m, 90, ((-3.4, 3.4), (-2.4, 4.4), (0, 4)), 7, gap=(-1.35, 3.6)); key = light("AREA", (-3, -4, 2.4), 90, (1, .86, .7), 2.5, target=(0, 0, 1.3))
    def f(t):
        y = 2.95 - .82 * t; f3(t, 0, y, walk=.82, lift=.02 + .17 * ss(.15, .75, t)); cheer(t, P, .14); cf(t); key.location.y = y - 4
        cam.at(kf(t, (0, (-.30, y - 2.0, .42)), (1.25, (-.22, y - 2.15, .50)), (2.6, (-.25, y - 3.75, 1.05)), (4, (-.10, y - 3.55, 1.12))), kf(t, (0, (0, y, .52)), (1.25, (0, y, .60)), (2.6, (.03, y, 1.28)), (4, (.03, y, 1.34))), kf(t, (0, (0, y, .4)), (1.25, (0, y - .1, .6)), (2.6, (0, y - .3, 1.6)), (4, (0, y - .3, 1.6))), t=t)
    return f
# ---------- 610: "Yes. That's our winner." ----------
def s610():
    m = M(); set_stadium(m); light_warm((0, 0, 1.3)); cam = Cam(48, 3.); f3, h, a, b = trio(m); J = [Char(**q) for q in JUDGE]; [tophat(j, h=(.40, .30, .36)[i]) for i, j in enumerate(J)]; [own("judge%d" % i, j.root) for i, j in enumerate(J)]; P = people(); cf = confetti(m, 110, ((-3.6, 3.6), (-2, 3.4), (0, 4)), 9, gap=(-1.0, 2.2))
    fl = own("flag", anim(empty())); fg = patch(mat("winflag", (.86, .56, .10), .7, sheen=.5, bump=(60, .2)), lambda u, v: Vector((-.012 - u * .78, 0, 1.02 + .46 * v)), 26, 8, fl, .004); anim(fg); base = [v.co.copy() for v in fg.data.vertices]; join([rod(m["dark"], (0, 0, 0), (0, 0, 1.55), .013), ball(m["gold"], .035, None, (0, 0, 1.57), n=14)]).parent = fl; t1 = text("No. 1", mat("bred", (.36, .02, .02), .8), .24, fl, (-.42, -.034, 1.25), (pi / 2, 0, 0), "rye.ttf", .002)
    mono = own("monocle", anim(empty(J[1].head, (-.118, -.375, .05)))); join([tube(m["gold"], [(.076 * math.cos(q), 0, .076 * math.sin(q)) for q in np.linspace(0, 2 * pi, 33)[:-1]], .0075, closed=True, n=8), tube(m["gold"], [(-.076, 0, 0), (-.10, .03, -.16), (-.06, .05, -.30)], .0035, n=5)]).parent = mono; OWN.pop("monocle"); nb = own("notebook", anim(empty())); join([box(m["leather"], .17, .02, .23, bev=.004), box(m["cream"], .155, .012, .215, loc=(0, .013, 0), bev=.002)]).parent = nb
    def f(t):
        A_ = t < 2.3; B_ = 2.3 <= t < 5.35; C_ = 5.35 <= t < 6.28; D_ = t >= 6.28; nod = lambda t0: .20 * math.sin(clamp((t - t0) / .5) * 2 * pi) * (t0 < t < t0 + .5)
        if B_: f3(t, 0, -.2, lift=.0 + .14, wave=True)
        elif D_: f3(t, 1.35, .10, lift=.14, rz=-.10, mood=0)
        else: f3(t, 0, 60, lift=.14)
        X = [(-.80, .10), (0, -.02), (.78, .12)] if not D_ else [(-1.40, .66), (-2.36, .22), (-.78, 1.35)]; rzz = [.22, .0, -.24] if not D_ else [.45, .35, .30]
        for i, j in enumerate(J):
            le = (.26 + .06 * math.sin(t * .9 + i)) * ss(0, .9, t) if A_ else .10 if C_ else .04; hd = (.05 if A_ else 0, .16 * math.sin(t * 1.3 + i * 2.1) if A_ else 0, 0); lk = (.12 * math.sin(t * 2 + i), -.10) if A_ else (0, 0)
            if C_: q = ss(5.4, 5.6, t) * (1 - ss(5.85, 6.05, t)); hd = (nod(5.55 + .09 * i) * 1.1, 0, (.55, -.42, -.55)[i] * q); lk = ((.35, -.30, -.35)[i] * q, 0)
            if D_: hd = (nod(6.6 + .15 * i), 0, (.35, .25, .30)[i] * (1 - .8 * ss(7.6, 8, t))); lk = (.2, .02)
            x, y = X[i] if not B_ else (X[i][0], 80); stand_(j, x, y, rz=rzz[i], t=t, ph=.3 * i + .1, lean=(le, .02 * math.sin(t + i), 0), head=hd, look=lk, brow=(.7 if A_ and i != 1 else .3) if not D_ else .5, brang=.15 if A_ and i == 0 else 0, mouth=("flat", "o", "flat")[i] if A_ and t > 1.2 else "smile" if not (D_ and i == 1) else "grin", lid=max((.0, .25, .12)[i] if A_ else .1, blink(t, 2.3 + .3 * i, i)))
        # hands
        k = ss(6.3, 6.75, t); wv = .22 * math.sin((t - 6.7) * 7) * ss(6.7, 7, t); j = J[1]; C = T(j, vl((-.36, -.30, .12), (-.40, -.20, .56), k)); ax = Vector((-.16 + wv, -.10, 1)) if D_ else Vector((-.3, -.1, 1)); show(fl, D_); hold(j, "R", fl, C, ax, .0135, .10, N=(.6, -.6, 0), pole=(-.9, .3, -.6))
        for v, c in zip(fg.data.vertices, base): v.co = c + Vector((0, .03 * abs(c.x) * math.sin(c.x * 9 + t * 9), .015 * math.sin(c.x * 7 + t * 8)))
        fg.data.update(); openhand(j, "L", T(j, (.50, -.26, .22)), (.1, -.8, .3), (-.2, 0, 1)) if not D_ else openhand(j, "L", T(j, (.40, -.36, .42)), (.55, -.8, .15), (-.2, 0, 1))
        j = J[0]; W = T(j, (.10, -.35, .22)); W = hold(j, "L", None, W, Rz(j.root.rotation_euler.z) @ Vector((0, .15, 1)), .017, N=(-.7, -.6, 0), pole=(.8, .3, -.8), plate=True); R = Rz(j.root.rotation_euler.z); nb.location = W + R @ Vector((-.055, -.005, .055)); nb.rotation_euler = (.2, 0, j.root.rotation_euler.z + .15); show(nb, 0)
        openhand(j, "R", T(j, (-.17, -.36, .46 + .015 * math.sin(t * 5))), (.35, -.2, .9), (.3, .9, 0), pole=(-.8, .2, -.8)) if not D_ else openhand(j, "R", T(j, (-.36, -.06, .05)), (-.1, -.2, -1), (1, 0, 0))
        j = J[2]; openhand(j, "L", T(j, (.34, -.06, .04)), (.1, -.2, -1), (-1, 0, 0)); openhand(j, "R", T(j, (-.32, -.12, .05)), (.0, -.3, -1), (1, 0, 0)) if not D_ else openhand(j, "R", T(j, (-.45, -.18, .66)), (-.2 + .4 * math.sin(t * 9), 0, 1), (0, -1, 0))
        cheer(t if D_ else t * .4, P, .15 if D_ else .03)
        if D_: cf(t)
        else: cf(0) if t < .05 else None; [show(o_, 0) for o_ in bpy.data.objects if o_.name.startswith("puffc")] if not D_ else None
        if D_: [show(o_, 1) for o_ in bpy.data.objects if o_.name.startswith("puffc")]
        if A_: cam.at(kf(t, (0, (.05, -1.95, 1.02)), (2.3, (-.03, -1.72, 1.06))), kf(t, (0, (0, 0, 1.52)), (2.3, (0, 0, 1.56))), (0, -.3, 1.5), t=t, lens=38, roll=.05 * math.sin(t * 1.7))
        elif B_: cam.at(kf(t, (2.3, (.25, -4.1, 1.45)), (5.35, (.05, -2.75, 1.60))), kf(t, (2.3, (.05, 0, 1.30)), (5.35, (.02, 0, 1.52))), (0, -.5, 1.6), t=t, lens=48)
        elif C_: cam.at((.0, -2.45, 1.52), (0, 0, 1.60), (0, -.2, 1.6), t=t, lens=44)
        else: cam.at(kf(t, (6.28, (-.30, -5.75, 1.30)), (9.24, (-.28, -5.35, 1.38))), kf(t, (6.28, (-.30, .3, 1.50)), (9.24, (-.28, .3, 1.55))), (-.6, 0, 1.5), t=t, lens=44)
    return f
SHOTS = {601: (205.22, 209.6, s601, {}), 602: (209.6, 217.6, s602, dict(expo=.3, haze=HAZE['finish'])), 603: (217.6, 221.8, s603, ROAD), 604: (221.8, 229.2, s604, ROAD),
         605: (229.2, 236.8, s605, ROAD), 606: (236.8, 241.8, s606, ROAD), 607: (241.8, 251.1, s607, dict(expo=.3)), 608: (251.1, 255.5, s608, dict(expo=.25, haze=((1.0, .62, .66), 8, 80, .5))),
         609: (255.5, 259.5, s609, FIN), 610: (259.5, 268.74, s610, FIN)}
