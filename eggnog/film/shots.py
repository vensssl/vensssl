"""The film: every shot is build() -> fn(t) with t in seconds from the start of that shot."""
from sets import *
KEYS = []
DAVIS = dict(tone=(.74, .44, .31), hair=(.42, .13, .03), eye=(.10, .30, .45), style="quiff", scarf=(.42, .02, .02), seed=3)
CAPT = dict(tone=(.68, .42, .30), hair=(.045, .026, .016), eye=(.16, .10, .04), coat="captain", style="back", hat="bicorne", beard="chops", stache=True, tall=1.12, drunk=.12, seed=5, nose=1.25, lids=.20)
BOSS = dict(tone=(.72, .45, .34), hair=(.45, .43, .40), coat="boss", style="bald", fat=1.32, beard="chops", seed=8, drunk=.3, old=True, eye=(.2, .25, .3), nose=1.3)
GANG = [dict(tone=(.76, .50, .38), hair=(.55, .36, .12), eye=(.12, .28, .16), style="curly", seed=11, nose=1.1), dict(tone=(.70, .42, .29), hair=(.05, .028, .016), eye=(.18, .10, .04), style="bowl", seed=12, fat=1.28), dict(tone=(.75, .47, .35), hair=(.20, .085, .03), eye=(.10, .25, .40), style="tousle", seed=13, tall=1.08, specs=True),
        dict(tone=(.66, .40, .27), hair=(.02, .013, .010), eye=(.14, .08, .03), style="curly", seed=14, nose=1.3, tall=.95), dict(tone=(.77, .52, .42), hair=(.62, .47, .22), eye=(.20, .34, .42), style="side", seed=15, tall=1.05), dict(tone=(.70, .43, .32), hair=(.13, .055, .022), eye=(.10, .20, .10), style="side", seed=16, stache=True, fat=1.12), dict(tone=(.74, .45, .33), hair=(.30, .10, .03), eye=(.12, .28, .20), style="tousle", seed=17, tall=.93)]
def gang(i, **k): return Char(**{**GANG[i % len(GANG)], **k})
def wm(o):
    m = Matrix.LocRotScale(o.location, o.rotation_quaternion if o.rotation_mode == "QUATERNION" else o.rotation_euler, o.scale)
    return wm(o.parent) @ m if o.parent else m
def hold(ch, side, o, tilt=0, off=(0, 0, -.075), turn=0):
    if o.name.startswith("joined") and "pewter" in o.data.materials[0].name: o.scale = (1.5,) * 3; off = (off[0], off[1] - .02, off[2] - .06)
    h = ch.arms[side][2]; M_ = wm(h); o.location = M_ @ Vector(off); o.rotation_euler = (tilt, 0, ch.root.rotation_euler.z + turn)
def walk(t, f=1.6, st=.17, lift=.10, ph=0):
    a = 2 * pi * f * t + ph; c = lambda q: (st * math.sin(q), max(0, math.cos(q)) * lift)
    l, r = c(a), c(a + pi); return dict(fL=(.115, -l[0], l[1], -.5 * l[1] / max(lift, .01) * .6), fR=(-.115, -r[0], r[1], -.5 * r[1] / max(lift, .01) * .6), hz=-.035 + .03 * abs(math.sin(a)))
def blink(t, *ts): return max([0] + [1 - abs(t - x) / .09 for x in ts if abs(t - x) < .09])
def show(o, on): o.scale = (1, 1, 1) if on else (0, 0, 0)
class Shards:
    def __init__(s, m, c, T, n=26, w=.7, h=1., out=(0, -1, 0), seed=0, power=2.6, floor=0.):
        r = random.Random(seed); s.T = T; s.fl = floor; s.p = []
        for i in range(n):
            a = r.uniform(.05, .15); v = [Vector((r.uniform(-a, a), 0, r.uniform(-a, a))) for _ in range(3)]; o = anim(mesh("shard", v, [(0, 1, 2)], m["glass"], False)); p = Vector(c) + Vector((r.uniform(-w, w) / 2, 0, r.uniform(-h, h) / 2))
            s.p.append((o, p, Vector(out) * power * r.uniform(.5, 1.5) + Vector((r.uniform(-1, 1), r.uniform(-.4, .4), r.uniform(-.2, 2.2))), [r.uniform(-9, 9) for _ in range(3)]))
    def __call__(s, t):
        k = t - s.T
        for o, p, v, w in s.p:
            if k < 0: o.scale = (0, 0, 0); o.location = p; continue
            q = p + v * k + Vector((0, 0, -4.9 * k * k)); o.scale = (1, 1, 1)
            if q.z < s.fl: q.z = s.fl + .01
            o.location = q; o.rotation_euler = [x * min(k, 1.1) for x in w] if q.z > s.fl + .02 else o.rotation_euler
def fly(o, t, T, p, v, w, g=4.9, floor=.1, rest=None):
    k = t - T
    if k < 0: o.scale = (0, 0, 0); o.location = p; return
    o.scale = (1, 1, 1); a = -g; disc = v[2] ** 2 + 4 * g * (p[2] - floor); kl = (v[2] + math.sqrt(max(0, disc))) / (2 * g); q = min(k, kl)
    o.location = (p[0] + v[0] * q, p[1] + v[1] * q, p[2] + v[2] * q - g * q * q); o.rotation_euler = tuple(x * q for x in w)
def tumble(o, t, T, p, v, w, floor=.1, rest=(0, 0, 0), g=4.9, b=.34):
    """Throw with two bounces, then settle into a resting pose."""
    k = t - T; p, v = Vector(p), Vector(v)
    if k < 0: o.scale = (0, 0, 0); o.location = p; return None
    o.scale = (1, 1, 1); land = None; tt = 0; rot = Vector((0, 0, 0)); q = p
    for i in range(3):
        kl = (v.z + math.sqrt(max(0, v.z ** 2 + 4 * g * (p.z - floor)))) / (2 * g)
        if i == 0: land = T + kl; first = kl
        d = min(k - tt, kl); q = p + v * d + Vector((0, 0, -g * d * d))
        if k - tt <= kl: break
        tt += kl; p = Vector((p.x + v.x * kl, p.y + v.y * kl, floor)); v = Vector((v.x * .45, v.y * .45, abs(v.z - 2 * g * kl) * b)); q = p
    a = min(k, first); spin = Vector([x * a for x in w]); full = Vector([x * first for x in w]); tgt = Vector([z + 2 * pi * round((f - z) / (2 * pi)) for z, f in zip(rest, full)]); e = ss(first, first + .55, k)
    o.location = q; o.rotation_euler = spin if k < first else full.lerp(tgt, e); return land
class Puff:
    """Snow kicked up by a landing."""
    def __init__(s, m, n=18, seed=0, size=.05): r = random.Random(seed); s.p = [(anim(ball(m["snow"], 1, n=8)), r.uniform(0, 6.28), r.uniform(.6, 1.7), r.uniform(1.0, 2.6), r.uniform(.5, 1.3) * size) for _ in range(n)]
    def __call__(s, t, T, c):
        k = t - T
        for o, a, h, u, z in s.p: q = Vector(c) + Vector((math.cos(a) * h * k, math.sin(a) * h * k, u * k - 4.9 * k * k)); on = k > 0 and q.z > c[2] - .12; o.location = q if on else c; o.scale = (z,) * 3 if on else (0, 0, 0)
def leaner(c, wx, wz, u, t, sc=.80, mouth="open", mo=.8, B=None, wave=1., look=(0, -.1)):
    """Climb onto the sill of window (centre wx, wz) and lean out through the cleared frame. u 0..1."""
    a = t * 13 + wx; c.pose(loc=(wx, lerp(.95, .20, u), wz - lerp(1.42, .93, u)), lean=(.72 * u, .05 * wave * math.sin(a), 0), head=(-.42 * u + .06 * wave * math.sin(a * .7), .09 * wave * math.sin(a), 0), look=look, mouth=mouth, mo=mo, brow=1, brang=-.3, lid=.05,
        L=(.20, -.34 - .05 * wave * math.sin(a), .40 + .10 * wave * math.sin(a)), R=(-.20, -.34, .40 - .10 * wave * math.sin(a)), fL=(.10, .10, 0), fR=(-.10, .10, 0), pL=(.15, .6, -.6), pR=(-.15, .6, -.6)); c.root.scale = (sc,) * 3
def snowman(m, loc):
    e = empty(None, loc); ball(m["snow"], .42, e, (0, 0, .34)); ball(m["snow"], .30, e, (0, 0, .92)); hd = anim(empty(e, (0, 0, 1.33)))
    ball(m["snow"], .22, hd); lathe([(.035, 0), (.002, .24)], mat("carrot", (.75, .22, .03), .5), 12, parent=hd, loc=(0, -.20, 0), rot=(pi / 2, 0, 0))
    for sd in (-1, 1): ball(m["black"], .03, hd, (sd * .08, -.195, .07), n=10); tube(m["dark"], [(sd * .26, 0, 1.0), (sd * .5, -.05, 1.12), (sd * .68, -.05, 1.30)], .018, e, n=8); tube(m["dark"], [(sd * .5, -.05, 1.12), (sd * .62, -.08, 1.12)], .012, e, n=6)
    for i in range(5): ball(m["black"], .018, hd, ((i - 2) * .045, -.205 + abs(i - 2) * .006, -.075 + .012 * abs(i - 2)), n=8)
    for i in range(3): ball(m["black"], .03, e, (0, -.30 + .02 * abs(i - 1), 1.05 - i * .13), n=10)
    fe = mat("felt", (.012, .012, .015), .8, sheen=.5, bump=(140, .3)); lathe([(.20, .12), (.19, .2), (.21, .42), (.225, .47), (.1, .48)], fe, 28, parent=hd, rot=(0, .14, 0)); ball(m["brass"], 1, hd, (.03, -.2, .3), None, (.05, .012, .06), n=12); ball(m["snow"], 1, hd, (.06, 0, .49), None, (.2, .2, .04), n=14)
    r = m["red"]; tube(r, [(.225 * math.cos(a), .225 * math.sin(a), 1.145) for a in np.linspace(0, 2 * pi, 25)[:-1]], .05, e, closed=True); tube(r, [(.1, -.22, 1.13), (.13, -.30, 1.0), (.14, -.32, .85)], .045, e, flat=.4); return hd
def cannon(m, loc, rz):
    e = empty(None, loc, (0, 0, rz)); L = [lathe(smoothprof([(.13, -.4), (.15, -.3), (.13, .3), (.10, .9), (.13, 1.0), (.10, 1.02), (.07, .95)], 4), m["iron"], 24, loc=(0, 0, .55), rot=(pi / 2 - .15, 0, 0)), ball(m["snow"], 1, None, (0, -.25, .70), (.15, 0, 0), (.10, .55, .05), n=16), box(m["dark"], .16, 1.4, .14, loc=(0, .5, .36), rot=(-.25, 0, 0))]
    for sd in (-1, 1):
        L.append(tube(m["dark"], [(sd * .26, .42 * math.cos(a), .42 + .42 * math.sin(a)) for a in np.linspace(0, 2 * pi, 33)[:-1]], .035, closed=True))
        for i in range(5): a = i * pi / 5; L.append(tube(m["dark"], [(sd * .26, .42 * math.cos(a), .42 + .42 * math.sin(a)), (sd * .26, -.42 * math.cos(a), .42 - .42 * math.sin(a))], .02, n=6))
    join(L).parent = e
def yard(m, cols=5, floors=4, dawn=False, hills=True, **k):
    before = set(bpy.data.objects); b = barracks(m, cols, floors, **k); B = anim(empty())
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not B: o.parent = B
    b["root"] = B
    if hills:
        rs = random.Random(3); hm = mat("hill", (.20, .26, .40) if not dawn else (.50, .36, .42), .95)
        for i in range(9): x = -38 + i * 9.5; h = rs.uniform(9, 17); lathe([(rs.uniform(9, 13), -1), (5, h * .5), (1.2, h * .93), (.1, h)], hm, 18, loc=(x, 48, 0), fn=lambda p, a, i=i: Vector((p.x * (1 + .15 * math.sin(a * 3 + i)), p.y, p.z)))
    return b
def silh(b, t, wild=1.):
    for q, ph in b["sil"]: q.location.x = .14 * math.sin(t * 3.1 * wild + ph); q.location.z = -.40 + .09 * abs(math.sin(t * 5.2 * wild + ph)); q.rotation_euler = (0, .18 * math.sin(t * 4 * wild + ph), 0)
def nightlight(k=1.):
    light("SUN", (0, 0, 10), .85 * k, (.42, .58, 1), .06, rot=(math.radians(52), math.radians(-28), 0))

# ---------------------------------------------------------------- 1  a chair through the window
def s_yard():
    m = M(); moonsky(); hw, dw = (2, 2), (1, 1); T0, T1 = .46, 4.08
    b = yard(m, broken={hw, dw}, clear={hw}, dark={(0, 3), (4, 0), (2, 3)}); nightlight(1.5); snowground(m, 34, 30, (0, -13, 0), .20); moon((3.1, 30, 24.6), 1.6)
    for i, (x, y, h) in enumerate(((-5.6, .5, 4.6), (-7.2, 3.5, 6.0), (5.4, 1.4, 5.2), (7.4, 4, 6.6), (-4.6, -3.6, 3.0), (4.9, -3.0, 2.7))): pine(m, None, (x, y, -.05), h, i)
    lamp(m, (-2.0, -3.6, 0), 45); lamp(m, (2.6, -2.4, 0), 40); hd = snowman(m, (-1.12, -6.5, .02)); cannon(m, (1.75, -5.3, 0), .5)
    for i in range(9):
        x = -4.2 + i * 1.05
        if abs(x) > .8: box(m["dark"], .09, .09, .85, loc=(x, -1.7, .4)); ball(m["snow"], 1, None, (x, -1.7, .84), None, (.08, .08, .05), n=10)
    wc = Vector((0, .06, 4.5)); dc = Vector((-1.45, .06, 2.75)); wins = [(anim(window(m, .74, 1.02, None, c, None, None, True)), T) for c, T in ((wc, T0), (dc, T1))]; sh = [Shards(m, wc, T0, 70, .74, 1.0, seed=1, power=3.0, floor=.05), Shards(m, dc, T1, 30, seed=2, floor=.05)]
    light("POINT", (0, .55, 4.95), 16, (1, .58, .26), .12); light("AREA", (.5, -2.6, 5.3), 16, (.55, .68, 1), .8, target=(0, 0, 4.5))
    # room behind the hero window: back wall with a picture and a candle-lit friend
    portrait(m, (-.20, .97, 4.72), .22, .28); A = gang(0); ch = chair(m); dr = anim(empty()); pf, pd = Puff(m, 26, 1, .06), Puff(m, 14, 2)
    L = [lathe([(.22, -.16), (.225, -.15), (.225, .15), (.22, .16)], m["quilt"], 28), lathe([(.236, .13), (.24, .15), (.236, .17)], m["red"], 28, cap=False), lathe([(.236, -.17), (.24, -.15), (.236, -.13)], m["red"], 28, cap=False), lathe([(.2, .155), (.225, .16), (.1, .165)], m["linen"], 28), ball(m["brass"], 1, None, (0, -.22, 0), None, (.08, .015, .08), n=16)]
    for i in range(10): a = i * pi / 5; L.append(tube(m["linen"], [(.232 * math.cos(a), .232 * math.sin(a), .14), (.232 * math.cos(a + pi / 10), .232 * math.sin(a + pi / 10), -.14), (.232 * math.cos(a + pi / 5), .232 * math.sin(a + pi / 5), .14)], .006, n=5))
    join(L).parent = dr; cam = Cam(40, 3.2)
    def f(t):
        silh(b, t)
        for (w, T) in wins: show(w, t < T)
        for x in sh: x(t)
        # wind-up behind the glass, then he looks out at what he has done
        u = ss(T0 + .22, T0 + .62, t); back_ = 1 - ss(.10, T0, t)
        if t < T0 + .20: A.pose(loc=(.03, .72, 3.02), lean=(-.12 + .30 * (1 - back_), 0, 0), head=(-.05, 0, 0), mouth="open", mo=.9, brow=1, brang=.3, L=(.30, -.10, .60), R=(-.30, -.10, .60)); A.root.scale = (.78,) * 3
        else: leaner(A, 0, 4.5, u, t, .78, "o", .8, wave=.25, look=(0, -.30))
        land = tumble(ch, t, T0 - .02, (0, -.10, 4.25), (-.10, -4.5, 1.3), (4.2, .9, .8), floor=.17, rest=(-pi / 2, 0, .5));
        if t < T0 - .02: w_ = ss(.12, T0 - .04, t); ch.location = (0, lerp(.66, .34, w_), lerp(4.78, 4.50, w_)); ch.scale = (.72,) * 3; ch.rotation_euler = (lerp(-.5, .35, w_), 0, 0)
        pf(t, land or 99, (ch.location.x, ch.location.y, .08) if land and t >= land else (0, -4.8, .08))
        ld = tumble(dr, t, T1, (-1.45, -.25, 2.7), (.55, -4.6, 1.9), (6, .5, 1.2), floor=.24, rest=(pi / 2, 0, .4)); pd(t, ld or 99, (dr.location.x, dr.location.y, .08) if ld and t >= ld else (-1, -4, .08))
        hd.rotation_euler = (kf(t, (1.35, 0), (1.6, -.12), (2.2, 0), (4.1, 0), (4.4, -.25)), 0, kf(t, (1.35, .1), (1.62, .85), (2.4, .85), (2.9, -.1), (4.12, -.1), (4.4, .3)))
        k = ss(.62, 2.35, t); pos = lerp3((.42, -2.75, 4.42), (.15, -13.2, 1.75), k); pos = (pos[0], pos[1] + .10 * max(0, t - 2.35), pos[2]); tg = lerp3((0, 0, 4.47), (.15, 0, 4.45), k); tg = (tg[0], tg[1], tg[2] - 1.5 * math.sin(pi * clamp((t - .62) / 1.73)) ** 1.5)
        cam.at(pos, tg, lerp3((0, -.05, 4.5), (0, -5, 2), k), shake=.045 * math.exp(-max(0, t - T0) * 6) * (t > T0) + .05 * math.exp(-max(0, t - T1) * 5) * (t > T1), t=t)
    return f

# ---------------------------------------------------------------- 2  the mug
def dress_table(m, tb, full=True):
    H = .78; bowl(m, tb, (.12, .06, H)); rs = random.Random(8)
    for i, (x, y) in enumerate(((-.66, .24), (.66, .22))): candle(m, tb, (x, y, H), .13 + .05 * i)
    if full:
        jug(m, tb, (-.40, .24, H), (0, 0, .2), .85); jug(m, tb, (.50, .26, H), (0, 0, -.3), .85)
        for x, y in ((-.30, -.22), (-.24, -.27), (-.21, -.20)): egg(m, tb, (x, y, H + .03), (1.4, 0, rs.uniform(0, 6)))
        for i in range(3): tube(m["woodx"], [(.36 + i * .03, -.30, H + .012), (.46 + i * .02, -.20, H + .012)], .009, tb)
def s_mug():
    m = M(); world((.03, .04, .07), 1); g = room(m); tb = table(m, loc=(0, 0, 0)); dress_table(m, tb)
    mg = anim(mug(m, scale=1.0)); a, b = gang(0), gang(4, scarf=None); m1, m2 = anim(mug(m)), anim(mug(m)); light("AREA", (-1.2, -1.2, 1.9), 9, (1, .72, .42), .5, target=(0, -.2, .85)); light("AREA", (1.3, .4, 1.7), 8, (.55, .7, 1), .4, target=(0, -.2, .85))
    drops = [(anim(ball(m["cream"], .006 + .003 * (i % 3), n=10)), Vector((-.35 + .06 * i, -.25 + .07 * ((i * 7) % 5), 1.1 + .16 * (i % 4)))) for i in range(9)]; cam = Cam(62, 2.0)
    def f(t):
        fireanim(g, t); x = .42 * (1 - ss(-.12, .26, t)) if t < .26 else 0; w = 0 if t < .22 else math.exp(-(t - .22) * 6) * math.sin((t - .22) * 26); mg.location = (x - .02, -.29, .78); mg.rotation_euler = (0, .16 * w - .1 * (t < .3), .55)
        for o, v in drops: k = t - .24; q = Vector((-.04, -.29, .915)) + v * k + Vector((0, 0, -4.9 * k * k)); o.location = q if k > 0 and q.z > .782 else (q.x, q.y, .782) if k > 0 else (0, -.29, .8); o.scale = (0, 0, 0) if k < 0 else (1, 1, 1) if q.z > .782 else (1.6, 1.6, .4)
        for ch, x, mm, s, ph in ((a, -.45, m1, "R", 0), (b, .5, m2, "L", 1.7)):
            u = .5 + .5 * math.sin(t * 5 + ph); ch.pose(loc=(x, .85, 0), rz=-.25 * (1 if x < 0 else -1), head=(-.1 - .1 * u, .1 * math.sin(t * 5 + ph), 0), mouth="open", mo=.7 + .3 * u, brow=.7, lid=.25, **{s: ((.34 if s == "L" else -.34), -.24, .62 + .10 * u), "g" + s.lower(): "grip"}); hold(ch, s, mm, .1)
        k = ss(0, 1.8, t); cam.at(vl((.10, -1.02, 1.05), (-.03, -.86, .99), k), (0, -.27, .885), (0, -.34, .88), t=t)
    return f

# ---------------------------------------------------------------- 3  the boss
def s_boss():
    m = M(); moonsky(True, (.010, .020, .06), (.05, .085, .17)); r = random.Random(1); L = []; W, Y, HH = 7.0, 3.6, 4.6; dk, wd = m["dark"], m["wood"]
    grn = mat("studywall", (.030, .075, .062), .8, vary=.35, vscale=2, bump=(9, .2), col2=(.022, .058, .050)); wx, ww, z0, z1 = .92, 1.70, .72, 3.35
    # floor with a rug, coffered ceiling, back wall with a real window opening
    for i in range(24): x = -W / 2 + (i + .5) * W / 24; c = r.uniform(-1, 1.5); L += [box(m["woody"], W / 24 - .008, b - a - .006, .05, loc=(x, (a + b) / 2, -.025), bev=.006) for a, b in ((-5, c), (c, Y))]
    L += [box(grn, a, .2, h, loc=(x, Y + .1, z), bev=0) for x, a, z, h in ((-W / 4 + (wx - ww / 2) / 2, W / 2 + wx - ww / 2, HH / 2, HH), ((wx + ww / 2 + W / 2) / 2, W / 2 - wx - ww / 2, HH / 2, HH), (wx, ww, z0 / 2, z0), (wx, ww, (z1 + HH) / 2, HH - z1))]
    L += [box(grn, .2, 9, HH, loc=(q * (W / 2 + .1), 0, HH / 2), bev=0) for q in (-1, 1)] + [box(dk, W, 9, .08, loc=(0, 0, HH + .04), bev=0)] + [box(wd, W, .18, .20, loc=(0, y, HH - .1), bev=.03) for y in (-1.8, 0, 1.8, 3.4)] + [box(wd, .18, 8, .20, loc=(x, 0, HH - .1), bev=.03) for x in (-2, 0, 2)]
    L += [box(wd, W, .10, .26, loc=(0, Y - .05, HH - .34), bev=.03), box(m["gold"], W, .03, .03, loc=(0, Y - .11, HH - .50), bev=.008)]
    # panelling under and beside the window
    L += [box(wd, W, .05, z0 + .18, loc=(0, Y - .02, (z0 + .18) / 2)), box(dk, W, .11, .07, loc=(0, Y - .05, z0 + .18)), box(dk, W, .09, .16, loc=(0, Y - .04, .08))] + [box(dk, .50, .03, .50, loc=(-3.1 + i * .62, Y - .05, .50)) for i in range(11)]; join(L); L = []
    join([box(m["red"], 3.6, 2.6, .014, loc=(-.1, .1, .008), bev=.004), box(m["quilt"], 3.3, 2.3, .018, loc=(-.1, .1, .009), bev=.004), box(m["red"], 2.9, 1.9, .022, loc=(-.1, .1, .010), bev=.004)] + [tube(m["gold"], [(-1.7, y, .02), (1.5, y, .02)], .012, n=6) for y in (-1.0, 1.2)])
    # tall window: frame, bars, deep sill, heavy curtains with tie-backs
    ln = m["linen"]; F = [box(ln, .10, .30, z1 - z0 + .1, loc=(wx + q * ww / 2, Y + .05, (z0 + z1) / 2)) for q in (-1, 1)] + [box(ln, ww + .3, .34, .10, loc=(wx, Y + .03, z1 + .04)), box(ln, ww + .4, .42, .08, loc=(wx, Y - .03, z0)), box(ln, .07, .07, z1 - z0, loc=(wx, Y + .10, (z0 + z1) / 2))]
    F += [box(ln, .028, .04, z1 - z0, loc=(wx + q * ww / 4, Y + .10, (z0 + z1) / 2), bev=.005) for q in (-1, 1)] + [box(ln, ww, .04, .028, loc=(wx, Y + .10, z), bev=.005) for z in (1.42, 2.08, 2.74)] + [ball(m["snow"], 1, None, (wx, Y + .22, z0 + .05), None, (ww / 2, .10, .06), n=20)]; join(F)
    for q in (-1, 1): patch(m["red"], lambda u, v, q=q: Vector((wx + q * (ww / 2 - .16 + (.52 - .24 * math.exp(-((v - .38) / .16) ** 2)) * u), Y - .16 - .05 * math.sin(u * 22), .06 + 3.55 * v)), 60, 24, thick=.014); tube(m["gold"], [(wx + q * (ww / 2 - .20), Y - .22, 1.42), (wx + q * (ww / 2 - .02), Y - .25, 1.37), (wx + q * (ww / 2 + .16), Y - .20, 1.45)], .028)
    patch(m["red"], lambda u, v: Vector((wx + lerp(-1.32, 1.32, u), Y - .24 - .03 * math.sin(u * 40), 3.62 - (.34 + .16 * abs(math.sin(u * pi * 3))) * v)), 90, 8, thick=.014); tube(m["brass"], [(wx - 1.42, Y - .20, 3.66), (wx + 1.42, Y - .20, 3.66)], .03)
    # bookcase wall on the left, with ladder
    bk = [mat("bk%d" % i, c, .6, vary=.4) for i, c in enumerate(((.30, .04, .03), (.05, .12, .09), (.06, .09, .22), (.35, .22, .07), (.16, .07, .04)))]
    for X in (-2.62, -1.28):
        L += [box(dk, 1.28, .05, 3.55, loc=(X, Y - .06, 1.80)), box(wd, 1.42, .46, .14, loc=(X, Y - .26, 3.62), bev=.03), box(wd, 1.36, .44, .74, loc=(X, Y - .26, .37))] + [box(wd, .07, .42, 3.55, loc=(X + q * .645, Y - .25, 1.80)) for q in (-1, 1)] + [box(dk, .54, .03, .50, loc=(X + q * .31, Y - .49, .38)) for q in (-1, 1)] + [ball(m["brass"], .02, None, (X + q * .06, Y - .51, .40), n=8) for q in (-1, 1)]
        for k, z in enumerate((.76, 1.22, 1.68, 2.14, 2.60, 3.06)):
            L.append(box(wd, 1.26, .40, .035, loc=(X, Y - .25, z))); x = X - .60
            while x < X + .54:
                w, h = r.uniform(.035, .078), r.uniform(.27, .38)
                if r.random() < .92: L += [box(r.choice(bk), w, .24, h, loc=(x + w / 2, Y - .27, z + .02 + h / 2), rot=(0, .13 if r.random() < .07 else 0, 0), bev=.007), box(m["gold"], w * .92, .004, .012, loc=(x + w / 2, Y - .392, z + h * .8), bev=0)]
                x += w + .003
    join(L); garland(m, [(-3.25 + 2.6 * k, Y - .52, 3.60 - .12 * abs(math.sin(k * pi * 4))) for k in np.linspace(0, 1, 30)], None, 70, .06)
    portrait(m, (2.55, Y - .06, 2.35), .85, 1.15)
    # globe, flagless coat stand, grandfather clock
    join([lathe(smoothprof([(.22, 0), (.20, .04), (.04, .10), (.035, .55), (.10, .62)], 4), wd, 20, loc=(2.35, 2.6, 0)), ball(mat("globe", (.10, .22, .30), .4, coat=.5, vary=1, vscale=2.2, col2=(.45, .33, .15)), .27, None, (2.35, 2.6, .92)), tube(m["brass"], [(2.35 + .31 * math.cos(a), 2.6, .92 + .31 * math.sin(a)) for a in np.linspace(-1.9, 1.9, 24)], .014)])
    # outside: snowy yard, trees, a lamp, the other wing of the school with lit windows
    snowground(m, 26, 14, (0, 11.2, .05), .10, n=60); [pine(m, None, (x, y, 0), h, i) for i, (x, y, h) in enumerate(((-1.2, 9.5, 3.6), (6.4, 9.5, 4.4), (7.6, 12, 5.5)))]; lamp(m, (1.95, 7.4, .05), 90)
    st = stone(); wing = [box(st, 14, .5, 7, loc=(0, 15, 3.4), bev=0), box(m["snow"], 14.4, 1.2, .3, loc=(0, 14.9, 7.0), bev=.1)]; join(wing)
    for i in range(7): [box(m["glow"], .8, .05, 1.1, loc=(-5.4 + i * 1.8, 14.72, z), bev=0) for z in (1.9, 4.4) if (i * 3 + int(z)) % 4]
    # two cadets sneaking past outside, whole bodies, one with a jug
    A, B2 = gang(2, hat="shako"), gang(1, hat="shako"); jg = jug(m, A.tor, (0, -.345, .06), None, .92)
    # desk
    tb = table(m, 2.1, .85, .80, (.12, -.10, 0)); candle(m, tb, (.70, .10, .80), .17); candle(m, tb, (.86, -.06, .80), .11); L = [box(m["paper"], .24, .32, .012, loc=(.52 + .01 * i, -.20, .806 + i * .012), rot=(0, 0, .2 + i * .13), bev=0) for i in range(5)]; join(L)
    ip = join([cyl(m["black"], .035, .06, loc=(0, 0, 0)), tube(ln, [(0, 0, .05), (.03, .02, .2), (.11, .04, .34)], .012, flat=.3, taper=lambda k: .4 + 1.4 * k * (1.4 - k))]); ip.location = (.86, -.30, .80)
    b = Char(**BOSS); ps = anim(empty()); join([box(m["paper"], .74, .010, .92, bev=.003), tube(dk, [(-.39, 0, .46), (.39, 0, .46)], .022), tube(dk, [(-.39, 0, -.46), (.39, 0, -.46)], .022)]).parent = ps
    ink, red = m["ink"], mat("inkred", (.42, .015, .012), .6); [text(t_, c, z_, ps, (0, -.009, y_), (pi / 2, 0, 0), "rye.ttf", .001) for t_, c, z_, y_ in (("BY ORDER", ink, .085, .33), ("NO", red, .27, .155), ("ALCOHOL", red, .150, -.055), ("NOT EVEN\nAT CHRISTMAS", ink, .072, -.255))]
    light("AREA", (-2.0, -2.4, 3.4), 175, (1, .72, .45), 1.2, target=(-.2, .4, 1.3)); light("AREA", (2.4, -1.0, 2.9), 45, (.5, .66, 1), .8, target=(0, .4, 1.4)); light("POINT", (.82, .02, 1.25), 14, (1, .60, .28), .1); light("AREA", (-1.6, 1.2, 4.2), 80, (1, .68, .38), 1.4, target=(-1.7, 3.4, 1.8)); light("POINT", (2.2, 2.0, 2.6), 26, (1, .62, .32), .3)
    light("SUN", (0, 0, 9), 1.0, (.42, .58, 1), .06, rot=(math.radians(-48), math.radians(22), 0)); light("AREA", (.2, 4.6, 3.3), 150, (.6, .74, 1), 1.2, target=(1.0, 6.2, .9)); cam = Cam(42, 4.0)
    def f(t):
        u = spring(t - .62, 2.2, 6); z = lerp(.62, 1.10, u); ps.location = (-.26, -.68 + .02 * math.sin(t * 2), z); ps.rotation_euler = (-.06 + .10 * (1 - u), 0, .03 * math.exp(-max(0, t - .62) * 4) * math.sin(t * 30))
        b.pose(loc=(-.26, .72, .16), lean=(.10 * u, 0, 0), head=(-.12 - .05 * u, 0, .10 * math.sin(t * 1.4)), look=(kf(t, (1.35, 0), (1.5, .45), (1.8, .45), (1.95, 0)), 0), brow=-1.0 + .5 * ss(1.35, 1.5, t), brang=.45, mouth="open" if .7 < t < 1.25 else "frown", mo=.7 + .3 * math.sin(t * 22), lid=blink(t, .3, 1.36), L=(.36, -.78, z - .66), R=(-.36, -.78, z - .66), gl="grip", gr="grip")
        for i, c in enumerate((A, B2)):
            a = 2 * pi * 1.6 * t + i * 2; x = lerp(-.55, 2.1, clamp(t / 2.15)) - i * .92; w = walk(t, 1.6, .16, .15, i * 2)
            c.pose(loc=(x, 5.9 + i * .35, .16), rz=1.45, lean=(.16, .05 * math.sin(a), 0), head=(-.05, 0, kf(t, (.6, 0), (1.0, -1.0), (1.7, -1.0), (2.0, 0))), look=(kf(t, (.6, 0), (1.0, -.3)), 0), brow=.8, brang=-.3, mouth="grin" if i == 0 else "wavy", mo=.8, L=(.15, -.40, .15) if i == 0 else (.28, -.30, .30), R=(-.15, -.42, .12) if i == 0 else (-.28, -.30, .30), gl="grip", gr="grip", **w)
        k = ss(0, 2.2, t); cam.at(vl((.42, -4.30, 1.62), (.16, -3.75, 1.60), k), vl((.06, 0, 1.52), (.10, 0, 1.55), k), (-.26, -.1, 1.4), t=t, shake=.02 * math.exp(-max(0, t - .7) * 7) * (t > .7))
    return f

# ---------------------------------------------------------------- 4  the smugglers
def s_smug():
    m = M(); moonsky(); b = yard(m, 5, 3, dark={(0, 1), (3, 2), (1, 0)}); nightlight(1.5); fp = [(-.55 + .5 * math.sin(i * .6) * .2 + (.1 if i % 2 else -.1), -1.2 - i * .36, .10, .07) for i in range(14)]
    snowground(m, 26, 22, (0, -8, 0), .16, n=150); moon((-3.4, 34, 19), 1.7)
    for i, (x, y, h) in enumerate(((-3.6, -3.2, 3.6), (-4.6, -.8, 4.8), (4.2, -1.6, 4.2), (3.3, -4.6, 2.6), (-2.7, -6.6, 1.9))): pine(m, None, (x, y, -.05), h, i)
    lamp(m, (-1.75, -4.4, 0), 70)
    # sentry box and sleeping sentry
    sb = empty(None, (2.0, -4.0, .02), (0, 0, -.45)); wd = mat("doorp", (.055, .10, .085), .5, coat=.2, bump=(20, .2)); join([box(wd, 1.22, .06, 2.1, loc=(0, .50, 1.05)), box(wd, .06, 1.0, 2.1, loc=(-.60, 0, 1.05)), box(wd, .06, 1.0, 2.1, loc=(.60, 0, 1.05)), box(m["linen"], .97, .87, .10, loc=(0, 0, 1.2)) if 0 else box(m["dark"], 1.26, 1.05, .06, loc=(0, 0, .03)), lathe([(.96, 2.08), (.92, 2.14), (.03, 2.70)], m["dark"], 4, rot=(0, 0, pi / 4), smooth=False), lathe([(.94, 2.15), (.88, 2.22), (.0, 2.78)], m["snow"], 4, rot=(0, 0, pi / 4), smooth=False)]).parent = sb
    z = gang(5, hat="shako", tall=.80); z.root.parent = sb; mk = empty(sb, (-.42, -.44, .06), (0, 0, 0)); join([cyl(m["wood"], .025, 1.35, n=12), cyl(m["iron"], .014, .55, loc=(0, 0, 1.3), n=10), box(m["wood"], .05, .12, .30, loc=(0, .02, .15))]).parent = mk
    D = Char(**{**DAVIS, "hat": None}); cs = [gang(2, hat="shako"), D, gang(1, hat="shako"), gang(0)]; J = [jug(m, c.tor, (0, -.345, .06), (0, 0, 0), .92) for c in cs]; lan = anim(empty()); join([lathe([(.05, 0), (.055, .01), (.05, .02)], m["brass"], 16), lathe([(.055, .15), (.03, .19), (.01, .21)], m["brass"], 16)] + [tube(m["brass"], [(.045 * math.cos(a), .045 * math.sin(a), .01), (.045 * math.cos(a), .045 * math.sin(a), .16)], .004, n=6) for a in np.arange(0, 6.2, pi / 2)] + [ball(m["flame"], 1, None, (0, 0, .08), None, (.014, .014, .032), n=10)]).parent = lan; lan.parent = cs[0].tor; lan.location = (.33, -.30, .05); light("POINT", (0, 0, .09), 16, (1, .56, .22), .05, parent=lan)
    light("AREA", (-2.6, -10.2, 3.0), 90, (.50, .66, 1), 1.5, target=(-.2, -6, 1)); cam = Cam(40, 2.8)
    def f(t):
        silh(b, t)
        for i, c in enumerate(cs):
            w = walk(t, 1.35, .15, .17, i * 1.9); y = -6.9 + i * 1.0 - t * .42; x = (-.62, .42, -.12, .72)[i]; hush = i == 0
            nod = 2 * pi * 1.35 * t + i * 1.9
            c.pose(loc=(x, y, .02), rz=.08 * math.sin(i), lean=(.16 + .03 * math.sin(nod * 2), .07 * math.sin(nod), 0), head=(-.10, -.06 * math.sin(nod), kf(t, (.3 + i * .1, 0), (.8 + i * .1, .5), (1.7 + i * .1, .5), (2.2, -.1))), look=(kf(t, (.2 + i * .1, 0), (.5 + i * .1, .5), (1.7 + i * .1, .4), (2.0, -.3), (2.7, 0)), 0), brow=.7, brang=-.25, lid=blink(t, .9 + i * .5, 2.6 + i * .2), mouth=("o", "grin", "wavy", "smile")[i], mo=.8, L=(.15, -.40, .15) if not hush else (.33, -.34, .30), R=(-.15, -.42, .12), gl="grip", sway=.12 * math.sin(nod), **w)
        br = math.sin(t * 2.6); z.pose(loc=(.06, .04, .06), lean=(.05 + .02 * br, .07, 0), head=(.34 + .05 * br, .14, 0), lid=1, brow=.1, mouth="o", mo=.6 + .3 * br, R=(-.30, -.36, .42), gr="grip")
        cam.at((-.05 + .1 * t, -12.3 - .30 * t, 2.35 + .05 * t), (.16, -6.4 - .3 * t, 1.20), (-.3, -7.2 - .42 * t, 1.2), t=t)
    return f

# ---------------------------------------------------------------- 5  the captain in the corridor
def s_hall():
    m = M(); world((.02, .03, .06), 1); g = room(m, 9.0, 3.2, 3.8, door=.62, win=-1.35, bunk=False, fire=False); bpy.data.objects.remove(g["hall"])
    y = 1.6
    gl = mat("leak", (1, .55, .18), emit=16)
    for q in ((.62, .03, .98, .015), ): box(gl, q[2], .03, .022, loc=(.62, y - .05, .016), bev=0)
    for sd in (-1, 1): box(gl, .014, .02, 2.08, loc=(.62 + sd * .497, y - .005, 1.05), bev=0)
    box(gl, .98, .02, .014, loc=(.62, y - .005, 2.112), bev=0); lk = light("AREA", (.62, y - .12, .05), 13, (1, .5, .16), .9, rot=(-pi / 2 - .5, 0, 0), sizey=.05)
    portrait(m, (1.75, y - .05, 1.75), .5, .68); nm = text("ROOM 5", m["brass"], .085, g["door"], (.5, -.05, 1.90), (pi / 2, 0, 0), "rye.ttf", .004)
    wreath(m, .17, g["door"], (.5, -.06, 1.55)); L = [box(m["dark"], .5, .36, .05, loc=(-.35, 1.36, .82)), box(m["wood"], .06, .3, .8, loc=(-.55, 1.36, .4)), box(m["wood"], .06, .3, .8, loc=(-.15, 1.36, .4))]; join(L); candle(m, None, (-.36, 1.34, .845), .12)
    c = Char(**CAPT); cd = candle(m, None, None, .13); anim(cd); pl = light("POINT", (0, 0, 0), 26, (1, .56, .22), .05); anim(pl)
    light("AREA", (-2.4, -.4, 2.4), 24, (.40, .58, 1), .8, target=(-.2, .6, 1.2)); light("AREA", (.9, -1.8, 2.1), 30, (1, .72, .48), 1, target=(.1, .9, 1.4)); cam = Cam(46, 2.6)
    dust = [(anim(ball(m["paper"], .012, n=6)), i) for i in range(10)]
    def f(t):
        k = ss(0, 1.15, t); e = ss(1.15, 1.55, t); x = lerp(-1.25, .06, k); mv = 1 - ss(1.0, 1.2, t); w = walk(t, 1.7, .17 * mv + .001, .09 * mv + .001)
        th = .5 + .5 * math.sin(t * 11); jol = max(0, math.sin(t * 13)) ** 4; g["door"].rotation_euler = (0, 0, 0); g["door"].location.y = 1.58 - .014 * jol * (t > .3)
        rz = lerp(1.25, .75, e); c.pose(loc=(x, .80 + .30 * e, 0), rz=rz, lean=(.05 + .05 * e, -.18 * e, 0), head=(0, -.30 * e, lerp(-.35, -.55, e)), look=(kf(t, (1.2, .1), (1.5, .55), (1.95, .55), (2.15, -.55)), 0), lid=kf(t, (1.3, .15), (1.5, .5), (1.95, .5), (2.1, -.0)) + blink(t, .6), brow=kf(t, (1.2, -.3), (1.6, .6), (2.0, .4), (2.15, 1.4)), brang=.1, mouth="flat" if t < 2.1 else "o", mo=.8, R=(-.32, -.40, .22), gr="grip", L=lerp3((.30, -.1, .05), (.44, -.06, .60), e), **w)
        hold(c, "R", cd, 0, (0, 0, -.06)); pl.location = Vector(cd.location) + Vector((0, -.05, .24)); pl.data.energy = 7
        for o, i in dust: q = (t * .9 + i * .37) % 1.0; o.location = (.2 + i * .09, y - .16 - .02 * i, 2.1 - 1.2 * q * q); s_ = (1 if t > .4 else 0) * (q < .95) * .9; o.scale = (s_ * .012,) * 3
        cam.at(vl((-.75, -2.7, 1.42), (.10, -2.1, 1.50), ss(0, 2.3, t)), vl((-.30, 1.0, 1.22), (.24, 1.1, 1.34), ss(.1, 1.7, t)), Vector((x, .9, 1.4)), t=t)
    return f
def lerp3(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))

# ---------------------------------------------------------------- 6  "The captain's coming!"  (one take)
def partyroom(m, table_at=(-.62, .72, 0), dress=True, **k):
    world((.03, .04, .07), 1); g = bighall(m, **k); tb = table(m, loc=table_at)
    if dress: dress_table(m, tb)
    light("AREA", (-.6, -2.8, 3.4), 85, (1, .74, .48), 1.5, target=(0, .3, 1.0)); light("AREA", (2.6, -1.4, 2.9), 45, (.48, .64, 1), .9, target=(0, .2, 1.2)); light("POINT", (table_at[0], table_at[1], 1.40), 16, (1, .60, .26), .15)
    # second long table with benches behind, crates and a barrel by the columns
    t2 = table(m, 2.3, .8, .78, (-1.75, 2.55, 0)); [mug(m, t2, (x, .1 * (-1) ** i, .78), (0, 0, i), 1.3) for i, x in enumerate((-.8, -.3, .35, .8))]; candle(m, t2, (.02, 0, .78), .15)
    br = lathe(smoothprof([(.24, 0), (.30, .25), (.31, .42), (.30, .58), (.24, .84)], 4), m["wood"], 28, loc=(2.25, 2.35, 0)); [lathe([(q, z), (q + .012, z + .03), (q, z + .06)], m["iron"], 28, loc=(2.25, 2.35, 0), cap=False) for q, z in ((.27, .08), (.31, .30), (.305, .52), (.265, .70))]
    return g, tb
def s_burst():
    m = M(); g, tb = partyroom(m, crowd=(-1.95, -.95, .72, 1.75), table_at=(-.74, .72, 0)); O = 14.8; D = Char(**DAVIS); C = Char(**CAPT); cd = anim(candle(m, None, None, .13)); pl = anim(light("POINT", (0, 0, 0), 9, (1, .58, .24), .05))
    G = [(gang(0), (-1.98, .62, 0), .75, "R"), (gang(1), (-1.24, 1.66, 0), .30, "R"), (gang(2), (-.40, 1.74, 0), -.05, "R"), (gang(4), (.46, 1.22, 0), -.45, "R"), (gang(5), (2.55, 1.00, 0), -.75, "R"), (gang(3), (-1.72, -.30, 0), .85, "L")]; Mg = [anim(mug(m)) for _ in G]
    cam = Cam(38, 2.8); path = [(1.40, 5.9), (1.38, 4.2), (1.46, 2.4), (1.30, .55), (.40, -.72)]; P = [Vector((*p, 0)) for p in path]
    def along(k): k = clamp(k) * (len(P) - 1); i = min(int(k), len(P) - 2); a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]; u = k - i; return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    def f(t):
        T = t + O; fireanim(g, t); g["door"].rotation_euler = (0, 0, (-1.95 * spring(T - 15.36, 1.6, 7)) if T > 15.36 else 0); galanim(g, t, 1 - ss(15.5, 15.8, T)); g["chand"].rotation_euler = (.03 * math.sin(t * 1.7), .02 * math.sin(t * 1.3), 0)
        run = clamp((T - 15.42) / 1.56); run = run + (0 if run in (0, 1) else .06 * math.sin(run * pi)); p = along(run); mv = 1 - ss(16.84, 16.99, T); w = walk(t, 3.1, .27 * mv + .001, .17 * mv + .001)
        sh = ss(16.92, 17.06, T) * (1 - ss(18.42, 18.58, T)); word = .55 * math.sin(clamp((T - 17.05) / .26) * pi) + .85 * math.sin(clamp((T - 17.33) / .34) * pi) + .5 * math.sin(clamp((T - 17.65) / .22) * pi) + 1.0 * ss(17.88, 17.98, T) * (1 - ss(18.28, 18.44, T))
        pant = math.sin(t * 13) * (1 - ss(19.2, 19.7, T)) * ss(18.4, 18.55, T); turn = ss(19.70, 20.35, T); real = ss(18.7, 18.9, T)
        D.pose(loc=(p.x, p.y, 0), rz=lerp(-.10, 0, mv) if run > .5 else -.15, lean=(.22 * mv + .10 * sh, .05 * math.sin(t * 16) * mv, 0), head=(-.16 * sh - .05 * turn, 0, lerp(.12 * math.sin(t * 9) * sh, -.92, turn)), look=(kf(T, (18.70, 0), (18.88, -.55), (19.65, -.5), (20.3, -.42)), kf(T, (20.3, 0), (20.6, .16))), brow=.6 + .7 * sh + .5 * turn, brang=-.35, lid=blink(T, 18.62, 19.35, 20.95), mouth="open" if mv > .5 or (sh > .5) else ("grin" if T < 18.85 else ("wavy" if T < 21.05 else "grin")), mo=(.55 + .2 * math.sin(t * 20) if mv > .5 else .18 + word * 1.0) if (mv > .5 or sh > .5) else (.8 if T < 18.85 else .55 * ss(21.05, 21.2, T) + .2), squash=1 + .02 * pant + .03 * sh,
               L=lerp3(lerp3((.34, -.20 - .16 * math.sin(t * 16), .28), (.33, -.05, .10), 1 - mv), (.42, -.18, .84 + .05 * math.sin(t * 24)), sh), R=lerp3(lerp3((-.34, -.20 + .16 * math.sin(t * 16), .28), (-.32, -.05, .10), 1 - mv), (-.40, -.16, .80 + .05 * math.sin(t * 24 + 1)), sh), sway=.6 * mv + .05 * math.sin(t * 3), **w)
        bl = blink(T, 20.1) + blink(T, 21.6); C.pose(loc=(-.60, -.64, 0) if T > 17.4 else (-6, -.64, 0), rz=.10, head=(.05, 0, .55 + .05 * ss(19.5, 20.0, T)), look=(.36, -.02), lid=clamp(.42 + bl), brow=-.25, brow2=kf(T, (20.7, -.25), (20.95, 1.35)), mouth="flat", L=(.24, -.40, .36), gl="grip", R=(-.28, .10, .02), squash=1 + .008 * math.sin(t * 2)); hold(C, "L", cd, 0, (0, 0, -.06)); pl.location = Vector(cd.location) + Vector((0, -.06, .24))
        fr = ss(17.3, 17.6, T) if T < 18.9 else 1  # party freezes: everyone already sees the captain
        for i, ((ch, loc, rz, s), mm) in enumerate(zip(G, Mg)):
            u = (.5 + .5 * math.sin(t * 7 + i * 1.8)) * (1 - ss(15.4, 15.7, T)); o = "R" if s == "L" else "L"; sd = 1 if s == "L" else -1; to = math.atan2(-.5 - loc[0], -( -.64 - loc[1])) - rz; to = clamp(to, -.8, .8)
            ch.pose(loc=loc, rz=rz, lean=(.02, .07 * math.sin(t * 7 + i) * (1 - ss(15.4, 15.7, T)), 0), head=(-.12 * u, .10 * math.sin(t * 5 + i) * (T < 15.5), to * ss(15.5, 15.9, T)), look=(0, 0), lid=.28 * (T < 15.6) + blink(T, 19.6 + i * .43, 21.3 + i * .21), brow=.3 + .9 * ss(15.5, 15.8, T), brang=-.3, mouth=("grin" if i % 2 else "open") if T < 15.6 else ("o", "wavy", "flat", "o", "wavy", "o")[i], mo=.6 + .4 * u, **{s: (sd * .47, -.26, .40 + .14 * u), "g" + s.lower(): "grip", o: (-sd * .30, -.10, .06 + .2 * u)}); hold(ch, s, mm, (.0 if i != 3 else .9 * ss(17.6, 19.2, T)))
        k1, k2, k3 = ss(15.3, 17.0, T), ss(18.45, 19.2, T), ss(19.7, 22.0, T); pos = lerp3(lerp3((-.12, -2.9, 1.75), (.40, -2.12, 1.38), k1), (-.09, -2.72, 1.36), k2); pos = lerp3(pos, (-.09, -2.50, 1.40), k3); tg = lerp3(lerp3((.10, 1.0, 1.42), (.37, -.72, 1.42), k1), (-.09, -.66, 1.32), k2)
        fo = ss(15.15, 15.5, T) * (1 - ss(16.45, 16.95, T)); tg = lerp3(tg, (p.x * .92, p.y, 1.22), fo); pos = lerp3(pos, (1.15, -2.95, 1.50), fo)
        cam.at(pos, tg, lerp3((.3, .9, 1.2), (.36, -.98, 1.4), ss(15.9, 16.9, T)) if T < 18.5 else (-.09, -.95, 1.4), shake=.035 * math.exp(-max(0, T - 15.5) * 5) * (T > 15.5) + .012 * sh, t=t)
    return f

# ---------------------------------------------------------------- 7  riot inside
def s_riot():
    m = M(); g, tb = partyroom(m, (-.78, 1.10, 0), dress=False, chand=(.74, 2.25), crowd=(-2.35, -1.30, -.25, 1.80)); g["door"].rotation_euler = (0, 0, -1.8); light("AREA", (.8, -3.8, 2.8), 55, (1, .70, .42), 1.4, target=(0, .4, 1.1)); candle(m, tb, (-.66, .24, .78), .13); jug(m, tb, (.62, .22, .78), None, .85)
    A, P1, P2, S, E = gang(0, tall=.88), gang(1), gang(2, seed=13), gang(4), gang(3); C = Char(**CAPT); rs = random.Random(6)
    ch = [chair(m) for _ in range(2)]; pw = anim(box(m["linen"], .50, .18, .34, bev=.08, seg=4)); mg = [anim(mug(m)) for _ in range(2)]; jj = anim(jug(m)); 
    # the overturned table the captain hides behind: its top faces us, legs point back
    bt = table(m, 1.15, .78, .70, (-.28, -.62, .40)); bt.rotation_euler = (pi / 2, 0, 0)
    fe = [(anim(ball(m["linen"], 1, None, None, None, (.028, .008, .012), n=8)), Vector((rs.uniform(-1.6, 1.6), rs.uniform(-1.7, 1.2), rs.uniform(.8, 3.2))), rs.uniform(0, 6)) for _ in range(80)]; sp = [(anim(ball(m["cream"], .016 + .008 * (i % 3), n=10)), Vector((rs.uniform(1.4, 2.6), rs.uniform(-.2, .1), rs.uniform(1.0, 2.6))), rs.uniform(0, .5)) for i in range(16)]
    broke = [box(m["wood"], .05, .05, .42, loc=(.95, -1.35, .03), rot=(0, pi / 2, .5)), box(m["woody"], .40, .38, .04, loc=(.75, -1.75, .025), rot=(0, 0, .7))]; cam = Cam(32, 4)
    def f(t):
        fireanim(g, t); q = 2 * pi * 1.9 * t; j = abs(math.sin(q))
        # dancing on the table
        A.pose(loc=(-.72, 1.12, .78 + .11 * j), rz=.25 * math.sin(q * .5), hz=-.05 * (1 - j), lean=(0, .10 * math.sin(q), 0), head=(-.10 * j, .12 * math.sin(q), .15 * math.sin(q * .5)), L=(.46, -.10, .80 + .08 * j), R=(-.46, -.10, .80 - .08 * j), gl="grip", mouth="open", mo=.75 + .25 * j, brow=1, brang=-.3, lid=.12, fL=(.15, 0, .07 * max(0, math.sin(q))), fR=(-.15, 0, .07 * max(0, -math.sin(q)))); hold(A, "L", mg[0], .2 * math.sin(q))
        # pillow fight: wind up, hit, recoil, once every .8 s
        ph = (t / .8) % 1; hit = ss(.38, .52, ph) * (1 - ss(.62, .98, ph)); im = math.exp(-max(0, ph - .52) * 9) * (ph > .52); r1, r2 = pi / 2 - .30, -pi / 2 + .30
        P1.pose(loc=(-.02, .20, 0), rz=r1, lean=(-.12 + .34 * hit, 0, 0), twist=.25 * (1 - hit), head=(-.05, 0, -.2), look=(-.2, 0), L=(.17, -.36 - .06 * hit, .66 - .16 * hit), R=(-.17, -.36 - .06 * hit, .66 - .16 * hit), gl="grip", gr="grip", mouth="grin" if hit < .5 else "open", mo=.9, brow=-.5, brang=.45, lid=.1)
        pv = wm(P1.tor) @ Vector((0, -.60 - .02 * hit, .84 - .20 * hit)); pw.location = pv; pw.rotation_euler = (-.7 + 1.1 * hit, 0, r1)
        P2.pose(loc=(1.18 + .05 * im, .26, 0), rz=r2, lean=(-.05 - .30 * im, 0, 0), head=(-.30 * im, .25 * im, .2), look=(.2, 0), L=(.36, -.20 - .1 * im, .20 + .45 * im), R=(-.36, -.20 - .1 * im, .20 + .45 * im), mouth="o" if im > .25 else "wavy", mo=.9, brow=.6 + .7 * im, brang=-.4, lid=.9 * (im > .6), fL=(.12, .10 * im, 0), fR=(-.12, 0, 0))
        # swinging from the ceiling beam
        sw = .34 * math.sin(t * 2.6 + .6); S.pose(loc=(0, 0, 0), rz=0, L=(.24, -.02, .86), R=(-.24, -.02, .86), pL=(1, .2, 0), pR=(-1, .2, 0), gl="grip", gr="grip", head=(.10, 0, .2 * math.sin(t * 3)), mouth="open", mo=.9, brow=1.1, brang=-.3, fL=(.13, -.10 + .20 * sw, .10, -.5), fR=(-.13, .06 - .20 * sw, .06, -.3), lid=.08)
        g["chand"].rotation_euler = (sw, 0, 0); Rm = Euler((sw, 0, 0)).to_matrix(); piv = Vector((.74, 2.25, 5.45)) + Rm @ Vector((0, -.62, -2.35)); S.root.rotation_euler = (sw, 0, 0); S.root.location = piv - Rm @ Vector((0, -.02, (.62 + .86) * 1.05))
        # cheering by the fire
        k2 = abs(math.sin(q + 1)); E.pose(loc=(-1.50, -.05, .10 * k2), rz=.7, L=(.50, -.22, .52 + .10 * k2), R=(-.46, -.14, .62), gl="grip", mouth="grin", brow=.9, lid=.2, head=(0, .12 * math.sin(q + 1), 0)); hold(E, "L", mg[1], .3 * math.sin(q))
        # captain behind the barricade: up, look left, right, a jug flies over, duck
        up = spring(t - .20, 1.5, 5) * (1 - ss(1.42, 1.54, t)) + spring(t - 2.0, 1.6, 6) * (t > 2.0) * .85; C.pose(loc=(-.28, -.70, -1.18 + .32 * up), look=(kf(t, (.4, 0), (.6, -.5), (.95, -.5), (1.1, .5), (1.4, .5), (2.1, 0)), .1), head=(.05, 0, kf(t, (.4, 0), (.65, .22), (.95, .22), (1.15, -.22), (2.0, 0))), lid=.05 + blink(t, .88, 2.45), brow=.6, brang=-.4, mouth="flat", L=(.20, -.05, .10), R=(-.20, -.05, .10))
        tumble(jj, t, 1.18, (-2.3, -1.72, 1.35), (3.4, 0, 2.2), (1.0, 5, 0), floor=.12, rest=(pi / 2, 0, .3)); tumble(ch[0], t, .10, (2.2, -1.95, 1.0), (-3.2, 0, 3.0), (.6, -4.5, .5), floor=.17, rest=(-pi / 2, 0, .8)); tumble(ch[1], t, 1.75, (-3.2, -1.0, 1.9), (3.4, -.35, 2.6), (1, 4, 1), floor=.17, rest=(-pi / 2, 0, .2))
        for o, p, a in fe: o.location = (p.x + .22 * math.sin(t * 1.7 + a), p.y + .1 * math.sin(t * 1.1 + a), max(.02, p.z - .42 * t + .06 * math.sin(t * 3 + a))); o.rotation_euler = (math.sin(t * 2 + a), math.sin(t * 1.6 + a * 2) * 1.2, a + t)
        for o, v, d in sp: k = t - 1.25 - d; q_ = Vector((-1.9, -1.72, 1.7)) + v * max(0, k) + Vector((0, 0, -4.9 * max(0, k) ** 2)); o.location = q_; o.scale = (1, 1, 1) if k > 0 and q_.z > .03 else (0, 0, 0)
        galanim(g, t); k = ss(0, 2.9, t); cam.at(lerp3((-.35, -5.1, 1.55), (.26, -4.55, 1.35), k), lerp3((-.05, .3, 1.72), (.10, .2, 1.62), k), (0, -.2, 1.2), t=t, shake=.035, roll=.045 * math.sin(t * 2.3))
    return f

# ---------------------------------------------------------------- 8  riot outside
def s_smash():
    m = M(); moonsky(); O = 25.6; seq = [(3, 2), (1, 1), (0, 2), (2, 2), (4, 1), (1, 3), (3, 0), (4, 3), (0, 0), (3, 3)]; Ts = [.12, .42, .72, .98, 1.2, 1.42, 1.62, 1.86, 2.1, 2.3]
    b = yard(m, broken=set(seq), clear={(1, 1), (3, 2)}, dark={(2, 3)}); nightlight(1.5); snowground(m, 34, 30, (0, -13, 0), .2); B = b["root"]
    for i, (x, y, h) in enumerate(((-5.6, .5, 4.6), (5.4, 1.4, 5.2), (-4.6, -3.6, 3.0), (4.9, -3.0, 2.7))): pine(m, None, (x, y, -.05), h, i)
    lamp(m, (-2.7, -3.0, 0), 45); hd = snowman(m, (1.15, -6.0, .02)); W = []
    for i, (w, T) in enumerate(zip(seq, Ts)):
        c = Vector(((w[0] - 2) * 1.45, .06, w[1] * 1.75 + 1.0)); wi = anim(window(m, .74, 1.02, B, c, None, None, True)); W.append((wi, T, Shards(m, c, T, 22, seed=i, floor=.05)))
    obj = [chair(m), chair(m), anim(jug(m)), anim(box(m["linen"], .5, .18, .36, bev=.08, seg=4)), chair(m), anim(portrait(m, None, .5, .66)), anim(mug(m, scale=1)), anim(box(m["quilt"], .6, .2, .5, bev=.08, seg=4)), chair(m), anim(jug(m))]; rs = random.Random(9); V = [((rs.uniform(-.9, .9), rs.uniform(-5.4, -3.2), rs.uniform(1.6, 3.2)), (rs.uniform(-6, 6), rs.uniform(-5, 5), rs.uniform(-3, 3))) for _ in obj]
    gd = [gang(3), gang(0)]; [setattr(c.root, 'parent', B) for c in gd]; pfs = [Puff(m, 12, i) for i in range(10)]; HE = b["H"]; cap = anim(empty(B, (0, 0, 0))); roofsnow = [(anim(ball(m["snow"], .10 + .06 * (i % 3), n=10)), rs.uniform(-3.8, 3.8), rs.uniform(1.5, 2.9)) for i in range(26)]; cam = Cam(33, 5.6)
    def f(t):
        silh(b, t, 1.9); sh = ss(.7, 1.4, t); B.rotation_euler = (.012 * sh * math.sin(t * 27), sh * (.055 * math.sin(t * 7.5) + .014 * math.sin(t * 31)), 0); B.scale = (1 + .012 * sh * math.sin(t * 15), 1, 1 - .018 * sh * math.sin(t * 15))
        for i, ((wi, T, sh_), o, (v, w), q) in enumerate(zip(W, obj, V, seq)):
            show(wi, t < T); sh_(t); ld = tumble(o, t, T, ((q[0] - 2) * 1.45, -.45, q[1] * 1.75 + .95), v, w, floor=.17, rest=(-pi / 2, 0, i * .7)); pfs[i](t, ld or 99, (o.location.x, o.location.y, .08) if ld and t >= ld else (0, -4, .08))
        # two cadets climb onto the sill and yell out of the emptied frames
        for i, (c, q, T) in enumerate(zip(gd, ((1, 1), (3, 2)), (.62, .34))):
            a = t * 15 + i * 2; leaner(c, (q[0] - 2) * 1.45, q[1] * 1.75 + 1.0, ss(T, T + .35, t), t, .76, "open", .75 + .25 * math.sin(a * 1.4)); c.root.scale = (.76,) * 3 if t > T - .12 else (0, 0, 0)
        d = clamp((t - 2.05) / .55); b["door"].rotation_euler = (1.45 * d * d, 0, 0) if d < 1 else (1.45, 0, 0)
        for o, x, T in roofsnow: k = t - T + .6; o.location = (x, -.42 - .35 * max(0, k), HE + .1 - 4.9 * max(0, k) ** 2); o.scale = (1, 1, .8) if k > 0 and o.location.z > .05 else (0, 0, 0)
        hd.rotation_euler = (-.32, 0, kf(t, (.1, -.5), (.5, .5), (.9, -.7), (1.3, .2), (1.7, .6), (2.3, 0), (2.8, 0)) if t < 2.9 else 0); hd.location.z = 1.33 + .03 * sh * math.sin(t * 40)
        cam.at(lerp3((-.1, -11.2, 1.7), (.1, -12.6, 1.5), ss(0, 3.4, t)), (0.05, 0, 4.05), (0, -1, 3), shake=.05 + .06 * sh, t=t, roll=.02 * math.sin(t * 5))
    return f

# ---------------------------------------------------------------- 9  the morning after
def dawnlight():
    moonsky(False, (.16, .28, .55), (.95, .50, .34), (.62, .46, .55)); light("SUN", (0, 0, 9), 3.0, (1, .62, .38), .03, rot=(math.radians(66), 0, math.radians(58))); light("AREA", (-3.4, -9.5, 4), 160, (.55, .68, 1), 3, target=(0, -4, 1))
def s_morning():
    m = M(); dawnlight(); m["glow"] = mat("dimglow", (.05, .035, .03), .8); br = {(3, 2), (1, 1), (0, 2), (2, 2), (4, 1), (3, 0), (1, 0), (2, 1)}; b = yard(m, 5, 3, dawn=True, broken=br, dark=set(), pane="night", sil=False); b["door"].rotation_euler = (1.5, 0, 0)
    snowground(m, 26, 22, (0, -8, 0), .16, n=140); [pine(m, None, (x, y, -.05), h, i) for i, (x, y, h) in enumerate(((-4.2, -2.0, 3.8), (-5.2, .6, 5.0), (4.3, -1.6, 4.0), (3.3, -5.2, 2.2)))]
    for i, (x, y, r) in enumerate(((-1.35, -3.4, (1.6, .3, .5)), (1.7, -4.3, (1.2, 1.5, 0)), (1.15, -2.2, (3.0, .2, 1)))): c = chair(m, None, (x, y, .30), r)
    jug(m, None, (-1.15, -5.6, .10), (1.45, 0, .7)); mug(m, None, (.95, -6.1, .06), (1.5, .2, .4), 1.1); portrait(m, (1.25, -3.2, .30), .5, .66, (-.5, .3, .4)); smk = mat("smoke", (.16, .13, .14), 1)
    S = [(anim(ball(smk, 1, n=14, fn=lambda p: p * (1 + .3 * noise.noise(p * 2.2)))), i) for i in range(12)]
    k_ = dict(bare=True, belts=False, drunk=.95, blood=.6, lids=.35); G = [gang(4, **k_), gang(1, **k_), gang(2, **k_), gang(0, **k_), gang(3, **k_)]; mm = anim(mug(m)); cam = Cam(42, 3.2); bk = anim(box(m["quilt"], .02, .02, .02))
    def f(t):
        for i, c in enumerate(G):
            a = 2 * pi * .85 * t + i * 2.1; w = walk(t, .85, .13, .12, i * 2.1); y = -5.9 + i * .86 - .55 * t; y = min(y, -.75) if i > 3 else y; x = (-.42, .40, -.22, .50, .05)[i] + .14 * math.sin(a * .5)
            c.pose(loc=(x, y, .02 if y < -1.1 else .22), rz=.22 * math.sin(a * .5 + i), lean=(.10 + .10 * math.sin(a), .20 * math.sin(a * .5 + 1), 0), head=(.10 + .12 * math.sin(a * .5), .28 * math.sin(a * .5 + 2), .2 * math.sin(a * .3)), look=(.35 * math.sin(a * .5), .1), lid=.45 + .15 * math.sin(a * .7), lidl=.62, brow=.4, brow2=-.3, brang=-.35, mouth=("wavy", "open", "o", "smile", "wavy")[i], mo=.55, squash=1 - .02 * math.sin(a * 2), L=((.40, -.20, .40), (.35, .0, .95), (.34, -.3, .3), (.33, -.2, .6), (.5, -.1, .5))[i], R=((-.48, -.02, .46 + .1 * math.sin(a)), (-.40, -.12, .2), (-.12, -.30, .96), (-.5, 0, .45), (-.5, -.1, .5))[i], gl="grip" if i in (0, 3) else "open", **w)
        hold(G[0], "L", mm, .25 + .2 * math.sin(t * 5))
        for o, i in S: q = (t * .16 + i / 12) % 1; o.location = (-2.0 + 1.4 * q + .1 * math.sin(i), 1.2, 7.8 + 3.6 * q); o.scale = (.15 + .5 * q,) * 3
        cam.at((-.10 + .05 * t, -10.7 + .1 * t, 1.25), (.0, -5.6, 1.36), Vector((-.1, -6.0 - .55 * t, 1.3)), t=t, roll=.035 * math.sin(t * 1.7))
    return f

def s_feet():
    m = M(); dawnlight(); snowground(m, 9, 9, (0, -1, 0), .05, n=150, path=[(-.42, .06, .16, .035), (-.12, .0, .16, .035), (.30, .1, .16, .035), (.62, .06, .16, .035)]); b = yard(m, 5, 2, dawn=True, pane="night", sil=False, hills=False); b["root"].location = (0, 7, 0)
    k_ = dict(bare=True, belts=False, strands_n=200); G = [gang(4, **k_), gang(1, **{**k_, "tone": (.62, .40, .42)})]; mg = mug(m, None, (.02, -.42, .045), (1.45, .3, .9), 1.0); sp = ball(m["cream"], 1, None, (-.04, -.62, .012), None, (.13, .09, .016), n=20); cam = Cam(74, 4)
    ic = [ball(m["glass"], .012, None, (-.3 + .1 * i, -.3 - .05 * (i % 3), .02), n=6) for i in range(7)]
    def f(t):
        for i, c in enumerate(G):
            a = t * 9 + i * 2; st = ss(.05 + .1 * i, .35 + .1 * i, t); hop = max(0, math.sin(a)); hop2 = max(0, math.sin(a + pi)); on = ss(.4, .5, t)
            c.pose(loc=(-.27 + .74 * i, .12, 0), rz=.05 - .1 * i, lean=(0, .05 * math.sin(a * .5), 0), fL=(.14, -.02, .10 * hop * on + .25 * (1 - st), -.35 * hop * on - .25 * (1 - st)), fR=(-.14, .02, .10 * hop2 * on, -.35 * hop2 * on))
        cam.at((.08 + .06 * t, -1.75, .22), (.09, 0, .205), (.0, -.05, .1), t=t)
    return f

def s_drunk():
    m = M(); dawnlight(); snowground(m, 20, 16, (0, 0, 0), .1, n=60); b = yard(m, 5, 3, dawn=True, pane="night", sil=False, broken={(1, 1), (2, 1), (3, 1), (2, 2)}); b["root"].location = (0, 6, 0); [pine(m, None, (x, 3.4, -.05), h, i) for i, (x, h) in enumerate(((-2.4, 3.4), (2.5, 3.0)))]
    k_ = dict(bare=True, belts=False, drunk=1., blood=.8, lids=.3); A, B = gang(1, **k_), gang(4, **k_); mg = anim(mug(m)); ice = lathe([(.0015, -.085), (.009, -.03), (.014, 0)], m["glass"], 10, parent=A.head, loc=on_face(0, -.075, .035)); bub = anim(ball(mat("bub", (.8, .9, 1), .03, coat=1, alpha=.22, spec=1), 1, n=24)); cam = Cam(58, 2.4)
    def f(t):
        hic = math.exp(-max(0, t - 1.05) * 9) * (t > 1.05); a = t * 3.1; dr = ss(.15, .45, t) * (1 - ss(.75, .95, t))
        A.pose(loc=(-.26, 0, 0), rz=.06, lean=(.03, .10 * math.sin(a), 0), hz=.07 * hic, head=(-.24 * dr - .15 * hic, .20 * math.sin(a + .8), .12 * math.sin(a * .6)), look=(.25 * math.sin(a), .05 + .2 * hic), lid=.52 - .5 * hic, lidl=.68 - .66 * hic, brow=.3 + 1.0 * hic, brow2=-.2 + 1.2 * hic, brang=-.3, mouth="o" if hic > .25 else ("open" if dr > .6 else "smile"), mo=.7, R=lerp3((-.24, -.40, .46), (-.16, -.44, .52), dr), gr="grip", L=(.34, -.08, .10), squash=1 + .05 * hic); hold(A, "R", mg, -.15 + 1.1 * dr, turn=2.6)
        B.pose(loc=(.58, .10, 0), rz=-.12, lean=(.02, .10 * math.sin(a), 0), head=(.12, -.14 + .06 * math.sin(a), .2), look=(-.3, 0), lid=.75, lidl=.9, brow=.2, mouth="wavy" if t < 1.05 else "smile", R=(-.36, -.05, .10), L=(.34, -.05, .1))
        k = clamp((t - 1.08) / .8); bub.location = (-.16 + .10 * k + .03 * math.sin(k * 9), -.55, 1.42 + .55 * k); bub.scale = ((.02 + .05 * k) * (0 < k < .97),) * 3
        cam.at((.04, -2.85 + .12 * t, 1.40), (.13, 0, 1.36), (-.1, -.35, 1.4), t=t, roll=.09 * math.sin(a + .4))
    return f

# ---------------------------------------------------------------- 10  court
def s_court():
    m = M(); world((.04, .045, .06), 1); L = []; w = m["wood"]; N = [5, 5, 5, 4]; rs = random.Random(12)
    for i in range(24): L.append(box(m["wood"], .29, .05, 8.4, loc=(-3.45 + i * .30, 3.9, 4.2), bev=.012))
    L += [box(m["dark"], 7.4, .14, .16, loc=(0, 3.85, z)) for z in (3.62, 5.72)]; join(L)
    for sx in (-1, 1): window(m, .8, 1.9, None, (sx * 1.35, 3.78, 4.6), None, "night", False, cols=2, rows=4); lathe(smoothprof([(.24, 0), (.24, .2), (.17, .3), (.16, 3.6), (.24, 3.8), (.26, 4.0)], 3), stone("trim", .8, (.34, .33, .32), (.27, .265, .265)), 24, loc=(sx * 2.45, 3.45, 0))
    G = []
    for r, n in enumerate(N):
        z, y = r * .62, r * .84; box(m["woodx"], 5.4, .90, .10, loc=(0, y + .06, z - .05)); box(w, 5.4, .05, .62, loc=(0, y - .33, z + .28)); box(m["dark"], 5.5, .11, .07, loc=(0, y - .34, z + .61))
        for i in range(11): box(m["woody"], .40, .02, .42, loc=(-2.5 + i * .5, y - .365, z + .28))
        for i in range(n):
            j = len(G); x = (i - (n - 1) / 2) * .83; c = gang(j, seed=30 + j, strands_n=650, belts=False, style=("curly", "bowl", "tousle", "side", "quiff", "side", "tousle")[j % 7], hair=[(.55, .36, .12), (.05, .028, .016), (.20, .085, .03), (.02, .013, .010), (.42, .13, .03), (.30, .10, .03), (.62, .47, .22)][(j * 3 + r) % 7], scarf=None, drunk=.7); G.append((c, x, y, z))
    assert len(G) == 19
    for i in range(26): box(m["woody"], .295, 7, .05, loc=(-3.75 + i * .30, -3.4, -.025), bev=.006)
    # judge from behind, bench, gavel
    box(m["dark"], 2.6, .55, .10, loc=(0, -2.55, .92)); box(w, 2.5, .08, .9, loc=(0, -2.32, .45)); J = Char(**{**BOSS, "strands_n": 1500}); gv = anim(empty()); join([cyl(m["woodx"], .055, .20, loc=(-.10, 0, 0), rot=(0, pi / 2, 0)), cyl(m["brass"], .058, .03, loc=(-.015, 0, 0), rot=(0, pi / 2, 0)), tube(m["wood"], [(0, 0, 0), (0, -.34, 0)], .014)]).parent = gv; cyl(m["dark"], .10, .03, loc=(.36, -2.52, .97)); candle(m, None, (.95, -2.5, .97), .15); [box(m["paper"], .26, .34, .012, loc=(-.15, -2.56, .976 + i * .012), rot=(0, 0, .1 * i), bev=0) for i in range(3)]
    light("AREA", (-2.4, -2.6, 4.6), 330, (1, .76, .5), 1.4, target=(0, 1, 1.4)); light("AREA", (2.8, -.6, 4.4), 130, (.5, .66, 1), 1.2, target=(0, 1.2, 1.5)); cam = Cam(34, 4.5)
    B1, B2 = 1.62, 2.0
    def f(t):
        hit = max(math.exp(-max(0, t - b) * 8) * (t >= b) for b in (B1, B2))
        for j, (c, x, y, z) in enumerate(G):
            a = t * 1.6 + j * 1.7; u = ss(B1, B1 + .12, t); late = math.exp(-max(0, t - B1 - .03 * (j % 5)) * 5) * (t > B1 + .03 * (j % 5))
            c.pose(loc=(x, y + .08, z), hz=.07 * late, lean=(.03, .06 * math.sin(a), 0), head=(.10 + .20 * u * (1 - late) - .1 * late, .12 * math.sin(a + 1), clamp(-x * .1 + .12 * math.sin(a * .7), -.3, .3)), look=(.2 * math.sin(a), -.1 * u), lid=.35 * (1 - late) * (1 - u) + .3 * u * (1 - late) + blink(t, .4 + (j * .37) % 2.2), brow=.2 + late + .5 * u, brang=-.45, mouth=("frown", "wavy", "flat")[j % 3] if late < .35 else "o", L=(.2, -.12, .02), R=(-.2, -.12, .02))
        up = 1 - max(ss(B1 - .10, B1, t) * (1 - ss(B1 + .04, B1 + .20, t)), ss(B2 - .10, B2, t)); up = up * ss(.4, 1.0, t) if t < 1.2 else up
        J.pose(loc=(-.30, -3.02, 0), rz=pi, lean=(.06, 0, 0), head=(.02 - .06 * hit, 0, -.10 * math.sin(t * 2)), R=(-.60, -.16, .50 + .30 * up), L=(.30, -.42, .40), gr="grip", pR=(-1, .2, -.4)); hp = wm(J.arms["R"][2]) @ Vector((0, 0, -.08)); gv.location = hp + Vector((0, .30, .02 + .10 * up)); gv.rotation_euler = (.9 * up, 0, 0)
        k = ss(0, 2.9, t); cam.at(lerp3((-.30, -7.1, 2.35), (0, -6.55, 2.40), k), lerp3((0, .6, 1.72), (0, .6, 1.80), k), (0, .8, 1.7), t=t, shake=.05 * hit)
    return f

# ---------------------------------------------------------------- 11  sent to bed
def s_bed():
    m = M(); world((.025, .035, .07), 1); O = 37.75; room(m, 5.2, 3.6, 3.8, door=-9, win=.98, bunk=False, fire=False); Y = 1.72
    D = Char(tone=DAVIS["tone"], hair=DAVIS["hair"], eye=DAVIS["eye"], coat="night", style="quiff", hat="nightcap", scarf=DAVIS["scarf"], seed=3, drunk=.7); C = Char(**CAPT); cd = anim(candle(m, None, None, .13)); pl = anim(light("POINT", (0, 0, 0), 3.5, (1, .57, .23), .07))
    bx = -.15; L = [patch(m["wood"], lambda u, v: Vector((bx + lerp(-.72, .72, u), Y - .10, .2 + v * (1.0 + .28 * math.sin(u * pi)))), 24, 6, thick=.08), tube(m["dark"], [(bx + lerp(-.74, .74, u), Y - .13, 1.21 + .28 * math.sin(u * pi)) for u in np.linspace(0, 1, 24)], .045), box(m["wood"], 1.44, 2.1, .16, loc=(bx, .65, .36), bev=.03), box(m["linen"], 1.36, 2.0, .20, loc=(bx, .65, .50), bev=.08, seg=4), box(m["wood"], 1.5, .09, .72, loc=(bx, -.42, .40), bev=.03)]
    L += [cyl(m["dark"], .06, 1.0 if y < 0 else 1.45, loc=(bx + sx * .74, y, 0)) for sx in (-1, 1) for y in (-.42, Y - .1)] + [ball(m["dark"], .08, None, (bx + sx * .74, y, 1.04 if y < 0 else 1.5), n=16) for sx in (-1, 1) for y in (-.42, Y - .1)]; join(L)
    ball(m["linen"], 1, None, (bx, 1.46, .84), (.35, 0, 0), (.50, .12, .30), n=28, fn=lambda p: Vector((p.x * (1 + .12 * abs(p.z)), p.y, p.z + .10 * abs(p.x) ** 3)))
    qm = [m["quilt"], m["red"], m["linen"], mat("qg", (.06, .16, .10), .9, sheen=.4, bump=(50, .5)), mat("qy", (.50, .30, .07), .9, sheen=.4, bump=(50, .5))]; qp = anim(empty()); nx, ny = 9, 9
    def qh(x, y):  # quilt surface: body bump, legs, feet, drop at the sides
        d = abs(x - bx); body = ss(-.36, -.12, y) * (.20 * math.exp(-((x - bx) / .30) ** 4) * (1 if y > .1 else .85) + .16 * math.exp(-(((x - bx) / .26) ** 2 + ((y + .02) / .14) ** 2))); z = .63 + body + .012 * noise.noise(Vector((x * 6, y * 6, 1))); 
        if d > .70: z -= (d - .70) * 3.2
        return z
    for i in range(nx):
        for j in range(ny):
            x0, y0 = bx - .86 + i * 1.72 / nx, -.34 + j * 1.42 / ny; dx, dy = 1.72 / nx, 1.42 / ny
            patch(qm[(i * 2 + j * 3) % 5], lambda u, v: Vector((x0 + dx * u, y0 + dy * v, qh(x0 + dx * u, y0 + dy * v) + .022 * (math.sin(u * pi) * math.sin(v * pi)) ** .5)), 8, 8, qp)
    fold = anim(empty()); tube(m["quilt"], [(bx + lerp(-.70, .70, u), 0, .02 + qh(bx + lerp(-.69, .69, u), 1.0) - .63) for u in np.linspace(0, 1, 30)], .055, fold)
    ns = [box(m["dark"], .46, .42, .05, loc=(-1.42, 1.42, .72)), box(m["wood"], .40, .36, .70, loc=(-1.42, 1.42, .35)), ball(m["brass"], .02, None, (-1.42, 1.22, .5), n=10)]; join(ns); candle(m, None, (-1.50, 1.40, .745), .13); mug(m, None, (-1.32, 1.34, .745), (0, 0, 2.4)); light("POINT", (-1.50, 1.30, 1.05), 11, (1, .58, .24), .06); portrait(m, (-.15, Y + .03, 2.20), .46, .60)
    light("AREA", (-1.7, -1.6, 2.6), 36, (1, .74, .48), 1.0, target=(bx, .9, 1)); light("AREA", (1.25, 1.2, 2.3), 34, (.40, .58, 1), .7, target=(bx, .6, .8)); light("AREA", (1.6, -1.9, 2.2), 13, (.45, .6, 1), 1, target=(bx, .8, 1)); cam = Cam(42, 2.8); Zs = []
    def f(t):
        T = t + O; lv = ss(40.35, 41.35, T); sl = ss(41.35, 41.7, T); sm = ss(40.95, 41.15, T); br = math.sin(t * 2.4); hide = spring(T - 38.7, 1.8, 6) * (1 - ss(40.7, 41.0, T))
        D.pose(loc=(bx, .88, .06 - .05 * hide - .04 * sl + .008 * br * sl), rz=0, lean=(-.24 - .05 * sl, .04 * sl, 0), hz=0, head=(.18 - .10 * sl, .16 * sl, kf(T, (38.4, .10), (38.7, .42), (40.5, .42), (40.9, .25), (41.2, 0))), look=(kf(T, (38.3, 0), (38.5, .42), (40.5, .42), (41.0, .5), (41.15, -.0)), .10 * (1 - sl)), lid=max(blink(T, 38.2, 39.3, 40.2), sl), brow=1.0 * (1 - sm) + .3 * sm, brang=-.42 * (1 - sm), brow2=1.0 * (1 - sm) + 1.0 * sm * (1 - sl) + .2 * sl, mouth="wavy" if T < 40.95 else ("grin" if T < 41.5 else "smile"), mo=.75, L=(.24, -.34, .30 + .13 * hide), R=(-.24, -.34, .30 + .13 * hide), gl="grip", gr="grip", fL=(.12, -.55, .52), fR=(-.12, -.55, .52))
        fold.location = (0, .98, .66 + .10 * hide); fold.rotation_euler = (-.2, 0, 0); qp.scale = (1, 1, 1 + .012 * br * sl)
        pt = ss(38.55, 38.75, T) * (1 - ss(40.2, 40.45, T)); w = walk(max(0, T - 40.35), 1.7, .17 * (0 < lv < 1) + .001, .09 * (0 < lv < 1) + .001); jab = .03 * math.sin(t * 14) * pt * (T < 39.9)
        C.pose(loc=(1.08 + .50 * lv, .30 - 2.1 * lv, 0), rz=lerp(-1.05, .25, ss(40.3, 40.6, T)), lean=(.10 * pt, 0, 0), head=(.10, 0, .05), look=(0, -.05), lid=.30 + blink(T, 39.6), brow=-.7, brang=.35, mouth="open" if pt > .5 and T < 39.9 else "flat", mo=.45 + .35 * math.sin(t * 17), R=lerp3((-.30, -.1, .05), (-.20, -.46 + jab, .44 + jab), pt), L=(.36, -.40, .30), gl="grip", **w); hold(C, "L", cd, 0, (0, 0, -.06)); pl.location = Vector(cd.location) + Vector((0, -.05, .24))
        k = ss(0, 4.75, t); cam.at(lerp3((.75, -3.2, 1.66), (.02, -1.95, 1.62), k), lerp3((.42, .9, 1.02), (-.08, 1.0, 1.04), ss(2.0, 4.0, t)), lerp3((bx, .75, 1.1), (bx, .75, 1.1), k), t=t)
    return f

# ---------------------------------------------------------------- 12  mister president
def s_pres():
    m = M(); O = 42.5; moonsky(False, (.20, .34, .62), (.72, .70, .72), (.50, .56, .70)); light("SUN", (0, 0, 9), 3.6, (1, .78, .52), .04, rot=(math.radians(50), 0, math.radians(-38))); light("AREA", (2.6, -4, 3), 90, (.6, .74, 1), 2, target=(0, 0, 1.6)); st = stone("trim", .8, (.42, .40, .38), (.36, .345, .335)); wl = stone("palace", .75, (.50, .37, .235), (.42, .30, .19), (.27, .21, .16))
    # palace front, dais, podium
    box(wl, 9, .4, 7, loc=(0, 3.2, 3.5), bev=0); box(st, 9.2, .6, .3, loc=(0, 3.0, 5.6)); 
    for i in range(4): box(st, 6.4 - i * .5, 4.2 - i * .4, .18, loc=(0, 1.0, .09 + i * .18), bev=.015)
    Z = .72; doorw = box(m["dark"], 1.3, .1, 2.6, loc=(0, 2.98, Z + 1.3)); box(st, 1.7, .2, .2, loc=(0, 2.95, Z + 2.7)); [window(m, .7, 1.3, None, (sx * 2.7, 2.90, Z + 1.8), None, "night", False) for sx in (-1, 1)]
    col = []
    for i, x in enumerate((-1.95, -1.12, 1.12, 1.95)):
        e = anim(empty(None, (x, 2.1, Z))); join([lathe(smoothprof([(.25, 0), (.25, .10), (.19, .16), (.18, .3), (.155, 2.9), (.18, 2.98), (.24, 3.06), (.26, 3.2)], 4), st, 32, fn=lambda p, a: Vector((p.x * (1 - .045 * max(0, math.cos(a * 16)) * (.2 < p.z < 2.95)), p.y * (1 - .045 * max(0, math.cos(a * 16)) * (.2 < p.z < 2.95)), p.z)))]).parent = e; col.append(e)
    box(st, 4.8, .6, .34, loc=(0, 2.1, Z + 3.37)); bn = anim(empty(None, (-1.42, 1.72, Z + 2.92))); join([box(m["red"], 2.84, .03, .52, loc=(1.42, 0, -.26), bev=.01), tube(m["gold"], [(0, 0, 0), (2.84, 0, 0)], .028)] + [tube(m["gold"], [(i * .142 + .07, 0, -.52), (i * .142 + .07, 0, -.60)], .014, n=6) for i in range(20)]).parent = bn; text("MR. PRESIDENT", mat("cloth_y", (.80, .58, .20), .6), .27, bn, (1.42, -.022, -.265), (pi / 2, 0, 0), "rye.ttf", .002)
    for sd in (-1, 1): patch(m["red"], lambda u, v, sd=sd: Vector((sd * (1.12 + .42 * u - .16 * v), 1.80 - .05 * math.sin(u * 14), Z + 3.15 - 2.3 * v - .28 * math.sin(u * pi) * v)), 24, 14, thick=.012)
    pd = [box(m["wood"], .86, .46, .74, loc=(0, -.42, Z + .37), bev=.02), box(m["dark"], 1.0, .58, .07, loc=(0, -.42, Z + .77), bev=.02), box(m["dark"], .96, .54, .08, loc=(0, -.42, Z + .04), bev=.02), box(m["woodx"], .62, .02, .46, loc=(0, -.66, Z + .38))]; join(pd); wreath(m, .15, None, (0, -.70, Z + .40)); 
    P = Char(tone=(.70, .44, .33), hair=(.36, .24, .15), eye=DAVIS["eye"], coat="pres", style="back", scarf=DAVIS["scarf"], beard="chin", seed=3, drunk=.25, old=True, tall=1.1)
    fl = anim(empty(None, (.60, -.10, Z + .2))); cyl(m["woodx"], .018, 1.55, fl); wf = [ribbon(m["linen"], [(.02 + .11 * i, 0, 0), (.02 + .11 * (i + 1.12), 0, 0)], .22, .005, fl) for i in range(6)]
    for i, o in enumerate(wf): anim(o); o.location = (0, 0, 1.30)
    r = random.Random(3); cf = [(anim(box(mat("cf%d" % (i % 4), ((.7, .45, .08), (.5, .03, .03), (.75, .72, .66), (.06, .14, .32))[i % 4], .5), .035, .004, .05, bev=0)), Vector((r.uniform(-1.6, 1.6), r.uniform(-1.4, .9), r.uniform(1.5, 4.6))), r.uniform(0, 6)) for i in range(90)]
    rub = [(anim(mesh("rb", *sph(1, 8, 6, lambda p: p * (1 + .35 * noise.noise(p * 1.7 + Vector((i, 0, 0))))), st, False)), r.uniform(-2.0, 2.0), r.uniform(-.2, 1.2), r.uniform(.06, .15), 45.55 + r.uniform(0, 2.0)) for i in range(26)]; dst = mat("dust", (.50, .45, .40), 1, alpha=.55); du = [(anim(ball(dst, 1, n=14, fn=lambda p: p * (1 + .3 * noise.noise(p * 2.2)))), r.uniform(-1, 1), r.uniform(0, .5)) for i in range(12)]
    bb_ = anim(box(st, .62, .5, .40, bev=.03))
    # crowd in the foreground: hats and backs
    cr = [gang(i, seed=50 + i, belts=False, strands_n=700, hat="shako" if i in (1, 3) else None) for i in range(4)]; cx = [(-1.02, -2.3), (-1.95, -2.5), (1.02, -2.3), (1.95, -2.5)]; snowground(m, 24, 14, (0, -7.9, -.75), .05, n=60); mg = anim(mug(m)); jg = jug(m, None, (-.62, .05, Z), (0, 0, .3)); cam = Cam(40, 3.2)
    def f(t):
        T = t + O; ch = ss(42.6, 43.3, T); lost = spring(T - 45.75, 1.8, 6); sip = ss(47.55, 47.95, T) * (1 - ss(48.55, 48.8, T)); gr = ss(47.0, 47.3, T); proud = 1 - clamp(lost); wv = math.sin(t * 9)
        P.pose(loc=(0, .20, Z), lean=(-.10 * ch * proud + .05 * clamp(lost), 0, 0), hz=-.03 * clamp(lost), head=(-.16 * ch * proud - .20 * sip + .03, 0, kf(T, (43.2, 0), (43.6, .35), (44.1, .35), (44.5, -.3), (45.2, 0), (46.0, 0), (46.25, .45), (46.8, .45), (47.0, -.3), (47.3, 0))), look=(kf(T, (45.9, 0), (46.1, .55), (46.8, .5), (47.0, -.3), (47.2, 0)), .0), brow=.3 + .4 * ch * proud + .6 * (T > 45.8) * (T < 46.9), brang=-.35 * clamp(lost), lid=(.35 * ch * proud) + blink(T, 43.4, 45.85, 47.25, 48.95) + .4 * sip, mouth=("grin" if T < 45.8 else ("o" if T < 46.7 else ("flat" if sip < .5 else "o"))), mo=.8, L=lerp3(lerp3((.30, -.1, .05), (.52, -.12, .90 + .06 * wv), ch), (.32, -.36, .16), clamp(lost)), R=lerp3(lerp3(lerp3((-.30, -.1, .05), (-.10, -.27, .30), ch), (-.30, -.30, .10), gr), (-.16, -.44, .54), sip), gr="grip", sway=.08 * math.sin(t * 3))
        hold(P, "R", mg, 1.0 * sip, turn=2.6); mg.scale = (1.5 * (T > 47.12),) * 3
        fl.location.z = Z - 1.0 + 1.25 * clamp(lost, 0, 1.2); show(fl, T > 45.7); fl.rotation_euler = (0, .10 + .06 * math.sin(t * 2.2), 0)
        for i, o in enumerate(wf): o.location = (0, .05 * (i + 1) / 6 * math.sin(t * 6 - i * .9), 1.30 - .006 * i)
        d = clamp((T - 46.35) / .6); bn.rotation_euler = (0, (1.32 * spring(T - 46.05, .85, 1.9)) if T > 46.05 else 0, 0)
        c = clamp((T - 46.6) / .95); col[3].rotation_euler = (.0, 1.25 * c ** 2.4, 0); q = clamp((T - 45.7) / 1.2); col[0].rotation_euler = (0, -.07 * ss(45.7, 46.2, T), 0)
        for o, x, y, s_, T0 in rub: k = T - T0; z = Z + 3.4 - 4.9 * max(0, k) ** 2; fz = Z + s_ * .6; o.location = (x, y, max(fz, z)); o.scale = (s_,) * 3 if k > 0 else (0, 0, 0); o.rotation_euler = (min(k, .75) * 6, min(k, .75) * 4, 0)
        fk = clamp((T - 46.72) / .75); bb_.location = (.98, .45, lerp(5.2, Z + .20, fk * fk) + .10 * math.sin(clamp((T - 47.47) / .22) * pi)); bb_.rotation_euler = (0, .5 * (1 - fk) + .10 * ss(47.47, 47.69, T), .35)
        for o, x, p in du: k = clamp((T - 47.45 - p * .5) / 1.4); o.location = (.98 + x * .75 * (.5 + k), .35 - .3 * abs(x), Z + .1 + .55 * k); o.scale = ((.10 + .26 * k) * (0 < k < 1) * (1 - k ** 3),) * 3
        for o, p, ph in cf: z = p.z + 2.2 - .75 * max(0, T - 42.5); o.location = (p.x + .15 * math.sin(t * 2 + ph), p.y, max(Z + .01 if p.y > -.9 else .02, z)); o.rotation_euler = (t * 4 + ph, t * 3 + ph, 0) if o.location.z > Z + .02 else (pi / 2, 0, ph)
        for i, (c_, (x, y)) in enumerate(zip(cr, cx)):
            u = max(0, math.sin(t * 9 + i * 1.7)) * (T < 45.7); lv = ss(46.9 + .45 * (i in (0, 2)), 48.2 + .45 * (i in (0, 2)), T); sd = 1 if x > 0 else -1; w = walk(t, 1.8, .16, .1, i) if 0 < lv < 1 else {}
            c_.pose(loc=(x + sd * 1.5 * lv, y - .35 - .2 * lv, .08 * u - .75), rz=pi - sd * 1.5 * ss(46.6 + .45 * (i in (0, 2)), 46.95 + .45 * (i in (0, 2)), T) * -1, L=(.38, -.05, .95) if T < 45.7 else (.3, -.05, .05), R=(-.38, -.05, .95 - .1 * u) if T < 45.7 else (-.3, -.05, .05), mouth="open" if T < 45.7 else "flat", **w)
        k = ss(42.5, 45.1, T); k2 = ss(45.35, 46.4, T); k3 = ss(47.0, 48.9, T); pos = lerp3(lerp3((.42, -2.5, 1.62), (.06, -2.0, 1.86), k), (0, -5.5, 2.05), k2); pos = lerp3(pos, (0, -4.3, 2.05), k3); tg = lerp3(lerp3((0, 0, 1.95), (0, 0, 2.10), k), (0, 0, 2.25), k2); tg = lerp3(tg, (0, 0, 2.10), k3)
        cam.at(pos, tg, (0, -.25, 2.1), t=t, shake=.03 * math.exp(-max(0, T - 47.5) * 4) * (T > 47.5) + .015 * (45.8 < T < 46.6))
    return f

SHOTS = dict(yard=((0, 4.9), s_yard), mug=((4.9, 6.7), s_mug), boss=((6.7, 8.85), s_boss), smug=((8.85, 12.15), s_smug), hall=((12.15, 14.8), s_hall), burst=((14.8, 22.0), s_burst), riot=((22.7, 25.6), s_riot), smash=((25.6, 29.0), s_smash), morning=((29.0, 31.7), s_morning), feet=((31.7, 32.95), s_feet), drunk=((32.95, 34.85), s_drunk), court=((34.85, 37.75), s_court), bed=((37.75, 42.5), s_bed), pres=((42.5, 49.0), s_pres))
EXPO = dict(yard=.35, mug=.6, boss=.3, smug=.2, hall=.55, burst=.45, riot=.5, smash=.4, morning=.1, court=.35, bed=.4)
