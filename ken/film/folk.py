"""People of this film.  Nobody shares a head, a body, hair or clothes with anybody else."""
from apes import *
def tomesh(o):
    dg = workshop([o]); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new("txtm", me); bpy.context.scene.collection.objects.link(q); q.rotation_euler = o.rotation_euler; q.location = o.location; bpy.data.objects.remove(o); return q
@cached
def hawaii(key, base, petal, leaf, k=9.):
    """Printed holiday shirt: five-petal flowers and leaves wrapped round the body, woven cotton underneath."""
    g = NG(key, .78, sheen=.25); an = g.ma("ARCTAN2", g.x(0), g.ma("MULTIPLY", g.x(1), -1)); uv = g.n("CombineXYZ", {0: g.ma("MULTIPLY", an, .24), 1: g.x(2)}).outputs[0]; c = g.mix(g.r(g.noise(5, 3), .3, .7), base, tuple(x * .72 for x in base))
    for i, (sc, col, pet, r0, r1) in enumerate(((k * .8, leaf, 2, .10, .30), (k, petal, 5, .22, .15), (k, tuple(min(1, x * 1.25 + .05) for x in petal), 5, .10, .06), (k, (.95, .70, .10), 5, .055, 0))):
        o = g.n("VectorMath", {0: uv, 1: (.37 if i == 0 else 0, .21 if i == 0 else 0, 0)}, operation="ADD").outputs[0]; v = g.n("TexVoronoi", {"Vector": o, "Scale": sc, "Randomness": .55}, voronoi_dimensions="2D"); d = g.n("SeparateXYZ", {0: g.n("VectorMath", {0: g.n("VectorMath", {0: o, 1: (sc, sc, 0)}, operation="MULTIPLY").outputs[0], 1: g.n("VectorMath", {0: v.outputs["Position"], 1: (sc, sc, 0)}, operation="MULTIPLY").outputs[0]}, operation="SUBTRACT").outputs[0]}).outputs
        rnd = g.n("SeparateColor", {0: v.outputs["Color"]}).outputs[0]; th = g.ma("ADD", g.ma("ARCTAN2", d[0], d[1]), g.ma("MULTIPLY", rnd, 6.28)); rr = g.ma("ADD", r0, g.ma("MULTIPLY", g.ma("ABSOLUTE", g.ma("COSINE", g.ma("MULTIPLY", th, pet / 2))), r1)); c = g.mix(g.r(g.ma("SUBTRACT", rr, v.outputs["Distance"]), -.008, .008), c, col)
    w = g.ma("ADD", g.noise(1, 1, (520, 520, 45)), g.noise(1, 1, (60, 60, 560))); c = g.mul(g.r(w, .8, 1.15, .6, 0), c, .62); g.bump(g.ma("ADD", g.ma("MULTIPLY", w, .7), g.ma("MULTIPLY", g.noise(11, 3), 1.6)), .5, .008); return g.done(c)
def printed(s, lines, col, z, size, x=0., back=False):
    """Letters pressed onto the shirt: every point of the text lies on the body surface."""
    m = mat("ink%s" % (col,), col, .75); bv = BVHTree.FromPolygons([v.co for v in s.body.data.vertices], [tuple(p.vertices) for p in s.body.data.polygons])
    def lie(p):  # drop the point onto the real, wrinkled cloth
        d = Vector((-p.x, -p.y, 0)).normalized(); h = bv.ray_cast(p - d * .15, d); return h[0] - d * .0042 if h[0] is not None else p
    for i, ln in enumerate(lines):
        o = tomesh(text(ln, m, size, font="caption.ttf", ext=.0)); 
        for v in o.data.vertices: v.co = lie(s.out(x + v.co.x, z - i * size * 1.08 + v.co.y, .026))
        o.rotation_euler = (0, 0, 0); o.parent = s.tor; add(s, o)
        if back:
            o = tomesh(text(ln, m, size, font="caption.ttf", ext=.0))
            for v in o.data.vertices: v.co = lie(s.out(-x - v.co.x, z - i * size * 1.08 + v.co.y, .026, True))
            o.rotation_euler = (0, 0, 0); o.parent = s.tor; add(s, o)
def bucket(s, m, band_, z=.10, brim=.085, tip=0., tag=False):
    """Soft fishing hat with stitched, drooping brim."""
    rx, ry, cy = s.ring(z, .020); top = max(p.z for p in s.hv) - z + .030; b = brim / rx; wob = lambda p, a: Vector((p.x, p.y, p.z + .010 * math.sin(a * 3 + 1) * clamp((math.hypot(p.x / rx, p.y / ry) - 1.02) / .2)))
    A = [lathe(smoothprof([(1.0, .012), (1 + b * .5, -.030), (1 + b, -.066), (1 + b * 1.02, -.058), (1 + b * .5, -.018), (1.015, .026)], 5) + s.clear(smoothprof([(1.015, .027), (.99, top * .45), (.93, top * .86), (.84, top), (.45, top + .012), (.0005, top + .014)], 5), z), m, 64, sx=rx, sy=ry, fn=wob, cap=False), lathe([(1.02, .026), (1.034, .030), (1.026, .066), (1.012, .070)], band_, 64, sx=rx, sy=ry, cap=False)]
    st = mat("hatst", (.75, .68, .52), .8); A += [tube(st, [wob(Vector((rx * (1 + b * k) * math.cos(a), ry * (1 + b * k) * math.sin(a), h)), a) for a in np.linspace(0, 2 * pi, 73)[:-1]], .0016, closed=True, n=4) for k, h in ((.35, -.006), (.68, -.030))]
    o = join(A); o.parent = s.head; o.location = (0, cy, z); o.rotation_euler = (tip, 0, 0); s.hat = o
    if tag:
        s.tag = anim(empty(o, (rx * (1 + b) * .80, -ry * (1 + b) * .62, -.062))); st2 = mat("string", (.85, .82, .74), .8); pt = mat("cardtag", (.90, .86, .74), .7, bump=(160, .2)); tube(st2, [(0, 0, 0), (.004, -.002, -.03), (0, 0, -.060)], .0022, s.tag, n=6); box(pt, .072, .005, .105, s.tag, (0, 0, -.112), None, .004); t = tomesh(text("$4.99", mat("tagred", (.70, .03, .03), .6), .026, font="caption.ttf", ext=.001)); t.parent = s.tag; t.rotation_euler = (pi / 2, 0, 0); t.location = (0, -.0036, -.108); t2 = tomesh(text("SALE", mat("tagblk", (.03, .03, .03), .6), .018, font="caption.ttf", ext=.001)); t2.parent = s.tag; t2.rotation_euler = (pi / 2, 0, 0); t2.location = (0, -.0036, -.138); ring_c = tube(mat("steel", (.5, .5, .5), .3, 1), [(.008 * math.cos(a), -.003, -.070 + .008 * math.sin(a)) for a in np.linspace(0, 6.28, 13)[:-1]], .002, s.tag, closed=True, n=5)
    return o
def drops(s, n, seed=1, r=.007, zr=(-.7, .85), front=True):
    """Beads of water standing on the skin."""
    k = "drop"; m = mat(k, (.93, .96, 1.), .04, coat=1, alpha=.30, spec=1.); rs = np.random.RandomState(seed)
    for i in range(n):
        x, z = rs.uniform(-.82, .82) * s.W, rs.uniform(*zr) * s.H; p = s.on(x, z, .001)
        if p.y > -.03: continue
        if any((Vector((abs(p.x), p.z)) - Vector((s.eyes["L"].location.x, s.eyes["L"].location.z))).length < s.ER * 1.25 for _ in (0,)): continue
        q = r * rs.uniform(.5, 1.25); ball(m, 1, s.head, p, None, (q, q * .75, q * 1.35), n=12)
def wetskin(s):
    b = s.skin.node_tree.nodes["Principled BSDF"].inputs; b["Coat Weight"].default_value = 1; b["Coat Roughness"].default_value = .07
def camera_(s, strapcol=(.05, .04, .035), z=.10):
    """35 mm camera on a neck strap, resting on the chest."""
    bk, sv, gl = mat("cam_b", (.015, .015, .017), .5, bump=(190, .4)), mat("cam_s", (.60, .60, .60), .28, 1), mat("cam_g", (.02, .03, .06), .04, coat=1); p = s.out(0, z, .045); L = [box(bk, .125, .045, .062, None, None, None, .008), box(sv, .127, .047, .020, None, (0, 0, .038), None, .006), box(sv, .040, .046, .022, None, (0, 0, .055), None, .006), cyl(bk, .029, .042, None, (0, -.018, -.002), (pi / 2, 0, 0), n=28), cyl(sv, .031, .010, None, (0, -.046, -.002), (pi / 2, 0, 0), n=28), cyl(gl, .022, .004, None, (0, -.057, -.002), (pi / 2, 0, 0), n=24), cyl(sv, .009, .012, None, (.042, 0, .046), n=14), box(gl, .020, .003, .012, None, (.040, -.024, .036), None, .001)]; o = join(L); o.parent = s.tor; o.location = p; o.rotation_euler = (.12, 0, 0); m = cloth("cstrap%s" % (strapcol,), strapcol, "leather")
    for sd in (-1, 1): add(s, strap(m, [Vector((sd * .064, p.y, p.z + .02))] + [s.out(sd * lerp(.075, .11, k), lerp(z + .06, s.z1 - .05, k), .016) for k in np.linspace(0, 1, 9)], .008, .002, s.tor))
def fanny(s, col, z=-.03):
    m = cloth("fp%s" % (col,), col, "satin"); band(s, z - .012, z + .014, mat("fpb", (.02, .02, .022), .7), .008, .005); add(s, patch(m, lambda u, v: s.out((u - .5) * .22, z + (v - .5) * .10, .014 + .055 * (math.sin(u * pi) * math.sin(v * pi)) ** .5), 18, 12, s.tor, .004)); add(s, tube(mat("zipm", (.7, .7, .7), .3, 1), [s.out((u - .5) * .17, z + .026, .068 * math.sin(u * pi) ** .5 + .010) for u in np.linspace(.08, .92, 12)], .003, s.tor, n=6))
def tee(s, col, key, z=None, size=.052, ink=(.95, .93, .88)): printed(s, ("FREE", "KEN", "ALLEN"), ink, z if z is not None else s.shz - .055, size * 1.22, back=True)

# ================================================================= the two keepers
def keeperA(dis=False):
    kh = cloth("ka_k", (.43, .35, .19), "cotton", (.33, .26, .13)); tr = cloth("ka_t", (.17, .15, .085), "cotton"); ha = hawaii((.035, .19, .36), (.92, .30, .22), (.12, .42, .22), 8.); top = ha if dis else kh; sh = cloth("ka_sh", (.62, .52, .36), "cotton")
    def dress(s):
        s.fat_ = 0; collar(s, top, None, h=.050, spread=.055, tip=.055); placket(s, top, -.10, .50, 6, mat("wbtn", (.75, .72, .65), .3, coat=.5)); band(s, -.15, -.125, top, .002, .006)
        if dis: camera_(s, z=.16); bucket(s, cloth("ka_bh", (.80, .74, .58), "cotton"), cloth("ka_bb", (.62, .12, .08), "cotton"), .20, .095, .03, True)
        else:
            [pocket(s, kh, sd * .092, .36, .075, .08, True, (.25, .19, .09)) for sd in (-1, 1)]; b = mat("badge", (.80, .60, .22), .25, 1); belt(s, -.07); add(s, ball(b, 1, s.tor, s.out(.092, .455, .012), None, (.022, .007, .026), n=16)); cap_(s, cloth("ka_cap", (.10, .16, .075), "cotton"), cloth("ka_vis", (.06, .10, .045), "cotton"), .21, .0, .02, .15, .12, True); printed(s, ("ZOO",), (.12, .20, .08), .335, .030, -.092)
        glasses(s, .072, m=mat("specA", (.10, .055, .03), .25, coat=.8)); moustache(s, .098, .060, 620, .75, (.42, .41, .40), .017)
    return Toon("keeperA", head=(.185, .230, .350), jaw=.10, crown=.06, cheek=.02, chin=.22, eyes=(.076, .070, .056), eye=(.16, .30, .40), lids=.16, nose=("hook", 1.15), mouth=(-.58, .72), tone=(.76, .50, .38), blush=.35, hair=(.38, .37, .36), style="under", hatz=.20 if dis else .21, hairn=1500, brow=(1.25, (.36, .35, .34)), ears=1.15,
        body=((-.15, .155, .125), (.05, .148, .118), (.28, .172, .128), (.46, .190, .130), (.55, .150, .112), (.62, .070, .070)), leg=.98, hip=(.072, .14), th=(.074, .058), sh=(.172, .515), arm=(.305, .285), ar=(.060, .046), hand=1.05, neck=.056, top=top, sleeve=top, trous=sh if dis else tr, shorts=dis, sock=(.80, .78, .72) if dis else None, fore=True, shoe=(.36, .18, .07) if dis else (.05, .028, .015), foot=1.12, extra=(dress,), seed=212, hc=.62 + .20 + .31)
def keeperB(dis=False):
    kh = cloth("kb_k", (.40, .33, .19), "cotton", (.27, .20, .10)); tr = cloth("kb_t", (.16, .14, .08), "cotton"); ha = hawaii((.80, .16, .10), (.98, .78, .22), (.05, .30, .16), 7.); top = ha if dis else kh; sh = cloth("kb_sh", (.22, .34, .44), "cotton")
    def dress(s):
        s.fat_ = 1.6; collar(s, top, None, h=.045, spread=.055, tip=.05); placket(s, top, .0, .36, 5, mat("wbtn", (.75, .72, .65), .3, coat=.5)); band(s, -.16, -.03, s.trous, .004, .006)
        if dis: bucket(s, cloth("kb_bh", (.24, .42, .24), "cotton"), cloth("kb_bb", (.85, .72, .30), "cotton"), .135, .080, -.06); fanny(s, (.62, .05, .30), .02)
        else: [pocket(s, kh, sd * .13, .235, .085, .08, True, (.25, .19, .09)) for sd in (-1, 1)]; belt(s, -.05); printed(s, ("ZOO",), (.12, .20, .08), .222, .032, -.13); add(s, tube(s.brass, [s.out(-.20 + .022 * math.cos(a), -.085 + .022 * math.sin(a), .03) for a in np.linspace(0, 6.28, 17)[:-1]], .003, s.tor, closed=True, n=6), *[box(s.brass, .010, .004, .055, s.tor, s.out(-.20 + (i - 1) * .016, -.135, .032), (0, (i - 1) * .3, 0), .001) for i in range(3)])
        drops(s, 34, 5, .0085, (-.3, .75) if not dis else (-.5, .30))
    return Toon("keeperB", head=(.330, .310, .285), jaw=-.10, crown=.16, cheek=.18, eyes=(.106, .030, .066), eye=(.24, .13, .05), lids=.10, nose=("button", 1.75), mouth=(-.52, 1.0), tone=(.86, .50, .39), blush=.95, hair=(.30, .15, .07), style=None, hatz=.135 if dis else 9, brow=(1.0, (.26, .13, .06)), ears=1.0,
        body=((-.16, .235, .205), (-.02, .325, .290), (.10, .352, .325), (.22, .315, .270), (.33, .220, .185), (.39, .125, .118)), belly=.05, leg=.40, hip=(.125, .2), th=(.125, .095), sh=(.262, .285), arm=(.180, .160), ar=(.088, .062), hand=.98, neck=.125, top=top, sleeve=top, trous=sh if dis else tr, shorts=dis, sock=(.82, .80, .76) if dis else None, fore=True, shoe=(.65, .62, .56) if dis else (.045, .025, .014), extra=(dress,), seed=227, hc=.39 + .225)

# ================================================================= visitors (tee=True: dressed for the fan club)
FT = lambda n, tee_, col, normal: cloth("fan_" + n, col, "cotton") if tee_ else normal
def dad(tee_=False):
    p = FT("dad", tee_, (.70, .10, .07), cloth("dad_p", (.86, .62, .14), "cotton", stripes=((.88, .84, .74), .085, .3)))
    def dress(s):
        s.fat_ = 1; band(s, -.16, -.05, s.trous, .004, .006)
        if tee_: tee(s, 0, 0, .30, .070)
        else: collar(s, p, None, h=.045, spread=.05, tip=.045); placket(s, p, .26, .42, 2, mat("wbtn", (.75, .72, .65), .3, coat=.5)); camera_(s, z=.13)
        rx, ry, cy = s.ring(.15, .014); g = mat("visor_g", (.08, .30, .14), .3, coat=.6); o = join([lathe([(1.0, -.012), (1.03, -.01), (1.03, .040), (1.0, .042)], cloth("visor_b", (.85, .82, .74), "cotton"), 60, sx=rx, sy=ry, cap=False), patch(g, lambda u, v: Vector(((rx + .16 * v * .6) * math.sin((u - .5) * 2.2), -(ry + .16 * v) * math.cos((u - .5) * 2.2), .0 - .05 * v)), 26, 8, None, .006)]); o.parent = s.head; o.location = (0, cy, .15)
        moustache(s, .085, .040, 420, .5, (.24, .11, .04), .015)
    return Toon("dad", head=(.285, .290, .320), jaw=.02, crown=.12, cheek=.10, chin=.02, eyes=(.100, .040, .068), eye=(.10, .28, .16), lids=.16, nose=("ball", 1.45), mouth=(-.56, 1.05), tone=(.85, .47, .36), blush=.85, hair=(.26, .12, .045), hatz=.150, style="bald", hairn=1500, brow=(1.2, (.24, .11, .04)), body=((-.16, .225, .195), (.0, .285, .260), (.14, .295, .275), (.30, .255, .205), (.42, .200, .150), (.49, .100, .095)), belly=.06, leg=.62, hip=(.105, .18), th=(.105, .078), sh=(.235, .375), arm=(.235, .215), ar=(.084, .060), neck=.09, top=p, sleeve=p, trous=cloth("dad_s", (.52, .42, .27), "cotton"), shorts=True, sock=(.85, .83, .78), fore=True, shoe=(.30, .14, .05), extra=(dress,), seed=301, hc=.49 + .27)
def aero(tee_=False):
    w = FT("aero", tee_, (.10, .42, .46), cloth("aero_w", (.85, .12, .42), "satin", (.62, .07, .30))); y = cloth("aero_y", (.90, .80, .12), "satin")
    def dress(s):
        s.fat_ = 0
        if tee_: tee(s, 0, 0, .33, .050)
        else: band(s, .27, .35, y, .003, .005); band(s, -.10, -.06, y, .002, .008); z = mat("zip", (.72, .66, .52), .3, 1); [add(s, box(z, .012, .006, .005, s.tor, s.out(0, -.05 + i * .011, .010), None, 0)) for i in range(42)]; add(s, tube(w, [s.surf(a, s.z1 - .015, .012) for a in np.linspace(0, 6.28, 41)[:-1]], .022, s.tor, closed=True, n=10))
        rx, ry, cy = s.ring(.155, .022); o = lathe([(1.0, -.026), (1.04, -.018), (1.04, .018), (1.0, .026)], cloth("aero_h", (.15, .85, .62), "knit"), 60, sx=rx, sy=ry, cap=False); o.parent = s.head; o.location = (0, cy, .155); o.rotation_euler = (.10, 0, 0); m = mat("hoop", (.95, .75, .15), .2, 1); [tube(m, [(sd * (s.ring(-.12)[0] + .022), .02 + .040 * math.sin(a), -.165 + .040 * math.cos(a)) for a in np.linspace(0, 6.28, 25)[:-1]], .0055, s.head, closed=True, n=6) for sd in (-1, 1)]
    return Toon("aero", head=(.235, .250, .300), jaw=.26, crown=.02, cheek=.09, eyes=(.092, .045, .074), eye=(.20, .10, .035), lids=.18, nose=("button", 1.3), mouth=(-.54, .95), tone=(.33, .165, .095), blush=.3, hair=(.030, .016, .010), style="curly", hairn=5200, brow=(.7, None), lash=True, lipc=(.62, .06, .16), ears=.8, body=((-.11, .170, .150), (.03, .140, .118), (.20, .172, .150), (.33, .180, .130), (.43, .140, .108), (.51, .062, .062)), leg=.78, hip=(.078, .13), th=(.086, .060), sh=(.160, .395), arm=(.240, .225), ar=(.070, .052), hand=.92, neck=.054, top=w, trous=cloth("aero_l", (.16, .10, .48), "satin", stripes=((.05, .60, .62), .10, .3)), shoe=(.80, .78, .74), foot=.98, extra=(dress,), seed=311, hc=.51 + .245)
def surfer(tee_=False):
    t = FT("surf", tee_, (.90, .87, .78), cloth("surf_t", (.05, .50, .54), "cotton", stripes=((.95, .52, .12), .16, .25)))
    def dress(s):
        s.fat_ = 0
        if tee_: tee(s, 0, 0, .38, .052, (.75, .10, .06))
        band(s, -.13, -.10, t, .002, .006); m = furm((.72, .52, .20)); rs = np.random.RandomState(4); P, D = [], []  # long at the back
        while len(P) < 2600:
            u = Vector(rs.normal(0, 1, 3)).normalized(); az = abs(math.atan2(u.x, -u.y))
            if az > 1.75 and -.75 < u.z < .35: P.append(s.hf(u)); D.append((u.x * .3, .35, -1.))
        fur(P, D, .20, m, s.head, 6, .0028, 8, .5, sag=.1); sh = mat("shades", (.015, .015, .02), .06, coat=1)
        neck_ = mat("shell", (.88, .82, .70), .4, bump=(60, .2)); [add(s, ball(neck_, 1, s.tor, s.surf(a, s.z1 - .012 - .035 * max(0, -math.sin(a)), .012), (a, 0, a), (.011, .008, .009), n=8)) for a in np.linspace(0, 6.28, 27)[:-1]]
    return Toon("surfer", head=(.240, .260, .325), jaw=.12, crown=.04, cheek=.0, chin=.24, box_=1.08, eyes=(.092, .055, .064), eye=(.08, .34, .50), lids=.34, nose=("natural", 1.10), mouth=(-.55, 1.15), tone=(.74, .40, .235), blush=.35, hair=(.60, .42, .15), style="messy", hairn=3800, brow=(.9, (.42, .28, .10)), ears=.95, body=((-.12, .160, .130), (.05, .155, .125), (.26, .215, .150), (.44, .235, .150), (.53, .160, .115), (.60, .078, .078)), leg=.86, hip=(.080, .14), th=(.092, .066), sh=(.222, .470), arm=(.280, .255), ar=(.076, .056), hand=1.1, neck=.074, top=t, sleeve=t if tee_ else skin2((.74, .40, .235), .240, .260, .325, .35), trous=cloth("surf_s", (.92, .36, .22), "cotton", (.75, .22, .14)), shorts=True, fore=True if tee_ else "bare", shoe=(.20, .12, .07), extra=(dress,), seed=321, hc=.60 + .275)
def gran(tee_=False):
    d = hawaii((.32, .14, .42), (.92, .70, .80), (.20, .42, .24), 10.); t = FT("gran", tee_, (.86, .62, .14), d)
    def dress(s):
        s.fat_ = .3; skirt(s, d, ((.09, .206, .190), (-.03, .232, .215), (-.18, .262, .245), (-.33, .285, .268)), 9, .06); st = cloth("straw", (.80, .60, .28), "knit", (.60, .42, .17)); brimhat(s, st, cloth("gr_rb", (.75, .10, .28), "satin"), .115, .190, .15, .04, False, .01); lens = mat("dkl", (.012, .010, .014), .05, coat=1); fr = mat("cateye", (.85, .85, .80), .2, coat=.8); ex, ez, y = s.eyes["L"].location.x, s.eyes["L"].location.z, s.eyes["L"].location.y - s.ER - .012
        A = [patch(lens, lambda u, v, sd=sd: Vector((sd * ex + .088 * (u * 2 - 1) * math.sqrt(max(0, 1 - (v * 2 - 1) ** 2 * .92)), y - .012 * math.cos((u - .5) * 3), ez + .062 * (v * 2 - 1) + .024 * (u * 2 - 1) * sd)), 16, 12, None, .004) for sd in (-1, 1)] + [tube(fr, [(sd * ex + .092 * math.cos(a) * (1 + .10 * (math.cos(a) * sd > 0) * max(0, math.sin(a))), y - .010, ez + .066 * math.sin(a) + .026 * math.cos(a) * sd) for a in np.linspace(0, 6.28, 41)[:-1]], .0085, closed=True, n=8) for sd in (-1, 1)] + [tube(fr, [(sd * (ex + .088), y - .006, ez + .03), (sd * (s.ring(ez)[0] + .014), y + .12, ez + .022), (sd * (s.ring(ez)[0] + .014), .03, ez + .01)], .007, n=8) for sd in (-1, 1)] + [tube(fr, [(-.03, y - .012, ez + .012), (.03, y - .012, ez + .012)], .008, n=8)]
        o = join(A); o.parent = s.head
        if tee_: tee(s, 0, 0, .335, .054, (.45, .06, .10))
        else: pe = mat("pearl", (.85, .80, .72), .18, coat=1); [add(s, ball(pe, .012, s.tor, s.surf(a, s.z1 - .012 - .03 * max(0, -math.sin(a)), .012), n=10)) for a in np.linspace(0, 6.28, 25)[:-1]]
    return Toon("gran", head=(.250, .260, .270), jaw=.18, crown=.02, cheek=.15, chin=.12, eyes=(.088, .025, .060), eye=(.30, .40, .50), lids=.24, nose=("ball", 1.0), mouth=(-.54, .85), tone=(.83, .58, .48), blush=.55, hair=(.72, .70, .72), style="curly", hatz=.115, hairn=2600, brow=(.6, (.60, .58, .58)), lipc=(.60, .05, .12), ears=.9, body=((-.10, .220, .200), (.06, .205, .185), (.20, .225, .205), (.32, .205, .165), (.40, .155, .125), (.46, .072, .072)), leg=.50, hip=(.085, .14), sh=(.182, .345), arm=(.190, .180), ar=(.070, .046), hand=.86, neck=.060, top=t, skirt=True, fore=True, shoe=(.80, .76, .68), foot=.88, extra=(dress,), seed=331, hc=.46 + .235)
def girl(tee_=False):
    t = FT("girl", tee_, (.92, .40, .58), cloth("girl_t", (.95, .90, .80), "cotton", stripes=((.90, .25, .30), .04, .4))); de = cloth("girl_d", (.10, .19, .38), "denim", (.06, .12, .26))
    def dress(s):
        s.fat_ = 0; band(s, -.10, .045, de, .004, .008); hm = furm((.13, .055, .022))
        if tee_: tee(s, 0, 0, .225, .040)
        else: add(s, patch(de, lambda u, v: s.out((u - .5) * lerp(.20, .145, v), lerp(.03, .235, v), .013), 12, 12, s.tor, .006)); [add(s, strap(de, [s.out(sd * lerp(.062, .075, k), lerp(.225, .335, k), .016) for k in np.linspace(0, 1, 8)], .013, .003, s.tor), ball(s.brass, .011, s.tor, s.out(sd * .062, .220, .024), n=10)) for sd in (-1, 1)]; pocket(s, de, 0, .135, .085, .07, False, (.70, .50, .22))
        for sd in (-1, 1):  # pigtails
            p = s.hf(Vector((sd * .93, .10, .34)).normalized()); ball(mat("bobble", (.95, .20, .25), .2, coat=1), .024, s.head, p + Vector((sd * .018, 0, 0)), n=16); rs = np.random.RandomState(5 + sd); n = 1100; b = rs.uniform(0, 6.28, n); r = .020 * rs.uniform(0, 1, n) ** .5; P = np.stack([np.full(n, p.x + sd * .030), p.y + np.cos(b) * r, p.z + np.sin(b) * r], 1); fur(P, np.stack([np.full(n, sd * 1.), np.cos(b) * .55, .15 + np.sin(b) * .55], 1), .165, hm, s.head, 3, .0026, 9, .55, 12, .9, .012)
    return Toon("girl", head=(.262, .262, .280), jaw=.14, crown=.02, cheek=.12, eyes=(.100, .022, .086), eye=(.16, .30, .12), lids=.04, nose=("button", .85), mouth=(-.54, .95), tone=(.80, .50, .36), blush=.6, freckles=True, hair=(.13, .055, .022), style="slick", hairn=3400, brow=(.7, None), ears=.95, body=((-.09, .130, .115), (.05, .132, .118), (.18, .140, .118), (.28, .130, .105), (.35, .060, .060)), leg=.40, hip=(.062, .11), th=(.070, .054), foot=.80, sh=(.126, .255), arm=(.155, .145), ar=(.052, .040), hand=.76, neck=.048, top=t, sleeve=t, trous=de, fore=True, shoe=(.90, .22, .28), extra=(dress,), seed=341, hc=.35 + .225)
def flattop(tee_=False):
    j = FT("flat", tee_, (.09, .14, .34), cloth("flat_j", (.12, .28, .62), "satin", (.07, .18, .44)))
    def dress(s):
        s.fat_ = 0; wh = cloth("flat_w", (.90, .88, .84), "satin")
        if tee_: tee(s, 0, 0, .43, .056)
        else:
            z = mat("zip", (.72, .66, .52), .3, 1); [add(s, box(z, .012, .006, .005, s.tor, s.out(0, -.06 + i * .0115, .008), None, 0)) for i in range(50)]; band(s, .33, .40, wh, .002, .004); collar(s, j, None, h=.07, spread=.02, tip=.01)
        band(s, -.15, -.11, wh, .002, .008); rs = np.random.RandomState(3); P, L = [], []; zt = s.H * 1.06 + .115
        while len(P) < 6500:
            u = Vector(rs.normal(0, 1, 3)).normalized()
            if u.z > (.52 if u.y < -.2 else .40): p = s.hf(u); P.append(p); L.append((zt - p.z))
        P = np.array(P); K = 6; S_ = np.zeros((len(P), K, 3)); rj = rs.normal(0, .006, (len(P), K, 3)); q = P * np.array([1.06, 1.03, 1])
        for k in range(K): t_ = k / (K - 1); S_[:, k] = P * (1 - t_) + q * t_; S_[:, k, 2] = P[:, 2] + np.array(L) * t_; S_[:, k] += rj[:, k] * t_
        strands(S_, .0034, furm((.022, .014, .010), 1.4), s.head)
    return Toon("flattop", head=(.215, .250, .315), jaw=.14, crown=.10, cheek=.06, box_=1.06, chin=.08, eyes=(.084, .045, .062), eye=(.12, .06, .025), lids=.20, nose=("ball", 1.25), mouth=(-.52, 1.15), tone=(.20, .098, .055), blush=.2, hair=(.016, .011, .009), style="buzz", hairn=3600, brow=(1.05, None), ears=.95, body=((-.15, .175, .145), (.04, .170, .135), (.28, .215, .155), (.48, .245, .155), (.57, .165, .118), (.65, .080, .080)), leg=.94, hip=(.085, .14), th=(.092, .072), sh=(.232, .505), arm=(.300, .275), ar=(.074, .058), hand=1.14, neck=.074, top=j, trous=cloth("flat_t", (.10, .24, .56), "satin", (.06, .15, .38)), shoe=(.88, .86, .82), foot=1.15, extra=(dress,), seed=351, hc=.65 + .26)
def photog(tee_=False):
    v_ = cloth("ph_v", (.46, .40, .27), "cotton", (.34, .29, .18)); sh_ = FT("phot", tee_, (.26, .46, .24), cloth("ph_s", (.62, .74, .84), "cotton"))
    def dress(s):
        s.fat_ = .2; band(s, -.15, -.05, s.trous, .003, .005)
        if tee_: tee(s, 0, 0, .315, .052)
        else:
            collar(s, sh_, None, h=.045, spread=.045, tip=.04); placket(s, sh_, .05, .42, 5)
            for sd in (-1, 1): add(s, patch(v_, lambda u, v: s.surf(-pi / 2 + sd * lerp(lerp(.30, .22, v), pi * .5, u), lerp(-.10, .405, v), .014), 14, 26, s.tor, .008), patch(v_, lambda u, v: s.surf(pi / 2 + sd * lerp(0, pi * .5, u), lerp(-.10, .405, v), .014), 14, 26, s.tor, .008)); pocket(s, v_, sd * .125, .02, .085, .085, True, (.25, .21, .12)); pocket(s, v_, sd * .120, .25, .075, .07, True, (.25, .21, .12))
            camera_(s, (.35, .05, .04), .14)
        glasses(s, .078, m=mat("specP", (.02, .02, .022), .2, coat=.8))
    return Toon("photog", head=(.262, .262, .285), jaw=.06, crown=.08, cheek=.12, box_=1.05, eyes=(.092, .030, .056), eye=(.10, .05, .025), lids=.22, nose=("natural", .85), mouth=(-.54, .85), tone=(.78, .53, .36), blush=.35, hair=(.022, .018, .016), style="side", hairn=3600, brow=(.85, None), ears=1.0, body=((-.15, .185, .160), (.02, .205, .180), (.18, .215, .180), (.34, .215, .155), (.43, .160, .122), (.50, .080, .080)), leg=.58, hip=(.090, .15), th=(.094, .070), sh=(.196, .390), arm=(.215, .200), ar=(.074, .054), neck=.070, top=sh_, sleeve=sh_, trous=cloth("ph_t", (.20, .19, .18), "cotton"), fore=True, shoe=(.09, .05, .03), extra=(dress,), seed=361, hc=.50 + .24)
def turban(tee_=False):
    sh_ = FT("turb", tee_, (.92, .90, .84), cloth("tu_s", (.40, .62, .60), "cotton", check=((.82, .84, .74), .06)))
    def dress(s):
        s.fat_ = .3; band(s, -.17, -.06, s.trous, .003, .005); belt(s, -.075, (.09, .04, .02)); m = cloth("tu_t", (.80, .30, .04), "cotton", (.62, .20, .02))
        if tee_: tee(s, 0, 0, .41, .060, (.10, .20, .40))
        else: collar(s, sh_, None, h=.05, spread=.05, tip=.05); placket(s, sh_, -.03, .50, 6, mat("wbtn", (.75, .72, .65), .3, coat=.5))
        rx, ry, cy = s.ring(.10, .022); A = []
        for i in range(9):  # overlapping folds crossing on the forehead
            k = i / 8; zz = .02 + .175 * k; q = 1.10 - .34 * max(0, k - .35) ** 1.3 * 1.6
            for sd in (-1, 1): A.append(tube(m, [(rx * q * math.sin(a), -ry * q * math.cos(a), zz + sd * .055 * math.sin(a) + .040 * (1 - k) * math.cos(a) * (abs(a) < 1.6)) for a in np.linspace(-pi, pi, 49)[:-1]], .034, closed=True, n=10, flat=.8))
        A.append(lathe(smoothprof([(1.02, .0), (1.06, .08), (.98, .17), (.70, .235), (.0005, .25)], 5), m, 48, sx=rx, sy=ry, cap=False)); o = join(A); o.parent = s.head; o.location = (0, cy, .10); o.rotation_euler = (-.10, 0, 0); s.hat = o; beard(s, "full", 3600, .085); moustache(s, .095, .045, 460, .25, None, .016)
    return Toon("turban", head=(.255, .270, .310), jaw=.04, crown=.05, cheek=.03, eyes=(.092, .030, .064), eye=(.14, .07, .03), lids=.18, nose=("hook", 1.25), mouth=(-.52, .9), tone=(.52, .295, .175), blush=.3, hair=(.030, .022, .018), style="under", hatz=.10, hairn=900, brow=(1.5, None), ears=.9, body=((-.17, .200, .170), (.02, .225, .195), (.22, .245, .195), (.42, .250, .170), (.52, .185, .135), (.60, .090, .088)), belly=.02, leg=.80, hip=(.092, .16), th=(.100, .076), sh=(.236, .465), arm=(.265, .245), ar=(.082, .060), hand=1.08, neck=.082, top=sh_, sleeve=sh_, trous=cloth("tu_p", (.16, .13, .11), "cotton"), fore=True, shoe=(.07, .035, .02), extra=(dress,), seed=371, hc=.60 + .265)
def punk(tee_=False):
    j = FT("punk", tee_, (.035, .033, .038), cloth("pk_j", (.030, .028, .033), "leather"))
    def dress(s):
        s.fat_ = 0; sv = mat("stud", (.75, .75, .75), .2, 1)
        if tee_: tee(s, 0, 0, .335, .046, (.95, .25, .55))
        else: lapels(s, j, .12, .44, .060, cloth("pk_t", (.80, .78, .74), "cotton", stripes=((.6, .04, .10), .05, .5))); belt(s, -.075, (.02, .02, .02), (.75, .75, .75)); [add(s, ball(sv, .0085, s.tor, s.surf(-pi / 2 + sd * lerp(.75, 1.45, k), lerp(.375, .435, k), .012), n=8)) for sd in (-1, 1) for k in np.linspace(0, 1, 6)]
        [ball(sv, .010, s.head, (sd * (s.ring(-.06)[0] + .020), .035, -.10 - i * .001 + i * .03), n=10) for sd in (-1, 1) for i in range(3)]; rs = np.random.RandomState(6); n = 3000; a = rs.uniform(-.95, 1.9, n); P = np.array([s.hf(Vector((rs.normal(0, .045), -math.sin(q), math.cos(q))).normalized()) for q in a * -1 * -1]); P = np.array([s.hf(Vector((x, -math.cos(q + pi / 2 - 0) * -1, math.sin(q + pi / 2))).normalized()) for x, q in zip(rs.normal(0, .05, n), -a)]); D = P / np.linalg.norm(P, axis=1)[:, None]; D[:, 0] *= .25; fur(P, D, .19, furm((.88, .07, .36), 1.3), s.head, 8, .0030, 7, .72, 13, .05)
    return Toon("punk", head=(.222, .245, .295), jaw=.36, crown=.02, cheek=.08, chin=.10, eyes=(.088, .040, .076), eye=(.16, .42, .44), lids=.30, nose=("natural", .72), mouth=(-.56, .78), tone=(.88, .66, .57), blush=.3, hair=(.10, .03, .05), style="buzz", hairn=3600, brow=(.8, (.05, .02, .03)), lash=True, lipc=(.16, .02, .07), ears=.85, body=((-.12, .150, .130), (.02, .130, .110), (.20, .160, .140), (.34, .172, .122), (.43, .130, .100), (.51, .056, .056)), leg=.74, hip=(.072, .12), th=(.078, .054), sh=(.158, .395), arm=(.230, .215), ar=(.064, .048), hand=.90, neck=.050, top=j, trous=cloth("pk_p", (.62, .60, .58), "denim", check=((.60, .05, .07), .045)), shoe=(.03, .028, .03), foot=1.10, extra=(dress,), seed=381, hc=.51 + .245)
def boy(tee_=False):
    t = FT("boy", tee_, (.94, .55, .10), cloth("boy_t", (.20, .52, .28), "cotton", stripes=((.92, .84, .40), .07, .45)))
    def dress(s):
        s.fat_ = .4; band(s, -.12, -.04, s.trous, .003, .005); rx, ry, cy = s.ring(.125, .018); top = max(p.z for p in s.hv) - .125 + .02; C = [cloth("bc%d" % i, c, "cotton") for i, c in enumerate(((.85, .10, .08), (.95, .78, .12), (.08, .28, .65)))]
        prof = s.clear(smoothprof([(1.0, 0), (1.01, .04), (.90, top * .72), (.55, top * .98), (.02, top + .01)], 5), .125); A = []
        for i in range(6): A.append(mesh("gore", [(r * rx * math.cos(a), r * ry * math.sin(a), h) for r, h in prof for a in np.linspace(i * pi / 3, (i + 1) * pi / 3, 9)], grid_faces(9, len(prof), False), C[i % 3], True))
        A += [patch(C[0], lambda u, v: Vector(((rx + .05 * v) * math.sin((u - .5) * 1.9), -(ry + .10 * v) * math.cos((u - .5) * 1.9), .006 - .03 * v)), 22, 6, None, .007), cyl(mat("steel", (.5, .5, .5), .3, 1), .006, .05, None, (0, 0, top)), ball(C[1], .012, None, (0, 0, top + .052), n=10)]; o = join(A); o.parent = s.head; o.location = (0, cy, .125); s.hat = o; s.prop = anim(empty(o, (0, 0, top + .040))); join([box(C[k], .085, .024, .004, s.prop, (sd * .048, 0, 0), (sd * .35, 0, 0), .002) for sd, k in ((-1, 0), (1, 1))])
        if tee_: tee(s, 0, 0, .205, .050, (.62, .04, .03))
    return Toon("boy", head=(.285, .275, .270), jaw=.0, crown=.06, cheek=.20, eyes=(.100, .020, .078), eye=(.18, .09, .035), lids=.05, nose=("button", 1.15), mouth=(-.52, 1.05), tone=(.58, .335, .205), blush=.4, hair=(.035, .020, .013), style="under", hatz=.125, hairn=1500, brow=(.9, None), ears=1.25, body=((-.12, .165, .150), (.0, .195, .185), (.10, .195, .185), (.22, .165, .140), (.30, .110, .100), (.35, .068, .068)), belly=.03, leg=.34, hip=(.078, .12), th=(.082, .062), foot=.84, sh=(.150, .245), arm=(.150, .140), ar=(.060, .045), hand=.78, neck=.058, top=t, sleeve=t, trous=cloth("boy_s", (.10, .16, .34), "denim"), shorts=True, sock=(.90, .88, .84), fore=True, shoe=(.80, .12, .10), extra=(dress,), seed=391, hc=.35 + .210)

def worker():
    ov = cloth("wk_o", (.13, .22, .40), "denim", (.08, .14, .28)); sh_ = cloth("wk_s", (.62, .20, .12), "cotton", check=((.20, .10, .09), .06))
    def dress(s):
        s.fat_ = .4; band(s, -.16, .10, ov, .014, .008); add(s, patch(ov, lambda u, v: s.out((u - .5) * lerp(.36, .24, v), lerp(.08, .36, v), .013), 12, 12, s.tor, .006)); [add(s, strap(ov, [s.out(sd * lerp(.09, .10, k), lerp(.34, .50, k), .016, bk) for k in np.linspace(0, 1, 9)], .018, .004, s.tor)) for sd in (-1, 1) for bk in (False, True)]; collar(s, sh_, None, h=.045, spread=.05, tip=.04); hh = paint((.88, .62, .04), .4, .5); rx, ry, cy = s.ring(.13, .02); top = max(p.z for p in s.hv) - .13 + .045; o = lathe([(1.30, -.012), (1.31, .0), (1.05, .018)] + s.clear(smoothprof([(1.03, .02), (1.0, top * .5), (.80, top * .88), (.45, top), (.0005, top + .01)], 5), .13), hh, 60, sx=rx, sy=ry, cap=False); o.parent = s.head; o.location = (0, cy, .13); s.hat = o
    return Toon("worker", head=(.270, .275, .300), jaw=.0, crown=.08, cheek=.08, box_=1.08, eyes=(.096, .035, .062), eye=(.14, .22, .12), nose=("ball", 1.2), mouth=(-.55, 1.), tone=(.66, .38, .25), stubble=(.12, .08, .07), hair=(.07, .04, .025), style="under", hatz=.13, hairn=1200, body=((-.16, .205, .180), (.02, .235, .210), (.20, .250, .205), (.38, .245, .170), (.47, .175, .130), (.55, .090, .088)), leg=.66, hip=(.098, .17), th=(.105, .082), sh=(.228, .415), arm=(.250, .230), ar=(.084, .064), hand=1.1, neck=.086, top=sh_, trous=ov, fore=True, shoe=(.22, .12, .05), foot=1.15, extra=(dress,), seed=401, hc=.55 + .25)

# ================================================================= tomorrow's robbers
def broad():
    j = cloth("br_j", (.16, .14, .13), "wool", (.09, .08, .075)); 
    def dress(s): s.fat_ = .3; lapels(s, j, .16, .62, .085, cloth("br_s", (.80, .78, .72), "cotton"), cloth("br_t", (.30, .05, .05), "satin", stripes=((.7, .65, .5), .04, .3))); collar(s, cloth("br_s", (.80, .78, .72), "cotton"), None, h=.05, spread=.05, tip=.04); buttons(s, (.0, .09), 0, .013); wetskin(s); drops(s, 60, 9, .0085)
    return Toon("broad", head=(.290, .285, .325), jaw=-.16, crown=.10, cheek=.05, box_=1.10, chin=.10, eyes=(.100, .055, .062), eye=(.16, .09, .04), lids=.20, nose=("broken", 1.1) if 0 else ("ball", 1.3), mouth=(-.54, 1.25), tone=(.58, .35, .24), blush=.4, stubble=(.13, .09, .08), hair=(.05, .028, .018), style="curly", hairn=5200, brow=(1.7, None), ears=1.05, body=((-.18, .240, .200), (.02, .255, .210), (.24, .320, .235), (.46, .390, .260), (.60, .330, .215), (.69, .150, .140)), leg=.76, hip=(.11, .2), th=(.12, .09), sh=(.350, .530), arm=(.330, .300), ar=(.115, .088), hand=1.35, neck=.125, top=j, trous=j, shoe=(.03, .02, .015), foot=1.2, extra=(dress,), seed=411, hc=.69 + .235)
def skinny():
    j = cloth("sk_j", (.44, .40, .34), "cotton", (.32, .28, .23))
    def dress(s): s.fat_ = 0; kn = cloth("sk_k", (.24, .22, .22), "knit"); lapels(s, j, .10, .58, .040, kn); add(s, tube(kn, [s.surf(a, s.z1 - .01, .010) for a in np.linspace(0, 6.28, 41)[:-1]], .026, s.tor, closed=True, n=10)); wetskin(s); drops(s, 60, 12, .0075)
    return Toon("skinny", head=(.185, .225, .330), jaw=.42, crown=.0, cheek=.02, chin=.06, eyes=(.074, .080, .056), eye=(.20, .28, .30), lids=.10, nose=("big", 1.75), mouth=(-.68, .74), tone=(.80, .56, .45), blush=.3, hair=(.16, .08, .035), style="slick", hairn=3200, brow=(.8, None), ears=1.35, body=((-.14, .135, .112), (.06, .128, .106), (.28, .145, .112), (.46, .165, .112), (.55, .125, .095), (.63, .058, .058)), leg=.92, hip=(.066, .12), th=(.066, .050), sh=(.150, .510), arm=(.295, .275), ar=(.056, .044), hand=1.0, neck=.048, top=j, trous=cloth("sk_t", (.14, .13, .14), "denim"), shoe=(.05, .035, .025), extra=(dress,), seed=421, hc=.63 + .285)
VISIT = dict(dad=dad, aero=aero, surfer=surfer, gran=gran, girl=girl, flattop=flattop, photog=photog, turban=turban, punk=punk, boy=boy)
FOLK = dict(worker=worker, keeperA=keeperA, keeperB=keeperB, keeperAd=lambda: keeperA(True), keeperBd=lambda: keeperB(True), broad=broad, skinny=skinny, **VISIT, **{k + "T": (lambda f=f: f(True)) for k, f in VISIT.items()})
