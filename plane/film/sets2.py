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
def opening(L, M_, x, z, w, h, lit, r, style=0):
    """Sash window: recessed room, curtains, frame, sill, lintel."""
    tr = M_["trim"]; fr = M_["wf"]; room = shade(WARM[lit % 5], (2.4, 1.7, 1.2)[lit % 3] * (1 if lit < 8 else .5)) if lit >= 0 else mat("darkroom", (.012, .014, .022), .5); d = .42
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
    dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new("txtm", me); q.matrix_world = o.matrix_world.copy(); bpy.context.scene.collection.objects.link(q); q.rotation_euler = o.rotation_euler; q.location = o.location; bpy.data.objects.remove(o); return q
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
            for i in range(n): opening(L, M_, -w / 2 + (i + .5) * q, G0 + fl * FH + .62 + wh / 2, ww, wh, r.randrange(12) if r.random() < litp else -1, r, seed % 2)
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
    def __init__(s, side=1, y=5., w=6.4, name="BAR"):
        r = random.Random(4); M_ = S(); M_["wf"] = plasterwall((.12, .16, .13)); s.root = R0 = empty(None, (side * FACE, y, 0), (0, 0, -side * pi / 2)); L = []; wall = bricks(*BR[0]); G0 = 3.3; up = house("barup", w, 4, 0, "BAR", (.05, .10, .07), 5, .5, esc=False)
        up.parent = R0; bpy.data.objects.remove(up); q = w / 4; FH = 2.55; floors = 4; H = G0 + floors * FH + .55; ww, wh = .88, 1.42
        for i in range(5): x0 = -w / 2 + i * q - (q - ww) / 2 if i else -w / 2; x1 = -w / 2 + i * q + (q - ww) / 2 if i < 4 else w / 2; bx(L, wall, x1 - x0, .30, H - G0, (x0 + x1) / 2, .15, (G0 + H) / 2, 0)
        for fl in range(5):
            za = G0 + (fl - 1) * FH + .62 + wh if fl else G0; zb_ = G0 + fl * FH + .62 if fl < 4 else H; [bx(L, wall, ww, .30, zb_ - za, -w / 2 + (i + .5) * q, .15, (za + zb_) / 2, 0) for i in range(4)]
        for fl in range(4):
            for i in range(4): opening(L, M_, -w / 2 + (i + .5) * q, G0 + fl * FH + .62 + wh / 2, ww, wh, r.randrange(12) if r.random() < .55 else -1, r, 1)
        bx(L, M_["trim"], w + .1, .62, .16, 0, -.02, H, .02); bx(L, wall, w, .28, .5, 0, .16, H + .3, 0); fire_escape(L, M_, -w / 2 + 1.5 * q, 2 * q - .3, G0, FH, 4)
        sf = paint((.045, .105, .070), .3, .5, .3); gd = metal((.72, .46, .15), .25); s.dx = dx = 1.35; bx(L, sf, w, .22, .78, 0, -.03, G0 - .42, .02); bx(L, gd, w, .24, .03, 0, -.03, G0 - .06, 0); bx(L, gd, w, .24, .03, 0, -.03, G0 - .80, 0); a, b = -w / 2 + .30, dx - .72; wx, W2 = (a + b) / 2, b - a
        for xx in (-w / 2 + .15, dx - .66, dx + .66, w / 2 - .15): bx(L, sf, .28 if abs(xx) > 2.5 else .16, .30, G0 - .80, xx, .02, (G0 - .80) / 2, .02)
        bx(L, sf, W2, .24, .72, wx, .05, .36, .02); [bx(L, sf, W2 / 4 - .12, .03, .46, a + (i + .5) * W2 / 4, -.08, .37, .015) for i in range(4)]; bx(L, sf, w / 2 - dx - .90, .24, G0 - .8, (dx + .72 + w / 2 - .3) / 2, .05, (G0 - .8) / 2, .02)
        L.append(mesh("in", [(-w / 2, 2.3, 0), (w / 2, 2.3, 0), (w / 2, 2.3, G0), (-w / 2, 2.3, G0)], [(0, 1, 2, 3)], shade((1, .48, .16), 1.7), False)); bx(L, M_["woody"], w - .3, 2.3, .04, 0, 1.18, .02, 0); bx(L, M_["dark"], w - .3, 2.3, .04, 0, 1.18, G0 - .75, 0); [person_sil(L, M_["black"], x, yy, .9, k) for x, yy, k in ((-2.3, 1.7, 1.), (-1.6, 1.9, 1.1), (-.9, 1.6, .95), (.1, 1.9, 1.05))]; [L.append(lathe([(.17, 0), (.05, .16)], glow((1, .66, .30), 7.), 20, loc=(x, 1.0, 2.0), cap=False)) for x in (-2.0, -.7, 1.4)]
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
def street(y0=-6, y1=84, barside=1, bary=5., skip=(), lamps=None, bar=True, order=0, near_lights=5, cars=True, ends=True):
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
            if bar and sd == barside and y < bary + 3.2 and y + 5 > bary - 3.2: y = bary + 3.2; continue
            H = HOUSES[i % len(HOUSES)]; w = H[1]
            if bar and sd == barside and y < bary - 3.2 and y + w > bary - 3.2: w_ = bary - 3.2 - y; o = house(*H); o.location = (sd * FACE, bary - 3.2 - w / 2, 0); o.rotation_euler = (0, 0, -sd * pi / 2); y = bary + 3.2; i += 1; continue
            o = house(*H); o.location = (sd * FACE, y + w / 2, 0); o.rotation_euler = (0, 0, -sd * pi / 2); y += w; i += 1
    if bar: g["bar"] = BarFront(barside, bary)
    # lamps with real light close by, glow only far away
    g["lamps"] = []; ys = lamps or list(np.arange(y0 + 3.2, y1 - 6, 7.5))
    for k, y in enumerate(ys):
        sd = 1 if k % 2 else -1; o = lamppost(); o.location = (sd * 4.05, y, .11); o.rotation_euler = (0, 0, 0 if sd > 0 else pi); lx = sd * 3.2; c = cone((lx, y, 4.35), .10, 1.65, 4.3, (1, .60, .26), .24)
        if k < near_lights + 3: l = light("SPOT", (lx, y, 4.30), 520 if k < near_lights else 380, (1, .58, .24), .12, spread=2.3); g["lamps"].append(l)
    r = random.Random(9 + order)
    if cars:
        g["cars"] = []
        for sd in (-1, 1):
            for j, y in enumerate(np.arange(8.6 if sd > 0 else 6.2, y1 - 8, 5.6)):
                if r.random() < .14 and y > 20: continue
                c = car(YEL, True) if r.random() < .16 else car(CARC[r.randrange(6)]); c.location = (sd * 2.24, y + r.uniform(-.3, .3), 0); c.rotation_euler = (0, 0, (pi if sd > 0 else 0) + r.uniform(-.02, .02)); g["cars"].append(c)
    for x, y, f in ((-3.75, 4.2, hydrant), (3.62, 10.4, bin_), (3.98, 10.9, bin_), (-4.55, 8.9, bin_), (-4.5, 9.6, crate), (-4.45, 1.2, crate), (3.7, 16.6, hydrant), (-4.5, 16., bin_)): o = f(); o.location = (x, y, .12); o.rotation_euler = (0, 0, r.uniform(0, 3))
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
def moonsky2(loc, r, col=(1, .93, .78), es=5.5, halo=1.):
    m = NG("moonm", .9); c = m.mix(m.r(m.noise(1.1 / r * 2.2, 5), .42, .62), col, tuple(x * .62 for x in col)); o = ghost(ball(m.done(col, None, c, es), r, None, loc, n=40)); return o
def nightsky(top=(.010, .020, .062), hor=(.070, .105, .215), stars=True, strength=1., clouds=.5):
    """Night gradient, stars, and soft moonlit cloud banks."""
    w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; b = nt.nodes["Background"]; N = nt.nodes.new; K = nt.links.new; c = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); K(c.outputs["Generated"], s.inputs[0]); r = N("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = -.02; r.inputs[2].default_value = .62; K(s.outputs[2], r.inputs[0]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = (*hor, 1); x.inputs[7].default_value = (*top, 1); K(r.outputs[0], x.inputs[0]); col = x.outputs[2]
    if clouds: mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 3.4); K(c.outputs["Generated"], mp.inputs[0]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.6; n.inputs["Detail"].default_value = 7; K(mp.outputs[0], n.inputs["Vector"]); q = N("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs[1].default_value = .50; q.inputs[2].default_value = .74; q.inputs[4].default_value = clouds; K(n.outputs[0], q.inputs[0]); y = N("ShaderNodeMix"); y.data_type = "RGBA"; y.inputs[7].default_value = (.115, .150, .270, 1); K(q.outputs[0], y.inputs[0]); K(col, y.inputs[6]); col = y.outputs[2]
    if stars: v = N("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 95; K(c.outputs["Generated"], v.inputs["Vector"]); q = N("ShaderNodeMapRange"); q.inputs[1].default_value = .085; q.inputs[2].default_value = .02; q.inputs[4].default_value = 1.6; K(v.outputs["Distance"], q.inputs[0]); m = N("ShaderNodeMath"); m.operation = "MULTIPLY"; K(q.outputs[0], m.inputs[0]); K(v.outputs["Color"], m.inputs[1]); a = N("ShaderNodeMix"); a.data_type = "RGBA"; a.blend_type = "ADD"; a.inputs[0].default_value = 1; K(col, a.inputs[6]); K(m.outputs[0], a.inputs[7]); col = a.outputs[2]
    K(col, b.inputs[0]); b.inputs[1].default_value = strength
def cloud(loc, k, seed=0, col=(.16, .20, .33), es=.0):
    m = mat("cloudm%s" % (col,), col, 1, emit=0); m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*col, 1); m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .22; r = random.Random(seed); L = [ball(m, 1, None, (r.uniform(-1, 1) * k, r.uniform(-.25, .25) * k, r.uniform(-.10, .14) * k), None, (k * r.uniform(.35, .6), k * .3, k * r.uniform(.12, .24)), n=20, fn=lambda p: p * (1 + .22 * noise.noise(p * 2.3 + Vector((seed, 0, 0))))) for _ in range(9)]; o = join(L); o.location = loc; return o
def city_end(g, y):
    r = random.Random(3); A = [citywin(1.5, 1.9, .42, 2.0), citywin(1.2, 1.7, .34, 1.7, (.045, .045, .065)), citywin(1.9, 2.2, .5, 1.6, (.035, .045, .07))]
    for i in range(30): x = r.uniform(-62, 62); yy = y + r.uniform(16, 74); tower(x, yy, r.uniform(7, 13), r.uniform(7, 13), r.uniform(18, 44) * (1.25 if abs(x) > 12 else .62), A[i % 3], r.choice((1, 2, 3)), r.random() < .3)
    bridge(g, y + 12, -2, 30, 24, 2.)
