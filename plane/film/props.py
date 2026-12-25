"""World building blocks: surfaces, the aeroplane, cars, street furniture, houses with shops, small animals."""
from people import *
# ---------------------------------------------------------------- node helper
class NG:
    def __init__(s, name, rough=.5, metal=0, coat=0, sheen=0, **k): s.m = mat(name, (.5, .5, .5), rough, metal, sheen, coat, **k); s.nt = s.m.node_tree; s.b = s.nt.nodes["Principled BSDF"]; s.co = s.nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]; s.xyz = None
    def n(s, t, _i=None, **k):
        q = s.nt.nodes.new("ShaderNode" + t)
        for a, v in k.items(): setattr(q, a, v)
        for a, v in (_i or {}).items(): s.put(v, q.inputs[a])
        return q
    def put(s, v, i):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, i)
        elif isinstance(v, tuple) and len(v) == 3 and len(getattr(i, "default_value", (0,) * 3)) == 4: i.default_value = (*v, 1)
        else: i.default_value = v
    def ma(s, op, *a): return s.n("Math", dict(enumerate(a)), operation=op).outputs[0]
    def noise(s, sc, det=3, st=None, dist=0, v=None): return s.n("TexNoise", {"Scale": sc, "Detail": det, "Distortion": dist, "Vector": s.map(st, v) if st else (v or s.co)}).outputs[0]
    def map(s, st, v=None): return s.n("Mapping", {"Vector": v or s.co, "Scale": st}).outputs[0]
    def r(s, v, a, b, lo=0., hi=1.): return s.n("MapRange", {0: v, 1: a, 2: b, 3: lo, 4: hi}).outputs[0]
    def mix(s, f, a, b, bt="MIX"): return s.n("Mix", {0: f, 6: a, 7: b}, data_type="RGBA", blend_type=bt).outputs[2]
    def mul(s, f, c, k): return s.mix(f, c, (k, k, k) if not isinstance(k, tuple) else k, "MULTIPLY")
    def x(s, i):
        if not s.xyz: s.xyz = s.n("SeparateXYZ", {0: s.co}).outputs
        return s.xyz[i]
    def bump(s, h, st=.5, d=.02): s.put(s.n("Bump", {"Height": h, "Strength": st, "Distance": d}).outputs[0], s.b.inputs["Normal"])
    def done(s, col=None, rough=None, emit=None, es=0, metal=None):
        if col is not None: s.put(col, s.b.inputs["Base Color"])
        if rough is not None: s.put(rough, s.b.inputs["Roughness"])
        if metal is not None: s.put(metal, s.b.inputs["Metallic"])
        if emit is not None: s.put(emit, s.b.inputs["Emission Color"]); s.put(es, s.b.inputs["Emission Strength"])
        return s.m
def cached(f):
    def g(*a, **k):
        key = f.__name__ + repr(a) + repr(sorted(k.items()))
        if key not in MATS: m = f(key, *a, **k); MATS[key] = m
        return MATS[key]
    return g
@cached
def paint(key, col, dirt=.6, worn=.5, gloss=.28, stripe=None):
    """Old lacquer: faded patches, streaks running back, fine scratches, chips."""
    g = NG(key, coat=.55); base = col
    if stripe:  # a wide band and a thin line sweeping up along the body, sharp at any distance
        k = g.r(g.x(1), -1.6, 3.6); d = g.ma("SUBTRACT", g.x(2), g.ma("ADD", 1.02, g.ma("MULTIPLY", k, .34))); w = g.ma("ADD", .085, g.ma("MULTIPLY", k, .045)); f = g.ma("MAXIMUM", g.ma("LESS_THAN", g.ma("ABSOLUTE", d), w), g.ma("LESS_THAN", g.ma("ABSOLUTE", g.ma("ADD", g.ma("ADD", d, w), .055)), .015)); base = g.mix(f, col, stripe)
    c = g.mul(g.r(g.noise(2.2, 4), .35, .7, 0, .5), base, .76); st = g.r(g.noise(1, 4, (16, 1.0, 16)), .52, .74, 0, dirt); c = g.mix(st, c, (.17, .135, .10)); sc = g.r(g.noise(1, 2, (3, 170, 60), .4), .66, .70, 0, worn); c = g.mix(sc, c, (.36, .35, .33)); ch = g.r(g.noise(23, 5), .71, .73, 0, worn); c = g.mix(ch, c, (.20, .19, .18))
    g.bump(g.ma("ADD", g.noise(1.6, 2), g.ma("MULTIPLY", ch, -.25)), .35, .05); return g.done(c, g.r(g.noise(5, 4), .3, .7, gloss, gloss + .26))
@cached
def metal(key, col=(.55, .54, .52), rough=.35, rust=0.):
    g = NG(key, metal=1); c = g.mix(g.r(g.noise(7, 5), .4, .7), col, tuple(x * .6 for x in col)); r_ = g.r(g.noise(5, 6), .62 - rust * .3, .70 - rust * .3, 0, 1 if rust else 0); c = g.mix(r_, c, (.16, .055, .02)); g.bump(g.noise(60, 3), .15, .01); return g.done(c, g.r(g.noise(18, 3), .3, .7, rough, rough + .25), metal=g.ma("SUBTRACT", 1, r_) if rust else None)
@cached
def bricks(key, c1, c2, mortar=(.30, .27, .235), scale=4.6, soot=.6):
    g = NG(key, .9); s = g.ma("ADD", g.x(0), g.x(1)); v = g.n("CombineXYZ", {0: s, 1: g.x(2)}).outputs[0]; k = g.n("TexBrick", {"Vector": v, "Scale": scale, "Color1": c1, "Color2": c2, "Mortar": mortar, "Mortar Size": .014, "Mortar Smooth": .3, "Bias": -.2, "Brick Width": .95, "Row Height": .32}); c = g.mul(g.r(g.noise(26, 4), .35, .7, 0, .75), k.outputs[0], .62); c = g.mul(g.r(g.noise(.9, 5, (1, 1, .45)), .42, .75, 0, soot), c, (.40, .37, .36)); c = g.mix(g.r(g.noise(1.7, 6), .66, .80, 0, .35), c, (.55, .50, .44))
    g.bump(g.ma("ADD", g.ma("MULTIPLY", k.outputs[1], -1.2), g.ma("MULTIPLY", g.noise(40, 4), .5)), .8, .016); return g.done(c, g.r(g.noise(3, 3), .3, .7, .62, .95))
@cached
def plasterwall(key, col, col2=None, wet=0.):
    g = NG(key, .85); c = g.mix(g.r(g.noise(1.3, 6), .38, .68), col, col2 or tuple(x * .55 for x in col)); c = g.mul(g.r(g.noise(1, 4, (7, 7, .5)), .52, .75, 0, .7), c, .5); v = g.n("TexVoronoi", {"Vector": g.n("VectorMath", {0: g.co, 1: g.n("TexNoise", {"Vector": g.co, "Scale": 2.}).outputs[1]}, operation="ADD").outputs[0], "Scale": 1.3}, feature="DISTANCE_TO_EDGE").outputs[0]; cr = g.r(v, .012, 0); c = g.mul(g.ma("MULTIPLY", cr, .8), c, .3); g.bump(g.ma("SUBTRACT", g.noise(14, 6), cr), .4, .02); return g.done(c)
@cached
def woodm(key, col, axis=2, gloss=.42, worn=.5, planks=0.):
    st = [11, 11, 11]; st[axis] = .8; g = NG(key, gloss, coat=.15); gr = g.noise(1, 6, tuple(st), 1.6); fine = g.noise(1, 3, tuple(x * 7 for x in st)); c = g.mix(g.r(gr, .32, .70), col, tuple(x * .32 for x in col)); c = g.mul(g.r(fine, .45, .75, 0, .6), c, .5); w = g.r(g.noise(3.2, 6), .60, .74, 0, worn); c = g.mix(w, c, tuple(min(1, x * 2.1 + .05) for x in col)); sc = g.r(g.noise(1, 2, (70, 4, 40), .8), .69, .72, 0, worn); c = g.mix(sc, c, tuple(x * 2.4 + .04 for x in col)); g.bump(g.ma("ADD", gr, g.ma("SUBTRACT", g.ma("MULTIPLY", fine, .5), g.ma("MULTIPLY", sc, .5))), .35, .012); return g.done(c, g.r(g.noise(6, 4), .3, .7, gloss - .14, gloss + .22))
@cached
def asphalt(key, puddle=.5):
    """Wet street: cracks, patches, gravel, puddles that turn into mirrors."""
    g = NG(key, .5, spec=.6); big = g.noise(.55, 5); fine = g.noise(95, 3); v = g.n("TexVoronoi", {"Vector": g.n("VectorMath", {0: g.co, 1: g.n("TexNoise", {"Vector": g.co, "Scale": 1.4, "Detail": 4}).outputs[1]}, operation="ADD").outputs[0], "Scale": .42}, feature="DISTANCE_TO_EDGE").outputs[0]; crack = g.r(v, .010, .0); c = g.mix(g.r(fine, .3, .75), (.020, .021, .024), (.085, .083, .082)); c = g.mul(g.r(big, .35, .65, 0, .7), c, .5); pt = g.r(g.noise(.35, 0, None), .60, .605); c = g.mul(pt, c, .55); c = g.mix(g.ma("MULTIPLY", crack, .9), c, (.006, .006, .007)); sp = g.r(g.n("TexVoronoi", {"Vector": g.co, "Scale": 9}).outputs[0], .055, .03); c = g.mix(g.ma("MULTIPLY", sp, .3), c, (.20, .19, .18))
    pd = g.r(g.noise(.42, 4), .50 + .04 * (1 - puddle), .565 + .04 * (1 - puddle)); c = g.mul(pd, c, .45); h = g.ma("MULTIPLY", g.ma("SUBTRACT", g.ma("ADD", g.ma("MULTIPLY", fine, .8), g.ma("MULTIPLY", big, .5)), g.ma("MULTIPLY", crack, 1.5)), g.ma("SUBTRACT", 1, pd)); g.bump(h, .55, .014); return g.done(c, g.ma("ADD", .03, g.ma("MULTIPLY", g.r(g.noise(2.6, 4), .3, .7, .20, .48), g.ma("SUBTRACT", 1, pd))))
@cached
def concrete(key, col=(.20, .195, .185), slab=1.1):
    g = NG(key, .7); c = g.mix(g.r(g.noise(3, 6), .35, .7), col, tuple(x * .5 for x in col)); f = lambda i: g.ma("LESS_THAN", g.ma("ABSOLUTE", g.ma("SUBTRACT", g.ma("FRACT", g.ma("ADD", g.ma("DIVIDE", g.x(i), slab), 100.5)), .5)), .011)
    j = g.ma("MAXIMUM", f(0), f(1)) if slab else 0.; c = g.mul(g.ma("MULTIPLY", j, .85), c, .2) if slab else c; c = g.mul(g.r(g.noise(60, 3), .4, .7, 0, .5), c, .6); g.bump(g.ma("SUBTRACT", g.noise(50, 4), j), .5, .010); return g.done(c, g.r(g.noise(1.4, 4), .4, .62, .16, .62))
@cached
def glow(key, col, es): g = NG(key, .6); return g.done(col, None, col, es)
@cached
def shade(key, col, es, fall=1.):
    """Lit room seen through a window: brighter near its lamp, wall paper stripes, darker corners."""
    g = NG(key, .9); st = g.r(g.ma("SINE", g.ma("MULTIPLY", g.x(0), 62)), -1, 1, .80, 1); v = g.ma("MULTIPLY", st, g.r(g.noise(1.4, 2), .3, .7, .45, 1.15)); return g.done(col, None, col, g.ma("MULTIPLY", v, es))
@cached
def glassm(key, tint=(.75, .85, .92), refl=.10, rough=.02, drops=0):
    """Thin pane: see-through with a fresnel reflection (no refraction noise)."""
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (*tint, 1); gl = N("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = rough; f0 = N("ShaderNodeLayerWeight"); f0.inputs[0].default_value = .5; f = N("ShaderNodeMath"); f.operation = "POWER"; f.inputs[1].default_value = 3.5; a = N("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = .7; a.inputs[2].default_value = refl * .55; a.use_clamp = True; x = N("ShaderNodeMixShader"); L = nt.links.new; L(f0.outputs["Facing"], f.inputs[0]); L(f.outputs[0], a.inputs[0]); L(a.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(gl.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); return m
@cached
def beam(key, col, es, power=2.):
    """Light shaft: glows strongest near the source (local z=0) and fades to nothing at z=-1 and at its silhouette."""
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); ad = N("ShaderNodeAddShader"); c = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); L(c.outputs["Object"], s.inputs[0]); k = N("ShaderNodeMapRange"); k.inputs[1].default_value = -1; k.inputs[2].default_value = 0; L(s.outputs[2], k.inputs[0]); p = N("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = power; L(k.outputs[0], p.inputs[0]); w = N("ShaderNodeLayerWeight"); w.inputs[0].default_value = .5; i = N("ShaderNodeMath"); i.operation = "SUBTRACT"; i.inputs[0].default_value = 1; L(w.outputs["Facing"], i.inputs[1]); q = N("ShaderNodeMath"); q.operation = "POWER"; q.inputs[1].default_value = 2.2; L(i.outputs[0], q.inputs[0]); a = N("ShaderNodeMath"); a.operation = "MULTIPLY"; L(p.outputs[0], a.inputs[0]); L(q.outputs[0], a.inputs[1]); b = N("ShaderNodeMath"); b.operation = "MULTIPLY"; b.inputs[1].default_value = es; L(a.outputs[0], b.inputs[0]); L(b.outputs[0], e.inputs[1]); L(t.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); L(ad.outputs[0], o.inputs[0]); return m
def ghost(o):  # seen by the camera only: never casts shadows or lights anything
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow", "visible_volume_scatter"): setattr(o, a, False)
    return o
def cone(loc, r0, r1, h, col=(1, .62, .28), es=.35, rot=None, parent=None):
    o = lathe([(r1 / 1, -1), (r0, 0)], beam(col, es), 40, parent=parent, cap=False); o.location = loc; o.scale = (1, 1, h)
    if rot: o.rotation_euler = rot
    return ghost(o)
@cached
def citywin(key, cx=.9, cz=1.15, frac=.55, es=3.2, wall=(.030, .034, .050), cool=.15):
    """Far houses: a grid of windows, each one lit or dark at random, with its own tint."""
    g = NG(key, .8); u = g.ma("ADD", g.x(0), g.x(1)); a, b = g.ma("DIVIDE", u, cx), g.ma("DIVIDE", g.x(2), cz); ri = g.n("ObjectInfo").outputs["Random"]; cell = g.n("CombineXYZ", {0: g.ma("FLOOR", a), 1: g.ma("FLOOR", b), 2: g.ma("MULTIPLY", ri, 97)}).outputs[0]; w = g.n("TexWhiteNoise", {0: cell}, noise_dimensions="3D"); fa, fb = g.ma("FRACT", a), g.ma("FRACT", b); inside = g.ma("MULTIPLY", g.ma("MULTIPLY", g.ma("GREATER_THAN", fa, .24), g.ma("LESS_THAN", fa, .76)), g.ma("MULTIPLY", g.ma("GREATER_THAN", fb, .22), g.ma("LESS_THAN", fb, .80))); lit = g.ma("LESS_THAN", w.outputs[0], frac); sc = g.n("SeparateColor", {0: w.outputs[1]}).outputs; warm = g.mix(sc[0], (1, .46, .13), (1, .74, .40)); warm = g.mix(g.ma("LESS_THAN", sc[1], cool), warm, (.45, .75, 1.)); nz_ = g.n("SeparateXYZ", {0: g.n("NewGeometry").outputs["Normal"]}).outputs[2]; side = g.ma("LESS_THAN", g.ma("ABSOLUTE", nz_), .5); e = g.ma("MULTIPLY", g.ma("MULTIPLY", g.ma("MULTIPLY", inside, lit), side), g.ma("MULTIPLY", g.r(sc[2], 0, 1, .25, 1.2), es)); col = g.mix(g.ma("MULTIPLY", inside, side), g.mix(g.r(g.noise(.25, 4), .3, .7), wall, tuple(x * 1.9 for x in wall)), (.012, .015, .025)); return g.done(col, None, warm, e)
def S():
    """Shared surfaces."""
    return dict(chrome=metal((.70, .69, .67), .16), steel=metal((.42, .42, .43), .36), iron=metal((.055, .055, .062), .5, .35), rust=metal((.10, .085, .08), .6, .8), rubber=mat("rubber", (.018, .017, .018), .78, bump=(70, .5), vary=.6, vscale=9, col2=(.06, .052, .045)), glass=glassm(), black=mat("blk", (.010, .010, .012), .55, bump=(80, .1)), kerb=concrete((.24, .235, .22), 0), pave=concrete((.17, .168, .165), 1.25), trim=plasterwall((.36, .33, .28)), wood=woodm((.20, .088, .036)), woodx=woodm((.23, .105, .045), 0), woody=woodm((.23, .105, .045), 1), dark=woodm((.075, .034, .018)), darkx=woodm((.075, .034, .018), 0), brass=metal((.72, .46, .15), .22), paper=mat("paper_", (.66, .60, .47), .85, vary=.5, vscale=5, bump=(40, .15)), tar=mat("tar", (.035, .034, .038), .8, vary=.7, vscale=3, bump=(20, .5)), leaf=mat("leaf", (.05, .16, .035), .6, vary=.7, vscale=20), clay=mat("terra", (.38, .13, .055), .8, vary=.4, vscale=8, bump=(40, .2)))

def loft(sec, m, n=40, cap=True, parent=None, fmat=None, mats=None):
    """sec: list of rings (lists of points)."""
    v = [Vector(p) for r_ in sec for p in r_]; k = len(sec[0]); f = grid_faces(k, len(sec)); 
    if cap: f += [tuple(range(k))[::-1], tuple(range((len(sec) - 1) * k, len(sec) * k))]
    o = mesh("loft", v, f, m, True, parent)
    if mats:
        for q in mats: o.data.materials.append(q)
        for p in o.data.polygons: p.material_index = fmat(p.center)
    return o
def ring_(y, hw, z0, z1, n=40, e=2.6, x0=0.):
    zc, hh = (z0 + z1) / 2, (z1 - z0) / 2; return [(x0 + hw * math.copysign(abs(math.cos(a)) ** (2 / e), math.cos(a)), y, zc + hh * math.copysign(abs(math.sin(a)) ** (2 / e), math.sin(a))) for a in np.linspace(0, 2 * pi, n + 1)[:-1]]
def dots(m, pts, r, parent=None, n=6):
    """Many small domes in one mesh (rivets, drops)."""
    b, f = sph(1, n, 5); V, F = [], []
    for i, p in enumerate(pts): k = len(V); q = r if not isinstance(r, (list, tuple, np.ndarray)) else r[i]; V += [Vector(p) + x * q for x in b]; F += [tuple(j + k for j in g) for g in f]
    return mesh("dots", V, F, m, True, parent)

# ================================================================= the aeroplane.  Nose along -Y, main wheels touch z=0 at y=0.
class Plane:
    SILL, WZ = 1.32, 2.42
    def __init__(s, stripe=(.52, .015, .018), seat=True, rivets=True, simple=False):
        M_ = S(); s.root = anim(empty()); s.root["who"] = "plane"; s.att = P = anim(empty(s.root, (0, 0, .0095))); W_ = paint((.74, .71, .64)); B_ = paint((.74, .71, .64), stripe=stripe); R_ = paint(stripe, .5, .6); al = metal((.50, .50, .49), .38); dk = M_["black"]; L = []; YS = lambda *a: PchipInterpolator(*zip(*a)); s.M = M_
        hw = YS((-1.62, .30), (-1.50, .42), (-1.1, .50), (-.62, .58), (.2, .63), (1.1, .60), (1.9, .42), (3.0, .20), (3.75, .06)); zb = YS((-1.62, .92), (-1.5, .80), (-1.1, .70), (-.62, .64), (.4, .60), (1.1, .66), (2.4, .98), (3.75, 1.28)); zt = YS((-1.62, 1.48), (-1.5, 1.60), (-1.1, 1.66), (-.62, 1.68), (.4, 1.9), (1.10, 2.36), (1.6, 2.18), (2.4, 1.86), (3.75, 1.58)); s.hw, s.zb, s.zt = hw, zb, zt
        def fm(c): t = lerp(1.02, 1.36, clamp((c.y + 1.6) / 5.2)); w = .085 + .045 * clamp((c.y + 1.6) / 5); return 1 if abs(c.z - t) < w or (abs(c.z - t + w + .055) < .017) else 0
        cowl = loft([ring_(y, float(hw(y)), float(zb(y)), float(zt(y)), 56) for y in [-1.62, -1.60, -1.56] + list(np.linspace(-1.5, -.70, 10))], B_, parent=P); tail = loft([ring_(y, float(hw(y)), float(zb(y)), float(zt(y)), 56, lerp(2.9, 2.1, clamp((y - 1.1) / 2))) for y in np.linspace(1.12, 3.75, 24)], B_, parent=P)
        # cabin tub: outer and inner shell below the window sill
        def U(y, off, n=30): h, b = float(hw(y)) - off, float(zb(y)) + off; A_ = np.linspace(0, pi, n); return [(h * math.copysign(abs(math.cos(a)) ** (2 / 3.2), math.cos(a)), y, s.SILL - (s.SILL - b) * abs(math.sin(a)) ** (2 / 3.2)) for a in A_]
        ys = np.linspace(-.70, 1.12, 16); v = []
        for y in ys: a, b = U(y, 0), U(y, .035)[::-1]; v += [Vector(p) for p in a + b]
        tub = mesh("tub", v, grid_faces(60, 16), B_, True, P); tub.data.materials.append(R_); tub.data.materials.append(mat("cabin", (.16, .10, .065), .8, bump=(90, .4), vary=.5))
        for p in tub.data.polygons: p.material_index = 2 if (p.index % 60) >= 29 else 0
        # window frames, windscreen, side panes, roof
        F = []; wz, sl = s.WZ - .02, s.SILL; fr = lambda pts, r=.026: F.append(tube(W_, pts, r, P, n=8))
        for q in (-1, 1): fr([(q * .52, -.72, 1.62), (q * .56, -.46, 2.0), (q * .57, -.26, wz)]); fr([(q * .615, .42, sl - .02), (q * .60, .42, wz)]); fr([(q * .60, 1.10, sl - .02), (q * .57, 1.06, wz)]); fr([(q * float(hw(y)) * 1.0, y, sl) for y in np.linspace(-.70, 1.12, 12)], .024); fr([(q * .57, -.26, wz), (q * .585, .4, wz), (q * .57, 1.08, wz)], .03); fr([(q * .545, -.70, sl), (q * .52, -.72, 1.62)])
        fr([(x, -.72 - .03 * (1 - (x / .52) ** 2), 1.62 + .055 * (1 - (x / .52) ** 2)) for x in np.linspace(-.52, .52, 11)], .024); fr([(-.57, -.26, wz), (0, -.30, wz + .01), (.57, -.26, wz)], .028); fr([(0, -.752, 1.675), (0, -.50, 2.04), (0, -.30, wz)], .014); join(F)
        gl = glassm((.80, .88, .90), .03); s.screen = patch(gl, lambda u, v: Vector((lerp(-.52, .52, u) * (1 + .09 * v), lerp(-.72, -.27, v) - .03 * (1 - (2 * u - 1) ** 2) * (1 - v), lerp(1.63, wz, v) + .055 * (1 - (2 * u - 1) ** 2) * (1 - v))), 14, 10, P); s.panes = [patch(gl, lambda u, v, q=q: Vector((q * lerp(.60, .575, v), lerp(.44, 1.07, u), lerp(sl, wz, v))), 5, 5, P) for q in (-1, 1)]
        # wing: one airfoil section swept along the span
        cw, hs = 1.42, 3.72; s.span = hs; prof = [(-.5, .0), (-.485, .035), (-.42, .075), (-.25, .112), (0, .115), (.25, .075), (.5, .008), (.5, -.004), (.2, -.022), (-.2, -.040), (-.42, -.034), (-.485, -.018)]; pr = np.array(prof); sec = []; xs = [-hs, -hs + .02, -hs + .09, -hs + .22] + list(np.linspace(-hs + .5, hs - .5, 21)) + [hs - .22, hs - .09, hs - .02, hs]
        for x in xs: e = max(0, 1 - (hs - abs(x)) / .24); k = math.sqrt(max(.02, 1 - e * e)); c_ = cw * (1 - .10 * abs(x) / hs) * lerp(.72, 1, k); sec.append([(x, .40 + p[0] * c_, s.WZ + .05 + .028 * abs(x) + p[1] * lerp(.18, 1.15, k)) for p in pr])
        s.wing = loft(sec, W_, parent=P, fmat=lambda c: 1 if hs - .95 < abs(c.x) < hs - .45 else 0, mats=[R_]); s.wing["part"] = "wing"
        G = []; groove = mat("groove", (.03, .028, .026), .8)
        for q in (-1, 1):
            G += [tube(groove, [(q * x, .40 + p[0] * cw * (1 - .10 * x / hs), s.WZ + .0515 + .028 * x + p[1] * 1.15) for p in pr[1:7]], .0035, P, n=4) for x in (.75, 1.45, 2.15, 2.85)]; G.append(tube(groove, [(q * x, .84, s.WZ + .058 + .028 * x + .075) for x in (1.3, 2.4, 3.4)], .0045, P, n=4)); G.append(tube(al, [(q * .56, -.02, .86), (q * 1.95, .16, s.WZ + .08)], .034, P, n=10, flat=.55)); G.append(tube(al, [(q * .56, .62, .86), (q * 1.95, .52, s.WZ + .08)], .028, P, n=10, flat=.55))
            G += [tube(al, [(q * .46, .0, .72), (q * .74, .0, .54), (q * .93, .0, .335)], .040, P, n=10, flat=.6), tube(al, [(q * .46, .36, .72), (q * .93, .0, .335)], .022, P, n=8)]
        # tail feathers
        def fin(pts, th, axis, col):
            q = np.array(smoothprof(pts, 4)); c = q.mean(0); rings = []
            for k, w in ((.93, -1), (.985, -.8), (1, -.3), (1, .3), (.985, .8), (.93, 1)): rings.append([((w * th, *(c + (p - c) * k)) if axis == 0 else (*(c + (p - c) * k)[::1], w * th)) for p in q])
            return loft(rings, col, parent=P)
        fin([(2.75, 1.70), (3.05, 2.02), (3.42, 2.52), (3.80, 2.56), (3.98, 2.30), (3.98, 1.62), (3.80, 1.30), (3.45, 1.45)], .026, 0, R_)
        for q in (-1, 1): h = fin([(q * .03, 3.05), (q * .55, 3.10), (q * 1.18, 3.26), (q * 1.36, 3.50), (q * 1.22, 3.76), (q * .5, 3.86), (q * .03, 3.86)], .024, 2, W_); h.location.z = 1.56
        # cowling face, engine cylinders, exhaust, spinner
        for q in (-1, 1): G.append(ball(dk, 1, P, (q * .19, -1.605, 1.24), None, (.095, .05, .12), n=20)); G.append(tube(al, [(q * .19 + .105 * math.cos(a), -1.628, 1.24 + .13 * math.sin(a)) for a in np.linspace(0, 2 * pi, 25)[:-1]], .013, P, closed=True, n=6)); G.append(tube(M_["rust"], [(q * .26, -1.05, .74), (q * .30, -1.12, .64), (q * .31, -1.02, .55)], .038, P, n=12)); G += [ball(M_["steel"], 1, P, (q * .485, -1.30 + j * .22, 1.35), None, (.05, .07, .07), n=14) for j in range(3)]
        lampg = glow((1, .86, .62), 0.); s.lampm = mat("planelamp", (1, .84, .58), .2, emit=1.); G.append(ball(s.lampm, 1, P, (0, -1.632, 1.02), None, (.085, .035, .085), n=20)); G.append(tube(M_["chrome"], [(.095 * math.cos(a), -1.63, 1.02 + .095 * math.sin(a)) for a in np.linspace(0, 2 * pi, 25)[:-1]], .012, P, closed=True, n=6)); join(G)
        s.prop = anim(empty(P, (0, -1.70, 1.24))); s.prop.rotation_mode = "XYZ"; ball(R_, 1, s.prop, (0, -.02, 0), None, (.125, .19, .125), n=28); wd = woodm((.17, .075, .032), 2, .3); Bl = []
        for q in (-1, 1): Bl.append(loft([[(math.cos(a) * w * math.cos(tw) , math.sin(a) * t + math.cos(a) * w * math.sin(tw), q * z) for a in np.linspace(0, 2 * pi, 17)[:-1]][::int(q)] for z, w, t, tw in ((.05, .05, .035, .9), (.18, .065, .030, .75), (.40, .092, .022, .5), (.62, .088, .015, .35), (.76, .062, .010, .3), (.81, .028, .006, .28))], wd, parent=s.prop)); Bl.append(loft([[(math.cos(a) * w * math.cos(tw) * 1.03, math.sin(a) * (t + .003) + math.cos(a) * w * math.sin(tw), q * z) for a in np.linspace(0, 2 * pi, 17)[:-1]][::int(q)] for z, w, t, tw in ((.665, .083, .014, .34), (.76, .064, .011, .3), (.815, .030, .008, .28))], mat("tipy", (.62, .42, .05), .4, bump=(50, .2)), parent=s.prop))
        s.blades = anim(join(Bl)); s.disc = anim(ghost(lathe([(.10, 0), (.82, 0)], s._disc(), 64, parent=s.prop, cap=False, rot=(pi / 2, 0, 0))))
        s.wheels = []
        for q in (-1, 1): w = anim(empty(P, (q * 1.0, 0, .30))); w["fixed"] = 1; s.wheel(w, .30, .085); s.wheels.append(w)
        tw = anim(empty(P, (0, 3.42, 1.02))); s.wheel(tw, .11, .04); s.wheels.append(tw); tube(al, [(0, 3.30, 1.30), (0, 3.42, 1.14), (0, 3.42, 1.02)], .024, P, n=8); s.tp = math.atan2(1.02 - .11, 3.42)
        if rivets:
            pts = []
            for y in (-1.44, -1.08, -.72, 1.2, 1.62, 2.04, 2.46, 2.9, 3.3): r_ = ring_(y, float(hw(y)) + .001, float(zb(y)) - .001, float(zt(y)) + .001, 44, 2.6 if y < 1 else lerp(2.9, 2.1, clamp((y - 1.1) / 2))); pts += r_
            for q in (-1, 1): pts += [(q * (float(hw(y)) + .001), y, s.SILL - .05) for y in np.linspace(-.66, 1.08, 34)]
            for x in (.72, .78, 1.42, 1.48, 2.12, 2.18, 2.82, 2.88):
                for q in (-1, 1):
                    for sf in (0, 1):
                        for t in np.linspace(.03, .97, 24): i = (np.linspace(1, 6, 200), np.linspace(11, 7, 200))[sf]; a = i[int(t * 199)]; j = int(a) if a < 11 else 10; p = pr[j] + (pr[min(j + 1, 11)] - pr[j]) * (a - j); pts.append((q * x, .40 + p[0] * cw * (1 - .10 * x / hs), s.WZ + .05 + .028 * x + p[1] * 1.15))
            dots(metal((.40, .39, .37), .4), pts, .0085, P, 6)
        if seat: s._cockpit(P, dk, al)
    def _disc(s):
        k = "propdisc"
        if k in MATS: return MATS[k]
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (.34, .30, .26, 1); e.inputs[1].default_value = .55; x = N("ShaderNodeMixShader"); c = N("ShaderNodeTexCoord"); s_ = N("ShaderNodeSeparateXYZ"); L(c.outputs["Object"], s_.inputs[0]); a = N("ShaderNodeMath"); a.operation = "ARCTAN2"; L(s_.outputs[0], a.inputs[0]); L(s_.outputs[1], a.inputs[1]); w = N("ShaderNodeMath"); w.operation = "MULTIPLY"; w.inputs[1].default_value = 1; L(a.outputs[0], w.inputs[0]); c2 = N("ShaderNodeMath"); c2.operation = "COSINE"; L(w.outputs[0], c2.inputs[0]); ab = N("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L(c2.outputs[0], ab.inputs[0]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .55; r.inputs[2].default_value = 1; r.inputs[3].default_value = .07; r.inputs[4].default_value = .34; L(ab.outputs[0], r.inputs[0]); L(r.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); MATS[k] = m; return m
    def wheel(s, p, r, w):
        ru, al = s.M["rubber"], s.M["steel"]; k = r / .30; pr = [(r * .62, -w * .7), (r * .80, -w), (r * .94, -w * .82), (r, -w * .35), (r, w * .35), (r * .94, w * .82), (r * .80, w), (r * .62, w * .7)]; L = [lathe(smoothprof(pr, 4), ru, 48, rot=(0, pi / 2, 0)), lathe([(.001, -w * .55), (r * .30, -w * .62), (r * .58, -w * .45), (r * .66, -w * .74), (r * .66, w * .74), (r * .58, w * .45), (r * .30, w * .62), (.001, w * .55)], al, 32, rot=(0, pi / 2, 0))]
        L += [box(ru, w * 1.1, .014 * k, .030 * k, None, (0, (r + .001) * math.cos(a), (r + .001) * math.sin(a)), (a + pi / 2, 0, 0), .003) for a in np.linspace(0, 2 * pi, 29)[:-1]]; j = join(L); j.parent = p
    def _cockpit(s, P, dk, al):
        """Panel with glowing dials, worn stick, padded seat."""
        L = []; pn = mat("panel", (.045, .040, .038), .55, bump=(130, .35), vary=.6, vscale=8, col2=(.11, .095, .08)); L.append(box(pn, 1.0, .05, .46, P, (0, -.68, 1.40), None, .03, 3)); s.needles = []; face = mat("dialface", (.90, .74, .42), .5, emit=.55); mk = mat("dialmk", (.015, .012, .010), .6); ndl = mat("needle", (.62, .05, .02), .4)
        for x, z, r in ((-.36, 1.48, .070), (-.19, 1.50, .080), (0, 1.505, .085), (.19, 1.50, .080), (.36, 1.48, .070), (-.28, 1.315, .058), (-.12, 1.315, .058), (.12, 1.315, .058), (.28, 1.315, .058)):
            L += [cyl(face, r * .88, .010, P, (x, -.652, z), (-pi / 2, 0, 0), n=32), tube(s.M["chrome"], [(x + r * math.cos(a), -.645, z + r * math.sin(a)) for a in np.linspace(0, 2 * pi, 33)[:-1]], .0085, P, closed=True, n=8)]
            L += [box(mk, .004, .004, r * (.20 if i % 3 else .32), P, (x + r * .70 * math.sin(a), -.640, z + r * .70 * math.cos(a)), (0, a, 0), 0) for i, a in enumerate(np.linspace(-2.3, 2.3, 13))]; nd = anim(empty(P, (x, -.637, z))); box(ndl, .007, .004, r * .72, nd, (0, 0, r * .26), None, 0); ball(mk, .010, nd, n=8); s.needles.append(nd)
        for i in range(6): L += [cyl(s.M["chrome"], .010, .035, P, (-.42 + i * .168, -.652, 1.215), (-pi / 2, 0, 0), n=10), ball(mat("knob%d" % (i % 3), ((.4, .02, .02), (.03, .03, .03), (.6, .5, .3))[i % 3], .3, coat=.6), .016, P, (-.42 + i * .168, -.612, 1.215), n=10)]
        le = cloth("seatle", (.20, .070, .030), "leather"); L += [box(le, .60, .52, .13, P, (0, .22, .80), None, .05, 4), box(le, .60, .13, .66, P, (0, .56, 1.12), (-.14, 0, 0), .05, 4), box(dk, .54, .46, .10, P, (0, .22, .69))]; L += [tube(le, [(x, -.03, .872), (x, .22, .878), (x, .46, .870)], .014, P, n=6) for x in (-.18, 0, .18)]; join(L)
        s.stick = anim(empty(P, (0, -.24, .70))); sk = [tube(metal((.30, .28, .26), .4), [(0, 0, 0), (0, .02, .18), (0, .04, .36)], .014, s.stick, n=10), tube(cloth("gripl", (.10, .042, .020), "leather"), [(0, .04, .32), (0, .045, .38), (0, .052, .46)], .0165, s.stick, n=12), ball(s.M["chrome"], .019, s.stick, (0, .053, .474), n=12)]; join(sk)
    def pose(s, loc, rz=0, pitch=0., roll=0., spin=0., rpm=1., lamp=0., stick=(0, 0), t=0.):
        """pitch>0 lifts the nose; ground attitude is s.tp.  rpm 0..1 fades between real blades and the blurred disc."""
        s.root.location = loc; s.root.rotation_euler = (0, 0, rz); s.att.rotation_euler = (-pitch, roll, 0); s.prop.rotation_euler = (0, spin, 0); f = ss(.25, .5, rpm); s.disc.scale = (1, 1, 1) if f > .5 else (0, 0, 0); s.blades.scale = (1, 1, 1) if f <= .5 else (0, 0, 0)
        if hasattr(s, "stick"): s.stick.rotation_euler = (stick[0], stick[1], 0)
        for i, n in enumerate(getattr(s, "needles", ())): n.rotation_euler = (0, 1.2 * math.sin(i * 2.1) + .25 * nz(t * 2.5, i) * (rpm > .2), 0)
        for w in s.wheels: w.rotation_euler = (getattr(s, "roll_", 0) * (1 if w.get("fixed") else 2.7), 0, 0)
    def grab(s, c):
        """Swing the stick so that its handle runs through the closed right hand."""
        h = c.arms["R"][2]; m = Matrix.Identity(4); q = h
        while q and q is not s.att: m = Matrix.LocRotScale(q.location, q.rotation_quaternion if q.rotation_mode == "QUATERNION" else q.rotation_euler, q.scale) @ m; q = q.parent
        p = m @ (Vector((.046, 0, -.064)) * 1.15 * c.hs); d = p - Vector((0, -.24, .70)); L = math.hypot(.40, .046); a0 = math.atan2(.046, .40); s.stick.rotation_euler = (-(math.atan2(d.y, d.z) - a0) , math.atan2(d.x, math.hypot(d.y, d.z)), 0); k = d.length / L; s.stick.scale = (1, 1, k)
    def sit(s, c, **k):
        """Pilot in the seat, right hand on the stick."""
        c.root.parent = s.att; d = dict(loc=(0, .24, .885 - c.hipz + .20), fL=(.17, -.62, c.hipz - .38, -.25), fR=(-.17, -.62, c.hipz - .38, -.25)); return {**d, **k}

# ================================================================= cars
def car(col, taxi=False, seed=0):
    """1950s sedan, about 4.3 m, nose along -Y, wheels on z=0."""
    key = "car%s%s" % (col, taxi)
    def f():
        M_ = S(); p = paint(col, .35, .3, .16); L = []; YS = lambda *a: PchipInterpolator(*zip(*a)); hw = YS((-2.15, .62), (-1.95, .80), (-1.2, .86), (.0, .87), (1.2, .85), (1.9, .78), (2.12, .60)); zb = YS((-2.15, .42), (-1.9, .30), (0, .26), (1.9, .32), (2.12, .45)); zt = YS((-2.15, .74), (-1.95, .88), (-1.0, .95), (0, .94), (1.2, .92), (1.9, .84), (2.12, .66)); L.append(loft([ring_(y, float(hw(y)), float(zb(y)), float(zt(y)), 48, 3.0) for y in np.linspace(-2.15, 2.12, 40)], p))
        gw = YS((-1.05, .70), (-.55, .68), (.4, .67), (1.15, .66)); gt = YS((-1.06, .93), (-.92, .98), (-.50, 1.34), (-.1, 1.43), (.45, 1.42), (.85, 1.28), (1.28, .94)); wn = mat("carglass", (.012, .016, .022), .05, coat=1, spec=.9); L.append(loft([ring_(y, float(gw(clamp(y, -1.05, 1.15))) * lerp(1, .86, clamp((float(gt(y)) - .95) / .5)), .82, float(gt(y)), 40, 3.4) for y in np.linspace(-1.05, 1.27, 26)], p))
        for q in (-1, 1): L += [patch(wn, lambda u, v, a=a, b=b: Vector((q * (lerp(.681, .600, v) + .012), lerp(a, b, u) + (.10 * v if a < -.3 else -.12 * v * u if a > .2 else 0), lerp(.985, 1.30, v))), 8, 6, None, .004) for a, b in ((-.62, -.02), (.05, .62))]; L += [tube(M_["chrome"], [(q * float(hw(y)) * 1.004, y, .665 + .02 * math.sin(y)) for y in np.linspace(-1.75, 1.8, 24)], .013, n=6), ball(M_["chrome"], 1, None, (q * .885, .02, .80), None, (.012, .07, .014), n=10), ball(M_["chrome"], 1, None, (q * .885, .62, .80), None, (.012, .07, .014), n=10)]
        L += [patch(wn, lambda u, v: Vector((lerp(-.58, .58, u) * lerp(1, .88, v), -.905 + .37 * v - .05 * (1 - (2 * u - 1) ** 2) - .022, 1.005 + .315 * v)), 14, 6, None, .004), patch(wn, lambda u, v: Vector((lerp(.52, -.52, u) * lerp(1, .86, v), 1.235 - .34 * v + .04 * (1 - (2 * u - 1) ** 2), .995 + .275 * v)), 14, 6, None, .004)]
        for y, q in ((-2.17, -1), (2.15, 1)): L += [tube(M_["chrome"], [(x, y - q * (.16 * abs(x / .84) ** 3), .43) for x in np.linspace(-.84, .84, 17)], .052, n=12), *[ball(M_["chrome"], 1, None, (k * .34, y + q * .03, .46), None, (.045, .05, .085), n=12) for k in (-1, 1)]]
        hl = mat("carlamp", (.80, .74, .60), .1, coat=1, emit=.12); tl = mat("cartail", (.42, .012, .010), .15, coat=1, emit=.35)
        for q in (-1, 1): L += [ball(hl, 1, None, (q * .60, -2.02, .71), None, (.105, .06, .105), n=18), tube(M_["chrome"], [(q * .60 + .112 * math.cos(a), -2.045, .71 + .112 * math.sin(a)) for a in np.linspace(0, 2 * pi, 25)[:-1]], .014, closed=True, n=6), ball(tl, 1, None, (q * .62, 2.02, .70), None, (.06, .05, .09), n=14)]
        for i in range(7): L.append(tube(M_["chrome"], [(x, -2.145 + .10 * abs(x / .5) ** 2.5, .50 + i * .034) for x in np.linspace(-.44, .44, 9)], .008, n=5))
        for y in (-1.32, 1.30):
            for q in (-1, 1): L += [cyl(M_["black"], .37, .10, None, (q * .80 - .05, y, .335), (0, pi / 2, 0), n=28)]; L += [lathe(smoothprof([(.19, -.08), (.27, -.095), (.315, -.07), (.325, 0), (.315, .07), (.27, .095), (.19, .08)], 3), M_["rubber"], 36, rot=(0, pi / 2, 0), loc=(q * .80, y, .325)), lathe([(.195, .096), (.258, .0975)], mat("whitewall", (.62, .59, .52), .8, vary=.5, vscale=12), 36, rot=(0, q * pi / 2, 0), loc=(q * .80, y, .325), cap=False), lathe([(.001, .135), (.08, .125), (.16, .10), (.20, .085)], M_["chrome"], 28, rot=(0, q * pi / 2, 0), loc=(q * .80, y, .325), cap=False)]
        if taxi: L += [box(mat("taxilamp", (1, .72, .30), .4, emit=2.2), .34, .12, .11, None, (0, -.05, 1.475), None, .03, 3)]; [L.append(box(M_["black"] if (i + j) % 2 else mat("chk", (.7, .66, .55), .5), .004, .062, .040, None, (q * (float(hw(-1.0 + i * .062)) + .003), -1.0 + i * .062, .765 + j * .040), None, 0)) for q in (-1, 1) for i in range(30) for j in range(2)]
        o = join(L); return o
    return inst(once_(key, f))
def once_(key, fn):
    if key not in MESH: o = fn(); o.location = (0, 0, -900); o.hide_render = True; MESH[key] = o
    return MESH[key]
CARC = [(.055, .15, .17), (.34, .035, .030), (.09, .10, .13), (.42, .36, .24), (.05, .11, .07), (.10, .045, .075)]
YEL = (.66, .36, .025)
