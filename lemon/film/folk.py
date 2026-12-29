"""Helpers for clothes, prints, hats and wet skin shared by the series."""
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
    b = s.skin.node_tree.nodes["Principled BSDF"].inputs; nt = s.skin.node_tree; co = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9; n.inputs["Detail"].default_value = 3; r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = .40; r.inputs[2].default_value = .62; r.inputs[3].default_value = .18; r.inputs[4].default_value = .95; nt.links.new(co.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b["Coat Weight"]); b["Coat Roughness"].default_value = .13; b["Roughness"].default_value = .44
def camera_(s, strapcol=(.05, .04, .035), z=.10):
    """35 mm camera on a neck strap, resting on the chest."""
    bk, sv, gl = mat("cam_b", (.015, .015, .017), .5, bump=(190, .4)), mat("cam_s", (.60, .60, .60), .28, 1), mat("cam_g", (.02, .03, .06), .04, coat=1); p = s.out(0, z, .045); L = [box(bk, .125, .045, .062, None, None, None, .008), box(sv, .127, .047, .020, None, (0, 0, .038), None, .006), box(sv, .040, .046, .022, None, (0, 0, .055), None, .006), cyl(bk, .029, .042, None, (0, -.018, -.002), (pi / 2, 0, 0), n=28), cyl(sv, .031, .010, None, (0, -.046, -.002), (pi / 2, 0, 0), n=28), cyl(gl, .022, .004, None, (0, -.057, -.002), (pi / 2, 0, 0), n=24), cyl(sv, .009, .012, None, (.042, 0, .046), n=14), box(gl, .020, .003, .012, None, (.040, -.024, .036), None, .001)]; o = join(L); o.parent = s.tor; o.location = p; o.rotation_euler = (.12, 0, 0); m = cloth("cstrap%s" % (strapcol,), strapcol, "leather")
    for sd in (-1, 1): add(s, strap(m, [Vector((sd * .064, p.y, p.z + .02))] + [s.out(sd * lerp(.075, .11, k), lerp(z + .06, s.z1 - .05, k), .016) for k in np.linspace(0, 1, 9)], .008, .002, s.tor))
def fanny(s, col, z=-.03):
    m = cloth("fp%s" % (col,), col, "satin"); band(s, z - .012, z + .014, mat("fpb", (.02, .02, .022), .7), .008, .005); add(s, patch(m, lambda u, v: s.out((u - .5) * .22, z + (v - .5) * .10, .014 + .055 * (math.sin(u * pi) * math.sin(v * pi)) ** .5), 18, 12, s.tor, .004)); add(s, tube(mat("zipm", (.7, .7, .7), .3, 1), [s.out((u - .5) * .17, z + .026, .068 * math.sin(u * pi) ** .5 + .010) for u in np.linspace(.08, .92, 12)], .003, s.tor, n=6))
def tee(s, col, key, z=None, size=.052, ink=(.95, .93, .88)): printed(s, ("FREE", "KEN", "ALLEN"), ink, z if z is not None else s.shz - .055, size * 1.22, back=True)

