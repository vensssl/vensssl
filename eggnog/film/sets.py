from kit import *
R = random.Random(7)
def M():
    """Shared set materials."""
    m = dict(
        snow=mat("snow", (.80, .85, .93), .7, sheen=.25, bump=(14, .5)), wood=mat("wood", (.21, .105, .048), .5, vary=.75, vscale=3.2, stretch=(1, 1, 9), bump=(22, .25)),
        woodx=mat("woodx", (.24, .12, .055), .45, vary=.8, vscale=3, stretch=(.7, 9, 9), bump=(20, .25)), woody=mat("woody", (.23, .115, .052), .4, coat=.12, vary=.85, vscale=3, stretch=(8, .7, 8), bump=(20, .3)),
        dark=mat("dark", (.055, .028, .015), .45, vary=.6, vscale=4, stretch=(1, 1, 7), coat=.15), plaster=mat("plaster", (.30, .33, .27), .9, vary=.55, vscale=1.8, bump=(9, .35), col2=(.20, .22, .175)),
        cream=mat("cream", (.80, .69, .45), .35, coat=.5, bump=(26, .3)), pewter=mat("pewter", (.42, .41, .40), .32, 1, bump=(30, .08)), iron=mat("iron", (.03, .03, .035), .5, .8), brass=mat("brass", (.83, .55, .18), .25, 1),
        wax=mat("wax", (.80, .72, .55), .4, coat=.3), flame=mat("flame", (1, .55, .14), emit=26), glow=mat("glow", (1, .30, .035), emit=1.7), night=mat("night", (.07, .13, .30), emit=1.1), glass=mat("glass", (.75, .85, .95), .05, spec=.9, alpha=.35),
        green=mat("fir", (.022, .075, .035), .8, vary=.6, vscale=14), berry=mat("berry", (.5, .015, .02), .25, coat=.8), red=mat("redcl", (.36, .02, .025), .85, sheen=.5, bump=(90, .5)), quilt=mat("quilt", (.09, .13, .24), .9, sheen=.4, bump=(50, .5)),
        linen=mat("linen", (.70, .66, .57), .85, sheen=.3, bump=(60, .3)), clay=mat("clay", (.50, .37, .23), .35, coat=.6, vary=.4, vscale=4), claytop=mat("claytop", (.20, .085, .035), .28, coat=.8), paper=mat("paper", (.72, .63, .45), .85, vary=.35, vscale=3), ink=mat("ink", (.03, .018, .012), .7),
        gold=mat("gold", (.85, .52, .14), .3, 1, bump=(30, .2)), black=mat("blk", (.01, .01, .012), .6), shell=mat("shell", (.78, .60, .45), .45))
    return m
def stone(name="stone", scale=1., c1=(.23, .225, .23), c2=(.13, .13, .145), mortar=(.30, .31, .34)):
    if name in MATS: return MATS[name]
    m = mat(name, c1, .9); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; Lk = nt.links.new
    t = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); c = N("ShaderNodeCombineXYZ"); a = N("ShaderNodeMath"); a.operation = "ADD"
    Lk(t.outputs["Object"], s.inputs[0]); Lk(s.outputs[0], a.inputs[0]); Lk(s.outputs[1], a.inputs[1]); Lk(a.outputs[0], c.inputs[0]); Lk(s.outputs[2], c.inputs[1])
    k = N("ShaderNodeTexBrick"); k.inputs["Scale"].default_value = scale; k.inputs["Color1"].default_value = (*c1, 1); k.inputs["Color2"].default_value = (*c2, 1); k.inputs["Mortar"].default_value = (*mortar, 1); k.inputs["Mortar Size"].default_value = .022; k.inputs["Mortar Smooth"].default_value = .4; k.inputs["Brick Width"].default_value = .62; k.inputs["Row Height"].default_value = .3
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 7; n.inputs["Detail"].default_value = 5; mx = N("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = -1.0
    Lk(c.outputs[0], k.inputs["Vector"]); Lk(t.outputs["Object"], n.inputs["Vector"]); Lk(k.outputs["Fac"], mx.inputs[0]); Lk(n.outputs[0], mx.inputs[2])
    p = N("ShaderNodeBump"); p.inputs["Strength"].default_value = .7; p.inputs["Distance"].default_value = .05; Lk(mx.outputs[0], p.inputs["Height"]); Lk(p.outputs[0], b.inputs["Normal"]); Lk(k.outputs["Color"], b.inputs["Base Color"])
    return m
_c = {}
def once(key, fn):
    if key not in MESH: o = fn(); o.location = (0, -500, 0); MESH[key] = o
    return MESH[key]

# ---------- props ----------
def mug(m, parent=None, loc=None, rot=None, scale=None, full=True):
    def f():
        L = [lathe(smoothprof([(.052, 0), (.056, .008), (.052, .03), (.049, .075), (.051, .118), (.054, .125), (.049, .126), (.046, .118), (.044, .02)], 3), m["pewter"], 32), tube(m["pewter"], [(.050, 0, .10), (.082, 0, .105), (.094, 0, .07), (.080, 0, .035), (.050, 0, .03)], .0075, n=8)]
        L += [lathe([(.0545, z), (.0565, z + .004), (.0545, z + .008)], m["pewter"], 32, cap=False) for z in (.022, .095)]
        if full:
            L.append(ball(m["cream"], 1, None, (0, 0, .118), None, (.047, .047, .018), n=20)); r = random.Random(3)
            L.append(ball(m["cream"], 1, None, (0, 0, .122), None, (.0475, .0475, .034), n=32, fn=lambda p: p * (1 + .16 * noise.noise(p * 2.6)))); [L.append(ball(m["cream"], .006 + .005 * r.random(), None, (.040 * math.cos(i * 1.7), .040 * math.sin(i * 1.7), .134), n=10)) for i in range(11)]
            L.append(tube(m["woodx"], [(-.01, .01, .08), (.035, -.012, .205)], .0075, n=8))
            for i in range(26): a, q = r.uniform(0, 6.3), r.uniform(0, .04); L.append(ball(m["claytop"], .0022, None, (q * math.cos(a), q * math.sin(a), .1555 - .012 * (q / .04) ** 2), n=6))
            L.append(tube(m["cream"], [(.0, -.053, .125), (.004, -.056, .10), (.003, -.0555, .07), (.004, -.056, .06)], .007, n=8))
        return join(L)
    return inst(once("mug%d" % full, f), parent, loc, rot, scale)
def jug(m, parent=None, loc=None, rot=None, scale=None):
    def f():
        L = [lathe(smoothprof([(.12, 0), (.135, .01), (.14, .06), (.14, .2)], 4), m["clay"], 32, cap=True), lathe(smoothprof([(.141, .198), (.138, .24), (.10, .30), (.045, .335), (.035, .36), (.044, .375), (.04, .39)], 4), m["claytop"], 32), tube(m["claytop"], [(.03, 0, .365), (.085, 0, .38), (.115, 0, .33), (.10, 0, .285)], .014, n=10), cyl(m["wood"], .024, .045, loc=(0, 0, .375))]
        L.append(patch(m["paper"], lambda u, v: Vector((.1425 * math.sin((u - .5) * 1.5), -.1425 * math.cos((u - .5) * 1.5), .055 + .115 * v)), 12, 4)); o = join(L); return o
    o = inst(once("jug", f), parent, loc, rot, scale)
    text("WHISKEY", m["ink"], .046, o, (0, -.147, .125), (pi / 2, 0, 0), "rye.ttf", .001); text("1 GALLON", m["ink"], .03, o, (0, -.147, .082), (pi / 2, 0, 0), "rye.ttf", .001)
    return o
def candle(m, parent=None, loc=None, h=.14, holder=True, lit=True):
    e = empty(parent, loc or (0, 0, 0)); L = [cyl(m["wax"], .02, h, None, (0, 0, .012), bev=.004), tube(m["black"], [(0, 0, h + .01), (.002, 0, h + .026)], .002, n=6), tube(m["wax"], [(.018, -.008, h + .01), (.021, -.009, h - .03), (.02, -.009, h - .055)], .005, n=6)]
    if holder: L += [lathe([(.055, 0), (.062, .004), (.066, .016), (.058, .01), (.03, .008)], m["brass"], 28), lathe([(.027, .005), (.029, .05), (.024, .05)], m["brass"], 20), tube(m["brass"], [(.062 + .02 * (1 - math.cos(a)), 0, .012 + .02 * math.sin(a)) for a in np.linspace(0, 2 * pi, 14)], .004, n=6)]
    j = join(L); j.parent = e
    if lit:
        f = anim(ball(m["flame"], 1, e, (0, 0, h + .045), None, (.011, .011, .026), n=12, fn=lambda p: Vector((p.x * (1 - .5 * p.z), p.y * (1 - .5 * p.z), p.z)))); e["fl"] = f.name
    return e
def chair(m, parent=None, loc=None, rot=None):
    def f():
        L = [box(m["woody"], .42, .40, .04, loc=(0, 0, .44))]
        for x in (-.18, .18):
            L.append(cyl(m["wood"], .02, .44, loc=(x, -.17, 0), r2=.024)); L.append(tube(m["wood"], [(x, .17, 0), (x, .175, .44), (x, .20, .7), (x, .235, .95)], .021)); L.append(cyl(m["wood"], .012, .34, loc=(x, -.17, .2), rot=(-pi / 2, 0, 0)))
        for z in (.62, .74, .86): L.append(patch(m["woodx"], lambda u, v, z=z: Vector((lerp(-.18, .18, u), .195 + (z - .65) * .16 + .03 * math.sin(u * pi), z + .055 * v)), 10, 3, thick=.014))
        return join(L)
    return anim(inst(once("chair", f), parent, loc, rot))
def bowl(m, parent=None, loc=None):
    L = [lathe(smoothprof([(.09, 0), (.10, .012), (.06, .04), (.12, .07), (.22, .14), (.25, .21), (.255, .225), (.24, .222), (.21, .15)], 4), m["linen"], 48), ball(m["cream"], 1, None, (0, 0, .185), None, (.232, .232, .028), n=32)]
    for i in range(16): a = i * 2.4; q = .055 * math.sqrt(i); L.append(ball(m["cream"], 1, None, (q * math.cos(a) * .9, q * math.sin(a) * .9, .205), None, (.045, .045, .022), n=12))
    L.append(tube(m["pewter"], [(.05, -.02, .19), (.14, -.04, .27), (.25, -.07, .40), (.29, -.08, .42)], .009)); L += [tube(m["quilt"], [(.257 * math.cos(a), .257 * math.sin(a), .205) for a in np.linspace(0, 2 * pi, 49)[:-1]], .005, closed=True, n=6)]
    o = join(L); o.parent = parent; o.location = loc or (0, 0, 0); return o
def egg(m, parent=None, loc=None, rot=None): return inst(once("egg", lambda: ball(m["shell"], 1, None, None, None, (.03, .03, .038), n=16)), parent, loc, rot, (.03, .03, .038))
def garland(m, pts, parent=None, n=60, r=.05):
    P = [Vector(p) for p in pts]; rs = random.Random(4); L = [tube(m["green"], P, r * .45, n=8)]; v, f = [], []
    for i in range(n * 7):
        k = rs.random() * (len(P) - 1); a = int(k); c = P[a].lerp(P[min(a + 1, len(P) - 1)], k - a); d = Vector((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, 1))).normalized() * r * rs.uniform(.8, 1.7); s = d.cross(Vector((rs.random(), rs.random(), .3))).normalized() * r * .13; q = len(v); v += [c - s, c + s, c + d]; f.append((q, q + 1, q + 2))
    L.append(mesh("ndl", v, f, m["green"], False))
    for i in range(n // 4): k = rs.random() * (len(P) - 1); a = int(k); L.append(ball(m["berry"], r * .28, None, P[a].lerp(P[min(a + 1, len(P) - 1)], k - a) + Vector((rs.uniform(-1, 1) * r * .6, -r * .8, rs.uniform(-1, 1) * r * .6)), n=10))
    j = join(L); j.parent = parent; return j
def wreath(m, r, parent=None, loc=None, rot=None):
    j = garland(m, [(r * math.cos(a), 0, r * math.sin(a)) for a in np.linspace(0, 2 * pi, 25)], parent, 45, r * .28)
    e = empty(parent, loc, rot); j.parent = e
    for sd in (-1, 1): ball(m["red"], 1, e, (sd * r * .3, -r * .35, -r * .95), (0, sd * .5, 0), (r * .3, r * .1, r * .17), n=14); tube(m["red"], [(0, -r * .35, -r), (sd * r * .2, -r * .4, -r * 1.35), (sd * r * .28, -r * .36, -r * 1.7)], r * .08, e, flat=.4)
    return e
def pine(m, parent=None, loc=None, h=3., seed=0):
    def f():
        rs = random.Random(seed); L = [cyl(m["dark"], .10, .6, loc=(0, 0, 0), n=10)]
        for i in range(7):
            k = i / 6; z = .35 + k * (h - .8); r = lerp(h * .30, h * .06, k); n = 22
            tier = lambda off, k2: lathe([(r * k2 * (1.0), z + off), (r * k2 * .72, z + off + h * .055), (r * k2 * .08, z + off + h * .22)], None, n, cap=False, fn=lambda p, a, i=i: Vector((p.x * (1 + .16 * math.sin(a * 6 + i * 2) * (p.length > 0)), p.y * (1 + .16 * math.sin(a * 6 + i * 2)), p.z - .10 * r * (1 + math.sin(a * 6 + i * 2)))))
            a, b = tier(0, 1), tier(h * .022, .93); a.data.materials.clear(); a.data.materials.append(m["green"]); b.data.materials.clear(); b.data.materials.append(m["snow"]); L += [a, b]
        return join(L)
    return inst(once("pine%d_%s" % (seed, h), f), parent, loc, (0, 0, seed * 1.3))
def window(m, w, h, parent=None, loc=None, rot=None, pane="glow", snow=True, broken=False, cols=2, rows=3, depth=.12):
    e = empty(parent, loc, rot); L = []; t = .05
    for sd in (-1, 1): L.append(box(m["linen"], t, depth, h + t * 2, loc=(sd * (w / 2 + t / 2), 0, 0)))
    L += [box(m["linen"], w + t * 3.4, depth * 1.5, t * 1.2, loc=(0, -.01, h / 2 + t * .8)), box(m["linen"], w + t * 3.4, depth * 2, t * 1.2, loc=(0, -.03, -h / 2 - t * .6))]
    r = random.Random(int(abs((loc or (0, 0, 0))[0] * 77)))
    if not broken:
        for i in range(1, cols): L.append(box(m["linen"], .022, .03, h, loc=(-w / 2 + w * i / cols, .02, 0), bev=.004))
        for i in range(1, rows): L.append(box(m["linen"], w, .03, .022, loc=(0, .02, -h / 2 + h * i / rows), bev=.004))
    else:
        for i in range(12):
            a = i / 12 * 2 * pi; c = Vector((clamp(math.cos(a) * 1.5, -1, 1) * w / 2, .02, clamp(math.sin(a) * 1.5, -1, 1) * h / 2)); d = Vector((-c.z, 0, c.x)).normalized() * .09; L.append(mesh("sh", [c - d, c + d, c * (r.uniform(.45, .75) if broken != 'clear' else r.uniform(.80, .93)) + Vector((0, .02, 0)), c - d + Vector((0, .008, 0))], [(0, 1, 2), (3, 2, 1)], m["glass"], False))
    if snow: L.append(ball(m["snow"], 1, None, (0, -.05, -h / 2 - .005), None, (w * .62, .10, .05), n=20)); L.append(ball(m["snow"], 1, None, (0, -.03, h / 2 + .075), None, (w * .60, .08, .035), n=20))
    j = join(L); j.parent = e
    if pane: mesh("pane", [(-w / 2, .05, -h / 2), (w / 2, .05, -h / 2), (w / 2, .05, h / 2), (-w / 2, .05, h / 2)], [(0, 1, 2, 3)], m[pane], False, e)
    return e
def snowground(m, sx, sy, loc=(0, 0, 0), amp=.12, path=None, n=110, flat=None):
    v = [];
    for j in range(n):
        for i in range(n):
            x, y = (i / (n - 1) - .5) * sx, (j / (n - 1) - .5) * sy; z = amp * noise.noise(Vector((x * .45, y * .45, 1))) + amp * .35 * noise.noise(Vector((x * 1.7, y * 1.7, 4)))
            if flat: z *= clamp((math.hypot(x - flat[0], y - flat[1]) - flat[2]) / 2)
            if path:
                for (px, py, r, d) in path:
                    q = math.hypot(x - px, (y - py)); z += -d * math.exp(-(q / r) ** 4) + d * .35 * math.exp(-((q - r * 1.35) / (r * .4)) ** 2)
            v.append((x, y, z))
    return mesh("snowg", v, grid_faces(n, n, False), m["snow"], True, None, loc)
def lamp(m, loc, energy=60):
    e = empty(None, loc); L = [lathe(smoothprof([(.10, 0), (.10, .08), (.045, .14), (.035, .5), (.03, 1.9), (.05, 1.95)], 4), m["iron"], 16)]
    for a in range(4): q = a * pi / 2 + pi / 4; L.append(tube(m["iron"], [(.06 * math.cos(q), .06 * math.sin(q), 1.97), (.11 * math.cos(q), .11 * math.sin(q), 2.25)], .010, n=6))
    L += [lathe([(.15, 2.25), (.13, 2.29), (.03, 2.40), (.02, 2.45)], m["iron"], 16), lathe([(.15, 2.285), (.11, 2.34), (.03, 2.43), (.0, 2.46)], m["snow"], 16)]
    join(L).parent = e; ball(m["flame"], 1, e, (0, 0, 2.09), None, (.025, .025, .06), n=10); light("POINT", (0, 0, 2.1), energy, (1, .55, .22), .06, parent=e); return e
def moonsky(stars=True, top=(.012, .022, .06), hor=(.05, .085, .17), dawn=None):
    w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; b = nt.nodes["Background"]; N = nt.nodes.new; Lk = nt.links.new
    t = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); r = N("ShaderNodeValToRGB"); Lk(t.outputs["Generated"], s.inputs[0]); Lk(s.outputs[2], r.inputs[0]); e = r.color_ramp.elements
    e[0].color = (*hor, 1); e[1].position = .55; e[1].color = (*top, 1)
    if dawn: q = e.new(.16); q.color = (*dawn, 1)
    out = r.outputs[0]
    if stars:
        v = N("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 70; g = N("ShaderNodeMapRange"); g.inputs[1].default_value = .055; g.inputs[2].default_value = .0; g.inputs[4].default_value = 2.2; a = N("ShaderNodeMix"); a.data_type = "RGBA"; a.blend_type = "ADD"; a.inputs[0].default_value = 1
        c = N("ShaderNodeCombineColor"); Lk(t.outputs["Generated"], v.inputs["Vector"]); Lk(v.outputs["Distance"], g.inputs[0]); [Lk(g.outputs[0], c.inputs[i]) for i in range(3)]; Lk(out, a.inputs[6]); Lk(c.outputs[0], a.inputs[7]); out = a.outputs[2]
    Lk(out, b.inputs[0]); b.inputs[1].default_value = 1
def moon(loc, r=1.3):
    m = mat("moon", (.95, .93, .82), emit=3.2); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 6; q = nt.nodes.new("ShaderNodeValToRGB"); q.color_ramp.elements[0].position = .38; q.color_ramp.elements[0].color = (.45, .46, .46, 1); q.color_ramp.elements[1].position = .6; q.color_ramp.elements[1].color = (1, .96, .84, 1); t = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(t.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs["Emission Color"]); b.inputs["Base Color"].default_value = (0, 0, 0, 1); return ball(m, r, None, loc, n=40)

# ---------- barracks ----------
def barracks(m, cols=5, floors=4, dark=(), broken=(), clear=(), open_=(), pane="glow", sil=True):
    """Stone barracks: front face at y=0, centred on x=0. Returns dict of window empties, silhouettes, door."""
    W, FH = cols * 1.45 + .7, 1.75; H = floors * FH + .5; st = stone(); g = {}; sils = []; L = []
    xs = [(i - (cols - 1) / 2) * 1.45 for i in range(cols)]; ww, wh = .74, 1.02
    # facade in strips so windows are real holes
    for f in range(floors):
        z0 = f * FH; zc = z0 + 1.0
        if f == 0: pass
        L.append(box(st, W, .35, zc - wh / 2 - z0, loc=(0, .175, z0 + (zc - wh / 2 - z0) / 2), bev=0)); L.append(box(st, W, .35, FH - (zc - z0) - wh / 2, loc=(0, .175, (zc + wh / 2 + z0 + FH) / 2), bev=0))
        e = [-W / 2] + sum([[x - ww / 2, x + ww / 2] for x in xs], []) + [W / 2]
        for i in range(0, len(e), 2): L.append(box(st, e[i + 1] - e[i], .35, wh, loc=((e[i] + e[i + 1]) / 2, .175, zc), bev=0))
    L.append(box(st, W, .35, .5, loc=(0, .175, floors * FH + .25), bev=0))
    trim = stone("trim", .8, (.34, .33, .32), (.27, .265, .265))
    for z in (floors * FH + .06, floors * FH + .5): L.append(box(trim, W + .24, .28, .13, loc=(0, -.02, z)))
    L.append(box(trim, W + .1, .16, .30, loc=(0, -.02, .15)))
    for sd in (-1, 1):
        for i in range(int(H / .36)): L.append(box(trim, .34 if i % 2 else .24, .10, .33, loc=(sd * (W / 2 - (.17 if i % 2 else .12) + .02), -.02, .17 + i * .36), bev=.02))
    L.append(box(st, .35, 5, H, loc=(-W / 2 + .175, 2.5, H / 2), bev=0)); L.append(box(st, .35, 5, H, loc=(W / 2 - .175, 2.5, H / 2), bev=0))
    # roof, snow, chimneys
    roof = lambda off, ov: patch(m["dark"] if off == 0 else m["snow"], lambda u, v: Vector((lerp(-W / 2 - ov, W / 2 + ov, u), lerp(-.32, 2.6, v), H + .04 + off + v * 1.75 + (.035 * noise.noise(Vector((u * 14, v * 6, 2))) if off else 0) - (.06 * abs(math.sin(u * 23)) * (v < .05) if off else 0))), 90, 14, thick=.10 if off else .05)
    L += [roof(0, .2), roof(.12, .16)]
    for x in (-W * .3, W * .27): L += [box(st, .62, .5, 1.6, loc=(x, 1.5, H + 1.6), bev=.02), box(trim, .74, .62, .12, loc=(x, 1.5, H + 2.4)), ball(m["snow"], 1, None, (x, 1.5, H + 2.46), None, (.36, .30, .09), n=16)]
    rs = random.Random(2)
    for i in range(int(W * 7)): x = -W / 2 + i / 7 + rs.uniform(-.04, .04); l = rs.uniform(.08, .36); L.append(lathe([(.001, -l), (.012, -l * .5), (.026, 0)], m["glass"], 7, loc=(x, -.33, H + .13)))
    join(L)
    door = (cols // 2, 0); dk = m["black"]
    for f in range(floors):
        for i, x in enumerate(xs):
            if (i, f) == door: continue
            p = None if (i, f) in open_ or (i, f) in broken else ("night" if (i, f) in dark else pane); w = window(m, ww, wh, None, (x, .06, f * FH + 1.0), None, p, True, 'clear' if (i, f) in clear else (i, f) in broken); g[(i, f)] = w
            if p is None: mesh("rm", [(x - .5, 1.0, f * FH + .3), (x + .5, 1.0, f * FH + .3), (x + .5, 1.0, f * FH + 1.8), (x - .5, 1.0, f * FH + 1.8)], [(0, 1, 2, 3)], m[pane], False)
            if sil and p == pane and rs.random() < .72:
                q = anim(empty(w, (rs.uniform(-.14, .14), .043, -.40))); sb = mat("silh", (.10, .035, .012), .9)
                j = join([ball(sb, 1, None, (0, 0, .44), None, (.125, .004, .14), n=16), ball(sb, 1, None, (0, 0, .02), None, (.15, .004, .33), n=16), box(sb, .19, .004, .17, loc=(0, 0, .62), bev=0), tube(sb, [(.12, 0, .2), (.24, 0, .34), (.22, 0, .52)], .035, flat=.12), box(sb, .07, .004, .09, loc=(.22, 0, .58))]); j.parent = q; sils.append((q, rs.uniform(0, 6)))
    # door with steps, lantern, wreath
    x = xs[door[0]]; D = [box(trim, .16, .34, 1.75, loc=(x + sd * .58, -.05, .875)) for sd in (-1, 1)] + [box(trim, 1.5, .42, .2, loc=(x, -.07, 1.82)), ball(m["snow"], 1, None, (x, -.09, 1.92), None, (.74, .22, .07), n=20)]
    D += [box(trim, 1.7 - i * .2, .9 - i * .28, .1, loc=(x, -.30 + i * .1, .05 + i * .1)) for i in range(3)]; join(D)
    dr = empty(None, (x - .5, -.02, .28)); P = [box(m["red"] if 0 else mat("doorp", (.055, .10, .085), .5, coat=.2, bump=(20, .2)), 1.0, .06, 1.42, loc=(.5, 0, .71))]
    P += [box(MATS["doorp"], .36, .03, .5, loc=(.5 + sd * .23, -.035, z)) for sd in (-1, 1) for z in (.36, 1.02)] + [ball(m["brass"], .035, None, (.9, -.07, .68), n=12)]; join(P).parent = dr; g["door"] = dr; g["wreath"] = wreath(m, .2, dr, (.5, -.075, 1.02)); anim(dr)
    g["sil"] = sils; g["W"], g["H"] = W, H; return g

# ---------- room ----------
def room(m, w=5.2, d=4.6, h=3.0, door=1.05, doorw=1.0, win=True, bunk=True, fire=True, front=False):
    """Interior: x in [-w/2,w/2], back wall at y=d/2. Door hole in the back wall."""
    g = {}; rs = random.Random(5); y1 = d / 2; L = []; pl = m["plaster"]
    n = int(w / .23)
    for i in range(n):  # floor planks
        x = -w / 2 + (i + .5) * w / n; cut = rs.uniform(-1, 1)
        for a, b in ((-y1 - 3, cut), (cut, y1 + 1.6)): L.append(box(m["woody"], w / n - .008, b - a - .006, .05, loc=(x, (a + b) / 2, -.025 + rs.uniform(-.003, .002)), bev=.006))
    fl = join(L); L = []
    dl, dr_ = door - doorw / 2, door + doorw / 2; dh = 2.12
    for a, b, z0, z1 in ((-w / 2, dl, 0, h), (dr_, w / 2, 0, h), (dl, dr_, dh, h)): L.append(box(pl, b - a, .14, z1 - z0, loc=((a + b) / 2, y1 + .07, (z0 + z1) / 2), bev=0))
    for sd in (-1, 1): L.append(box(pl, .14, d + 3, h, loc=(sd * (w / 2 + .07), -1.5, h / 2), bev=0))
    # wainscot
    def pan(x0, x1, fn):
        k = max(1, int(round((x1 - x0) / .42))); q = (x1 - x0) / k; o = [fn((x0 + x1) / 2, .012, .44, x1 - x0, .03, .88), fn((x0 + x1) / 2, .035, .90, x1 - x0, .07, .05), fn((x0 + x1) / 2, .03, .07, x1 - x0, .06, .14)]
        for i in range(k): o.append(fn(x0 + (i + .5) * q, .03, .50, q - .09, .03, .58))
        return o
    bk = lambda x, y, z, a, b, c: box(m["wood"], a, b, c, loc=(x, y1 - y, z), bev=.01)
    L += pan(-w / 2, dl - .08, bk) + pan(dr_ + .08, w / 2, bk)
    for sd in (-1, 1): L += pan(-y1 - 2, y1, lambda x, y, z, a, b, c, sd=sd: box(m["wood"], b, a, c, loc=(sd * (w / 2 - y), x, z), bev=.01))
    for x in (dl - .05, dr_ + .05): L.append(box(m["dark"], .10, .22, dh + .05, loc=(x, y1, dh / 2)))
    L.append(box(m["dark"], doorw + .34, .24, .13, loc=(door, y1, dh + .06)))
    for i in range(4): L.append(box(m["dark"], w, .16, .20, loc=(0, -y1 + .4 + i * 1.3, h - .10), bev=.02))
    L.append(box(m["dark"], w, d + 3, .06, loc=(0, -1.5, h + .03), bev=0)); join(L)
    # hallway behind the door
    box(pl, 3, .1, 3, loc=(door, y1 + 1.7, 1.5), bev=0); g["hall"] = light("POINT", (door + .1, y1 + .9, 1.9), 30, (.45, .6, 1), .15)
    D = [box(m["wood"], doorw - .02, .055, dh - .02, loc=(doorw / 2, 0, dh / 2))] + [box(m["dark"], doorw * .36, .03, .72, loc=(doorw / 2 + sd * doorw * .23, sg * .035, z)) for sd in (-1, 1) for z in (.55, 1.5) for sg in (-1, 1)] + [ball(m["brass"], .035, None, (doorw - .09, sg * .07, 1.0), n=12) for sg in (-1, 1)] + [box(m["iron"], .3, .07, .05, loc=(.15, 0, z)) for z in (.3, 1.8)]
    e = anim(empty(None, (dl, y1 - .02, 0))); join(D).parent = e; g["door"] = e
    if win:
        x = -w * .19 if win is True else win; g["win"] = window(m, .95, 1.15, None, (x, y1 - .075, 1.72), (0, 0, 0), "night", True, cols=3, rows=3)
        for sd in (-1, 1): patch(m["red"], lambda u, v, sd=sd: Vector((x + sd * (.44 + .34 * u - .10 * (1 - v) * (v > .3)), y1 - .13 - .03 * math.sin(u * 19), 1.05 + 1.36 * v)), 40, 10, thick=.012)
        tube(m["brass"], [(x - .85, y1 - .13, 2.44), (x + .85, y1 - .13, 2.44)], .016)
        garland(m, [(x - .8 + 1.6 * k, y1 - .19, 2.47 - .16 * math.sin(k * pi * 2) ** 2) for k in np.linspace(0, 1, 17)], None, 60, .05)
    if fire:  # fireplace on the left wall
        X = -w / 2; Y = .55; st = stone("hearth", 2.4, (.30, .16, .115), (.20, .10, .075), (.32, .29, .25)); F = [box(st, .42, .30, 1.1, loc=(X + .21, Y + sd * .62, .55), bev=.01) for sd in (-1, 1)] + [box(st, .42, 1.54, .32, loc=(X + .21, Y, 1.22), bev=.01), box(st, .30, 1.2, 1.7, loc=(X + .15, Y, 2.2), bev=.01), box(m["black"], .05, 1, 1.1, loc=(X + .06, Y, .55)), box(m["dark"], .54, 1.86, .09, loc=(X + .26, Y, 1.42)), box(st, .85, 1.6, .06, loc=(X + .42, Y, .03))]
        for i in range(4): F.append(cyl(m["dark"], .05, .7, loc=(X + .20 + .07 * (i % 2), Y - .35, .12 + .07 * i), rot=(-pi / 2, 0, .1 * (-1) ** i), n=12))
        join(F); garland(m, [(X + .50, Y - .9 + 1.8 * k, 1.40 - .13 * abs(math.sin(k * pi * 3))) for k in np.linspace(0, 1, 25)], None, 60, .05); g["flames"] = []
        fm = mat("fire", (1, .30, .04), emit=14); fy = mat("firey", (1, .62, .18), emit=22)
        for i in range(9): g["flames"].append((anim(ball(fm if i % 3 else fy, 1, None, (X + .24 + .05 * (i % 2), Y - .28 + i * .07, .26), None, (.05, .055, .16), n=10, fn=lambda p: Vector((p.x * (1 - .55 * p.z), p.y * (1 - .55 * p.z), p.z)))), i))
        g["firel"] = light("POINT", (X + .62, Y, .55), 95, (1, .42, .12), .18)
        for i, y in enumerate((-.7, .72)): c = candle(m, None, (X + .3, Y + y, 1.465)); 
        for i in range(3):
            c = (m["red"], m["green"], m["linen"])[i]; join([tube(c, [(X + .55, Y - .45 + i * .42, 1.36), (X + .56, Y - .45 + i * .42, 1.14), (X + .60, Y - .47 + i * .42, 1.04), (X + .67, Y - .52 + i * .42, 1.02)], .055), tube(m["linen"], [(X + .55, Y - .45 + i * .42, 1.40), (X + .55, Y - .45 + i * .42, 1.34)], .064)])
    if bunk:
        X = w / 2 - .52; B = []
        for x in (-.46, .46):
            for y in (-.95, .95): B.append(box(m["wood"], .08, .08, 2.05, loc=(X + x, .55 + y, 1.02)))
        for z in (.42, 1.38):
            B += [box(m["woody"], .92, 1.9, .07, loc=(X, .55, z)), box(m["linen"], .86, 1.84, .13, loc=(X, .55, z + .10), bev=.05, seg=4), box(m["quilt"] if z < 1 else m["red"], .92, 1.25, .10, loc=(X - .01, .25, z + .16), bev=.04, seg=4), ball(m["linen"], 1, None, (X, 1.28, z + .22), None, (.33, .2, .09), n=20)]
            for i in range(5): B.append(box(m["linen"], .925, .02, .104, loc=(X - .01, -.25 + i * .25, z + .162), bev=.004))
        join(B)
    # pegs with coats, hats, map, portrait
    P = [box(m["dark"], 1.0, .03, .09, loc=(door - 1.38, y1 - .03, 1.95))] if win is not True else []
    if P: join(P)
    return g
def bighall(m, chand=(.0, 1.7), crowd=()):
    """The mess hall: high beamed ceiling, columns, back gallery with tall arched windows, hearth and doors under it."""
    g = {}; rs = random.Random(5); W, Y1, HH, GY, GZ = 9.6, 4.8, 6.4, 3.1, 2.85; pl, wd, dk = m["plaster"], m["wood"], m["dark"]; L = []
    n = 30
    for i in range(n):
        x = -W / 2 + (i + .5) * W / n; c1, c2 = rs.uniform(-2.5, -.5), rs.uniform(1, 3.4)
        for a, b in ((-6, c1), (c1, c2), (c2, Y1 + 2)): L.append(box(m["woody"], W / n - .008, b - a - .006, .05, loc=(x, (a + b) / 2, -.025 + rs.uniform(-.003, .002)), bev=.006))
    join(L); L = []; dx, dw, dh = 1.35, 1.25, 2.3; fx = -1.55
    # back wall with door hole, arched windows above the gallery
    for a, b, z0, z1 in ((-W / 2, dx - dw / 2, 0, GZ), (dx + dw / 2, W / 2, 0, GZ), (dx - dw / 2, dx + dw / 2, dh, GZ)): L.append(box(pl, b - a, .16, z1 - z0, loc=((a + b) / 2, Y1 + .08, (z0 + z1) / 2), bev=0))
    xs = [-2.9, -1.45, 0, 1.45, 2.9]; ww = .92; e = [-W / 2] + sum([[x - ww / 2, x + ww / 2] for x in xs], []) + [W / 2]
    for i in range(0, len(e), 2): L.append(box(pl, e[i + 1] - e[i], .16, HH - GZ, loc=((e[i] + e[i + 1]) / 2, Y1 + .08, (GZ + HH) / 2), bev=0))
    for x in xs:
        L += [box(pl, ww, .16, .75, loc=(x, Y1 + .08, GZ + .37), bev=0), box(pl, ww, .16, HH - 5.55, loc=(x, Y1 + .08, (HH + 5.55) / 2), bev=0)]
        mesh("sky", [(x - ww / 2, Y1 + .10, GZ + .7), (x + ww / 2, Y1 + .10, GZ + .7), (x + ww / 2, Y1 + .10, 5.6), (x - ww / 2, Y1 + .10, 5.6)], [(0, 1, 2, 3)], m["night"], False)
        for q in (-1, 1): L.append(box(m["linen"], .06, .20, 1.98, loc=(x + q * (ww / 2 - .02), Y1 + .02, GZ + 1.72)))
        L += [box(m["linen"], .03, .05, 1.9, loc=(x + q * .15, Y1 + .02, GZ + 1.7), bev=.004) for q in (-1, 1)] + [box(m["linen"], ww, .05, .03, loc=(x, Y1 + .02, GZ + .75 + i * .40), bev=.004) for i in range(5)] + [tube(m["linen"], [(x - (ww / 2 - .02) * math.cos(a), Y1 + .0, 5.33 + .36 * math.sin(a)) for a in np.linspace(0, pi, 15)], .04)]
        # fill the spandrels over the arch
        for q in (-1, 1): L.append(mesh("sp", [(x + q * ww / 2, Y1 - .005, 5.30)] + [(x + q * (ww / 2) * math.cos(a), Y1 - .005, 5.33 + .36 * math.sin(a)) for a in np.linspace(0, pi / 2, 9)] + [(x, Y1 - .005, 5.72), (x + q * ww / 2, Y1 - .005, 5.72)], [tuple(range(12)) if q < 0 else tuple(range(12))[::-1]], pl, False))
        L.append(ball(m["snow"], 1, None, (x, Y1 + .02, GZ + .77), None, (.42, .07, .05), n=14))
    for sd in (-1, 1): L.append(box(pl, .16, 11, HH, loc=(sd * (W / 2 + .08), -.6, HH / 2), bev=0))
    # tall wainscot
    def pans(x0, x1):
        k = max(1, round((x1 - x0) / .5)); q = (x1 - x0) / k; o = [box(wd, x1 - x0, .03, 1.35, loc=((x0 + x1) / 2, Y1 - .015, .675)), box(dk, x1 - x0, .09, .07, loc=((x0 + x1) / 2, Y1 - .04, 1.37)), box(dk, x1 - x0, .07, .18, loc=((x0 + x1) / 2, Y1 - .035, .09))]
        return o + [box(dk, q - .11, .03, .95, loc=(x0 + (i + .5) * q, Y1 - .035, .76)) for i in range(k)]
    L += pans(-W / 2, fx - .95) + pans(fx + .95, dx - dw / 2 - .1) + pans(dx + dw / 2 + .1, W / 2)
    for q in (-1, 1): L.append(box(dk, .13, .26, dh + .06, loc=(dx + q * (dw / 2 + .055), Y1, dh / 2)))
    L.append(box(dk, dw + .42, .28, .16, loc=(dx, Y1, dh + .08))); join(L); L = []
    # gallery: floor, fascia, balustrade, columns running towards us, roof trusses
    L += [box(m["woodx"], W, Y1 - GY, .12, loc=(0, (Y1 + GY) / 2, GZ), bev=.01), box(dk, W, .16, .34, loc=(0, GY + .02, GZ - .08), bev=.02), box(dk, W, .11, .09, loc=(0, GY + .05, GZ + .92), bev=.02), box(dk, W, .09, .06, loc=(0, GY + .05, GZ + .12), bev=.01)]
    for i in range(int(W / .17)): L.append(lathe([(.022, 0), (.034, .10), (.018, .22), (.036, .42), (.018, .62), (.022, .74)], wd, 10, loc=(-W / 2 + .08 + i * .17, GY + .05, GZ + .15)))
    for x in (-2.55, -.35, 2.45, 4.6, -4.6): L += [lathe(smoothprof([(.20, 0), (.20, .16), (.125, .24), (.12, 1.2), (.11, GZ - .55), (.13, GZ - .48), (.19, GZ - .36), (.21, GZ - .25)], 3), wd, 24, loc=(x, GY + .12, 0))]
    for y in (-2.6, -.6, 1.4, 3.3):
        L += [box(dk, W, .20, .26, loc=(0, y, HH - .95), bev=.02), box(dk, .18, .18, .95, loc=(0, y, HH - .45), bev=.02)] + [tube(dk, [(q * 3.6, y, HH - .9), (q * .1, y, HH + .15)], .085, n=6) for q in (-1, 1)] + [tube(dk, [(q * 4.75, y, HH - 2.0), (q * 4.0, y, HH - 1.25), (q * 3.2, y, HH - 1.02)], .09, n=6) for q in (-1, 1)]
    L.append(box(m["wood"], W, 12, .06, loc=(0, -1, HH + .12), bev=0)); join(L)
    # swags, banners
    for i in range(5): x0 = -4 + i * 1.75; garland(m, [(x0 + 1.55 * k, GY - .09, GZ + .06 - .34 * math.sin(k * pi)) for k in np.linspace(0, 1, 13)], None, 40, .06)
    for x, c in ((-2.55, "red"), (-.35, "quilt"), (2.45, "red")): join([patch(m[c], lambda u, v: Vector((x + (u - .5) * .56, GY - .13 - .02 * math.sin(u * 9 + v * 4), GZ + .84 - 1.35 * v - .16 * (1 - abs(2 * u - 1)) * v ** 6)), 14, 14), tube(m["gold"], [(x - .31, GY - .13, GZ + .85), (x + .31, GY - .13, GZ + .85)], .022), tube(m["gold"], [(x + (u - .5) * .56, GY - .15, GZ - .51 - .16 * (1 - abs(2 * u - 1))) for u in np.linspace(0, 1, 9)], .016)])
    # hearth
    st = stone("hearth", 2.4, (.30, .16, .115), (.20, .10, .075), (.32, .29, .25)); F = [box(st, .40, .55, 1.35, loc=(fx + q * .72, Y1 - .27, .675), bev=.015) for q in (-1, 1)] + [box(st, 1.84, .55, .34, loc=(fx, Y1 - .27, 1.50), bev=.015), box(st, 1.4, .36, 1.0, loc=(fx, Y1 - .18, 2.2), bev=.015), box(m["black"], 1.1, .06, 1.35, loc=(fx, Y1 - .06, .67)), box(dk, 2.1, .68, .10, loc=(fx, Y1 - .32, 1.72)), box(st, 1.9, 1.0, .07, loc=(fx, Y1 - .5, .035))]
    for i in range(5): F.append(cyl(dk, .06, .85, loc=(fx - .42, Y1 - .30 - .08 * (i % 2), .14 + .07 * i), rot=(0, pi / 2, .1 * (-1) ** i), n=12))
    join(F); garland(m, [(fx - 1.0 + 2 * k, Y1 - .70, 1.70 - .15 * abs(math.sin(k * pi * 3))) for k in np.linspace(0, 1, 25)], None, 60, .055); g["flames"] = []
    fm = mat("fire", (1, .30, .04), emit=14); fy = mat("firey", (1, .62, .18), emit=22)
    for i in range(11): o = anim(ball(fm if i % 3 else fy, 1, None, (fx - .38 + i * .076, Y1 - .34 - .05 * (i % 2), .3), None, (.06, .06, .2), n=10, fn=lambda p: Vector((p.x * (1 - .55 * p.z), p.y * (1 - .55 * p.z), p.z)))); g["flames"].append((o, i))
    light("POINT", (fx, Y1 - .95, .7), 130, (1, .42, .12), .2)
    for q in (-.75, .78): candle(m, None, (fx + q, Y1 - .35, 1.77), .16)
    for i, c in enumerate(("red", "green", "linen")): x = fx - .45 + i * .45; join([tube(m[c], [(x, Y1 - .69, 1.62), (x, Y1 - .70, 1.36), (x + .02, Y1 - .72, 1.24), (x + .09, Y1 - .74, 1.20)], .062), tube(m["linen"], [(x, Y1 - .69, 1.66), (x, Y1 - .69, 1.59)], .072)])
    # door, opens into the room; lit passage behind
    D = [box(wd, dw - .02, .06, dh - .02, loc=(dw / 2, 0, dh / 2))] + [box(dk, dw * .36, .03, .80, loc=(dw / 2 + q * dw * .23, sg * .038, z)) for q in (-1, 1) for z in (.6, 1.65) for sg in (-1, 1)] + [ball(m["brass"], .04, None, (dw - .1, sg * .08, 1.1), n=12) for sg in (-1, 1)]
    e = anim(empty(None, (dx - dw / 2, Y1 - .02, 0))); join(D).parent = e; g["door"] = e; box(pl, 3, .1, 3, loc=(dx, Y1 + 2.4, 1.5), bev=0); g["hall"] = light("POINT", (dx + .2, Y1 + 1.4, 2.0), 45, (.45, .6, 1), .15)
    # iron ring chandelier
    ch = anim(empty(None, (chand[0], chand[1], HH - .95))); R_, dz = .62, -2.35; Q = [tube(m["iron"], [(R_ * math.cos(a), R_ * math.sin(a), dz) for a in np.linspace(0, 2 * pi, 41)[:-1]], .032, closed=True, n=8), tube(m["iron"], [(0, 0, .0), (0, 0, dz + .95)], .016, n=6), ball(m["iron"], .06, None, (0, 0, dz + .95), n=12)]
    for i in range(4): a = i * pi / 2 + pi / 4; Q.append(tube(m["iron"], [(0, 0, dz + .95), (R_ * math.cos(a), R_ * math.sin(a), dz)], .012, n=6))
    for i in range(8): a = i * pi / 4; p = (R_ * math.cos(a), R_ * math.sin(a), dz); Q += [cyl(m["iron"], .05, .03, loc=p), cyl(m["wax"], .024, .16, loc=(p[0], p[1], p[2] + .03)), ball(m["flame"], 1, None, (p[0], p[1], p[2] + .235), None, (.013, .013, .032), n=8)]
    join(Q).parent = ch; light("POINT", (0, 0, dz + .45), 85, (1, .62, .28), .25, parent=ch); g["chand"] = ch
    light("POINT", (.3, GY + .8, GZ + 1.7), 40, (1, .60, .27), .2); light("AREA", (0, Y1 - .3, 4.6), 55, (.42, .60, 1), 3.5, target=(0, 0, 1))
    # cadets cheering on the gallery
    g["gal"] = []
    for i, x in enumerate(crowd): c = Char(**{**GAL[i % len(GAL)], "strands_n": 600, "belts": bool(i % 2)}); g["gal"].append((c, x, i))
    g["gz"], g["gy"] = GZ + .06, GY; return g
GAL = [dict(tone=(.76, .50, .38), hair=(.55, .36, .12), style="curly", seed=41), dict(tone=(.70, .42, .29), hair=(.05, .028, .016), style="side", seed=42, hat="shako"), dict(tone=(.75, .47, .35), hair=(.30, .10, .03), style="tousle", seed=43), dict(tone=(.70, .43, .32), hair=(.13, .055, .022), style="bowl", seed=44)]
def galanim(g, t, party=1.):
    for c, x, i in g["gal"]:
        a = t * 7 + i * 1.9; u = abs(math.sin(a)) * party; c.pose(loc=(x, g["gy"] + .52, g["gz"] + .08 * u), rz=.1 * math.sin(i), L=(.38, -.16, .62 + .20 * u), R=(-.38, -.16, .60 + .20 * (party - u)), mouth="open" if party > .5 else "o", mo=.6 + .3 * u, brow=1, head=(.12, .10 * math.sin(a) * party, 0), lid=.1)
def fireanim(g, t):
    for o, i in g.get("flames", []): o.scale = (.055, .06, .16 + .05 * i % .06 + .07 * nz(t * 5, i)); o.rotation_euler = (.25 * nz(t * 4, i + 20), .25 * nz(t * 4, i + 40), 0); o.location.z = .24 + o.scale.z * .6
def table(m, w=1.7, d=.85, h=.78, loc=(0, 0, 0)):
    e = empty(None, loc); L = [box(m["woodx"], w, d / 4 - .006, .06, loc=(0, -d / 2 + (i + .5) * d / 4, h - .03)) for i in range(4)] + [box(m["dark"], .09, .09, h - .06, loc=(sx * (w / 2 - .1), sy * (d / 2 - .1), (h - .06) / 2)) for sx in (-1, 1) for sy in (-1, 1)] + [box(m["dark"], w - .2, .04, .12, loc=(0, sy * (d / 2 - .1), h - .12)) for sy in (-1, 1)]
    j = join(L); j.parent = e; return e
def portrait(m, loc, w=.6, h=.8, rot=None, tone=(.6, .4, .3)):
    e = anim(empty(None, loc, rot)); g = m["gold"]; L = [tube(g, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2)], .04), tube(g, [(-w / 2, 0, h / 2), (w / 2, 0, h / 2)], .04), tube(g, [(-w / 2, 0, -h / 2), (-w / 2, 0, h / 2)], .04), tube(g, [(w / 2, 0, -h / 2), (w / 2, 0, h / 2)], .04)] + [ball(g, .055, None, (a * w / 2, -.01, b * h / 2), n=12) for a in (-1, 1) for b in (-1, 1)]
    cv = mat("canvas", (.05, .035, .022), .5, coat=.3, vary=.6, vscale=4); sk = mat("ptone", tone, .5, coat=.3); ct = mat("pcoat", (.02, .03, .07), .5, coat=.3); hr = mat("phair", (.6, .58, .53), .6)
    L += [box(cv, w, .02, h, loc=(0, .01, 0)), ball(sk, 1, None, (0, -.005, h * .12), None, (w * .17, .012, h * .17), n=20), ball(hr, 1, None, (0, -.002, h * .2), None, (w * .21, .01, h * .14), n=20), ball(ct, 1, None, (0, -.003, -h * .36), None, (w * .40, .010, h * .30), n=24), ball(hr, 1, None, (0, -.008, -h * .09), None, (w * .09, .012, h * .06), n=12)]
    for sd in (-1, 1): L.append(ball(m["black"], .012, None, (sd * w * .07, -.018, h * .14), n=8))
    join(L).parent = e; return e
