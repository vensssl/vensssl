"""Sets and props for Marathon 1904. Characters face -Y; metres-ish (a character is ~1.85 tall)."""
from kit import *
def M():
    return dict(
        wood=mat("wood", (.30, .17, .085), .6, vary=.7, vscale=3.2, stretch=(1, 1, 9), bump=(22, .25)), woodx=mat("woodx", (.32, .185, .09), .6, vary=.7, vscale=3, stretch=(.7, 9, 9), bump=(20, .25)), dark=mat("dark", (.07, .036, .018), .45, vary=.6, vscale=4, stretch=(1, 1, 7), coat=.15),
        white=mat("whitew", (.74, .71, .64), .65, vary=.35, vscale=2.5, bump=(18, .2), col2=(.58, .53, .44)), plaster=mat("palace", (.80, .74, .62), .75, vary=.45, vscale=.6, bump=(5, .15), col2=(.66, .57, .44)), plaster2=mat("palace2", (.62, .54, .42), .8), gold=mat("gold", (.88, .56, .16), .28, 1), brass=mat("brass", (.83, .55, .18), .25, 1),
        iron=mat("iron", (.05, .055, .06), .45, .7), steel=mat("steel", (.35, .37, .40), .4, .6), red=mat("redcl", (.42, .025, .025), .8, sheen=.5, bump=(60, .3)), blue=mat("bluecl", (.03, .06, .24), .8, sheen=.5, bump=(60, .3)), cream=mat("creamcl", (.78, .73, .62), .8, sheen=.4, bump=(60, .3)), black=mat("blk", (.012, .012, .014), .6), ink=mat("ink", (.03, .018, .012), .7),
        glass=mat("glass", (.85, .9, .95), .05, spec=.9, alpha=.35), bulb=mat("bulb", (1, .62, .22), emit=7), dirt=mat("dirt", (.40, .235, .125), .95, vary=.65, vscale=1.3, bump=(16, .6), col2=(.27, .15, .075)), grass=mat("grass", (.13, .17, .035), .9, vary=.8, vscale=2.2, col2=(.30, .24, .07)), straw=mat("strawf", (.50, .38, .13), .9, vary=.6, vscale=4), tree=mat("leaf", (.075, .135, .028), .8, vary=.9, vscale=7, col2=(.20, .20, .04), sss=0), leather=mat("tuft", (.17, .022, .014), .32, coat=.35, bump=(45, .15)), carp=mat("carpaint", (.022, .085, .055), .22, coat=1), rubber=mat("rubber", (.50, .46, .40), .8, bump=(30, .2)), paper=mat("paper", (.72, .63, .45), .85, vary=.35, vscale=3))
def grp(L, parent=None, loc=None, rot=None): j = join(L); j.parent = parent; j.location = loc or (0, 0, 0); j.rotation_euler = rot or (0, 0, 0); return j
def pr(objs):
    for o in objs: o.location.y -= 900
def rod(m, a, b, r, n=8): return tube(m, [a, b], r, n=n)
def sky(sun, hor=(1.0, .62, .30), mid=(.42, .55, .72), top=(.10, .24, .52), glow=(1, .55, .18), cloud=(1, .82, .62), amt=.75, strength=1.):
    w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; b = nt.nodes["Background"]; N = nt.nodes.new; K = nt.links.new
    t = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); K(t.outputs["Generated"], s.inputs[0]); r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].color = (*hor, 1); e[1].position = .75; e[1].color = (*top, 1); q = e.new(.22); q.color = (*mid, 1); K(s.outputs[2], r.inputs[0])
    # clouds: noise on a plane overhead
    z = N("ShaderNodeMath"); z.operation = "MAXIMUM"; z.inputs[1].default_value = .04; K(s.outputs[2], z.inputs[0]); z2 = N("ShaderNodeMath"); z2.operation = "ADD"; z2.inputs[1].default_value = .12; K(z.outputs[0], z2.inputs[0]); dv = []
    for i in (0, 1): d = N("ShaderNodeMath"); d.operation = "DIVIDE"; K(s.outputs[i], d.inputs[0]); K(z2.outputs[0], d.inputs[1]); dv.append(d)
    c = N("ShaderNodeCombineXYZ"); K(dv[0].outputs[0], c.inputs[0]); K(dv[1].outputs[0], c.inputs[1]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.1; n.inputs["Detail"].default_value = 6; n.inputs["Roughness"].default_value = .55; K(c.outputs[0], n.inputs["Vector"])
    g = N("ShaderNodeMapRange"); g.interpolation_type = "SMOOTHSTEP"; g.inputs[1].default_value = .50; g.inputs[2].default_value = .72; g.inputs[4].default_value = amt; K(n.outputs[0], g.inputs[0]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; K(g.outputs[0], x.inputs[0]); K(r.outputs[0], x.inputs[6]); x.inputs[7].default_value = (*cloud, 1)
    # sun glow
    v = N("ShaderNodeVectorMath"); v.operation = "DOT_PRODUCT"; v.inputs[1].default_value = Vector(sun).normalized(); K(t.outputs["Generated"], v.inputs[0]); p = N("ShaderNodeMapRange"); p.interpolation_type = "SMOOTHERSTEP"; p.inputs[1].default_value = .55; p.inputs[2].default_value = 1.; p.inputs[4].default_value = 1.; K(v.outputs["Value"], p.inputs[0]); y = N("ShaderNodeMix"); y.data_type = "RGBA"; y.blend_type = "ADD"; K(p.outputs[0], y.inputs[0]); K(x.outputs[2], y.inputs[6]); y.inputs[7].default_value = (*glow, 1); K(y.outputs[2], b.inputs[0]); b.inputs[1].default_value = strength
def sun(d, e=5, col=(1, .72, .42), ang=.03): return light("SUN", Vector(d) * 30, e, col, ang, target=(0, 0, 0))
def puff_mat(col=(.72, .50, .30), a=.5):
    nm = "puff%s%s" % (col, a)
    if nm in MATS: return MATS[nm]
    m = mat(nm, col, 1, spec=0); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; K = nt.links.new; t = N("ShaderNodeTexCoord"); l = N("ShaderNodeVectorMath"); l.operation = "LENGTH"; K(t.outputs["Object"], l.inputs[0]); oi = N("ShaderNodeObjectInfo"); ad = N("ShaderNodeVectorMath"); ad.operation = "ADD"; K(t.outputs["Object"], ad.inputs[0]); K(oi.outputs["Location"], ad.inputs[1])
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.3; n.inputs["Detail"].default_value = 4; K(ad.outputs[0], n.inputs["Vector"]); g = N("ShaderNodeMapRange"); g.interpolation_type = "SMOOTHSTEP"; g.inputs[1].default_value = 1.; g.inputs[2].default_value = .05; K(l.outputs["Value"], g.inputs[0]); h = N("ShaderNodeMapRange"); h.interpolation_type = "SMOOTHSTEP"; h.inputs[1].default_value = .32; h.inputs[2].default_value = .72; h.inputs[4].default_value = a; K(n.outputs[0], h.inputs[0]); x = N("ShaderNodeMath"); x.operation = "MULTIPLY"; K(g.outputs[0], x.inputs[0]); K(h.outputs[0], x.inputs[1]); K(x.outputs[0], b.inputs["Alpha"]); b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = .35
    return m
def puffs(pts, cam, m):
    """Soft dust cards facing the camera."""
    for (x, y, z, r) in pts:
        o = mesh("puff", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m, False, None, (x, y, z)); o.scale = (r * 1.35, r, 1); o.rotation_euler = (Vector(cam) - Vector((x, y, z))).to_track_quat("Z", "Y").to_euler(); o.visible_shadow = False; o.visible_diffuse = False
def ground(m, sx, sy, loc=(0, 0, 0), amp=.05, n=120, fn=None, flat=0):
    v = []
    for j in range(n):
        for i in range(n):
            x, y = (i / (n - 1) - .5) * sx + loc[0], (j / (n - 1) - .5) * sy + loc[1]; z = amp * noise.noise(Vector((x * .5, y * .5, 1))) + amp * .3 * noise.noise(Vector((x * 2.1, y * 2.1, 4))); z *= ss(flat, flat * 2.2, math.hypot(x, y)) if flat else 1; v.append((x, y, loc[2] + z + (fn(x, y) if fn else 0)))
    return mesh("ground", v, grid_faces(n, n, False), m, True)
def pebbles(m, n, x0, x1, y0, y1, seed=1, r=(.008, .04)):
    rs = random.Random(seed); L = []
    for _ in range(n): q = rs.uniform(*r) * rs.random() + r[0]; L.append(ball(m, 1, None, (rs.uniform(x0, x1), rs.uniform(y0, y1), q * .25), (rs.random(), rs.random(), rs.random() * 6), (q, q * rs.uniform(.6, 1), q * .6), n=7))
    return join(L)
def blades(m, n, area, h=(.08, .22), seed=2, w=.008, excl=None):
    rs = random.Random(seed); v, f = [], []
    while len(f) < n:
        x, y = rs.uniform(area[0], area[1]), rs.uniform(area[2], area[3])
        if excl and excl(x, y): continue
        l = rs.uniform(*h); a = rs.uniform(0, 6.3); d = Vector((math.cos(a), math.sin(a), 0)); b = d.cross(Vector((0, 0, 1))) * w; p = Vector((x, y, -.01)); k = len(v); v += [p - b, p + b, p + d * l * .15 + Vector((0, 0, l * .6)) + b * .7, p + d * l * .45 + Vector((0, 0, l))]; f.append((k, k + 1, k + 2, k + 3))
    return mesh("blades", v, f, m, False)
def tree(m, loc, h=5., seed=0, apples=False, n=2600):
    rs = random.Random(seed); np.random.seed(seed); e = empty(None, loc); th = h * .34; L = [tube(m["dark"], [(0, 0, -.1), (.05 * h * .2, 0, th * .5), (0, .02, th), (.04, 0, th * 1.6)], h * .035, taper=lambda k: 1.5 - k)]; cs = []
    for i in range(9): a = i * 2.4; r = h * .20 * math.sqrt(i / 9 + .05); c = Vector((r * math.cos(a), r * math.sin(a), th * 1.35 + h * .42 * rs.uniform(.25, 1) * (1 - i / 14))); cs.append((c, h * rs.uniform(.13, .20))); L.append(tube(m["dark"], [(0, 0, th * .95), c * .55 + Vector((0, 0, th * .45)), c], h * .012, taper=lambda k: 1.3 - k))
    v, f = [], []
    for i in range(n):
        c, r = rs.choice(cs); d = Vector((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, 1))).normalized(); p = c + d * r * rs.uniform(.75, 1.12); s = h * .022 * rs.uniform(.7, 1.4); t = (d + Vector((rs.gauss(0, .7), rs.gauss(0, .7), rs.gauss(0, .7)))).normalized(); u = t.orthogonal().normalized() * s; w = t.cross(u); k = len(v); v += [p - u * 1.5, p - w * .8, p + u * 1.5, p + w * .8]; f.append((k, k + 1, k + 2, k + 3))
    L.append(mesh("lv", v, f, m["tree"], False)); [L.append(ball(m["tree"], r * .86, None, c, n=14)) for c, r in cs]; join(L).parent = e; return e

# ---------- crowd ----------
SUITS = [(.055, .05, .055), (.13, .085, .05), (.03, .04, .08), (.20, .17, .12), (.09, .10, .085), (.24, .14, .08), (.045, .03, .03)]
DRESS = [(.62, .56, .46), (.45, .12, .14), (.16, .24, .42), (.52, .36, .42), (.60, .50, .22), (.24, .36, .26), (.70, .66, .60)]
def folk(m, seed, up=0, sitting=False):
    """One background person as a single mesh (instanced)."""
    key = "folk%d_%d_%d" % (seed, up, sitting)
    if key in MESH: return MESH[key]
    r = random.Random(seed * 7 + 3); lady = seed % 3 == 1; tone = r.choice([(.72, .45, .32), (.76, .5, .38), (.66, .40, .27), (.34, .18, .10), (.74, .48, .36)]); sk = mat("fsk%s" % (tone,), tone, .5, sheen=.1); hc = r.choice([(.05, .028, .016), (.20, .085, .03), (.42, .30, .14), (.38, .36, .34), (.28, .09, .03)]); hr = mat("fhr%s" % (hc,), hc, .6, bump=(40, .6), stretch=(1, 1, .2)); cc = r.choice(DRESS if lady else SUITS); cl = mat("fcl%s" % (cc,), cc, .85, sheen=.3, bump=(120, .2)); wh = m["cream"]; L = []; dk = m["black"]; hz = 1.48
    if lady: L.append(lathe(smoothprof([(.40, 0), (.38, .03), (.30, .35), (.17, .72), (.145, .80), (.19, .98), (.20, 1.05), (.12, 1.14), (.09, 1.2)], 4), cl, 28, fn=lambda p, a: Vector((p.x * (1 + .05 * math.sin(a * 9) * (p.z < .6)), p.y * (1 + .05 * math.sin(a * 9) * (p.z < .6)), p.z)))); L.append(lathe([(.15, .765), (.155, .77), (.15, .82)], mat("fbelt", (.12, .03, .03), .5), 28, cap=False)); L.append(lathe([(.10, 1.13), (.10, 1.2)], wh, 20, cap=False))
    else:
        L.append(lathe(smoothprof([(.24, .42), (.25, .44), (.22, .65), (.225, .9), (.21, 1.05), (.12, 1.15), (.09, 1.2)], 4), cl, 28, sy=.86)); L.append(patch(wh, lambda u, v: Vector(((u - .5) * .15 * (.2 + .8 * v), -.198 + .05 * v * v, .84 + .28 * v)), 5, 5)); tc = mat("ftie%d" % (seed % 4), [(.35, .03, .03), (.03, .05, .2), (.02, .02, .02), (.1, .2, .08)][seed % 4], .5); L.append(patch(tc, lambda u, v: Vector(((u - .5) * .045, -.207 + .05 * v * v, .86 + .26 * v)), 3, 5))
        for sd in (-1, 1): L.append(tube(cl, [(sd * .10, 0, .5), (sd * .11, -.01, .25), (sd * .11, 0, .06)], .08, n=10)); L.append(ball(dk, 1, None, (sd * .115, -.05, .045), None, (.065, .125, .05), n=12))
    for sd in (-1, 1):
        u_ = up == 3 or (up == 1 and sd == 1) or (up == 2 and sd == -1); pts = [(sd * .19, 0, 1.02), (sd * .36, -.03, 1.16), (sd * .40, -.08, 1.42)] if u_ else ([(sd * .19, 0, 1.02), (sd * .29, .0, .82), (sd * .12, -.25, .84)] if seed % 2 else [(sd * .19, 0, 1.02), (sd * .29, .01, .8), (sd * .29, -.05, .6)])
        L.append(tube(cl, pts, .062, n=10, taper=lambda k: 1.1 - .25 * k)); q = Vector(pts[-1]); d = (q - Vector(pts[1])).normalized(); L.append(ball(sk, .06, None, q + d * .05, n=12))
        if u_ and seed % 2: L.append(tube(sk, [q + d * .06, q + d * .13], .018, n=6))
    L.append(ball(sk, .29, None, (0, 0, hz), None, (1, 1.02, 1.06), n=26)); L.append(cyl(sk, .07, .15, loc=(0, 0, 1.12))); L.append(ball(sk, .04, None, (0, -.30, hz - .03), n=12)); L.append(ball(hr, .302, None, (0, .035, hz + .03), None, (1, 1, 1.03), n=22))
    for sd in (-1, 1): L += [ball(mat("feye", (.85, .82, .78), .2, coat=.6), .062, None, (sd * .10, -.235, hz + .045), n=14), ball(dk, .030, None, (sd * .095, -.282, hz + .045), n=10), ball(sk, .05, None, (sd * .285, 0, hz - .01), n=10), tube(hr, [(sd * .045, -.288, hz + .135), (sd * .10, -.275, hz + .155), (sd * .155, -.245, hz + .13)], .011, n=6)]
    if up: L.append(ball(mat("fmth", (.10, .015, .015), .5), 1, None, (0, -.265, hz - .13), (.35, 0, 0), (.06, .02, .05), n=14))
    else: L.append(tube(mat("flip", (.35, .10, .08), .5), [(-.05, -.268, hz - .125), (0, -.277, hz - .14), (.05, -.268, hz - .125)], .010, n=6))
    if not lady and seed % 4 != 0: [L.append(ball(hr, 1, None, (sd * .045, -.292, hz - .085), (0, sd * .35, 0), (.055, .018, .02), n=10)) for sd in (-1, 1)]
    if lady:
        hcol = r.choice(DRESS); hm = mat("fhat%s" % (hcol,), hcol, .8, sheen=.4); L += [lathe([(.001, .245), (.2, .24), (.26, .19), (.46, .15), (.47, .16), (.25, .235)], hm, 28, loc=(0, 0, hz + .02))] + [ball(mat("ffl%d" % (i % 3), [(.6, .1, .12), (.75, .7, .6), (.65, .4, .1)][i % 3], .7), .05, None, (.24 * math.cos(i), .24 * math.sin(i), hz + .235), n=8) for i in range(6)]
    elif seed % 2: s_ = mat("straw", (.66, .47, .20), .6, bump=(38, .8), stretch=(1, 1, 9), vary=.35, vscale=30); L += [lathe([(.265, .14), (.268, .30), (.001, .31)], s_, 28, loc=(0, 0, hz)), lathe([(.25, .15), (.41, .15), (.41, .165), (.25, .17)], s_, 28, loc=(0, 0, hz), cap=False), lathe([(.271, .165), (.273, .22)], dk, 28, loc=(0, 0, hz), cap=False)]
    else: b_ = mat("fbowl%d" % (seed % 3), [(.02, .018, .02), (.10, .065, .04), (.05, .05, .055)][seed % 3], .7, sheen=.4); L += [lathe(smoothprof([(.27, .13), (.265, .26), (.19, .38), (.001, .41)], 4), b_, 28, loc=(0, 0, hz)), lathe([(.25, .135), (.36, .15), (.385, .185), (.35, .165), (.25, .15)], b_, 28, loc=(0, 0, hz), cap=False)]
    o = join(L); o.location = (0, 900, 0); MESH[key] = o; return o
def person(m, seed, loc, rz=0, up=0, s=1): return inst(folk(m, seed, up), None, loc, (0, 0, rz), s)
def parasol(m, col, loc, tilt=(.15, .1, 0), r=.55):
    c1 = mat("par%s" % (col,), col, .7, sheen=.3, sss=0); L = [lathe([(.001, .30), (r * .3, .27), (r * .7, .16), (r, 0)], c1, 48, cap=False, fn=lambda p, a: Vector((p.x, p.y, p.z - .03 * (1 - abs(math.cos(a * 4))) * (p.length / r) * -1))), rod(m["dark"], (0, 0, -.95), (0, 0, .36), .010)]
    return grp(L, None, loc, tilt)
def bunting(m, a, b, n=9, sag=.35, s=.30):
    a, b = Vector(a), Vector(b); P = [a.lerp(b, k) - Vector((0, 0, sag * 4 * k * (1 - k))) for k in np.linspace(0, 1, n * 2 + 1)]; L = [tube(m["cream"], P, .008, n=6)]; d = (b - a).normalized()
    for i in range(n): p = P[2 * i + 1]; L.append(mesh("bt", [p - d * s * .42, p + d * s * .42, p + Vector((0, .02, -s))], [(0, 1, 2)], m[("red", "cream", "blue")[i % 3]], False))
    return join(L)
def flag(m, loc, h=3.2, w=.95, ph=0, col=None):
    L = [rod(m["cream"], (0, 0, 0), (0, 0, h), .025), ball(m["gold"], .055, None, (0, 0, h + .04), n=12)]
    if col: L.append(patch(m[col], lambda u, v: Vector((u * w, .07 * math.sin(u * 7 + ph) * u, h - .05 - w * .55 * (1 - v) - .06 * u)), 22, 6))
    else:
        for i in range(7): L.append(patch(m["red" if i % 2 == 0 else "cream"], lambda u, v, i=i: Vector((u * w, .07 * math.sin(u * 7 + ph) * u, h - .05 - w * .6 * (i + 1 - v) / 7 - .06 * u)), 22, 2))
        L.append(patch(m["blue"], lambda u, v: Vector((u * w * .42, .07 * math.sin(u * .42 * 7 + ph) * u * .42 - .006, h - .05 - w * .34 * (1 - v) - .06 * u * .42)), 10, 3)); L.append(patch(m["blue"], lambda u, v: Vector((u * w * .42, .07 * math.sin(u * .42 * 7 + ph) * u * .42 + .006, h - .05 - w * .34 * (1 - v) - .06 * u * .42)), 10, 3))
    return grp(L, None, loc)

# ---------- stadium ----------
def stand(m, x0, x1, y, rows=7, seed=1, base=1.0, fill=.93, roof=True):
    """Wooden grandstand running along X, facing -Y, first row at y."""
    rs = random.Random(seed); L = []; W = x1 - x0; dy, dz = .85, .46
    n = int(W / .16)
    for i in range(n): L.append(box(m["white"], .145, .05, base + .28, loc=(x0 + (i + .5) * W / n, y - .55, (base + .28) / 2), bev=.008))
    L.append(box(m["woodx"], W, .14, .07, loc=((x0 + x1) / 2, y - .55, base + .31)))
    for r in range(rows): L.append(box(m["woodx"], W, dy, .07, loc=((x0 + x1) / 2, y + r * dy, base + r * dz - .035))); L.append(box(m["wood"], W, .05, dz, loc=((x0 + x1) / 2, y + r * dy - dy / 2, base + r * dz - dz / 2)))
    Y = y + rows * dy; H = base + rows * dz + 2.6
    if roof:
        for i in range(int(W / 3.6) + 1):
            x = x0 + i * W / int(W / 3.6); L.append(box(m["white"], .14, .14, H, loc=(x, y + dy * 2.45, H / 2))); L.append(box(m["white"], .14, .14, H, loc=(x, Y, H / 2)))
            for sd in (-1, 1): L.append(rod(m["white"], (x, y + dy * 2.45, H - .7), (x + sd * .7, y + dy * 2.45, H - .02), .05))
        L.append(box(m["dark"], W + .8, Y - y + 1.4, .10, loc=((x0 + x1) / 2, (y + Y) / 2 - .1, H + .35), rot=(-.10, 0, 0))); L.append(box(m["white"], W + .8, .08, .34, loc=((x0 + x1) / 2, y - .86, H + .05)))
        k = int(W / .3); [L.append(ball(m["white"], 1, None, (x0 + (i + .5) * W / k, y - .86, H - .13), None, (.13, .035, .10), n=10)) for i in range(k)]
    join(L)
    for r in range(rows):
        x = x0 + rs.uniform(.3, .6)
        while x < x1 - .3:
            if rs.random() < fill: person(m, rs.randrange(14), (x, y + r * dy + rs.uniform(-.03, .06), base + r * dz - (0 if rs.random() < .6 else .12)), rs.uniform(-.35, .35), rs.choice([0, 0, 1, 2, 3, 3]), rs.uniform(.94, 1.04))
            x += rs.uniform(.86, 1.05)
    w = 1.7
    for i in range(int(W / w)):  # swags on the fence
        cx = x0 + (i + .5) * w
        for j, c in enumerate(("red", "cream", "blue")):
            f = lambda u, v, j=j: Vector((cx + (u - .5) * w * (1 - j * .24), y - .60 - .012 * (3 - j) - .035 * abs(math.sin(u * 17)), base + .30 - math.sin(u * pi) ** .7 * (.62 - j * .19) * (1 - v)))
            patch(m[c], f, 40, 6)
# ---------- motor car ----------
def wheel(m, r=.46, w=.10, n=12):
    A = np.linspace(0, 2 * pi, 49)[:-1]; L = [tube(m["rubber"], [(0, r * math.cos(a), r * math.sin(a)) for a in A], w * .52, closed=True, n=12), tube(m["red"], [(0, (r - .065) * math.cos(a), (r - .065) * math.sin(a)) for a in A], .030, closed=True, n=8)]
    for i in range(n): a = 2 * pi * i / n; L.append(rod(m["red"], (0, .05 * math.cos(a), .05 * math.sin(a)), (0, (r - .07) * math.cos(a), (r - .07) * math.sin(a)), .017))
    L += [ball(m["red"], 1, None, None, None, (.085, .085, .085), n=16), ball(m["brass"], 1, None, None, None, (.115, .055, .055), n=16)]; return join(L)
def car(m):
    """1904 tourer facing -Y. Front seat top z=.88 at y=-.10, rear seat top z=1.16 at y=1.02. Returns (empty, wheel pivot, steering data)."""
    e = anim(empty()); L = []; cp = m["carp"]; g = {}
    L += [box(cp, 1.72, 3.5, .10, loc=(0, .12, .56), bev=.03), box(m["woodx"], 1.60, 1.0, .03, loc=(0, -.62, .625))]
    # bonnet, radiator, dash
    L.append(patch(cp, lambda u, v: Vector((math.cos(pi * u) * .46 * (1 if True else 1), lerp(-1.98, -1.14, v), .62 + (.44 * math.sin(pi * u) ** .55))), 40, 4, None, .02)); L.append(box(cp, .92, .84, .06, loc=(0, -1.56, .63)))
    for i in range(6): [L.append(box(m["black"], .02, .035, .18, loc=(sd * .462, -1.86 + i * .10, .80), bev=.004)) for sd in (-1, 1)]
    L.append(box(m["brass"], .98, .12, .56, loc=(0, -2.03, .87), bev=.05, seg=4)); L.append(box(m["black"], .82, .03, .42, loc=(0, -2.092, .87)))
    for i in range(20): L.append(box(m["brass"], .010, .012, .42, loc=(-.40 + i * .042, -2.112, .87), bev=.002))
    L += [cyl(m["brass"], .06, .07, loc=(0, -2.03, 1.14)), ball(m["brass"], .04, None, (0, -2.03, 1.23), n=12), box(m["dark"], 1.66, .06, .62, loc=(0, -1.10, .92), bev=.02), tube(m["brass"], [(-.83, -1.10, 1.235), (.83, -1.10, 1.235)], .018)]
    for sd in (-1, 1):  # lamps
        c = Vector((sd * .62, -2.02, .98)); L += [lathe(smoothprof([(.03, .15), (.10, .12), (.145, .02), (.15, -.06), (.158, -.07), (.158, -.09), (.13, -.09)], 4), m["brass"], 32, loc=c, rot=(-pi / 2, 0, 0)), ball(mat("lens", (.95, .85, .6), .08, coat=1, emit=.5), 1, None, c + Vector((0, -.075, 0)), None, (.135, .035, .135), n=24), rod(m["brass"], c + Vector((0, 0, -.14)), (sd * .55, -1.95, .58), .02), cyl(m["brass"], .035, .06, loc=c + Vector((0, .03, .14)))]
        c = Vector((sd * .90, -1.06, 1.02)); L += [box(m["brass"], .13, .13, .17, loc=c), ball(MATS["lens"], .05, None, c + Vector((0, -.06, 0)), n=14), lathe([(.07, .085), (.03, .13), (.035, .16), (.001, .17)], m["brass"], 16, loc=c), rod(m["brass"], c - Vector((0, 0, .06)), (sd * .80, -1.06, .80), .015)]
        # wings
        for cy, r0 in ((-1.52, .60), (1.30, .60)): L.append(patch(cp, lambda u, v, sd=sd, cy=cy, r0=r0: Vector((sd * (.84 + .30 * u), cy - r0 * math.cos(lerp(.25, pi * .92, v)) , .47 + r0 * math.sin(lerp(.25, pi * .92, v)) + .015 * math.sin(u * pi))), 6, 26, None, .018))
        L.append(box(m["dark"], .26, 1.72, .045, loc=(sd * .98, -.12, .42))); L.append(box(m["brass"], .02, 1.72, .05, loc=(sd * 1.115, -.12, .42)))
        L.append(box(cp, .05, .84, .34, loc=(sd * .83, -.02, .78), bev=.02)); L.append(box(cp, .06, 1.12, .80, loc=(sd * .83, 1.10, .99), bev=.03))
        # seat arm rolls
        L.append(tube(m["leather"], [(sd * .80, .24, 1.36), (sd * .80, .06, 1.27), (sd * .80, -.18, 1.12), (sd * .80, -.34, 1.02)], .055, n=12)); L.append(patch(cp, lambda u, v, sd=sd: Vector((sd * .82, lerp(-.36, .28, u), lerp(.84, float(np.interp(lerp(-.36, .28, u), [-.34, -.18, .06, .24], [1.0, 1.10, 1.25, 1.34])), v))), 16, 4, None, .035)); L.append(tube(m["leather"], [(sd * .80, 1.58, 1.72), (sd * .80, 1.40, 1.60), (sd * .80, 1.05, 1.47), (sd * .80, .60, 1.42)], .06, n=12))
    # seats: base, cushion, tufted back
    def tuft(y, z0, h, lean, w=1.52):
        nx, nz_ = 7, 3
        def f(u, v):
            a = u * nx; b = v * nz_ + (0); q = abs(math.sin(a * pi)) * abs(math.sin(b * pi)); return Vector(((u - .5) * w, y - .05 - .05 * q ** .6 + lean * v * h, z0 + v * h))
        L.append(patch(m["leather"], f, 71, 31)); L.append(box(cp, w + .10, .07, h + .06, loc=(0, y + .06 + lean * h / 2, z0 + h / 2), rot=(-math.atan(lean), 0, 0), bev=.03)); L.append(tube(m["leather"], [((u - .5) * (w + .02), y + lean * h, z0 + h + .02) for u in np.linspace(0, 1, 12)], .06, n=12))
        for i in range(nx + 1):
            for j in (1, 2): L.append(ball(m["brass"], .012, None, f(clamp(i / nx, .005, .995), j / nz_) - Vector((0, .005, 0)), n=8))
    L += [box(cp, 1.60, .56, .20, loc=(0, -.03, .72)), box(m["leather"], 1.54, .60, .12, loc=(0, -.05, .82), bev=.05, seg=4)]; tuft(.29, .88, .50, .18)
    L += [box(cp, 1.60, .60, .46, loc=(0, 1.16, .86)), box(m["leather"], 1.54, .62, .12, loc=(0, 1.10, 1.10), bev=.05, seg=4), box(cp, 1.72, .07, .5, loc=(0, 1.68, .9))]; tuft(1.46, 1.16, .54, .18)
    join(L).parent = e
    for sd in (-1, 1):
        for y in (-1.52, 1.30): q = anim(wheel(m)); q.parent = e; q.location = (sd * .98, y, .46); g[(sd, y)] = q
    g["root"] = e; return g
def steer(m, parent, c, tilt, r=.19):
    """Steering wheel at c, rim plane normal tilted back towards the driver. Returns (pivot, normal, up)."""
    p = anim(empty(parent, c, (tilt, 0, 0))); A = np.linspace(0, 2 * pi, 49)[:-1]; L = [tube(m["dark"], [(r * math.cos(a), r * math.sin(a), 0) for a in A], .017, closed=True, n=12), ball(m["brass"], 1, None, None, None, (.045, .045, .025), n=16)] + [tube(m["brass"], [(.03 * math.cos(a), .03 * math.sin(a), 0), (r * math.cos(a), r * math.sin(a), 0)], .009, n=8) for a in (pi / 2, pi * 1.34, pi * 1.66)] + [rod(m["brass"], (0, 0, -.62), (0, 0, 0), .020)]
    join(L).parent = p; return p
# ---------- fair ----------
def column(m, h, r): return once_("col%.2f_%.2f" % (h, r), lambda: join([lathe([(r * 1.0, .12 * r * 4), (r * 1.02, h * .3), (r * .84, h - r * 1.4)], m["plaster"], 24, fn=lambda p, a: Vector((p.x * (1 - .06 * (math.sin(a * 6) > 0)), p.y * (1 - .06 * (math.sin(a * 6) > 0)), p.z))), box(m["plaster"], r * 2.8, r * 2.8, r * .3, loc=(0, 0, r * .15), bev=.01), lathe([(r * 1.3, r * .3), (r * 1.3, r * .5), (r, r * .6)], m["plaster"], 20), lathe([(r * .85, h - r * 1.5), (r * 1.5, h - r * .4), (r * 1.5, h - r * .3)], m["plaster"], 20), box(m["plaster"], r * 3, r * 3, r * .32, loc=(0, 0, h - r * .16), bev=.01)]))
def once_(k, f):
    if k not in MESH: o = f(); o.location = (0, 900, 0); MESH[k] = o
    return MESH[k]
def palace(m, loc, w=26, h=7, d=6, dome=True, rz=0, n=16, towers=True):
    e = empty(None, loc, (0, 0, rz)); P = m["plaster"]; L = [box(P, w + 1.6, d + 2, .5, loc=(0, 0, .25)), box(P, w + .8, d + 1.4, .4, loc=(0, 0, .65)), box(m["plaster2"], w * .96, d * .5, h, loc=(0, d * .22, h / 2 + .8)), box(P, w + .6, d + .6, h * .13, loc=(0, 0, .85 + h * 1.02)), box(P, w + 1.1, d + 1.1, h * .04, loc=(0, 0, .85 + h * 1.10)), box(P, w + .2, d, h * .14, loc=(0, 0, .85 + h * 1.18))]
    r = h * .058
    for i in range(n):
        x = -w / 2 + .5 + i * (w - 1) / (n - 1); inst(column(m, h, r), e, (x, -d / 2 + .3, .85))
        if i < n - 1:
            q = (w - 1) / (n - 1); L.append(box(m["bulb"] if 0 else mat("winw", (1, .55, .2), .3, emit=1.6), q * .42, .05, h * .52, loc=(x + q / 2, -d * .06, .85 + h * .40), bev=0)); L.append(box(P, q * .58, .12, h * .05, loc=(x + q / 2, -d * .07, .85 + h * .70)))
    for i in range(int(w / .5)): L.append(box(P, .22, .22, .2, loc=(-w / 2 + .25 + i * .5, -d / 2 - .42, .85 + h * 1.055), bev=.01))
    for i in range(n // 2 + 1): x = -w / 2 + i * w / (n // 2); L.append(lathe(smoothprof([(.16, 0), (.10, .2), (.22, .5), (.20, .8), (.06, 1.0), (.10, 1.08), (.001, 1.3)], 3), P, 12, loc=(x, -d / 2 + .1, .85 + h * 1.25)))
    if dome:
        z = .85 + h * 1.2; R = w * .19; L += [box(P, R * 2.5, R * 2.3, h * .45, loc=(0, .4, z + h * .22)), lathe([(R * 1.08, z + h * .45), (R * 1.08, z + h * .5), (R, z + h * .5), (R, z + h * .85), (R * 1.1, z + h * .87), (R * 1.1, z + h * .93)], P, 48, loc=(0, .4, 0)), lathe(smoothprof([(R * 1.02, 0), (R * 1.0, R * .28), (R * .82, R * .66), (R * .45, R * .95), (R * .16, R * 1.04)], 6), mat("dome", (.30, .47, .42), .45, vary=.5, vscale=1.2, coat=.2), 64, loc=(0, .4, z + h * .93), fn=lambda p, a: Vector((p.x * (1 + .012 * abs(math.sin(a * 12))), p.y * (1 + .012 * abs(math.sin(a * 12))), p.z)))]
        t = z + h * .93 + R * 1.02; L += [lathe(smoothprof([(R * .17, 0), (R * .16, R * .3), (R * .20, R * .32), (R * .12, R * .5), (.03, R * .75), (.02, R * 1.1)], 3), P, 20, loc=(0, .4, t)), ball(m["gold"], R * .06, None, (0, .4, t + R * 1.12), n=14)]
        for i in range(14): a = 2 * pi * i / 14; L.append(cyl(P, R * .05, h * .34, loc=(R * 1.02 * math.cos(a), .4 + R * 1.02 * math.sin(a), z + h * .5), n=10))
    if towers:
        for sd in (-1, 1): x = sd * w / 2; L += [box(P, 2.6, 2.6, h * 1.5, loc=(x, 0, h * .75 + .8)), box(P, 3, 3, .3, loc=(x, 0, .85 + h * 1.5)), lathe([(1.0, 0), (1.0, h * .3), (1.15, h * .31), (1.15, h * .35)], P, 20, loc=(x, 0, 1 + h * 1.5)), lathe(smoothprof([(1.08, 0), (.95, .5), (.4, 1.1), (.06, 1.5), (.03, 2.2)], 4), MATS.get("dome") or m["gold"], 28, loc=(x, 0, 1 + h * 1.85))]
    join(L).parent = e
    if towers:
        for sd in (-1, 1): f = flag(m, (0, 0, 0), 2.2, 1.6, sd, "red" if sd > 0 else "blue"); f.parent = e; f.location = (sd * w / 2, 0, 1 + h * 1.85 + 2)
    return e
def bigwheel(m, loc, R=9, rz=0, n=18):
    e = empty(None, loc, (0, 0, rz)); s = m["steel"]; hub = R + 1.6; A = np.linspace(0, 2 * pi, 73)[:-1]; L = []; w = anim(empty(e, (0, 0, hub)))
    for y in (-.75, .75):
        for r, q in ((R, .085), (R * .88, .05)): L.append(tube(s, [(r * math.cos(a), y, r * math.sin(a)) for a in A], q, closed=True, n=6))
        for i in range(n): a = 2 * pi * i / n; b = a + pi / n; L += [rod(s, (0, y * .6, 0), (R * math.cos(a), y, R * math.sin(a)), .028, 5), rod(s, (R * math.cos(a), y, R * math.sin(a)), (R * .88 * math.cos(b), y, R * .88 * math.sin(b)), .03, 5), rod(s, (R * math.cos(b + pi / n), y, R * math.sin(b + pi / n)), (R * .88 * math.cos(b), y, R * .88 * math.sin(b)), .03, 5), ball(m["bulb"], .085, None, (R * math.cos(b), y * 1.1, R * math.sin(b)), n=8)]
    L.append(tube(m["iron"], [(0, -1.5, 0), (0, 1.5, 0)], .32, n=16)); join(L).parent = w
    cab = once_("cabin", lambda: join([box(m["red"] if 0 else mat("cab", (.45, .10, .05), .4, coat=.4), 1.0, 1.35, .42, loc=(0, 0, -.75)), box(m["plaster"], 1.1, 1.45, .10, loc=(0, 0, -.06)), box(mat("winw", (1, .55, .2), .3, emit=1.6), .9, 1.25, .46, loc=(0, 0, -.33))] + [box(m["dark"], .07, .07, .55, loc=(x, y, -.33)) for x in (-.48, 0, .48) for y in (-.65, .65)]))
    for i in range(n): a = 2 * pi * i / n; inst(cab, e, (R * math.cos(a), 0, hub + R * math.sin(a) + .1))
    for y in (-1.3, 1.3):
        T = []
        for sd in (-1, 1): T += [rod(m["iron"], (sd * R * .52, y * 1.5, 0), (0, y, hub), .17), rod(m["iron"], (sd * R * .30, y * 1.5, 0), (0, y, hub), .10)] + [rod(m["iron"], (sd * R * .52 * (1 - k), y * (1.5 - .5 * k), hub * k), (sd * R * .30 * (1 - k - .1), y * (1.5 - .5 * k), hub * (k + .1)), .05, 5) for k in np.arange(0, .85, .1)]
        join(T).parent = e
    return e
def water(loc, sx, sy, col=(.02, .07, .085)):
    m = mat("water", col, .06, spec=.8, bump=(1.3, .32), stretch=(1, 2.6, 1)); return mesh("water", [(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0)], [(0, 1, 2, 3)], m, False, None, loc)
def boat(m, loc, rz=0, seeds=(1, 2, 5)):
    e = empty(None, loc, (0, 0, rz)); hull = lambda u, v: Vector(((u - .5) * 4.4, (v - .5) * 1.15 * (1 - abs(2 * u - 1) ** 2.4), .10 + .55 * abs(2 * u - 1) ** 3 + .42 * abs(2 * v - 1) ** 2 - .1)); L = [patch(mat("hull", (.05, .11, .12), .3, coat=.6), hull, 40, 12, None, .05), tube(m["gold"], [hull(u, 0) for u in np.linspace(0.02, .98, 24)], .035), tube(m["gold"], [hull(u, 1) for u in np.linspace(0.02, .98, 24)], .035)]
    for x in (-1.1, 0, 1.1): L += [rod(m["brass"], (x, -.45, .4), (x, -.45, 2.1), .02), rod(m["brass"], (x, .45, .4), (x, .45, 2.1), .02)]
    L.append(patch(m["cream"], lambda u, v: Vector(((u - .5) * 2.9, (v - .5) * 1.3, 2.1 + .22 * math.sin(v * pi))), 12, 10, None, .02)); [L.append(ball(m["red"], 1, None, (-1.35 + i * .3, sd * .65, 2.06), None, (.13, .02, .09), n=8)) for i in range(10) for sd in (-1, 1)]; join(L).parent = e
    for i, s in enumerate(seeds): o = person(m, s, ((i - 1) * .95, .05, -.28), .2 * i, 0, .82); o.parent = e
    return e
def lamppost(m, loc, h=3.1):
    def f():
        L = [lathe(smoothprof([(.16, 0), (.17, .1), (.09, .22), (.06, .5), (.045, h - .5), (.08, h - .45)], 4), m["iron"], 16), rod(m["iron"], (-.36, 0, h - .35), (.36, 0, h - .35), .025)]; gb = mat("globe", (1, .72, .36), .3, emit=2.6)
        for x, z in ((-.36, h - .16), (.36, h - .16), (0, h + .08)): L += [ball(gb, .145, None, (x, 0, z), n=18), cyl(m["iron"], .06, .05, loc=(x, 0, z - .18)), ball(m["brass"], .025, None, (x, 0, z + .155), n=8)]
        L.append(rod(m["iron"], (0, 0, h - .5), (0, 0, h - .08), .03)); return join(L)
    return inst(once_("lamp%.1f" % h, f), None, loc)
def balustrade(m, a, b, h=.75):
    a, b = Vector(a), Vector(b); d = b - a; n = int(d.length / .24); rz = math.atan2(d.y, d.x); c = (a + b) / 2
    bl = once_("bal", lambda: lathe(smoothprof([(.05, 0), (.045, .06), (.085, .2), (.04, .42), (.055, .5)], 4), m["plaster"], 14)); [inst(bl, None, a.lerp(b, (i + .5) / n) + Vector((0, 0, .12))) for i in range(n) if i % 12]
    for z, w, t in ((.06, .30, .12), (h - .07, .30, .14)): box(m["plaster"], d.length, w, t, loc=c + Vector((0, 0, z)), rot=(0, 0, rz), bev=.02)
    for i in range(0, n, 12): p = a.lerp(b, (i + .5) / n); box(m["plaster"], .34, .34, h + .12, loc=p + Vector((0, 0, h / 2 + .06)), bev=.02); lathe(smoothprof([(.10, 0), (.06, .08), (.17, .26), (.19, .30), (.15, .30)], 4), m["plaster"], 20, loc=p + Vector((0, 0, h + .12))); inst(once_("posy", lambda: posy(m)), None, p + Vector((0, 0, h + .40)), (0, 0, i))
def posy(m):
    rs = random.Random(4); L = [blades(m["tree"], 90, (-.13, .13, -.13, .13), (.10, .24), 5, .022)]; c = [mat("fl%d" % i, k, .6, sheen=.3) for i, k in enumerate(((.62, .03, .05), (.80, .30, .38), (.82, .72, .55)))]
    for i in range(34): a = rs.uniform(0, 6.3); q = .19 * math.sqrt(rs.random()); L.append(ball(c[i % 3], rs.uniform(.026, .042), None, (q * math.cos(a), q * math.sin(a), .20 - 1.8 * q * q + rs.uniform(-.02, .03)), n=8))
    return join(L)
