"""Places: the street with shops, the bar inside, the airfield, the sky over the city, court, cell."""
from props import *
ROAD, KERB, FACE = 3.1, 3.1, 5.0
def bx(L, m, sx, sy, sz, x, y, z, bev=.008, rot=None): L.append(box(m, sx, sy, sz, None, (x, y, z), rot, bev))
# ---------------------------------------------------------------- a house front, facing -Y, y=0 is the wall, x in [-w/2,w/2]
BR = [((.30, .085, .045), (.20, .055, .032)), ((.26, .155, .095), (.18, .10, .065)), ((.36, .20, .11), (.25, .13, .075)), ((.17, .070, .050), (.115, .048, .038)), ((.42, .33, .22), (.30, .23, .15)), ((.22, .11, .10), (.14, .07, .07))]
WARM = [(1, .50, .17), (1, .60, .26), (1, .43, .12), (1, .70, .40), (.55, .75, 1)]
def awning(L, w, d, z, c1, c2, h=.55):
    a, b = cloth("aw%s" % (c1,), c1, "denim"), cloth("aw%s" % (c2,), c2, "denim"); n = int(w / .24); n += 1 - n % 2; q = w / n
    for i in range(n): x0 = -w / 2 + i * q; m = a if i % 2 == 0 else b; L.append(patch(m, lambda u, v: Vector((x0 + u * q, -d * v, z + h * (1 - v) - .06 * math.sin(v * pi))), 3, 10, None, .012)); L.append(patch(m, lambda u, v: Vector((x0 + u * q, -d - .006, z - .015 - v * (.13 + .055 * math.sin(u * pi)))), 9, 4, None, .010))
    M_ = S(); [L.append(tube(M_["iron"], [(sd * (w / 2 - .03), 0, z), (sd * (w / 2 - .03), -d, z)], .014, n=6)) for sd in (-1, 1)]
def person_sil(L, m, x, y, z, k=1.): L += [ball(m, 1, None, (x, y, z + .62 * k), None, (.13 * k, .02, .16 * k), n=16), ball(m, 1, None, (x, y, z + .20 * k), None, (.24 * k, .02, .34 * k), n=16)]
def opening(L, M_, x, z, w, h, lit, r, style=0, wide=False):
    """Sash window: recessed room, curtains, frame, sill, lintel."""
    tr = M_["trim"]; fr = M_["wf"]; room = shade(WARM[lit % 5], (4.4, 3.2, 2.3)[lit % 3] * (1 if lit < 8 else .6)) if lit >= 0 else mat("darkroom", (.012, .014, .022), .5); d = .42
    if wide:  # a window standing open: only the hole, sill, lintel and a deep lit room
        L.append(mesh("room", [(x - 1.6, 1.7, z - 1.5), (x + 1.6, 1.7, z - 1.5), (x + 1.6, 1.7, z + 1.4), (x - 1.6, 1.7, z + 1.4)], [(0, 1, 2, 3)], shade((1, .56, .22), 1.5), False)); bx(L, tr, w + .22, .16, .075, x, -.045, z - h / 2 - .035, .012); bx(L, tr, w + .20, .09, .17, x, -.030, z + h / 2 + .085, .012); [bx(L, fr, .05, .055, h, x + sd * (w / 2 - .025), .03, z, .006) for sd in (-1, 1)]; return
    L.append(mesh("room", [(x - w / 2, d, z - h / 2), (x + w / 2, d, z - h / 2), (x + w / 2, d, z + h / 2), (x - w / 2, d, z + h / 2)], [(0, 1, 2, 3)], room, False)); wl = mat("reveal", (.16, .11, .08), .9)
    for a, b in (((x - w / 2, z - h / 2), (x + w / 2, z - h / 2)), ((x + w / 2, z - h / 2), (x + w / 2, z + h / 2)), ((x + w / 2, z + h / 2), (x - w / 2, z + h / 2)), ((x - w / 2, z + h / 2), (x - w / 2, z - h / 2))): L.append(mesh("rev", [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], d, b[1]), (a[0], d, a[1])], [(0, 1, 2, 3)], wl, False))
    if lit >= 0:
        cu = cloth("curt%d" % (r.randrange(4)), [(.60, .50, .36), (.45, .12, .08), (.25, .33, .22), (.62, .56, .48)][r.randrange(4)], "cotton"); k = r.random()
        if k < .6: [L.append(patch(cu, lambda u, v: Vector((x + sd * (w / 2 - u * w * (.20 + .16 * v)), .20 + .022 * math.sin(u * 17), z - h / 2 + v * h)), 14, 5)) for sd in (-1, 1)]
        elif k < .85: L.append(patch(cloth("blind", (.60, .52, .36), "cotton"), lambda u, v: Vector((x + (u - .5) * w, .16, z + h / 2 - v * h * (.25 + .4 * k))), 2, 2))
        if r.random() < .30: person_sil(L, M_["black"], x + r.uniform(-.15, .15), .32, z - h * .50, h * .82)
        elif r.random() < .4: L += [cyl(M_["black"], .015, h * .28, None, (x + w * .2, .33, z - h / 2)), lathe([(.13, 0), (.07, .16)], glow((1, .62, .25), 5.), 16, loc=(x + w * .2, .33, z - h * .24), cap=False)]
    for a, b, c, e in ((0, h / 2 - .025, w, .05), (0, -h / 2 + .03, w, .06), (0, .02, w, .045)): bx(L, fr, c, .05, e, x + a, .07 if b < h * .3 else .05, z + b, .006)
    for sd in (-1, 1): bx(L, fr, .05, .055, h, x + sd * (w / 2 - .025), .06, z, .006)
    bx(L, fr, .022, .035, h * .48, x, .055, z + h * .25, .004); L.append(mesh("pane", [(x - w / 2, .075, z - h / 2), (x + w / 2, .075, z - h / 2), (x + w / 2, .075, z + h / 2), (x - w / 2, .075, z + h / 2)], [(0, 1, 2, 3)], M_["glass"], False)); bx(L, tr, w + .22, .16, .075, x, -.045, z - h / 2 - .035, .012); bx(L, tr, w + .20, .09, .17, x, -.030, z + h / 2 + .085, .012)
    if style: bx(L, tr, .15, .13, .22, x, -.05, z + h / 2 + .10, .012)
def shopfill(L, M_, kind, x, w, z0, r):
    """Goods in the display window."""
    sh = M_["wood"]; y = .30; bx(L, sh, w, .42, .05, x, y, z0 + .02)
    if kind != "BAR": [bx(L, sh, w * .96, .22, .03, x, y + .14, z0 + q) for q in (.55, 1.0)]
    def row(fn, zs, n):
        for z in zs:
            for i in range(n): fn(x - w / 2 + (i + .5) * w / n + r.uniform(-.02, .02), y + (.0 if z < z0 + .1 else .14), z)
    if kind == "BAKERY":
        br = mat("bread", (.45, .20, .055), .6, bump=(30, .6), vary=.8, vscale=9, col2=(.62, .36, .13)); row(lambda a, b, c: L.append(ball(br, 1, None, (a, b, c + .06), (0, 0, r.uniform(-.5, .5)), (.12, .07, .065), n=14)), (z0 + .05, z0 + .57, z0 + 1.02), 6)
    elif kind == "BOOKS":
        for z in (z0 + .05, z0 + .57, z0 + 1.02):
            a = x - w / 2 + .05
            while a < x + w / 2 - .08: t = r.uniform(.03, .06); hh = r.uniform(.19, .30); bx(L, mat("bk%d" % r.randrange(7), [(.40, .05, .04), (.06, .16, .30), (.10, .22, .10), (.50, .36, .12), (.25, .10, .22), (.55, .50, .40), (.06, .06, .07)][r.randrange(7)], .6, bump=(60, .2)), t, .17, hh, a + t / 2, y + (.05 if z < z0 + .1 else .14), z + hh / 2, .004); a += t + .004
    elif kind == "FLOWERS":
        def fl(a, b, c):
            L.append(lathe([(.06, 0), (.085, .13), (.09, .14)], M_["clay"], 14, loc=(a, b, c)))
            for _ in range(9): p = (a + r.uniform(-.11, .11), b + r.uniform(-.07, .07), c + .20 + r.uniform(0, .13)); L.append(ball(mat("fl%d" % r.randrange(4), [(.75, .10, .16), (.85, .55, .08), (.70, .60, .62), (.45, .12, .50)][r.randrange(4)], .6), .032, None, p, n=8)); L.append(tube(M_["leaf"], [(a, b, c + .12), p], .006, n=4))
        row(fl, (z0 + .05, z0 + .57), 5)
    elif kind == "HATS":
        def ht(a, b, c): m = cloth("h%d" % r.randrange(4), [(.10, .07, .05), (.30, .28, .25), (.36, .04, .05), (.05, .09, .16)][r.randrange(4)], "wool"); L.extend([lathe(smoothprof([(.15, 0), (.155, .012), (.09, .02), (.085, .10), (.06, .125), (.001, .12)], 3), m, 20, loc=(a, b, c + .16)), cyl(sh, .02, .16, None, (a, b, c), n=8)])
        row(ht, (z0 + .05, z0 + .57, z0 + 1.02), 4)
    elif kind == "SHOES": row(lambda a, b, c: [L.append(ball(cloth("sh%d" % (int(a * 9) % 3), [(.12, .05, .02), (.02, .02, .02), (.40, .05, .05)][int(a * 9) % 3], "leather"), 1, None, (a + q, b, c + .045), None, (.04, .10, .05), n=12)) for q in (-.045, .045)], (z0 + .05, z0 + .57, z0 + 1.02), 5)
    elif kind == "TOYS":
        for i in range(5): a = x - w / 2 + (i + .5) * w / 5; L += [ball(mat("ty%d" % (i % 3), [(.60, .05, .04), (.08, .25, .50), (.70, .48, .06)][i % 3], .3, coat=.6), .085, None, (a, y, z0 + .13), n=16), ball(mat("bear", (.24, .12, .05), .95, sheen=.6, bump=(80, .8)), 1, None, (a, y + .14, z0 + .67), None, (.08, .07, .10), n=14), ball(mat("bear", (.24, .12, .05), .95), .062, None, (a, y + .12, z0 + .81), n=14)]
    elif kind == "DELI": row(lambda a, b, c: L.append(lathe([(.045, 0), (.05, .01), (.05, .12), (.035, .15), (.035, .17)], mat("jar%d" % (int(a * 13) % 4), [(.45, .10, .03), (.10, .25, .05), (.60, .40, .06), (.35, .04, .08)][int(a * 13) % 4], .1, coat=1), 14, loc=(a, b, c))), (z0 + .05, z0 + .57, z0 + 1.02), 8); [L.append(tube(mat("salami", (.28, .05, .035), .6, bump=(60, .5)), [(x - w * .4 + i * w * .16, y, z0 + 1.72), (x - w * .4 + i * w * .16, y, z0 + 1.42)], .035, n=10)) for i in range(6)]
def signtext(txt, col, size, x, y, z, font="caption.ttf", ext=.012, neon=0., rot=None):
    m = glow(col, neon) if neon else mat("sg%s" % (col,), col, .4, coat=.4); o = text(txt, m, size, None, (x, y, z), rot or (pi / 2, 0, 0), font, ext); return o
def tomesh(o):
    dg = workshop([o]); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new("txtm", me); bpy.context.scene.collection.objects.link(q); q.rotation_euler = o.rotation_euler; q.location = o.location; bpy.data.objects.remove(o); return q
def house(key, w=6., floors=4, brick=0, shop="BAKERY", col=(.08, .16, .12), seed=0, litp=.6, esc=False, cornice=True):
    """One joined mesh object: ground-floor shop + flats above + roof edge."""
    def f():
        r = random.Random(seed * 31 + 7); M_ = S(); M_["wf"] = plasterwall([(.50, .46, .38), (.10, .15, .13), (.28, .10, .07)][seed % 3]); wall = bricks(*BR[brick]); L = []; G0, FH = 3.05, 2.55; H = G0 + floors * FH + .55; n = max(2, round(w / 1.55)); ww, wh = .88, 1.42; q = w / n
        # brick piers and spandrels leave real holes for the windows
        for i in range(n + 1): x0 = -w / 2 + i * q - (q - ww) / 2 if i else -w / 2; x1 = -w / 2 + i * q + (q - ww) / 2 if i < n else w / 2; bx(L, wall, x1 - x0, .30, H - G0, (x0 + x1) / 2, .15, (G0 + H) / 2, 0)
        for fl in range(floors + 1):
            za = G0 + (fl - 1) * FH + .62 + wh if fl else G0; zb_ = G0 + fl * FH + .62 if fl < floors else H
            for i in range(n): bx(L, wall, ww, .30, zb_ - za, -w / 2 + (i + .5) * q, .15, (za + zb_) / 2, 0)
        for fl in range(floors):
            for i in range(n): opening(L, M_, -w / 2 + (i + .5) * q, G0 + fl * FH + .62 + wh / 2, ww, wh, r.randrange(12) if r.random() < litp + .16 else -1, r, seed % 2)
        for z in (G0 + .02,): bx(L, M_["trim"], w, .42, .14, 0, .06, z, .015); bx(L, M_["trim"], w, .34, .07, 0, .10, z + .14, .01)
        if cornice:
            bx(L, M_["trim"], w + .10, .62, .16, 0, -.02, H, .02); bx(L, M_["trim"], w, .44, .12, 0, .04, H - .16, .02); bx(L, wall, w, .28, .5, 0, .16, H + .30, 0); bx(L, M_["trim"], w + .04, .36, .07, 0, .14, H + .58, .012); [bx(L, M_["trim"], .12, .30, .26, -w / 2 + .2 + i * (w - .4) / (int(w / .55)), -.10, H - .24, .02) for i in range(int(w / .55) + 1)]
        for sd in (-1, 1): bx(L, wall, .30, 6.0, H, sd * (w / 2 - .15), 3.0, H / 2, 0)
        bx(L, M_["tar"], w, 6, .1, 0, 3, H - .05, 0)
        # shop front
        sf = paint(col, .35, .5, .34); dx = w * .5 - .95 if seed % 2 else -w * .5 + .95; bx(L, sf, w, .16, .62, 0, -.02, G0 - .42, .015); bx(L, sf, w, .30, .07, 0, -.06, G0 - .10, .015); bx(L, sf, w, .26, .06, 0, -.05, G0 - .75, .015)
        t = tomesh(signtext(shop, (.80, .62, .28), .42, 0, -.115, G0 - .435)); L.append(t); lf, rt = -w / 2, w / 2; a, b = (lf + .22, dx - .62) if seed % 2 else (dx + .62, rt - .22); wx, ww2 = (a + b) / 2, b - a; zs = .62
        for xx in (lf + .11, rt - .11, dx - .56, dx + .56): bx(L, sf, .22 if abs(xx) > w / 2 - .2 else .12, .26, G0 - .72, xx, .03, (G0 - .72) / 2, .02)
        bx(L, sf, ww2, .22, zs, wx, .06, zs / 2, .015); [bx(L, sf, ww2 / 4 - .10, .03, zs - .22, a + (i + .5) * ww2 / 4, -.06, zs / 2, .015) for i in range(4)]
        ins = shade(WARM[seed % 4], 1.5); L.append(mesh("in", [(lf, 1.5, 0), (rt, 1.5, 0), (rt, 1.5, G0 - .7), (lf, 1.5, G0 - .7)], [(0, 1, 2, 3)], ins, False)); bx(L, M_["woody"], w - .3, 1.5, .04, 0, .78, .02, 0); bx(L, plasterwall((.55, .46, .34)), w, 1.5, .04, 0, .78, G0 - .74, 0); shopfill(L, M_, shop, wx, ww2 - .05, zs, r)
        for i in range(1, 3): bx(L, sf, .045, .06, G0 - .75 - zs, a + i * ww2 / 3, .03, (zs + G0 - .75) / 2, .008)
        bx(L, sf, ww2, .06, .045, wx, .03, 1.95, .008); L.append(mesh("gl", [(a, .05, zs), (b, .05, zs), (b, .05, G0 - .75), (a, .05, G0 - .75)], [(0, 1, 2, 3)], M_["glass"], False))
        dr = woodm(tuple(min(1, x * 1.4) for x in col)); bx(L, dr, .98, .06, .80, dx, .14, .42, .02); bx(L, dr, .13, .06, 2.05, dx - .43, .14, 1.05, .015); bx(L, dr, .13, .06, 2.05, dx + .43, .14, 1.05, .015); bx(L, dr, .98, .06, .14, dx, .14, 2.05, .015); L.append(mesh("dg", [(dx - .37, .14, .8), (dx + .37, .14, .8), (dx + .37, .14, 2.0), (dx - .37, .14, 2.0)], [(0, 1, 2, 3)], M_["glass"], False)); L.append(tube(M_["brass"], [(dx + .36, .09, .9), (dx + .36, .05, .95), (dx + .36, .05, 1.2), (dx + .36, .09, 1.25)], .012, n=8)); bx(L, M_["kerb"], 1.15, .36, .12, dx, -.02, .04, .02); bx(L, M_["paper"], .24, .008, .15, dx, .10, 1.45, 0)
        if seed % 3 != 2: aw = [((.45, .04, .035), (.66, .60, .48)), ((.05, .20, .12), (.64, .60, .48)), ((.07, .13, .30), (.66, .62, .52)), ((.52, .30, .05), (.62, .56, .44))][seed % 4]; awning(L, ww2 + .15, .78, 2.02, *aw); L[-1:] = L[-1:]
        [bx(L, mat("poster%d" % k, [(.62, .50, .28), (.50, .13, .08), (.16, .30, .33)][k], .9, vary=.6, vscale=9, bump=(30, .4)), .34, .008, .48, lf + .11 + .0, -.107, .95 + k * .0, 0, (0, r.uniform(-.05, .05), 0)) for k in (seed % 3,)]
        if esc: fire_escape(L, M_, -w / 2 + 1.5 * q, 2 * q - .35, G0, FH, floors)
        L.append(tube(M_["rust"], [(rt - .20, -.05, .1), (rt - .20, -.05, H - .3)], .045, n=10)); [L.append(tube(M_["rust"], [(rt - .20, -.05, z), (rt - .20, -.05, z + .06)], .06, n=10)) for z in np.arange(1., H, 1.9)]
        aw_off = L; o = join(L); return o
    return inst(once_("house" + key, f))
def fire_escape(L, M_, x, w, G0, FH, floors, d=.95):
    ir = M_["iron"]
    for fl in range(1, floors):
        z = G0 + fl * FH + .42; [bx(L, ir, w, .035, .03, x, -.10 - i * (d - .1) / 8, z, 0) for i in range(9)]
        for zz in (.45, .90): L.append(tube(ir, [(x - w / 2, 0, z + zz), (x - w / 2, -d, z + zz), (x + w / 2, -d, z + zz), (x + w / 2, 0, z + zz)], .016, n=6))
        [L.append(tube(ir, [(x - w / 2 + i * w / 13, -d, z), (x - w / 2 + i * w / 13, -d, z + .9)], .009, n=5)) for i in range(14)]; [L.append(tube(ir, [(x + sd * w / 2, -.02, z - .7), (x + sd * w / 2, -d * .9, z - .02)], .018, n=6)) for sd in (-1, 1)]
        if fl < floors - 1:
            s_ = 1 if fl % 2 else -1; A, B = Vector((x - s_ * w * .36, -.55, z)), Vector((x + s_ * w * .30, -.55, z + FH)); [L.append(tube(ir, [A + Vector((0, q, 0)), B + Vector((0, q, 0))], .020, n=6)) for q in (-.24, .24)]; [bx(L, ir, .20, .48, .02, *(A.lerp(B, i / 11)), 0) for i in range(1, 11)]
def neon(L_, txt, col, size, x, y, z, rot=None, es=9.): o = tomesh(signtext(txt, col, size, x, y, z, "caption.ttf", .02, es, rot)); L_.append(o); return o
class BarFront:
    """The bar: brick front, big lit window, swinging door, green neon."""
    def __init__(s, side=1, y=5., w=6.4, name="BAR", openw=None):
        r = random.Random(4); M_ = S(); M_["wf"] = plasterwall((.12, .16, .13)); s.root = R0 = empty(None, (side * FACE, y, 0), (0, 0, -side * pi / 2)); L = []; wall = bricks(*BR[0]); G0 = 3.3; up = house("barup", w, 4, 0, "BAR", (.05, .10, .07), 5, .5, esc=False)
        up.parent = R0; bpy.data.objects.remove(up); q = w / 4; FH = 2.55; floors = 4; H = G0 + floors * FH + .55; ww, wh = .88, 1.42
        for i in range(5): x0 = -w / 2 + i * q - (q - ww) / 2 if i else -w / 2; x1 = -w / 2 + i * q + (q - ww) / 2 if i < 4 else w / 2; bx(L, wall, x1 - x0, .30, H - G0, (x0 + x1) / 2, .15, (G0 + H) / 2, 0)
        for fl in range(5):
            za = G0 + (fl - 1) * FH + .62 + wh if fl else G0; zb_ = G0 + fl * FH + .62 if fl < 4 else H; [bx(L, wall, ww, .30, zb_ - za, -w / 2 + (i + .5) * q, .15, (za + zb_) / 2, 0) for i in range(4)]
        for fl in range(4):
            for i in range(4): opening(L, M_, -w / 2 + (i + .5) * q, G0 + fl * FH + .62 + wh / 2, ww, wh, r.randrange(12) if r.random() < .72 else -1, r, 1, (fl, i) == openw)
        bx(L, M_["trim"], w + .1, .62, .16, 0, -.02, H, .02); bx(L, wall, w, .28, .5, 0, .16, H + .3, 0); fire_escape(L, M_, -w / 2 + 1.5 * q, 2 * q - .3, G0, FH, 4)
        sf = paint((.045, .105, .070), .3, .5, .3); gd = metal((.72, .46, .15), .25); s.dx = dx = 1.35; bx(L, sf, w, .22, .78, 0, -.03, G0 - .42, .02); bx(L, gd, w, .24, .03, 0, -.03, G0 - .06, 0); bx(L, gd, w, .24, .03, 0, -.03, G0 - .80, 0); a, b = -w / 2 + .30, dx - .72; wx, W2 = (a + b) / 2, b - a
        for xx in (-w / 2 + .15, dx - .66, dx + .66, w / 2 - .15): bx(L, sf, .28 if abs(xx) > 2.5 else .16, .30, G0 - .80, xx, .02, (G0 - .80) / 2, .02)
        bx(L, sf, W2, .24, .72, wx, .05, .36, .02); [bx(L, sf, W2 / 4 - .12, .03, .46, a + (i + .5) * W2 / 4, -.08, .37, .015) for i in range(4)]; bx(L, sf, w / 2 - dx - .90, .24, G0 - .8, (dx + .72 + w / 2 - .3) / 2, .05, (G0 - .8) / 2, .02)
        L.append(mesh("in", [(-w / 2, 2.3, 0), (w / 2, 2.3, 0), (w / 2, 2.3, G0), (-w / 2, 2.3, G0)], [(0, 1, 2, 3)], shade((1, .46, .15), .75), False)); [bx(L, M_["dark"], w - 1.2, .20, .04, -.4, 2.12, z, .004) for z in (1.15, 1.55, 1.95)]; [(b_ := bottle((i * 7 + j) % 12), setattr(b_, "location", (-3.0 + i * .21 + .03 * math.sin(i * 5 + j), 2.10, 1.175 + j * .40)), L.append(b_)) for i in range(25) for j in range(3)]; bx(L, M_["wood"], w - 1.4, .5, 1.05, -.5, 1.45, .52, .02); [L.append(lathe([(.02, 0), (.015, .10), (.10, .20), (.11, .22)], M_["brass"], 12, loc=(-2.4 + k * .9, 1.4, 1.05))) for k in range(4)]; bx(L, M_["woody"], w - .3, 2.3, .04, 0, 1.18, .02, 0); bx(L, M_["dark"], w - .3, 2.3, .04, 0, 1.18, G0 - .75, 0); [person_sil(L, M_["black"], x, yy, .9, k) for x, yy, k in ((-2.3, 1.7, 1.), (-1.6, 1.9, 1.1), (-.9, 1.6, .95), (.1, 1.9, 1.05))]; [L.append(lathe([(.17, 0), (.05, .16)], glow((1, .66, .30), 7.), 20, loc=(x, 1.0, 2.0), cap=False)) for x in (-2.0, -.7, 1.4)]
        for i in range(1, 4): bx(L, sf, .05, .07, G0 - 1.52, a + i * W2 / 4, .03, (.72 + G0 - .8) / 2, .008)
        L.append(mesh("gl", [(a, .05, .72), (b, .05, .72), (b, .05, G0 - .8), (a, .05, G0 - .8)], [(0, 1, 2, 3)], M_["glass"], False)); bx(L, M_["kerb"], 1.5, .4, .10, dx, -.05, .05, .02); bx(L, M_["paper"], .40, .008, .55, w / 2 - .62, -.085, 1.55, 0)
        gn = (.10, 1., .42); [L.append(tube(glow(gn, 11.), [(x0, -.17, z0), (x1, -.17, z1)], .020, n=8)) for x0, z0, x1, z1 in ((-w / 2 + .3, G0 - .72, w / 2 - .3, G0 - .72),)]; bx(L, M_["black"], .10, .95, 1.75, dx - 1.35, -.72, G0 + 1.05, .03); [neon(L, c, gn, .62, dx - 1.35 + sd * .062, -.72, G0 + 1.58 - i * .52, (pi / 2, 0, sd * pi / 2), 12.) for sd in (-1, 1) for i, c in enumerate("BAR")]; [L.append(tube(glow((1, .26, .10), 8.), [(dx - 1.35 + sd * .062, -.72 + .43 * u, G0 + 1.05 + .82 * v) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .014, closed=True, n=6)) for sd in (-1, 1)]; L.append(tube(M_["iron"], [(dx - 1.35, 0, G0 + 1.7), (dx - 1.35, -.5, G0 + 1.7)], .03, n=8)); neon(L, "COCKTAILS", (1, .22, .10), .27, wx, -.10, 2.18, None, 7.)
        t = tomesh(signtext(name, (.82, .60, .22), .56, -1.0, -.15, G0 - .43)); L.append(t); o = join(L); o.parent = R0; s.body = o
        s.door = anim(empty(R0, (dx - .56, .06, 0))); D = []; dw = woodm((.20, .055, .025)); bx(D, dw, 1.10, .06, .95, .56, 0, .50, .02); [bx(D, dw, .14, .06, 2.38, x, 0, 1.22, .015) for x in (.08, 1.04)]; bx(D, dw, 1.10, .06, .16, .56, 0, 2.36, .015); D.append(mesh("dg", [(.14, 0, .95), (.98, 0, .95), (.98, 0, 2.30), (.14, 0, 2.30)], [(0, 1, 2, 3)], glassm((.95, .80, .55), .06, .12), False)); D.append(tube(M_["brass"], [(.96, -.05, 1.0), (.96, -.10, 1.05), (.96, -.10, 1.4), (.96, -.05, 1.45)], .016, n=8)); j = join(D); j.parent = s.door
        s.light = light("AREA", (0, 0, 0), 60, (1, .55, .22), 1.6, parent=R0); s.light.location = (-.6, -.25, 1.7); s.light.rotation_euler = (pi / 2 + .5, 0, pi) if 0 else (-pi / 2 + .35, 0, 0); ln = light("POINT", (0, 0, 0), 55, gn, .28, parent=R0); ln.location = (dx - 1.35, -1.35, G0 + .85)
def lamppost(lit=True, energy=170, col=(1, .60, .24)):
    def f():
        M_ = S(); ir = M_["iron"]; L = [lathe(smoothprof([(.17, 0), (.17, .10), (.11, .22), (.095, .8), (.12, .86), (.065, .95), (.050, 4.1)], 3), ir, 20), tube(ir, [(0, 0, 4.05), (-.08, 0, 4.42), (-.45, 0, 4.62), (-.85, 0, 4.55)], .036, n=10), lathe([(.02, .18), (.07, .14), (.23, .03), (.25, 0), (.235, -.005)], ir, 28, loc=(-.85, 0, 4.38), cap=False), ball(glow(col, 22.) if lit else M_["glass"], 1, None, (-.85, 0, 4.34), None, (.105, .105, .12), n=20), tube(ir, [(0, 0, 3.7), (-.25, 0, 4.1), (-.42, 0, 4.58)], .016, n=6)]; return join(L)
    return inst(once_("lamp%s" % (lit,), f))
def hydrant(): return inst(once_("hyd", lambda: join([lathe(smoothprof([(.13, 0), (.13, .05), (.10, .07), (.095, .45), (.125, .48), (.11, .56), (.05, .64), (.04, .68)], 3), paint((.42, .035, .025), .5, .8), 24)] + [cyl(paint((.42, .035, .025), .5, .8), .05, .30, None, (-.15, 0, .38), (0, pi / 2, 0), n=16)])))
def bin_(lid=True): 
    def f():
        z = metal((.34, .35, .36), .42, .4); L = [lathe([(.20, 0), (.22, .02), (.25, .62), (.262, .63), (.262, .65), (.24, .65)], z, 36, fn=lambda p, a: Vector((p.x * (1 + .018 * math.sin(a * 18) * (.03 < p.z < .60)), p.y * (1 + .018 * math.sin(a * 18) * (.03 < p.z < .60)), p.z)))]; L += [lathe(smoothprof([(.275, .64), (.275, .67), (.18, .73), (.001, .75)], 3), z, 32), tube(z, [(-.07, 0, .74), (-.06, 0, .80), (.06, 0, .80), (.07, 0, .74)], .012, n=6)]; [L.append(tube(z, [(sd * .245, -.07, .48), (sd * .295, -.06, .46), (sd * .295, .06, .46), (sd * .245, .07, .48)], .011, n=6)) for sd in (-1, 1)]; return join(L)
    return inst(once_("bin", f))
def crate(): return inst(once_("crate", lambda: join([box(S()["woodx"], .5, .035, .085, None, (0, sd * .20, .06 + i * .11)) for sd in (-1, 1) for i in range(3)] + [box(S()["woody"], .035, .40, .085, None, (sd * .24, 0, .06 + i * .11)) for sd in (-1, 1) for i in range(3)] + [box(S()["woodx"], .5, .40, .02, None, (0, 0, .02))])))
def manhole():
    def f():
        m = metal((.12, .115, .11), .35, .5); L = [cyl(m, .36, .012, None, (0, 0, 0), n=40, bev=.003), tube(m, [(.385 * math.cos(a), .385 * math.sin(a), .010) for a in np.linspace(0, 2 * pi, 49)[:-1]], .016, closed=True, n=6)]; L += [box(m, .05, .05, .010, None, (i * .085 + (j % 2) * .042, j * .075, .014), (0, 0, .7), .003) for i in range(-4, 5) for j in range(-4, 5) if math.hypot(i * .085 + (j % 2) * .042, j * .075) < .31]; return join(L)
    return inst(once_("mh", f))
def watertower(parent=None):
    def f():
        w = woodm((.15, .085, .05)); M_ = S(); L = [lathe([(1.0, 0), (1.06, 1.0), (1.0, 2.1)], w, 28, loc=(0, 0, 2.0), smooth=False), lathe([(1.18, 0), (.02, .85)], M_["tar"], 28, loc=(0, 0, 4.08))] + [tube(M_["iron"], [(1.045 * math.cos(a), 1.045 * math.sin(a), z) for a in np.linspace(0, 2 * pi, 29)[:-1]], .022, closed=True, n=5) for z in (2.25, 2.7, 3.15, 3.6)] + [tube(M_["iron"], [(sx * .95, sy * .95, 0), (sx * .72, sy * .72, 2.0)], .055, n=6) for sx in (-1, 1) for sy in (-1, 1)] + [tube(M_["iron"], [(a * .9, b * .9, .3), (c * .75, d * .75, 1.8)], .025, n=5) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, -1, -1), (-1, 1, -1, -1), (1, 1, 1, -1))]; return join(L)
    o = inst(once_("wt", f)); o.parent = parent; return o

# ---- small animals
def cat(col=(.030, .028, .032)):
    fur = mat("cat%s" % (col,), col, .85, sheen=.8, bump=(110, .8), vary=.4, vscale=12); e = anim(empty()); L = [ball(fur, 1, None, (0, .05, .15), None, (.095, .125, .16), n=24), ball(fur, 1, None, (0, -.055, .115), None, (.07, .06, .125), n=18)] + [tube(fur, [(sd * .042, -.085, .12), (sd * .042, -.10, .015)], .022, n=10) for sd in (-1, 1)] + [ball(fur, 1, None, (sd * .042, -.118, .016), None, (.026, .036, .018), n=12) for sd in (-1, 1)]; join(L).parent = e
    h = anim(empty(e, (0, -.06, .345))); H = [ball(fur, 1, None, (0, 0, 0), None, (.105, .09, .088), n=26), ball(mat("catm", (.42, .38, .35), .9, bump=(110, .5)), 1, None, (0, -.080, -.030), None, (.038, .024, .024), n=14), ball(mat("catn", (.42, .14, .13), .4), .010, None, (0, -.104, -.018), n=8)] + [lathe([(.040, 0), (.026, .05), (.002, .095)], fur, 14, sy=.5, loc=(sd * .062, .0, .058), rot=(0, sd * .30, 0)) for sd in (-1, 1)] + [tube(mat("whisk", (.7, .7, .68), .5), [(sd * .03, -.095, -.028 + k * .010), (sd * .14, -.09, -.028 + k * .026)], .0013, n=4) for sd in (-1, 1) for k in (-1, 0, 1)]; join(H).parent = h; eyes = []
    for sd in (-1, 1): q = anim(ball(mat("cate", (.52, .62, .06), .05, coat=1, emit=.35), .031, h, (sd * .044, -.066, .014), n=18)); ball(S()["black"], 1, q, (0, -.028, 0), None, (.009, .006, .021), n=10); eyes.append(q)
    t = anim(empty(e, (0, .16, .04))); tube(fur, [(0, 0, 0), (.06, .06, -.01), (.14, .04, -.01), (.19, -.02, .03), (.20, -.03, .09)], .020, t, n=10, taper=lambda k: 1 - .35 * k); return dict(root=e, head=h, tail=t, eyes=eyes)
def pigeon(fly=False):
    g = mat("pig", (.17, .18, .22), .75, sheen=.5, bump=(90, .4), vary=.6, vscale=14); nk = mat("pign", (.05, .16, .12), .3, coat=.5); w = mat("pigw", (.34, .35, .39), .8, bump=(90, .5)); e = anim(empty()); org = mat("pigf", (.50, .14, .10), .6); L = [ball(g, 1, None, (0, .02, .15), (.25, 0, 0), (.080, .145, .085), n=22), ball(nk, 1, None, (0, -.085, .205), (.4, 0, 0), (.052, .055, .075), n=16), loft([[(x, y, z) for x, y, z in ((-k, a, .155), (k, a, .155), (k, a + .002, .143), (-k, a + .002, .143))] for a, k in ((.12, .045), (.20, .055), (.29, .062))], g)]; join(L).parent = e
    if not fly: join([q for sd in (-1, 1) for q in ([tube(org, [(sd * .03, .0, .085), (sd * .03, -.01, .012)], .008, n=6)] + [tube(org, [(sd * .03, -.01, .008), (sd * .03 + c * .022, -.045, .006)], .006, n=5) for c in (-1, 0, 1)])]).parent = e
    h = anim(empty(e, (0, -.115, .285))); H = [ball(g, 1, None, (0, 0, 0), None, (.046, .052, .046), n=18), lathe([(.014, 0), (.002, .045)], mat("beak", (.16, .13, .11), .5), 10, loc=(0, -.045, -.004), rot=(pi / 2, 0, 0))]; [H.extend([ball(mat("pige", (.80, .34, .05), .1, coat=1), .021, None, (sd * .034, -.022, .010), n=14), ball(S()["black"], .010, None, (sd * .049, -.031, .011), n=10)]) for sd in (-1, 1)]; join(H).parent = h; W_ = []
    for sd in (-1, 1): a = anim(empty(e, (sd * .055, -.02, .19))); W_.append(a); (patch(w, lambda u, v: Vector((sd * u * .34, .10 * v * (1.15 - .4 * u) - .05 + .05 * u * u, .012 * math.sin(v * pi) + .02 * math.sin(u * pi))), 12, 7, a, .008) if fly else ball(w, 1, a, (sd * .018, .055, -.03), (.25, 0, 0), (.020, .125, .060), n=16))
    return dict(root=e, head=h, wings=W_)
def paperplane(k=.16, m=None):
    m = m or mat("pplane", (.72, .69, .60), .85, bump=(120, .15), vary=.3, vscale=20); v = [(0, -k, 0), (-k * .62, k * .8, .02 * k), (-k * .07, k * .8, 0), (0, k * .8, -k * .26), (k * .07, k * .8, 0), (k * .62, k * .8, .02 * k)]; o = mesh("pp", v, [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 5, 4)], m, False); o.modifiers.new("s", "SOLIDIFY").thickness = .0018; return o

# ================================================================= the street, running along +Y
HOUSES = [("h1", 6., 4, 1, "BAKERY", (.36, .16, .05), 1, .6, True), ("h2", 5.6, 3, 4, "BOOKS", (.05, .13, .20), 2, .55, False), ("h3", 6.4, 5, 3, "FLOWERS", (.10, .20, .09), 3, .5, True), ("h4", 5.4, 4, 5, "HATS", (.24, .05, .06), 4, .6, False), ("h5", 6.2, 4, 2, "DELI", (.07, .17, .13), 6, .6, True), ("h6", 5.8, 3, 0, "TOYS", (.40, .22, .04), 7, .55, False), ("h7", 6.0, 5, 1, "SHOES", (.10, .08, .16), 8, .5, True)]
def street(y0=-6, y1=84, barside=1, bary=5., lamps=None, bar=True, order=0, near_lights=5, cars=True, ends=True, car0=(6.2, 8.6), gap=None, props=True, lk=1., detail=60, openw=None):
    g = {}; M_ = S(); asp = asphalt(.6); L = []; ln = y1 - y0; ym = (y0 + y1) / 2
    mesh("road", [(lerp(-ROAD, ROAD, i / 12), lerp(y0, y1, j / 60), .035 * (1 - (2 * i / 12 - 1) ** 2) - .035) for j in range(61) for i in range(13)], grid_faces(13, 61, False), asp)
    for sd in (-1, 1):
        kb = [box(M_["kerb"], .20, 1.18, .30, None, (sd * (ROAD + .10), y, -.02 + random.Random(int(y * 7)).uniform(-.006, .006)), None, .025, 2) for y in np.arange(y0, min(y1, 46), 1.2)]; join(kb); box(M_["kerb"], .20, max(1, y1 - 46), .30, None, (sd * (ROAD + .10), (y1 + 46) / 2, -.02)); box(M_["pave"], FACE - ROAD + .3, ln, .22, None, (sd * ((ROAD + .2 + FACE + .3) / 2), ym, .01), None, 0)
    # paint line, drains, manholes
    pl = plasterwall((.40, .37, .28)); [mesh("dash", [(-.05, y, .004), (.05, y, .004), (.05, y + 1.5, .004), (-.05, y + 1.5, .004)], [(0, 1, 2, 3)], pl, False) for y in np.arange(y0 + 1, 60, 3.6)]
    for x, y in ((.85, 3.1), (-.7, 13), (.6, 27)): o = manhole(); o.location = (x, y, .006)
    # houses
    for sd in (-1, 1):
        y = y0; i = order + (0 if sd > 0 else 3)
        while y < y1 - 3:
            if bar and sd == barside and bary - 3.2 - 2.2 < y < bary + 3.2: y = bary + 3.2; continue
            H = HOUSES[i % len(HOUSES)]; w = H[1]
            if gap and y + w > gap[0] and y < gap[1]:
                w_ = gap[0] - y
                if w_ > 2.6: o = house(*H); o.scale = (w_ / w, 1, 1); o.location = (sd * FACE, y + w_ / 2, 0); o.rotation_euler = (0, 0, -sd * pi / 2)
                y = gap[1]; i += 1; continue
            if bar and sd == barside and y < bary - 3.2 and y + w > bary - 3.2: w_ = bary - 3.2 - y; o = house(*H); o.scale = ((w_ + .10) / w, 1, 1); o.location = (sd * FACE, y + w_ / 2, 0); o.rotation_euler = (0, 0, -sd * pi / 2); y = bary + 3.2; i += 1; continue
            o = house(*H); o.location = (sd * FACE, y + w / 2, 0); o.rotation_euler = (0, 0, -sd * pi / 2); y += w; i += 1
    if bar: g["bar"] = BarFront(barside, bary, openw=openw)
    # lamps with real light close by, glow only far away
    g["lamps"] = []; ys = lamps or list(np.arange(y0 + 3.2, y1 - 6, 7.5))
    for k, y in enumerate(ys):
        sd = 1 if k % 2 else -1; o = lamppost(); o.location = (sd * 4.76, y, .11); o.rotation_euler = (0, 0, 0 if sd > 0 else pi); lx = sd * 3.91; c = cone((lx, y, 4.35), .10, 1.65, 4.3, (1, .60, .26), .24)
        if k < near_lights + 3: l = light("SPOT", (lx, y, 4.30), (620 if k < near_lights else 450) * lk, (1, .58, .24), .12, spread=2.3); g["lamps"].append(l)
    r = random.Random(9 + order)
    if cars:
        g["cars"] = []
        for sd in (-1, 1):
            for j, y in enumerate(np.arange(car0[1] if sd > 0 else car0[0], y1 - 8, 5.6)):
                if (r.random() < .14 and y > 20) or (gap and gap[0] - 2.4 < y < gap[1] + 2.4): continue
                c = car(YEL, True) if r.random() < .16 else car(CARC[r.randrange(6)]); c.location = (sd * 2.24, y + r.uniform(-.3, .3), 0); c.rotation_euler = (0, 0, (pi if sd > 0 else 0) + r.uniform(-.02, .02)); g["cars"].append(c)
    for x, y, f in ((-3.75, 4.2, hydrant), (3.62, 10.4, bin_), (3.98, 10.9, bin_), (-4.55, 8.9, bin_), (-4.5, 9.6, crate), (-4.45, 1.2, crate), (3.7, 16.6, hydrant), (-4.5, 16., bin_)) if props else (): o = f(); o.location = (x, y, .12); o.rotation_euler = (0, 0, r.uniform(0, 3))
    if ends: city_end(g, y1)
    return g
def tower(x, y, w, d, h, m, tiers=2, spire=False):
    L = []; z = 0; r = random.Random(int(x * 13 + y * 7))
    for t in range(tiers): hh = h * (.62 if t == 0 and tiers > 1 else .38 / max(1, tiers - 1)) if tiers > 1 else h; k = 1 - .24 * t; o = box(m, w * k, d * k, hh, None, (0, 0, z + hh / 2), None, 0); L.append(o); z += hh
    if spire: L.append(lathe([(w * .16, 0), (w * .09, h * .08), (.12, h * .22)], m, 8, loc=(0, 0, z), smooth=False))
    o = join(L); o.location = (x, y, 0); return o
def bridge(g, y, z=0, w=70, h=34, x=0., cars_=26, rot=0.):
    """Suspension bridge with lit cables and tiny moving car lights."""
    e = empty(None, (x, y, z), (0, 0, rot)); st = mat("bridgest", (.05, .06, .085), .7, vary=.4, vscale=.4); L = [box(st, w * 2, 2.4, .9, None, (0, 0, h * .30), None, 0)]; X = [-w * .42, w * .42]
    for a in X: L += [box(st, 1.2, 1.0, h, None, (a + q * 1.7, 0, h / 2), None, 0) for q in (-1, 1)] + [box(st, 4.4, 1.0, 1.3, None, (a, 0, k * h), None, 0) for k in (.55, .78, .985)] + [tube(st, [(a - 1.7, 0, h * p), (a + 1.7, 0, h * q)], .22, n=5) for p, q in ((.55, .78), (.78, .55))]
    cab = lambda t: h * .36 + (h * .62) * (abs(t) / (w * .42)) ** 2 if abs(t) <= w * .42 else lerp(h * .98, h * .32, (abs(t) - w * .42) / (w * .55)); xs = np.linspace(-w * .97, w * .97, 90); L += [tube(st, [(t, q, cab(t)) for t in xs], .16, n=5) for q in (-1.1, 1.1)] + [tube(st, [(t, -1.1, h * .32), (t, -1.1, cab(t))], .045, n=4) for t in xs[::2]]; join(L).parent = e
    o = dots(glow((1, .78, .48), 16.), [(t, -1.2, cab(t) + .2) for t in xs[1::2]], .20, e); [ball(glow((1, .06, .03), 20.), .4, e, (a, 0, h + .7), n=10) for a in X]; g["bcars"] = []
    for i in range(cars_): c = anim(ball(glow((1, .85, .6), 14.) if i % 2 else glow((1, .08, .03), 9.), 1, e, (0, 0, 0), None, (.36, .16, .20), n=8)); g["bcars"].append((c, i, w, h * .30 + .75))
    return e
def bridgecars(g, t, v=5.):
    for c, i, w, z in g.get("bcars", []): d = 1 if i % 2 else -1; x = ((i * 2 * w / len(g["bcars"]) + d * v * t) + w) % (2 * w) - w; c.location = (x, -1.25 if d > 0 else -.6, z)
def moonsky2(loc, r, col=(1, .90, .72), es=1.9, halo=1.):
    es = min(es, 1.9)
    m = NG("moonm", .9); c = m.mix(m.r(m.noise(1.1 / r * 2.2, 5), .42, .62), col, tuple(x * .62 for x in col)); o = ghost(ball(m.done(col, None, c, es), r, None, loc, n=40)); return o
def nightsky(top=(.010, .020, .062), hor=(.070, .105, .215), stars=True, strength=1., clouds=.5):
    """Night gradient, stars, and soft moonlit cloud banks."""
    w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; b = nt.nodes["Background"]; N = nt.nodes.new; K = nt.links.new; c = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); K(c.outputs["Generated"], s.inputs[0]); r = N("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = -.02; r.inputs[2].default_value = .62; K(s.outputs[2], r.inputs[0]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = (*hor, 1); x.inputs[7].default_value = (*top, 1); K(r.outputs[0], x.inputs[0]); col = x.outputs[2]
    if clouds: mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 3.4); K(c.outputs["Generated"], mp.inputs[0]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.6; n.inputs["Detail"].default_value = 7; K(mp.outputs[0], n.inputs["Vector"]); q = N("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs[1].default_value = .50; q.inputs[2].default_value = .74; q.inputs[4].default_value = clouds; K(n.outputs[0], q.inputs[0]); y = N("ShaderNodeMix"); y.data_type = "RGBA"; y.inputs[7].default_value = (.115, .150, .270, 1); K(q.outputs[0], y.inputs[0]); K(col, y.inputs[6]); col = y.outputs[2]
    if stars: v = N("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 95; K(c.outputs["Generated"], v.inputs["Vector"]); q = N("ShaderNodeMapRange"); q.inputs[1].default_value = .085; q.inputs[2].default_value = .02; q.inputs[4].default_value = 1.6; K(v.outputs["Distance"], q.inputs[0]); m = N("ShaderNodeMath"); m.operation = "MULTIPLY"; K(q.outputs[0], m.inputs[0]); K(v.outputs["Color"], m.inputs[1]); a = N("ShaderNodeMix"); a.data_type = "RGBA"; a.blend_type = "ADD"; a.inputs[0].default_value = 1; K(col, a.inputs[6]); K(m.outputs[0], a.inputs[7]); col = a.outputs[2]
    K(col, b.inputs[0]); b.inputs[1].default_value = strength
def softm(col, a=.42, power=1.7):
    """Vapour: dense in the middle, dissolving at every edge."""
    k = "soft%s%s" % (col, a)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); d = N("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (*col, 1); ad = N("ShaderNodeAddShader"); e.inputs[1].default_value = .55; L(e.outputs[0], ad.inputs[0]); L(d.outputs[0], ad.inputs[1]); w = N("ShaderNodeLayerWeight"); w.inputs[0].default_value = .5; i = N("ShaderNodeMath"); i.operation = "SUBTRACT"; i.inputs[0].default_value = 1; L(w.outputs["Facing"], i.inputs[1]); q = N("ShaderNodeMath"); q.operation = "POWER"; q.inputs[1].default_value = power; L(i.outputs[0], q.inputs[0]); b = N("ShaderNodeMath"); b.operation = "MULTIPLY"; b.inputs[1].default_value = a; L(q.outputs[0], b.inputs[0]); x = N("ShaderNodeMixShader"); L(b.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(ad.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); MATS[k] = m; return m
def cloud(loc, k, seed=0, col=(.16, .20, .33), es=.0):
    m = softm(col); r = random.Random(seed); L = [ball(m, 1, None, (r.uniform(-1, 1) * k, r.uniform(-.25, .25) * k, r.uniform(-.10, .14) * k), None, (k * r.uniform(.35, .6), k * .3, k * r.uniform(.14, .26)), n=22, fn=lambda p: p * (1 + .30 * noise.noise(p * 2.3 + Vector((seed, 0, 0))))) for _ in range(13)]; o = ghost(join(L)); o.location = loc; return o
def city_end(g, y):
    r = random.Random(3); A = [citywin(1.5, 1.9, .42, 2.0), citywin(1.2, 1.7, .34, 1.7, (.045, .045, .065)), citywin(1.9, 2.2, .5, 1.6, (.035, .045, .07))]
    for i in range(30): x = r.uniform(-62, 62); yy = y + r.uniform(16, 74); tower(x, yy, r.uniform(7, 13), r.uniform(7, 13), r.uniform(18, 44) * (1.25 if abs(x) > 12 else .62), A[i % 3], r.choice((1, 2, 3)), r.random() < .3)
    bridge(g, y + 12, -2, 30, 24, 2.)

# ================================================================= inside the bar.  Table at the origin, pilot sits at y=+.80 facing the camera (-Y)
def mugb(full=.72, seed=0):
    """Beer mug: glass wall, beer with bubbles, foam that sits on top."""
    def f():
        gl = glassm((.93, .95, .93), .10, .03); be = mat("beer", (.62, .27, .030), .12, coat=.6, emit=.10, vary=.4, vscale=10, col2=(.45, .16, .015)); fo = mat("foam", (.78, .70, .52), .8, bump=(90, .8)); h = .15; L = [lathe([(.052, 0), (.056, .004), (.056, .012), (.052, .016), (.055, h), (.052, h + .003), (.049, h), (.0465, .020), (.001, .018)], gl, 28), tube(gl, [(.053, 0, .140), (.088, 0, .141), (.100, 0, .125), (.100, 0, .030), (.088, 0, .013), (.053, 0, .014)], .0085, n=10)]
        z = .022 + (h - .030) * full; L += [lathe([(.001, .0195), (.0455, .0205), (.0482, z), (.001, z)], be, 28), dots(mat("bub", (.95, .75, .38), .1, emit=.35), [(q * math.cos(a), q * math.sin(a), u) for q, a, u in zip(np.random.RandomState(seed).uniform(.030, .0475, 60), np.random.RandomState(seed + 1).uniform(0, 6.28, 60), np.random.RandomState(seed + 2).uniform(.03, z, 60))], .0021)]; r = random.Random(seed); L += [ball(fo, 1, None, (0, 0, z + .004), None, (.0475, .0475, .013), n=24)] + [ball(fo, r.uniform(.010, .017), None, (.032 * math.cos(i * 1.3) * r.uniform(.3, 1), .032 * math.sin(i * 1.3) * r.uniform(.3, 1), z + .010), n=10) for i in range(14)]; return join(L)
    return anim(inst(once_("mug%s%d" % (full, seed), f)))
def bottle(k=0):
    def f():
        C = [(.03, .12, .04), (.22, .08, .015), (.35, .20, .06), (.05, .09, .14), (.28, .03, .03), (.45, .40, .30)][k % 6]; m = mat("bt%d" % (k % 6), C, .06, coat=1, emit=.10, spec=.8); P_ = [[(.036, 0), (.040, .01), (.040, .17), (.030, .205), (.014, .235), (.013, .29), (.016, .30)], [(.045, 0), (.050, .012), (.050, .12), (.046, .15), (.018, .175), (.016, .23), (.020, .24)], [(.030, 0), (.033, .01), (.033, .22), (.014, .27), (.013, .33), (.016, .335)], [(.050, 0), (.055, .02), (.050, .09), (.020, .14), (.018, .21), (.024, .22)]][k % 4]; L = [lathe(smoothprof(P_, 3), m, 20)]; r0 = P_[2][0]; h = P_[2][1]; L += [lathe([(r0 + .0012, h * .30), (r0 + .0012, h * .82)], mat("lab%d" % (k % 5), [(.66, .58, .40), (.48, .10, .06), (.12, .22, .15), (.70, .66, .55), (.16, .16, .26)][k % 5], .8, vary=.5, vscale=60, bump=(200, .2)), 20, cap=False), cyl(mat("corkb", (.20, .11, .05), .8), P_[-1][0] * .9, .025, None, (0, 0, P_[-1][1] - .003), n=12)]; return join(L)
    return inst(once_("bottle%d" % k, f))
def frame_pic(w=.34, h=.26, k=0, plane_=False):
    fr = woodm((.16, .07, .03), 0, .3) if k % 2 else metal((.60, .42, .16), .35, .2); L = [box(fr, w + .06, .035, .035, None, (0, 0, sd * (h / 2 + .012)), None, .008) for sd in (-1, 1)] + [box(fr, .035, .035, h + .06, None, (sd * (w / 2 + .012), 0, 0), None, .008) for sd in (-1, 1)]; sep = mat("sepia%d" % (k % 3), [(.40, .29, .17), (.33, .26, .18), (.46, .38, .27)][k % 3], .6, vary=.7, vscale=7, bump=(60, .1)); dk = mat("sepd", (.085, .052, .030), .6); L.append(box(sep, w, .012, h, None, (0, .004, 0), None, 0)); y = -.004; r = random.Random(k)
    if plane_: L += [ball(dk, 1, None, (.01, y, -.01), None, (w * .30, .003, h * .10), n=16), box(dk, w * .72, .004, h * .055, None, (-.02, y, h * .10), (0, .05, 0), 0), box(dk, w * .03, .004, h * .30, None, (w * .27, y, h * .06), None, 0), ball(dk, 1, None, (-w * .12, y, -h * .15), None, (.014, .003, .014), n=10), box(dk, w * .012, .004, h * .34, None, (-w * .30, y, 0), None, 0), box(mat("sepr", (.42, .05, .03), .6), w * .36, .005, h * .035, None, (.03, y - .001, -.012), None, 0)]
    elif k % 3 == 0: [L.extend([ball(dk, 1, None, (x, y, h * .10), None, (.026, .003, .034), n=12), ball(dk, 1, None, (x, y, -h * .28), None, (.050, .003, .080), n=12)]) for x in np.linspace(-w * .3, w * .3, 3)]
    elif k % 3 == 1: [L.append(box(dk, w * .11, .004, hh, None, (x, y, -h / 2 + hh / 2), None, 0)) for x, hh in ((-w * .36, h * .4), (-w * .2, h * .62), (-w * .03, h * .5), (w * .15, h * .8), (w * .33, h * .45))]
    else: L += [ball(dk, 1, None, (0, y, h * .12), None, (.045, .003, .055), n=14), ball(dk, 1, None, (0, y, -h * .33), None, (.09, .003, .075), n=14)]
    L.append(mesh("gl", [(-w / 2, -.012, -h / 2), (w / 2, -.012, -h / 2), (w / 2, -.012, h / 2), (-w / 2, -.012, h / 2)], [(0, 1, 2, 3)], S()["glass"], False)); return join(L)
def chairb(parent=None):
    def f(): M_ = S(); w = M_["wood"]; L = [cyl(M_["darkx"], .23, .045, None, (0, 0, .435), n=36, bev=.015)] + [tube(w, [(sx * .15, sy * .15, .44), (sx * .20, sy * .20, 0)], .020, n=10, taper=lambda t: 1 - .3 * t) for sx in (-1, 1) for sy in (-1, 1)] + [tube(w, [(.21 * math.cos(a), .21 * math.sin(a), .22) for a in np.linspace(0, 2 * pi, 25)[:-1]], .011, closed=True, n=8)] + [tube(w, [(-.20, .12, .45), (-.21, .20, .80), (-.12, .245, 1.02), (0, .26, 1.06), (.12, .245, 1.02), (.21, .20, .80), (.20, .12, .45)], .018, n=10), tube(w, [(-.11, .18, .45), (-.12, .225, .80), (0, .24, .93), (.12, .225, .80), (.11, .18, .45)], .013, n=8)]; return join(L)
    o = inst(once_("chairb", f)); o.parent = parent; return o
def stool():
    def f(): M_ = S(); return join([lathe(smoothprof([(.17, .70), (.185, .715), (.18, .76), (.10, .775), (.001, .775)], 3), cloth("stl", (.34, .035, .025), "leather"), 32), lathe([(.182, .70), (.19, .705), (.19, .73), (.182, .735)], M_["chrome"], 32, cap=False), cyl(M_["chrome"], .028, .70, None, (0, 0, 0), n=16), lathe(smoothprof([(.21, 0), (.20, .02), (.05, .06), (.03, .10)], 3), M_["chrome"], 32), tube(M_["chrome"], [(.17 * math.cos(a), .17 * math.sin(a), .24) for a in np.linspace(0, 2 * pi, 25)[:-1]], .011, closed=True, n=8)])
    return inst(once_("stool", f))
def piano():
    M_ = S(); w = woodm((.115, .040, .020), 0, .24, .35); L = [box(w, 1.55, .48, 1.22, None, (0, 0, .61), None, .02), box(w, 1.62, .54, .05, None, (0, 0, 1.245), None, .015), box(w, 1.55, .34, .06, None, (0, -.36, .66), None, .015), box(w, 1.42, .03, .42, None, (0, -.255, .98), None, .02)] + [box(w, .08, .30, .64, None, (sd * .72, -.36, .32), None, .02) for sd in (-1, 1)]; iv = mat("ivory", (.72, .67, .55), .25, coat=.5, vary=.3, vscale=30); L += [box(iv, .0255, .17, .022, None, (-.69 + i * .0268, -.445, .70), None, .003) for i in range(52)] + [box(M_["black"], .015, .10, .026, None, (-.677 + i * .0268, -.41, .716), None, .003) for i in range(51) if i % 7 not in (2, 6)] + [frame_pic(.16, .12, 1)]; L[-1].location = (.45, -.29, 1.05); return join(L)
def sleeper():
    """The man who sleeps on the piano in every bar scene."""
    tx = cloth("sl_t", (.035, .034, .045), "wool"); wh = cloth("sl_w", (.72, .69, .62), "cotton")
    def dress(s): s.fat_ = 1; lapels(s, tx, .10, .46, .10, wh, None); bow = cloth("sl_b", (.30, .02, .05), "satin"); [add(s, ball(bow, 1, s.tor, s.out(sd * .035, .455, .030), (0, sd * .2, 0), (.036, .018, .024), n=14)) for sd in (-1, 1)]; buttons(s, (.0, .06), 0, .012); moustache(s, .075, .035, 300, .5, None, .012)
    return Toon("sleeper", head=(.290, .290, .300), jaw=.02, crown=.12, cheek=.15, eyes=(.104, .050, .072), nose=("ball", 1.5), mouth=(-.52, .9), tone=(.78, .47, .37), blush=.85, hair=(.12, .11, .10), style="bald", hairn=1200, brow=(1.1, None), body=((-.16, .195, .175), (.03, .245, .235), (.18, .235, .215), (.36, .205, .165), (.44, .165, .135), (.50, .095, .092)), leg=.56, th=(.095, .072), sh=(.200, .385), arm=(.215, .20), ar=(.078, .056), top=tx, trous=tx, shoe=(.015, .013, .014), extra=(dress,), seed=201, hc=.50 + .24)
class Bar:
    def __init__(s, year=1956, red=0.):
        M_ = S(); s.M = M_; W, YB, H = 3.3, 4.9, 3.5; s.L = {}; pl = []; r = random.Random(12); wd = M_["woody"]
        for i in range(30): x = -W + (i + .5) * 2 * W / 30; c = r.uniform(-1, 3); [bx(pl, wd, 2 * W / 30 - .006, b - a - .006, .05, x, (a + b) / 2, -.025 + r.uniform(-.002, .002), .005) for a, b in ((-4.5, c), (c, YB))]
        join(pl); L = []; br = bricks(*BR[0], scale=4.2, soot=.45); wx, wz, ww, wh = -1.42, 2.08, 1.30, 1.45
        for a, b, z0, z1 in ((-W, wx - ww / 2, 0, H), (wx + ww / 2, W, 0, H), (wx - ww / 2, wx + ww / 2, 0, wz - wh / 2), (wx - ww / 2, wx + ww / 2, wz + wh / 2, H)): bx(L, br, b - a, .2, z1 - z0, (a + b) / 2, YB + .10, (z0 + z1) / 2, 0)
        for sd in (-1, 1): bx(L, br, .2, 10, H, sd * (W + .10), .2, H / 2, 0)
        bx(L, plasterwall((.30, .21, .13)), 2 * W, 10, .06, 0, .2, H + .03, 0); [bx(L, M_["darkx"], 2 * W, .20, .22, 0, y, H - .10, .02) for y in (-1.6, .1, 1.8, 3.5)]
        # wainscot
        pn = woodm((.13, .055, .025)); [bx(L, pn, .30, .03, .86, -W + .17 + i * .33, YB - .018, .52, .012) for i in range(20)]; bx(L, M_["darkx"], 2 * W, .07, .06, 0, YB - .035, 1.0, .015); bx(L, M_["darkx"], 2 * W, .05, .14, 0, YB - .025, .07, .015)
        for sd in (-1, 1): [bx(L, pn, .03, .30, .86, sd * (W - .018), -4 + i * .33, .52, .012) for i in range(27)]; bx(L, M_["dark"], .07, 9, .06, sd * (W - .035), .3, 1.0, .015)
        # window with rain
        wf = woodm((.20, .09, .04)); [bx(L, wf, .08, .16, wh + .1, wx + sd * ww / 2, YB + .02, wz, .015) for sd in (-1, 1)]; [bx(L, wf, ww + .1, .16, .08, wx, YB + .02, wz + sd * wh / 2, .015) for sd in (-1, 1)]; bx(L, wf, .035, .06, wh, wx, YB + .05, wz, .008); bx(L, wf, ww, .06, .035, wx, YB + .05, wz + .1, .008); bx(L, M_["darkx"], ww + .25, .26, .05, wx, YB - .06, wz - wh / 2 - .06, .015); join(L)
        mesh("pane", [(wx - ww / 2, YB + .07, wz - wh / 2), (wx + ww / 2, YB + .07, wz - wh / 2), (wx + ww / 2, YB + .07, wz + wh / 2), (wx - ww / 2, YB + .07, wz + wh / 2)], [(0, 1, 2, 3)], M_["glass"], False); rs = np.random.RandomState(5); dr = glassm((.80, .88, 1.), .32, .05); dots(dr, [(wx + rs.uniform(-.63, .63), YB + .064, wz + rs.uniform(-.70, .70)) for _ in range(420)], rs.uniform(.003, .0085, 420)); s.drops = [(anim(ball(dr, 1, None, (0, 0, 0), None, (.007, .005, .020), n=8)), rs.uniform(-.6, .6), rs.uniform(0, 1.4), rs.uniform(.25, .7)) for _ in range(26)]; s.win = (wx, wz, wh, YB); red_ = cloth("curtb", (.34, .035, .030), "wool")
        for sd in (-1, 1): patch(red_, lambda u, v: Vector((wx + sd * (.60 + .26 * u - .16 * math.sin(clamp(v / .4) * pi) * (v < .4)), YB - .13 - .035 * math.sin(u * 20), wz - .85 + 1.72 * v)), 40, 14, None, .012)
        tube(M_["brass"], [(wx - .95, YB - .13, wz + .90), (wx + .95, YB - .13, wz + .90)], .018)
        # street outside the window
        for i, hh in enumerate((HOUSES[1], HOUSES[4], HOUSES[2])): o = house(*hh); o.location = (wx - 7 + i * 6.3, YB + 8, -.6); o.rotation_euler = (0, 0, 0)
        box(asphalt(.6), 40, 8, .05, None, (wx, YB + 4.2, -.62), None, 0); s.ocar = anim(empty(None, (0, YB + 3.4, -.58))); c = car(CARC[4]); c.parent = s.ocar; c.rotation_euler = (0, 0, pi / 2); [ball(glow((1, .86, .58), 40.), 1, s.ocar, (2.12, sd * .60, .71), None, (.04, .11, .11), n=14) for sd in (-1, 1)]; o = lamppost(); o.location = (wx + 1.0, YB + 5.6, -.6); light("SPOT", (wx + .15, YB + 5.6, 3.7), 260, (1, .58, .24), .1, spread=2.2)
        # counter, shelves, bottles
        cx0, cx1, cy = -.35, 3.0, 3.25; L = []; cw = (cx0 + cx1) / 2; w = cx1 - cx0; cm = woodm((.155, .058, .024), 0, .25, .6); bx(L, cm, w + .10, .62, .07, cw, cy, 1.08, .025); bx(L, M_["dark"], w, .48, 1.02, cw, cy + .02, .52, .01); [bx(L, woodm((.17, .070, .030)), .46, .04, .70, cx0 + .28 + i * .555, cy - .235, .54, .02) for i in range(6)]; bx(L, M_["brass"], w, .03, .03, cw, cy - .33, 1.07, .006); L.append(tube(M_["brass"], [(cx0, cy - .42, .16), (cx1, cy - .42, .16)], .025)); [L.append(tube(M_["brass"], [(x, cy - .42, .16), (x, cy - .22, .16)], .014)) for x in np.arange(cx0 + .2, cx1, .8)]
        bk = woodm((.12, .048, .021), 0, .3); sx0, sx1 = -.30, 3.1; sw = (sx0 + sx1) / 2; bx(L, bk, sx1 - sx0, .34, .92, sw, YB - .19, .46, .01); bx(L, bk, sx1 - sx0 + .06, .40, .05, sw, YB - .21, .94, .015); mir = metal((.42, .36, .28), .10); bx(L, mir, sx1 - sx0 - .1, .02, 1.45, sw, YB - .05, 1.72, 0)
        for z in (1.32, 1.72, 2.12): bx(L, bk, sx1 - sx0, .20, .035, sw, YB - .13, z, .008)
        for x in np.linspace(sx0, sx1, 4): bx(L, bk, .07, .24, 1.60, x, YB - .13, 1.72, .015)
        bx(L, bk, sx1 - sx0 + .1, .30, .12, sw, YB - .14, 2.52, .02); join(L); r = random.Random(2)
        for z in (.965, 1.337, 1.737, 2.137):
            x = sx0 + .10
            while x < sx1 - .08:
                if min(abs(x - q) for q in np.linspace(sx0, sx1, 4)) > .085: b = bottle(r.randrange(12)); b.location = (x, YB - .15 + r.uniform(-.02, .02), z + .002); b.rotation_euler = (0, 0, r.uniform(-.8, .8))
                x += r.uniform(.105, .135)
        for z in (1.30, 1.70, 2.10): light("AREA", (sw - .4, YB - .28, z), 5.5, (1, .62, .28), 1.6, sizey=.04, target=(sw - .4, YB - .02, z + .3))
        for x, k in ((.15, 1), (.42, 2), (1.9, 3)): m_ = mugb(.7 if k % 2 else .4, k); m_.location = (x, cy - .10, 1.116)
        o = join([cyl(M_["brass"], .035, .34, None, (0, 0, 0)), tube(M_["brass"], [(0, 0, .32), (0, -.12, .32), (0, -.13, .27)], .016), tube(M_["dark"], [(0, 0, .34), (0, 0, .47)], .018)]); o.location = (1.35, cy + .10, 1.115)
        # pictures between window and shelf, and high up
        for i, (x, z, a) in enumerate(((-.52, 2.62, .30), (-.52, 1.50, .20), (.40, 2.86, .34), (1.10, 2.86, .30), (1.75, 2.88, .3), (-2.62, 2.3, .34), (-2.62, 1.75, .28))): o = frame_pic(a, a * .8, i); o.location = (x, YB - (.03 if z < 2.7 or x < -.3 else .04), z); o.rotation_euler = (0, (.05, -.04, .02, .06, -.03, .03, -.05)[i], 0)
        # upright piano under the window with the sleeping man on top
        p = piano(); p.location = (-1.52, 4.10, 0); s.bed = anim(empty(None, (-1.52, 4.12, 1.27))); s.sl = sleeper(); s.sl.root.parent = s.bed; mt = mugb(.25, 9); mt.location = (-.90, 3.97, 1.272)
        # table
        L = []; tm = woodm((.24, .100, .040), 0, .30, .8); [bx(L, tm, 1.22, .196, .055, 0, -.40 + i * .20 + .0, .752, .010) for i in range(5)]; [L.append(tube(M_["dark"], [(sx * .48, sy * .36, .73), (sx * .51, sy * .39, 0)], .040, n=12, taper=lambda t: 1 - .35 * t)) for sx in (-1, 1) for sy in (-1, 1)]; bx(L, M_["dark"], 1.0, .04, .10, 0, -.40, .675); bx(L, M_["dark"], 1.0, .04, .10, 0, .40, .675); join(L); s.tz = .7795
        # lamp over the table
        s.lamp = anim(empty(None, (0, .22, 3.38))); en = mat("enamel", (.030, .105, .060), .25, coat=.8, vary=.4, vscale=10); L = [tube(M_["black"], [(0, 0, 0), (0, 0, -.62)], .010, n=6), lathe(smoothprof([(.31, -.86), (.29, -.80), (.14, -.70), (.055, -.64), (.05, -.60)], 4), en, 44, cap=False), lathe([(.305, -.858), (.28, -.80), (.13, -.70)], mat("lampin", (.80, .62, .36), .6, emit=1.8), 40, cap=False), tube(M_["brass"], [(.312 * math.cos(a), .312 * math.sin(a), -.862) for a in np.linspace(0, 2 * pi, 41)[:-1]], .010, closed=True, n=6), ball(glow((1, .72, .38), 42.), .055, None, (0, 0, -.80), n=18)]; join(L).parent = s.lamp
        s.key = light("SPOT", (0, .22, 2.50), 250, (1, .66 - .16 * red, .34 - .14 * red), .16, spread=2.35); s.key.rotation_euler = (0, 0, 0); s.beam = cone((0, .22, 2.50), .29, 1.15, 1.75, (1, .62, .28), .20)
        s.fill = light("AREA", (-1.6, -2.6, 2.4), 40, (1, .70, .46), 2.2, target=(0, .6, 1.2)); s.rim = light("AREA", (-1.42, 4.55, 2.2), 95, (.36, .56, 1), 1.2, sizey=1.3, target=(.0, .6, 1.3)); s.rim2 = light("AREA", (2.4, 2.4, 2.9), 80, (1, .46 - .16 * red, .18), 1.0, target=(0, .7, 1.4)); s.back = light("POINT", (.9, 3.9, 2.9), 55, (1, .60, .28), .2); s.pl = light("POINT", (-1.5, 3.2, 2.9), 22, (1, .55, .26), .2); s.lights = [(l, l.data.energy) for l in (s.key, s.fill, s.rim, s.rim2, s.back, s.pl)]
        world((.05, .045, .06), .55); rs = np.random.RandomState(8); s.dust = [(anim(ghost(ball(glow((1, .74, .42), .8), rs.uniform(.0010, .0022), None, (0, 0, 0), n=6))), rs.uniform((-.9, -1.1, .85), (.9, 1.3, 2.4)), rs.uniform(0, 9)) for _ in range(70)]
        if year > 1957:
            s.wing = []; o = frame_pic(.46, .34, 0, True); o.location = (-.52, YB - .03, 2.10)
            for i, (x, y, z) in enumerate(((-.62, 2.3, 2.62), (.70, 2.7, 2.50), (-.25, 3.3, 2.80), (1.15, 1.9, 2.68), (-1.05, 1.7, 2.75))): e = anim(empty(None, (x, y, z))); q = paperplane(.17); q.parent = e; tube(M_["black"], [(0, 0, 0), (0, 0, 3.5 - z)], .0014, e, n=4); s.wing.append((e, i))
        s.year = year
    def tick(s, t, dark=0., still=False):
        wx, wz, wh, YB = s.win
        for o, x, p, v in s.drops: o.location = (wx + x + .01 * nz(t * 2 + p, 3), YB + .062, wz + wh / 2 - ((p + v * t) % wh))
        s.ocar.location.x = wx - 9 + 4.6 * t if s.year < 1957 else wx + 1.5 * t - 6; tt = 0 if still else t; s.bed.rotation_euler = (0, 0, 0); br = t * 2.1; s.sl.pose(loc=(0, 0, 0), br=br, lid=1, mouth="o", mo=.6 + .35 * math.sin(br), brow=.1 * math.sin(br), head=(0, 0, .12), nod=(0, -.045, 0), L=(.30, -.20, .02), R=(-.10, -.32, .20), fL=(.10, .02, 0), fR=(-.10, -.10, .12)); s.sl.root.rotation_euler = (-pi / 2, 0, 0); s.sl.root.rotation_mode = "XYZ"; s.bed.rotation_euler = (0, 0, pi / 2); s.bed.location = (-1.52 + .55, 4.12, 1.27 + .265)
        for o, p, q in s.dust: k = .35 if still else 1.; o.location = (p[0] + .10 * nz(t * .22 * k + q, 1), p[1] + .10 * nz(t * .22 * k + q, 2), p[2] + .14 * nz(t * .18 * k + q, 3))
        if s.year > 1957: [setattr(e, "rotation_euler", (.05 * math.sin(tt * 1.1 + i), .06 * math.sin(tt * .9 + i * 2), .5 * i + .5 * math.sin(tt * .5 + i))) for e, i in s.wing]
        for l, e in s.lights: k = 1 - dark * (.92 if l not in (s.key,) else .25); l.data.energy = e * k
def seat(c, x, y, rz, seat_z=.46, **k):
    """Sit a person down: the body rests on the seat, feet reach the floor or dangle if the legs are short."""
    th = max(c.trad, .15, -c.z0); h = seat_z + th + .002; f = c.hipz; reach = 2 * c.la
    if reach + .10 < h - .02: hy = -.16; ft = lambda q: (q * (abs(c.legs["L"][3].x) + .02), hy - reach * .97, h - .10 - .035, .75)
    else: hy = -.17; h += .025; y_ = hy - min(.40, .14 + c.la * .60); ft = lambda q: (q * (abs(c.legs["L"][3].x) + .05), y_, 0)
    d = dict(loc=(x, y, 0), rz=rz, hz=h - f, hy=hy, fL=ft(1), fR=ft(-1))
    if k.get("obst"): w = (math.sin(rz), -math.cos(rz), -.06); d["aL"] = d["aR"] = (w, (0, 0, -1))  # palms rest on the table
    return {**d, **k}

# ================================================================= the airfield at night
def grass(x0, x1, y0, y1, n, h=.12, seed=0, z=0., avoid=None):
    rs = np.random.RandomState(seed); P = np.zeros((n, 5, 3)); X = rs.uniform((x0, y0), (x1, y1), (n, 2)); a = rs.uniform(0, 6.28, n); l = h * rs.uniform(.5, 1.3, n); b = l * rs.uniform(.2, .8, n)
    for j in range(5): k = j / 4; P[:, j, 0] = X[:, 0] + np.cos(a) * b * k * k; P[:, j, 1] = X[:, 1] + np.sin(a) * b * k * k; P[:, j, 2] = z + l * k * (1 - .25 * k)
    if avoid: P = P[[not avoid(x, y) for x, y in X]]
    m = hair_mat((.055, .13, .035)); return strands(P, .0050 * (h / .12) ** .5, m), P
def hangar(w=11., d=13., h=5.6, lit=False):
    M_ = S(); tin = metal((.20, .235, .26), .5, .35); L = []; A = np.linspace(0, pi, 90); prof = [(w / 2 * math.cos(a) * (1 + .010 * (i % 2)), h * math.sin(a) ** .8 * (1 + .010 * (i % 2))) for i, a in enumerate(A)]; L.append(mesh("arch", [(x, y, z) for y in (0, d) for x, z in prof], grid_faces(90, 2, False), tin)); L.append(mesh("front", [(x, .02, z) for x, z in prof], [tuple(range(90))], tin, False))
    dk = metal((.13, .155, .18), .55, .5); [L.append(box(dk, w * .19, .10, h * .66, None, (-w * .29 + i * w * .195, -.06 - .05 * (i % 2), h * .33), None, .01)) for i in range(4)]; [L.append(box(M_["iron"], .05, .03, h * .62, None, (-w * .29 + i * w * .195 + q, -.14 - .05 * (i % 2), h * .33), None, 0)) for i in range(4) for q in (-.55, .55)]
    if lit: L.append(box(glow((1, .60, .24), 1.6), w * .10, .04, h * .60, None, (w * .30, -.04, h * .31), None, 0))
    [L.append(box(shade((1, .62, .28), 1.3) if (i + lit) % 2 else M_["black"], .7, .05, .5, None, (-w * .26 + i * w * .17, -.02, h * .82), None, 0)) for i in range(4)]; L.append(tube(M_["iron"], [(0, -.05, h + .05), (0, -.5, h + .15), (0, -.62, h - .02)], .03)); L.append(ball(glow((1, .66, .30), 26.), .10, None, (0, -.62, h - .10), n=12)); return join(L)
def ctower():
    M_ = S(); e = empty(None); w = plasterwall((.40, .39, .36)); L = [box(w, 2.6, 2.6, 8, None, (0, 0, 4), None, .03), box(M_["iron"], 4.0, 4.0, .18, None, (0, 0, 8.1), None, .02), box(w, 3.2, 3.2, .8, None, (0, 0, 8.6), None, .02), box(shade((.55, .85, .80), 1.5), 3.0, 3.0, 1.2, None, (0, 0, 9.6), None, 0), box(M_["iron"], 3.7, 3.7, .2, None, (0, 0, 10.3), None, .02)] + [box(M_["iron"], .09, .09, 1.3, None, (sx * 1.55, sy * 1.55, 9.6), None, 0) for sx in (-1, 0, 1) for sy in (-1, 0, 1) if sx or sy] + [tube(M_["iron"], [(1.95 * a, 1.95 * b, 8.95) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .025, closed=True, n=6)] + [box(shade((1, .60, .26), 1.4), .6, .04, .9, None, (0, -1.31, z), None, 0) for z in (2.2, 4.8)] + [tube(M_["iron"], [(0, 0, 10.3), (0, 0, 12.4)], .035, n=6), box(M_["dark"], .9, .06, 2.0, None, (.6, -1.31, 1.0), None, .01)]; person_sil(L, M_["black"], -.4, -1.56, 9.1, 1.0); join(L).parent = e; r = anim(ball(glow((1, .04, .02), 40.), .20, e, (0, 0, 12.5), n=16)); l = light("POINT", (0, 0, 12.3), 200, (1, .06, .03), .2, parent=e); return e, r, l
def dog():
    f = mat("dogf", (.36, .19, .075), .9, sheen=.6, bump=(90, .7), vary=.6, vscale=7, col2=(.62, .50, .34)); e = anim(empty()); L = [ball(f, 1, None, (0, .10, .30), (.75, 0, 0), (.13, .25, .15), n=24), ball(f, 1, None, (0, .20, .12), None, (.15, .15, .13), n=20)] + [tube(f, [(sd * .07, -.02, .34), (sd * .07, -.06, .02)], .034, n=10) for sd in (-1, 1)] + [ball(f, 1, None, (sd * .07, -.085, .025), None, (.04, .06, .026), n=12) for sd in (-1, 1)] + [ball(f, 1, None, (sd * .13, .06, .03), None, (.045, .10, .032), n=12) for sd in (-1, 1)] + [tube(cloth("collr", (.45, .03, .025), "leather"), [(.095 * math.cos(a), -.045 + .085 * math.sin(a), .485 + .03 * math.sin(a)) for a in np.linspace(0, 2 * pi, 25)[:-1]], .016, closed=True, n=8)]; join(L).parent = e; h = anim(empty(e, (0, -.06, .60))); dk = S()["black"]; H = [ball(f, 1, None, (0, 0, .02), None, (.125, .125, .12), n=24), ball(mat("dogm", (.62, .50, .34), .9, bump=(90, .5)), 1, None, (0, -.13, -.03), None, (.065, .085, .055), n=18), ball(dk, 1, None, (0, -.21, -.005), None, (.026, .020, .020), n=12), ball(mat("tongd", (.55, .12, .12), .4), 1, None, (0, -.165, -.085), (.4, 0, 0), (.028, .045, .010), n=12)] + [ball(f, 1, None, (sd * .125, .02, .00), (0, sd * .25, 0), (.026, .06, .105), n=16) for sd in (-1, 1)]
    for sd in (-1, 1): H += [ball(mat("eyw", (.8, .78, .72), .1, coat=1), .030, None, (sd * .050, -.095, .055), n=14), ball(dk, .021, None, (sd * .050, -.112, .056), n=12)]
    join(H).parent = h; t = anim(empty(e, (0, .30, .12))); tube(f, [(0, 0, 0), (0, .10, .05), (0, .15, .16), (0, .13, .26)], .032, t, taper=lambda k: 1 - .5 * k); return dict(root=e, head=h, tail=t)
def hills(y, z=0., seed=0, w=160, h=9, col=(.018, .030, .055)):
    v = [(lerp(-w, w, i / 90), y + 30 * j / 6, z - 3 + (h + 3) * (.55 + .45 * noise.noise(Vector((i * .09 + seed, seed, 0)))) * math.sin(j / 6 * pi / 2) ** .8) for j in range(7) for i in range(91)]; return mesh("hill", v, grid_faces(91, 7, False), mat("hillm%d" % seed, col, .95, vary=.8, vscale=.10, bump=(1.2, .8)))
def horizon_lights(y, n=260, x=130, seed=1, z=(1., 4.)):
    rs = np.random.RandomState(seed); p = np.stack([rs.uniform(-x, x, n), y + rs.uniform(0, 12, n), rs.uniform(*z, n)], 1); return dots(glow((1, .66, .32), 7.), p, rs.uniform(.10, .28, n))
def airfield():
    g = {}; M_ = S(); nightsky(strength=1.25); gm = NG("groundg", .95); c = gm.mix(gm.r(gm.noise(.8, 6), .35, .7), (.020, .045, .018), (.050, .062, .026)); c = gm.mul(gm.r(gm.noise(40, 3), .4, .7, 0, .7), c, .5); gm.bump(gm.noise(16, 5), .8, .06); mesh("gr", [(lerp(-150, 150, i / 40), lerp(-30, 130, j / 40), -.02) for j in range(41) for i in range(41)], grid_faces(41, 41, False), gm.done(c)); g["m"] = M_; return g
