"""Surfaces and mesh helpers shared by the whole series."""
from wear import *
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

