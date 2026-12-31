"""Toy-film kit for Blender/Cycles: materials, mesh helpers, the character rig."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler, noise
from mathutils.bvhtree import BVHTree
pi = math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "../fonts/")

DEAD = []
MATS, MESH, ANIM, VIS = {}, {}, set(), {}
# ---------- scene ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    if s.world is None: s.world = bpy.data.worlds.new("w")
    MATS.clear(); MESH.clear(); ANIM.clear(); VIS.clear(); DEAD.clear(); stage(new=True)
    return s
def stage(new=False, _c=[None]):
    """Objects are gathered in a collection outside the scene (linking into a live scene gets slower with every object); go_live() plugs it in."""
    if new: _c[0] = bpy.data.collections.new("film")
    return _c[0]
def go_live():
    s = bpy.context.scene; bpy.data.batch_remove(DEAD); DEAD.clear()
    if stage().name not in s.collection.children: s.collection.children.link(stage())


def link(o, parent=None, loc=None, rot=None, scale=None):
    stage().objects.link(o)
    if parent is not None: o.parent = parent
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = rot
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o
def empty(parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    return link(bpy.data.objects.new("e", None), parent, loc, rot)
def anim(*o):
    for x in o: ANIM.add(x)
    return o[0]

# ---------- materials ----------
def mat(name, col=(.8, .8, .8), rough=.5, metal=0, sheen=0, coat=0, sss=0, bump=None, vary=0, vscale=6, emit=0, trans=0, ior=1.45, alpha=1, stretch=None, col2=None, spec=.5):
    """col/col2 linear rgb. bump=(scale,strength). vary mixes col->col2 (or darker) by noise."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; I = b.inputs
    I["Base Color"].default_value = (*col, 1); I["Roughness"].default_value = rough; I["Metallic"].default_value = metal
    I["Sheen Weight"].default_value = sheen; I["Sheen Roughness"].default_value = .4
    I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .12
    I["Specular IOR Level"].default_value = spec; I["IOR"].default_value = ior
    I["Transmission Weight"].default_value = trans; I["Alpha"].default_value = alpha
    if sss:
        I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = (1, .35, .2); I["Subsurface Scale"].default_value = .06
    if emit:
        I["Emission Color"].default_value = (*col, 1); I["Emission Strength"].default_value = emit
    def tc():
        t = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        nt.links.new(t.outputs["Object"], mp.inputs[0])
        if stretch: mp.inputs["Scale"].default_value = stretch
        return mp.outputs[0]
    if vary or bump: co = tc()
    if vary:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = vscale; n.inputs["Detail"].default_value = 5
        r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = .35; r.inputs[2].default_value = .65; r.inputs[4].default_value = vary
        x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"
        c2 = col2 or tuple(c * .45 for c in col)
        x.inputs[6].default_value = (*col, 1); x.inputs[7].default_value = (*c2, 1)
        nt.links.new(co, n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], x.inputs[0]); nt.links.new(x.outputs[2], I["Base Color"])
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bump[0]; n.inputs["Detail"].default_value = 3
        k = nt.nodes.new("ShaderNodeBump"); k.inputs["Strength"].default_value = bump[1]; k.inputs["Distance"].default_value = .02
        nt.links.new(co, n.inputs["Vector"]); nt.links.new(n.outputs[0], k.inputs["Height"]); nt.links.new(k.outputs[0], I["Normal"])
    MATS[name] = m
    return m

def skin(tone, blush=(.75, .16, .11), drunk=.55):
    key = f"skin{tone}{drunk}"
    if key in MATS: return MATS[key]
    m = mat(key, tone, .42, coat=.05, sheen=.12)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexCoord")
    prev = None
    # blush on cheeks and nose tip, painted by distance in head space
    fac = None
    for (p, r, a) in (((-.19, -.25, -.075), .115, drunk), ((.19, -.25, -.075), .115, drunk), ((0, -.42, -.05), .085, drunk * .9), ((-.36, .02, -.02), .08, drunk * .7), ((.36, .02, -.02), .08, drunk * .7)):
        d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = p
        g = nt.nodes.new("ShaderNodeMapRange"); g.interpolation_type = "SMOOTHSTEP"
        g.inputs[1].default_value = r; g.inputs[2].default_value = r * .15; g.inputs[3].default_value = 0; g.inputs[4].default_value = a
        nt.links.new(t.outputs["Object"], d.inputs[0]); nt.links.new(d.outputs["Value"], g.inputs[0])
        if fac is None: fac = g.outputs[0]
        else:
            s = nt.nodes.new("ShaderNodeMath"); s.operation = "MAXIMUM"; nt.links.new(fac, s.inputs[0]); nt.links.new(g.outputs[0], s.inputs[1]); fac = s.outputs[0]
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = (*tone, 1); x.inputs[7].default_value = (*blush, 1)
    nt.links.new(fac, x.inputs[0]); nt.links.new(x.outputs[2], b.inputs["Base Color"])
    return m

def eye_mat(col, blood=0):
    key = f"eye{col}{blood}"
    if key in MATS: return MATS[key]
    m = mat(key, (.86, .84, .8), .08, coat=1)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexCoord"); v = nt.nodes.new("ShaderNodeVectorMath"); v.operation = "DOT_PRODUCT"; v.inputs[1].default_value = (0, -1, 0)
    n = nt.nodes.new("ShaderNodeVectorMath"); n.operation = "NORMALIZE"
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    w = (.86, .8 - blood * .2, .76 - blood * .22, 1); d = tuple(c * .35 for c in col)
    e[0].position = 0; e[0].color = w; e[1].position = 1; e[1].color = (.004, .004, .005, 1)
    for p, c in ((.835, w), (.85, (*d, 1)), (.88, (*col, 1)), (.935, (*[min(1, c * 1.7) for c in col], 1)), (.945, (.004, .004, .005, 1))):
        q = e.new(p); q.color = c
    nt.links.new(t.outputs["Object"], n.inputs[0]); nt.links.new(n.outputs[0], v.inputs[0]); nt.links.new(v.outputs["Value"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return m

def hair_mat(col):
    key = f"hair{col}"
    if key in MATS: return MATS[key]
    m = mat(key, col, .45, spec=.4)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    h = nt.nodes.new("ShaderNodeHairInfo"); r = nt.nodes.new("ShaderNodeMix"); r.data_type = "RGBA"
    r.inputs[6].default_value = (*[c * .5 for c in col], 1); r.inputs[7].default_value = (*[min(1, c * 1.45) for c in col], 1)
    nt.links.new(h.outputs["Random"], r.inputs[0]); nt.links.new(r.outputs[2], b.inputs["Base Color"])
    return m

# ---------- meshes ----------
def mesh(name, v, f, m=None, smooth=True, parent=None, loc=None, rot=None, scale=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], f); me.update()
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if m: me.materials.append(m)
    return link(bpy.data.objects.new(name, me), parent, loc, rot, scale)
def inst(o, parent=None, loc=None, rot=None, scale=None):
    return link(bpy.data.objects.new(o.name, o.data), parent, loc, rot, scale)

def grid_faces(nu, nv, wrap=True):
    f = []
    for j in range(nv - 1):
        for i in range(nu if wrap else nu - 1):
            a, b = j * nu + i, j * nu + (i + 1) % nu
            f.append((a, b, b + nu, a + nu))
    return f
def sph(r=1, nu=32, nv=18, fn=None):
    v = []
    for j in range(nv):
        th = pi * (1 - (j + .0) / (nv - 1)) ; th = min(max(th, 1e-3), pi - 1e-3)
        for i in range(nu):
            ph = 2 * pi * i / nu; p = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))) * r
            v.append(fn(p) if fn else p)
    f = grid_faces(nu, nv); f.append(tuple(range(nu))[::-1]); f.append(tuple(range((nv - 1) * nu, nv * nu)))
    return v, f
def ball(m, r=1, parent=None, loc=None, rot=None, scale=None, n=24, fn=None):
    v, f = sph(r, n, max(8, n * 5 // 8), fn); return mesh("ball", v, f, m, True, parent, loc, rot, scale)
def lathe(prof, m, nu=40, sx=1, sy=1, parent=None, loc=None, rot=None, scale=None, cap=True, fn=None, smooth=True):
    """prof: [(r,z),...] bottom to top."""
    v = []
    for r, z in prof:
        for i in range(nu):
            a = 2 * pi * i / nu; p = Vector((r * math.cos(a) * sx, r * math.sin(a) * sy, z)); v.append(fn(p, a) if fn else p)
    f = grid_faces(nu, len(prof))
    if cap: f.append(tuple(range(nu))[::-1]); f.append(tuple(range((len(prof) - 1) * nu, len(prof) * nu)))
    return mesh("lathe", v, f, m, smooth, parent, loc, rot, scale)
def smoothprof(p, n=6):
    """Catmull-Rom through profile points."""
    out = []
    q = [p[0]] + list(p) + [p[-1]]
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n; a, b, c, d = (np.array(q[i + j], float) for j in (-1, 0, 1, 2))
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(p[-1])]
def box(m, sx, sy, sz, parent=None, loc=None, rot=None, bev=.01, seg=2, scale=None):
    box.n += 1; e_ = .00035 * (box.n % 7); x, y, z = sx / 2 + e_, sy / 2 + e_, sz / 2 + e_  # no two faces ever share a plane
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh("box", v, f, m, bev > 0, parent, loc, rot, scale)
    if bev > 0:
        b = o.modifiers.new("b", "BEVEL"); b.width = min(bev, min(sx, sy, sz) * .45); b.segments = seg; b.harden_normals = True
    return o
def cyl(m, r, h, parent=None, loc=None, rot=None, r2=None, n=24, bev=.006):
    r2 = r if r2 is None else r2; b = min(bev, h * .3, r * .5)
    return lathe([(r - b, 0), (r, b), (r2, h - b), (r2 - b, h)], m, n, parent=parent, loc=loc, rot=rot)
def tube(m, pts, r, parent=None, loc=None, rot=None, n=10, taper=None, closed=False, flat=1):
    """Sweep a circle along points."""
    P = [Vector(p) for p in pts]; N = len(P); v = []; up = Vector((0, 0, 1)); prev = None
    for i, p in enumerate(P):
        t = (P[(i + 1) % N] - P[i - 1]) if closed else (P[min(i + 1, N - 1)] - P[max(i - 1, 0)])
        t.normalize()
        a = (prev - t * prev.dot(t)) if prev else t.cross(up if abs(t.dot(up)) < .95 else Vector((1, 0, 0)))
        a.normalize(); prev = a; b = t.cross(a); k = r * (taper(i / (N - 1)) if taper else 1)
        for j in range(n):
            q = 2 * pi * j / n; v.append(p + a * math.cos(q) * k + b * math.sin(q) * k * flat)
    f = grid_faces(n, N)
    if closed: f += [(((N - 1) * n + j), ((N - 1) * n + (j + 1) % n), (j + 1) % n, j) for j in range(n)]
    else: f.append(tuple(range(n))[::-1]); f.append(tuple(range((N - 1) * n, N * n)))
    return mesh("tube", v, f, m, True, parent, loc, rot)
def workshop(objs):
    """Evaluate modifiers in a small side scene, so a big set does not get recalculated for every piece."""
    w = bpy.data.scenes.get("workshop") or bpy.data.scenes.new("workshop"); main = stage()
    for o in list(w.collection.objects): w.collection.objects.unlink(o)
    for o in objs:
        w.collection.objects.link(o)
        if o.name in main.objects: main.objects.unlink(o)
    vl = w.view_layers[0]; vl.update(); return vl.depsgraph
def join(objs):
    """Bake a list of same-parent objects into one mesh object (keeps materials)."""
    V, F, S, M = [], [], [], []; par = objs[0].parent
    dg = workshop([o for o in objs if o.modifiers])
    for o in objs:
        e = o.evaluated_get(dg) if o.modifiers else None; me = e.to_mesh() if e else o.data; mw = Matrix.LocRotScale(o.location, o.rotation_euler if o.rotation_mode != "QUATERNION" else o.rotation_quaternion, o.scale); k = len(V); nv = len(me.vertices)
        co = np.empty(nv * 3, np.float64); me.vertices.foreach_get("co", co); m4 = np.array(mw); V.append(co.reshape(-1, 3) @ m4[:3, :3].T + m4[:3, 3]); k = sum(len(x) for x in V[:-1]) if False else join.n; join.n += nv
        mats = [s.material for s in o.material_slots]; idx = []
        for mm in (mats or [None]):
            if mm not in M: M.append(mm)
            idx.append(M.index(mm))
        for p in me.polygons: F.append([i + k for i in p.vertices]); S.append((p.use_smooth, idx[min(p.material_index, len(idx) - 1)]))
        if e: e.to_mesh_clear()
    V = np.concatenate(V).tolist(); join.n = 0
    r = mesh("joined", V, F, None, False, par)
    for mm in M: r.data.materials.append(mm)
    r.data.polygons.foreach_set("use_smooth", [s[0] for s in S]); r.data.polygons.foreach_set("material_index", [s[1] for s in S])
    for o in objs: DEAD.append(o); o.parent = None; [c.objects.unlink(o) for c in list(o.users_collection)]
    return r
def text(s, m, size=.2, parent=None, loc=None, rot=None, font="serif.ttf", ext=.004, align="CENTER", space=1):
    c = bpy.data.curves.new("txt", "FONT"); c.body = s; c.size = size; c.extrude = ext; c.align_x = align; c.align_y = "CENTER"; c.space_line = space
    p = FONT + font
    c.font = bpy.data.fonts.load(p, check_existing=True); c.materials.append(m)
    return link(bpy.data.objects.new("txt", c), parent, loc, rot)
def strands(P, R, m, parent=None):
    """P: (n,k,3) array of strand points, R root radius."""
    n, k, _ = P.shape
    c = bpy.data.hair_curves.new("hair"); c.add_curves([k] * n)
    c.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel())
    rad = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT")
    prof = R * (1 - np.linspace(0, 1, k) ** 2 * .8); rad.data.foreach_set("value", np.tile(prof, n).astype(np.float32))
    c.materials.append(m)
    return link(bpy.data.objects.new("hair", c), parent)

join.n = 0; box.n = 0
# ---------- easing ----------
def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def ss(a, b, t): x = clamp((t - a) / (b - a)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def vl(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def kf(t, *k):
    """kf(t,(t0,v0),(t1,v1),...) smooth keys, tuples or numbers."""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t < b:
            q = ss(a, b, t); return vl(x, y, q) if isinstance(x, tuple) else lerp(x, y, q)
    return k[-1][1]
def spring(t, f=2.6, d=5.): return 0 if t <= 0 else 1 - math.exp(-d * t) * math.cos(2 * pi * f * t)
def nz(t, seed=0): return noise.noise(Vector((t, seed * 7.13 + .5, seed * 3.7)))

# ---------- character ----------
HR = .36
def head_fn(p):
    x, y, z = p.x / HR, p.y / HR, p.z / HR
    x *= .95 + .10 * math.exp(-((z + .38) / .32) ** 2) - .05 * max(0, z)
    y *= 1.0 + (.06 if y > 0 else .03 * math.exp(-((z + .35) / .3) ** 2))
    if z < -.55: k = (-.55 - z); x *= 1 - .35 * k; y = y - .10 * k if y < 0 else y * (1 - .3 * k)
    z = z * 1.04 if z > 0 else z * .98
    return Vector((x, y, z)) * HR
_v, _f = sph(HR, 64, 40, head_fn)
BVH = BVHTree.FromPolygons(_v, _f)
def on_face(x, z, off=0.):
    h = BVH.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
    if h[0] is None: return Vector((x, 0, z))
    return h[0] + h[1] * off * (1 if h[1].y < 0 else -1)

def seg_mesh(m, r1, r2, L, cuff=None):
    """Limb segment pointing down -Z, seam-free sphere ends."""
    pr = [(r2 * math.sin(a), -L - r2 * math.cos(a)) for a in np.linspace(.02, pi / 2, 7)] + [(r1 * math.cos(a), r1 * math.sin(a)) for a in np.linspace(0, pi / 2 - .02, 7)]
    if cuff:  # open sleeve end with a turned cuff
        pr = [(r2 * .7, -L + .01), (r2 * 1.0, -L), (r2 * 1.16, -L + .005), (r2 * 1.2, -L + .02), (r2 * 1.17, -L + .085), (r2 * 1.04, -L + .095)] + pr[7:]
    return lathe(pr, m, 20)

class Char:
    def __init__(s, tone=(.72, .43, .3), hair=(.10, .045, .02), eye=(.08, .22, .42), coat="cadet", style="tousle", hat=None, fat=1., tall=1., seed=1, nose=1., side=0, belts=True,
                 drunk=.55, scarf=None, beard=None, stache=False, bare=False, strands_n=1700, blood=0, specs=False, lids=0., old=False):
        s.r = random.Random(seed); s.seed = seed; s.lidbase = lids; s.lowhat = {"bicorne": 1, "shako": 1, "nightcap": 2.6}.get(hat, 0)
        s.root = anim(empty()); s.root.scale = (tall,) * 3
        s.hips = anim(empty(s.root, (0, 0, .62)))
        s.tor = anim(empty(s.hips))
        s.head = anim(empty(s.tor, (0, -.01, .86)))
        s.fat = fat
        C = dict(cadet=((.155, .175, .21), (.62, .62, .58)), captain=((.018, .035, .10), (.62, .62, .58)), boss=((.016, .025, .07), (.55, .5, .4)), night=((.62, .58, .5), (.62, .58, .5)), judge=((.02, .02, .025), (.02, .02, .025)), pres=((.055, .05, .055), (.05, .05, .055)))[coat]
        s.cloth = mat("wool" + coat, C[0], .85, sheen=.35, bump=(260, .35), vary=.35, vscale=9, col2=tuple(c * .7 for c in C[0]))
        s.pant = mat("pant" + coat, C[1], .85, sheen=.25, bump=(240, .3), vary=.3, vscale=7, col2=tuple(c * .75 for c in C[1]))
        s.skin = skin(tone, drunk=drunk); brass = mat("brass", (.83, .55, .18), .25, 1); black = mat("blackcord", (.012, .012, .014), .6, sheen=.2)
        white = mat("belt", (.75, .73, .68), .55, bump=(90, .15)); leather = mat("boot", (.018, .013, .011), .28, coat=.5, bump=(60, .12))
        T = s.tor
        # torso: coat with waist, chest and skirt
        night = coat in ("night",)
        prof = [(.19, -.26), (.235, -.255), (.25, -.2), (.222, -.05), (.205, .05), (.225, .2), (.243, .33), (.225, .44), (.165, .52), (.115, .55), (.09, .56)]
        if night: prof = [(.31, -.38), (.32, -.37), (.29, -.2), (.25, -.02), (.235, .15), (.235, .33), (.215, .44), (.16, .52), (.11, .55), (.08, .56)]
        if coat in ("judge", "pres"): prof = [(.26, -.36), (.275, -.35), (.265, -.2), (.235, -.03), (.225, .1), (.235, .3), (.22, .44), (.165, .52), (.115, .55), (.09, .56)]
        belly = lambda z: 1 + (fat - 1) * math.exp(-((z - .08) / .2) ** 2) * 1.0
        def bf(p, a):
            k = belly(p.z) * (1 + .15 * (fat - 1)); q = Vector((p.x * k, p.y * k * .86 - max(0, k - 1) * .06, p.z))
            if coat in ('cadet', 'captain', 'boss') and q.z < 0: q.z = q.z * lerp(1.0, .16, clamp((.10 - q.y) / .14))
            if night: q.x += .012 * math.sin(a * 9) * clamp(.3 - p.z); q.y += .012 * math.cos(a * 11) * clamp(.3 - p.z)
            return q
        body = lathe(smoothprof(prof, 5), s.cloth, 48, parent=T, fn=bf)
        bt = BVHTree.FromPolygons([v.co for v in body.data.vertices], [tuple(p.vertices) for p in body.data.polygons])
        def front(x, z, off=.004, back=False):
            h = bt.ray_cast(Vector((x, 2 if back else -2, z)), Vector((0, -1 if back else 1, 0)))
            if h[0] is None: return Vector((x, 0, z))
            n = h[1] if (h[1].y > 0) == back else -h[1]; return h[0] + n * off
        s.front = front
        B = []
        if coat in ('cadet', 'captain', 'boss'): ball(s.pant, 1, s.hips, (0, .0, -.035), None, (.212 * (1 + (fat - 1) * .8), .178 * (1 + (fat - 1) * .9), .16), n=28)
        if not night:
            # collar
            col = {"captain": s.cloth, "boss": s.cloth}.get(coat, s.cloth)
            B.append(lathe([(.125, .5), (.135, .52), (.128, .60), (.118, .605), (.112, .56)], col, 32, sy=.95, parent=T, cap=False))
            if coat in ("captain", "boss"): B.append(tube(brass, [(.133 * math.cos(a), .126 * math.sin(a), .595) for a in np.linspace(0, 2 * pi, 33)[:-1]], .006, T, closed=True, n=6))
        if coat == "cadet":
            # three rows of bullet buttons joined by black cord
            for i in range(7):
                z = .47 - i * .066; w = .125 - .010 * i
                B.append(tube(black, [front(x, z + .012 * abs(x) / w, .004) for x in np.linspace(-w, w, 13)], .0065, T, n=6))
                for x in (-w, 0, w): B.append(ball(brass, .0135, T, front(x, z + (.012 if x else 0), .008), n=10))
            for sd in (-1, 1): B.append(box(black, .05, .012, .012, T, Vector((sd * .055, -.128, .57)), (0, 0, -sd * .4), .004))
        if coat in ("captain", "boss"):
            for i in range(6):
                z = .44 - i * .08
                for x in (-.075, .075): B.append(ball(brass, .017, T, front(x, z, .008), n=12))
            for sd in (-1, 1):  # epaulettes with fringe
                c = Vector((sd * .215, 0, .475)); B.append(ball(brass, 1, T, c, (0, sd * .45, 0), (.085, .075, .022), n=18))
                for a in np.linspace(-1.9, 1.9, 15):
                    q = c + Vector((sd * math.cos(a) * .082, math.sin(a) * .074, -.018)); B.append(tube(brass, [q, q + Vector((sd * .012, 0, -.03)), q + Vector((sd * .014, 0, -.065))], .0075, T, n=6))
            red = mat("sash", (.35, .015, .02), .6, sheen=.4, bump=(120, .3))
            B.append(lathe([(.232 * fat, .0), (.243 * fat, .02), (.243 * fat, .075), (.232 * fat, .095)], red, 40, sy=.88, parent=T, cap=False, loc=(0, -.012 * (fat > 1.05), 0)))
            B.append(tube(red, [(.19, -.12 * fat, .04), (.225, -.10 * fat, -.05), (.235, -.06 * fat, -.17)], .022, T, taper=lambda k: .7 + k * .6))
        if coat in ("judge", "pres"):
            w = mat("shirt", (.78, .76, .72), .7, bump=(150, .2))
            B.append(mesh("sf", *_patch(lambda u, v: front((u - .5) * .15 * (.25 + .75 * v), .2 + .32 * v, .005)), w, True, T))
            for sd in (-1, 1): B.append(tube(s.cloth, [front(sd * x, z, .008) for x, z in ((.02, .17), (.06, .3), (.095, .42), (.10, .5))], .026, T, flat=.4, taper=lambda k: .5 + .7 * math.sin(k * pi)))
            cr = mat("cravat", (.03, .03, .035) if coat == "pres" else (.7, .68, .64), .5, sheen=.3)
            for sd in (-1, 1): B.append(ball(cr, 1, T, (sd * .045, -.155, .505), (0, sd * .25, 0), (.05, .026, .03), n=14))
            B.append(ball(cr, .022, T, (0, -.165, .505), n=12))
            for i in range(3): B.append(ball(brass, .013, T, front(0, .12 - i * .08, .006), n=10))
        if coat == "cadet" and belts:
            for sd in (-1, 1):
                pts = [front(sd * lerp(-.15, .16, k), lerp(.485, .0, k), .013) for k in np.linspace(0, 1, 14)]
                pts2 = [front(sd * lerp(-.15, .16, k), lerp(.485, .0, k), .013, True) for k in np.linspace(0, 1, 14)]
                B += [ribbon(white, pts, .024, .006, T), ribbon(white, pts2, .024, .006, T)]
            B.append(box(brass, .062, .012, .05, T, front(0, .25, .024), None, .006))
        if B: join([body] + B)
        # scarf
        s.scarf = None
        if scarf:
            sc = mat("scarf%s" % (scarf,), scarf, .9, sheen=.6, bump=(70, .8), stretch=(1, 1, 3)); q = []
            for k, (rr, z) in enumerate(((.15, .555), (.158, .60), (.145, .635))):
                q.append(tube(sc, [(rr * math.cos(a), rr * .98 * math.sin(a) - .012, z + .012 * math.sin(a * 2 + k * 2)) for a in np.linspace(0, 2 * pi, 33)[:-1]], .036, T, closed=True, n=10))
            q.append(ball(sc, .045, T, (.075, -.165, .56), n=14)); join(q)
            s.scarf = anim(empty(T, (.075, -.175, .55)))
            ribbon(sc, [(0, 0, 0), (.012, -.03, -.1), (.02, -.035, -.22), (.03, -.03, -.34)], .05, .018, s.scarf)
            for i in range(6): tube(sc, [(.03 + (i - 2.5) * .017, -.03, -.335), (.03 + (i - 2.5) * .019, -.03, -.385)], .007, s.scarf, n=6)
        # legs
        s.legs = {}
        for k, sd in (("L", 1), ("R", -1)):
            th = seg_mesh(s.pant if not night else s.skin, .108 if not night else .07, .083 if not night else .055, .25); sh = seg_mesh(s.pant if not night else s.skin, .083 if not night else .055, .072 if not night else .045, .25)
            th.parent = s.root; sh.parent = s.root; anim(th, sh); th.rotation_mode = sh.rotation_mode = "QUATERNION"
            ft = anim(empty(s.root))
            if bare or night:
                fs = skin(tone, drunk=0); L = [ball(fs, 1, ft, (0, -.055, .035), None, (.055, .115, .042), n=18), ball(fs, .05, ft, (0, .02, .07), n=14)]
                for i in range(5): L.append(ball(fs, 1, ft, (sd * (-.042 + i * .022), -.165 + abs(i - .6) * .011, .026), None, (.0155 if i else .021, .024, .02 if i else .024), n=10))
                if bare: L.append(ball(s.pant, 1, ft, (0, .01, .12), None, (.078, .078, .03), n=14))
            else:
                L = [ball(leather, 1, ft, (0, -.065, .055), None, (.075, .135, .06), n=20, fn=lambda p: Vector((p.x, p.y, max(p.z, -.7)))), lathe([(.072, .04), (.075, .1), (.078, .17), (.072, .175)], leather, 20, parent=ft), ball(leather, 1, ft, (0, -.065, .012), None, (.083, .143, .013), n=20)]
            join(L); s.legs[k] = (th, sh, ft, Vector((sd * .105, 0, 0)))
        # arms
        s.arms = {}
        for k, sd in (("L", 1), ("R", -1)):
            up = seg_mesh(s.cloth, .078, .062, .23); fo = seg_mesh(s.cloth, .062, .056, .21, cuff=True)
            up.parent = T; fo.parent = T; anim(up, fo); up.rotation_mode = fo.rotation_mode = "QUATERNION"
            if coat != "night":
                for i in range(3): ball(brass, .010, fo, (0, -.066, -.205 + i * .028) if 0 else (sd * .062, 0, -.20 + i * .03), n=8)
            hd = anim(empty(fo, (0, 0, -.225))); s.arms[k] = (up, fo, hd, Vector((sd * .205, 0, .435)))
            s._hand(hd, sd, "grip" if 0 else "open")
        # neck, head
        cyl(s.skin, .085, .14, T, (0, 0, .5))
        H = s.head
        hv, hf = sph(HR, 64, 40, head_fn); s.hm = mesh("head", hv, hf, s.skin, True, H)
        fz = []
        fz.append(ball(s.skin, 1, H, on_face(0, -.045, .012) , None, (.043 * nose, .05 * nose, .04 * nose), n=20))
        for sd in (-1, 1):
            e = ball(s.skin, 1, H, (sd * .345, .02, -.015), (0, sd * .15, sd * .35), (.03, .06, .08), n=18); fz.append(e)
            fz.append(tube(s.skin, [(sd * (.365 + .006 * math.sin(a)), .02 + .045 * math.sin(a), -.01 + .066 * math.cos(a)) for a in np.linspace(-.3, 3.3, 12)], .011, H, n=8))
        s.eyes, s.lid, s.brow = {}, {}, {}
        ER = .098
        for k, sd in (("L", 1), ("R", -1)):
            c = Vector((sd * .128, -.262, .055))
            e = anim(ball(eye_mat(eye, blood), ER, H, c, n=32)); s.eyes[k] = e
            hv, hf = sph(ER * 1.075, 32, 20, lambda p: p); nu = 32
            keep = [f for f in hf if len(f) == 4 and all(hv[i].z > -.004 for i in f)] + [hf[-1]]
            keepl = [f for f in hf if len(f) == 4 and all(hv[i].z < .004 for i in f)] + [hf[-2]]
            u = anim(mesh("lidu", hv, keep, s.skin, True, H, c)); l = anim(mesh("lidl", hv, keepl, s.skin, True, H, c))
            for o in (u, l): o.modifiers.new("s", "SOLIDIFY").thickness = .008
            dk = mat("lash", (.02, .012, .01), .6)
            rr = ER * 1.085
            tube(dk, [(rr * math.cos(a), -rr * math.sin(a), 0) for a in np.linspace(.25, pi - .25, 18)], .0075, u, n=6, taper=lambda q: .35 + .65 * math.sin(q * pi))
            s.lid[k] = (u, l)
            bc = on_face(sd * .13, .185, .012); b = anim(empty(H, bc)); hm = hair_mat(tuple(c * .55 for c in hair) if not old else hair)
            th = .021 * (1.35 if old or coat in ("captain", "boss") else 1)
            tube(hm, [on_face(sd * .13 + x, .185 + .018 * math.cos(x * 22), .014) - bc for x in np.linspace(-.078, .078, 12)], th, b, n=10, flat=.75, taper=lambda q, sd=sd: .35 + .75 * math.sin(clamp((q if sd > 0 else 1 - q) * .85 + .15) * pi) ** .7)
            s.brow[k] = (b, bc, sd)
        # mouths, projected on the face
        s.mouth = {}; lip = mat("lip%s" % (tone,), tuple(c * k for c, k in zip(tone, (.72, .42, .42))), .4); dark = mat("mouthin", (.05, .008, .008), .5); tooth = mat("tooth", (.82, .78, .68), .25, coat=.4); tong = mat("tongue", (.55, .10, .09), .35)
        MZ = -.168; mc = on_face(0, MZ)
        def shape(name, fn):
            g = anim(empty(H, mc)); fn(g); s.mouth[name] = g
        def arc(w, bend, wav=0, r=.0095): return lambda g: tube(dark if 0 else lip, [on_face(x, MZ + bend * (1 - (x / w) ** 2) + wav * math.sin(x / w * 7), .002) - mc for x in np.linspace(-w, w, 17)], r, g, n=8, taper=lambda q: .5 + .5 * math.sin(q * pi))
        shape("flat", arc(.062, 0)); shape("smile", arc(.095, -.036)); shape("frown", arc(.085, .03)); shape("wavy", arc(.085, 0, .012))
        def openm(w, h, top, teeth=True):
            def f(g):
                out = lambda a, k=1: (w * math.cos(a) * k * (1 if math.sin(a) > 0 else .92), (h * top if math.sin(a) > 0 else h) * math.sin(a) * k)
                A = np.linspace(0, 2 * pi, 37)[:-1]; v = []
                for k in (0.001, .35, .7, 1):
                    for a in A: x, z = out(a, k); v.append(on_face(x, MZ + z, .0035) - mc)
                mesh("mi", v, grid_faces(36, 4), dark, True, g)
                if teeth: mesh("te", *_patch(lambda u, q: on_face((u - .5) * 2 * w * .78, MZ + h * top * lerp(.80, .22, q) * (1 - .35 * (2 * u - 1) ** 2) - .0, .0075) - mc, 14, 5), tooth, True, g)
                mesh("to", *_patch(lambda u, q: on_face((u - .5) * 2 * w * .58, MZ - h * lerp(.86, .40, q) * (1 - .3 * (2 * u - 1) ** 2 * (1 if q > .5 else 1)), .006 + .006 * math.sin(u * pi) * math.sin(q * pi)) - mc, 12, 6), tong, True, g)
                tube(lip, [on_face(*(lambda p: (p[0], MZ + p[1]))(out(a, 1.02)), .003) - mc for a in A], .0095, g, closed=True, n=8)
            return f
        shape("open", openm(.095, .085, .45)); shape("o", openm(.045, .05, 1, False)); shape("grin", openm(.115, .062, .18))
        # hair
        hm = hair_mat(hair); s.hair = hm
        if style: fz.append(s._hair(H, hm, style, strands_n, hat))
        if stache:
            for sd in (-1, 1): s._tuft(H, hm, [(on_face(sd * x, -.118 - x * x * 2.4, .006), Vector((sd * .8, -.35, -.55 + x))) for x in np.random.RandomState(seed).uniform(.004, .10, 260)], .055)
        if beard: s._beard(H, hm, beard)
        fz = [f for f in fz if f and f.type == "MESH"]; j = join(fz)
        if specs:
            for sd in (-1, 1): tube(brass, [(sd * .128 + .098 * math.cos(a), -.385, .05 + .09 * math.sin(a)) for a in np.linspace(0, 2 * pi, 33)[:-1]], .006, H, closed=True, n=6)
            tube(brass, [(-.03, -.387, .06), (0, -.392, .072), (.03, -.387, .06)], .006, H, n=6)
        if hat: s._hat(H, hat, brass, leather, black)
        s.pose()

    def _hand(s, hd, sd, kind):
        s.hands = getattr(s, "hands", {}); g = {}
        for kind in ("open", "grip"):
            L = [ball(s.skin, 1, hd, (0, 0, -.035), None, (.036, .048, .05), n=16)]
            for i in range(4):
                y = -.036 + i * .024; ln = (.062, .072, .068, .052)[i]
                if kind == "open": pts = [(0, y, -.06), (-sd * .004, y * 1.25, -.06 - ln * .6), (-sd * .016, y * 1.4, -.06 - ln)]
                else: pts = [(sd * .008, y, -.062), (-sd * .008, y, -.094), (-sd * .042, y, -.088), (-sd * .048, y, -.056)]
                L.append(tube(s.skin, pts, .0145, hd, n=8)); L.append(ball(s.skin, .0145, hd, pts[-1], n=8))
            pts = [(0, -.035, -.02), (-sd * .012, -.066, -.04), (-sd * .018, -.078, -.072)] if kind == "open" else [(0, -.035, -.02), (-sd * .03, -.058, -.045), (-sd * .052, -.036, -.072)]
            L += [tube(s.skin, pts, .0165, hd, n=8), ball(s.skin, .0165, hd, pts[-1], n=8)]
            g[kind] = anim(join(L))
        s.hands["L" if sd > 0 else "R"] = g

    def _tuft(s, H, hm, roots, ln):
        rs = np.random.RandomState(s.seed + 5); P = np.zeros((len(roots), 5, 3))
        for i, (p, d) in enumerate(roots):
            d = (d.normalized() + Vector(rs.normal(0, .12, 3))).normalized(); l = ln * rs.uniform(.7, 1.15)
            for j in range(5): k = j / 4; P[i, j] = p + d * l * k + Vector((0, -.012 * math.sin(k * pi), -.012 * k * k))
        return strands(P, .0042, hm, H)
    def _beard(s, H, hm, kind):
        rs = np.random.RandomState(s.seed + 9); R = []
        if kind == "chin":
            for _ in range(700):
                a = rs.uniform(-1, 1); z = rs.uniform(-.335, -.25); p = on_face(a * .105, z, .002); R.append((p, Vector((a * .25, -.35, -1))))
            s._tuft(H, hm, R, .13)
        else:  # mutton chops
            for sd in (-1, 1):
                for _ in range(700):
                    z = rs.uniform(-.23, .06); x = sd * rs.uniform(.245 if z < -.1 else .30, .355); p = on_face(x, z, .002)
                    if p.y > .02: continue
                    R.append((p, Vector((sd * .8, -.35, -.55))))
            s._tuft(H, hm, R, .06)
    def _hair(s, H, hm, style, n, hat):
        rs = np.random.RandomState(s.seed)
        def line(p):  # above hairline?
            a = math.atan2(p.x, -p.y)  # 0 = front
            f = abs(a) / pi
            h = lerp(.27 if style in ("quiff", "tousle", "side") else .235, .10, ss(.12, .3, f)) if f < .3 else lerp(.10, -.17, ss(.3, .55, f))
            if style == "bald": h = lerp(.42, .02, ss(.2, .36, f)) if f < .36 else lerp(.02, -.16, ss(.36, .6, f)); return h < p.z < .19 + .05 * f
            return p.z > h
        hv, hf = sph(HR, 64, 40, head_fn)
        cap = mesh("cap", [v * 1.018 for v in hv], [f for f in hf if all(line(hv[i]) for i in f)], hm, True, H)
        roots = []
        while len(roots) < n:
            d = Vector(rs.normal(0, 1, 3)).normalized() * HR; p = head_fn(d)
            if line(p) and not (hat in ("shako", "bicorne", "nightcap") and p.z > (.10 if hat == "nightcap" else .17)): roots.append(p)
        K = 8; P = np.zeros((len(roots), K, 3)); cl = [Vector(rs.normal(0, 1, 3)).normalized() for _ in range(70)]
        part = .09
        for i, p in enumerate(roots):
            nrm = p.normalized(); c = max(cl, key=lambda q: q.dot(nrm)); ci = cl.index(c); r = random.Random(ci * 13 + s.seed)
            sw = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.2, .8)))
            if style == "tousle": d = nrm * .55 + Vector((0, .25, .25)) + sw * .55; ln = .105; g = .5
            elif style == "quiff": d = nrm * .45 + Vector((.35 * (1 if p.x > part else -1) * (p.z > .15), -.35 if p.y < -.1 else .3, .85 if p.y < 0 else 0)) + sw * .25; ln = .17 if p.y < -.05 and p.z > .2 else .085; g = .55
            elif style == "side": d = nrm * .28 + Vector((-.9 if p.x < part else .9, -.1, .12)) + sw * .18; ln = .13; g = .9
            elif style == "back": d = nrm * .3 + Vector((0, 1, .1)) + sw * .15; ln = .12; g = .7
            elif style == "bald": d = nrm * .35 + Vector((0, .35, -.55)) + sw * .22; ln = .07; g = .5
            elif style == "bowl": d = nrm * .35 + Vector((0, 0, -.7)) + sw * .12; ln = .13; g = .9
            else: d = nrm; ln = .05; g = .2
            if style == "curly":
                t1 = nrm.orthogonal().normalized(); t2 = nrm.cross(t1); ph = r.uniform(0, 6.28) + rs.uniform(-.4, .4); q = p.lerp(c * p.length, .45); ln = .10
                for j in range(K): k = j / (K - 1); P[i, j] = p.lerp(q, k) + nrm * k * ln + (t1 * math.cos(ph + k * 9) + t2 * math.sin(ph + k * 9)) * .024 * min(1, k * 3)
                continue
            d.normalize(); ln *= rs.uniform(.75, 1.2) * r.uniform(.8, 1.2); tip = c * HR - p
            for j in range(K):
                k = j / (K - 1); q = p + d * ln * k + nrm * .02 * math.sin(k * pi) + tip * .28 * k * k + Vector((0, 0, -g * ln * k * k * .6))
                L = q.length; m = p.length * 1.012
                if L < m: q = q * (m / L)
                P[i, j] = q
        strands(P, .0052, hm, H)
        return cap
    def _hat(s, H, hat, brass, leather, black):
        if hat == "shako":
            fe = mat("felt", (.012, .012, .015), .8, sheen=.5, bump=(140, .3)); g = [lathe(smoothprof([(.315, .17), (.30, .24), (.285, .36), (.315, .52), (.33, .56), (.31, .575), (.2, .58)], 4), fe, 40, sy=1.04, parent=H),
                lathe([(.318, .175), (.326, .18), (.32, .215), (.31, .22)], leather, 40, sy=1.04, parent=H, cap=False), lathe([(.322, .535), (.337, .54), (.337, .57), (.32, .575)], leather, 40, sy=1.04, parent=H, cap=False)]
            g.append(mesh("vis", *_patch(lambda u, v: Vector(((.31 + .10 * v) * math.sin((u - .5) * 2.0), -(.32 + .13 * v) * math.cos((u - .5) * 2.0), .185 - .055 * v)), 20, 5), leather, True, H))
            g.append(ball(brass, 1, H, (0, -.315, .39), (-.05, 0, 0), (.06, .012, .075), n=16)); g.append(ball(mat("pom", (.75, .72, .66), .9, sheen=.5, bump=(60, 1)), 1, H, (0, -.30, .63), None, (.042, .042, .075), n=16))
            g.append(tube(mat("belt", (.75, .73, .68), .55), [(.33 * math.sin(a), -.345 * math.cos(a), .50 - .07 * math.cos(a) ** 2) for a in np.linspace(-1.45, 1.45, 20)], .010, H, n=8))
            join(g)
        if hat == "bicorne":
            fe = mat("felt", (.012, .012, .015), .8, sheen=.5, bump=(140, .3))
            def bi(u, v):  # crescent: u across, v from brim to crest
                a = lerp(-1, 1, u); return Vector((a * .52, -.03 + (.30 * (1 - a * a) ** .8) * (1 - v) * -1 , .20 + .10 * a * a + (.30 * (1 - a * a * .82)) * v))
            g = [mesh("b1", *_patch(bi, 30, 10), fe, True, H), mesh("b2", *_patch(lambda u, v: Vector((bi(u, v).x, -bi(u, v).y + .0, bi(u, v).z)), 30, 10), fe, True, H)]
            g.append(tube(brass, [bi(u, 1) + Vector((0, 0, .004)) for u in np.linspace(0, 1, 30)], .011, H, n=8))
            g.append(ball(mat("cock", (.02, .02, .022), .5), 1, H, (.13, -.135, .37), (.5, 0, 0), (.06, .015, .06), n=18)); g.append(ball(brass, .02, H, (.13, -.155, .37), n=10))
            join(g)
        if hat == "nightcap":
            a = mat("cap_r", (.45, .03, .03), .9, sheen=.5, bump=(90, .5)); b = mat("cap_w", (.75, .71, .64), .9, sheen=.5, bump=(90, .5)); g = []
            path = [Vector((.0, .03, .17)), Vector((.0, .05, .32)), Vector((.05, .07, .46)), Vector((.17, .06, .55)), Vector((.31, .0, .50)), Vector((.39, -.05, .36))]
            P = [Vector(p) for p in smoothprof([tuple(p) for p in path], 6)]; R = lambda k: .35 * (1 - k) ** .8 + .03
            for i in range(0, len(P) - 1, 2):
                seg = P[i:i + 3]; k0, k1 = i / (len(P) - 1), min(1, (i + 2) / (len(P) - 1)); g.append(tube(a if (i // 2) % 2 else b, seg, 1, H, n=28, taper=lambda q, k0=k0, k1=k1: R(lerp(k0, k1, q))))
            g.append(tube(b, [(.35 * math.cos(q), .365 * math.sin(q) + .02, .185 + .03 * math.sin(q)) for q in np.linspace(0, 2 * pi, 40)[:-1]], .036, H, closed=True, n=12)); g.append(ball(b, .058, H, P[-1], n=18)); join(g)

    # ---- posing ----
    def pose(s, loc=(0, 0, 0), rz=0., lean=(0, 0, 0), hz=0., head=(0, 0, 0), look=(0, 0), lid=0., brow=0., brang=0., mouth="smile", mo=1., L=None, R=None, fL=None, fR=None, hl=(0, 0, 0), hr=(0, 0, 0), gl="open", gr="open", squash=1., pL=None, pR=None, lidl=None, sway=0., brow2=None, twist=0., hy=0.):
        """L/R: hand targets in torso space, fL/fR: feet in root space (x,y,z[,pitch]). lean about hips. hz: hip offset."""
        s.root.location = loc; s.root.rotation_euler = (0, 0, rz)
        s.hips.location = (0, hy, .62 + hz); s.hips.rotation_euler = (lean[0], lean[1], lean[2]); s.tor.scale = (1 / math.sqrt(squash), 1 / math.sqrt(squash), squash); s.tor.rotation_euler = (0, 0, twist)
        s.head.rotation_euler = head
        for k, sd in (("L", 1), ("R", -1)):
            s.eyes[k].rotation_euler = (-look[1], 0, look[0])
            ld = clamp(lid if lidl is None or k == "R" else lidl) ; ld = max(ld, s.lidbase if lid < 1 else 1)
            u, l = s.lid[k]; u.rotation_euler = (math.radians(lerp(-46, 24, ld)) - look[1] * .4 * (1 - ld), sd * (.05 - brang * .38 * (1 - ld)), 0); l.rotation_euler = (math.radians(lerp(52, 30, ld)), 0, 0)
            b, bc, _ = s.brow[k]; bb = brow if brow2 is None or k == "R" else brow2; bb = bb * (.45 if s.lowhat and bb > 0 else 1) - (s.lowhat * .3); b.location = bc + Vector((0, .012 * max(0, bb), bb * (.034 if bb > 0 else .045))); b.rotation_euler = (0, -sd * brang, 0)
            up, fo, hd, S = s.arms[k]; T = L if k == "L" else R
            if T is None: T = (sd * .30, -.05, .02)
            pole = (pL if k == "L" else pR) or (sd * .8, .5, -.5)
            E, H = ik(S, Vector(T), .23, .225, Vector(pole))
            up.location = S; up.rotation_quaternion = aim(E - S, sd); fo.location = E; fo.rotation_quaternion = aim(H - E, sd)
            hd.rotation_euler = hl if k == "L" else hr; g = gl if k == "L" else gr
            for n, o in s.hands[k].items(): o.scale = (1.12,) * 3 if n == g else (0, 0, 0)
            th, sh, ft, Hp = s.legs[k]; F = (fL if k == "L" else fR) or (sd * .12, 0, 0)
            hp = Vector(s.hips.location) + Euler(s.hips.rotation_euler).to_matrix() @ Hp
            A = Vector((F[0], F[1], F[2] + .11)); E, An = ik(hp, A, .25, .25, Vector((sd * .15, -1, 0)))
            th.location = hp; th.rotation_quaternion = aim(E - hp, sd); sh.location = E; sh.rotation_quaternion = aim(An - E, sd)
            ft.location = An - Vector((0, 0, .11)); ft.rotation_euler = (F[3] if len(F) > 3 else 0, 0, sd * .18)
        for n, g in s.mouth.items():
            on = n == mouth; g.scale = ((1, 1, mo) if n in ("open", "o", "grin") else (1, 1, 1)) if on else (0, 0, 0)
        if s.scarf: s.scarf.rotation_euler = (sway - lean[0] * .8, 0, -lean[1])

def ik(S, T, a, b, pole):
    d = T - S; L = d.length; mx = (a + b) * .999
    if L > mx: T = S + d * (mx / L); d = T - S; L = mx
    L = max(L, abs(a - b) + .02); n = d.normalized(); x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0, a * a - x * x))
    p = pole - n * pole.dot(n); p.normalize()
    return S + n * x + p * h, T
def aim(d, sd):
    """Rotation taking -Z to d with a stable twist."""
    z = -d.normalized(); y = Vector((0, 1, 0)); y = y - z * y.dot(z)
    if y.length < .05: y = Vector((0, 0, 1)) - z * z.z
    y.normalize(); x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_quaternion()
def _patch(fn, nu=10, nv=8):
    v = [Vector(fn(i / (nu - 1), j / (nv - 1))) for j in range(nv) for i in range(nu)]
    return v, grid_faces(nu, nv, False)
def patch(m, fn, nu=10, nv=8, parent=None, thick=0, **k):
    o = mesh("patch", *_patch(fn, nu, nv), m, True, parent, **k)
    if thick: o.modifiers.new("s", "SOLIDIFY").thickness = thick
    return o
def ribbon(m, pts, w, th, parent=None):
    """Flat strap following points, width along the in-plane horizontal."""
    P = [Vector(p) for p in pts]; v = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((p.x * .3, -1 if p.y <= 0 else 1, 0)).normalized(); a = t.cross(n).normalized(); n = a.cross(t)
        for q in (a * w - n * th, a * w + n * th, -a * w + n * th, -a * w - n * th): v.append(p + q)
    f = grid_faces(4, len(P)); f += [(3, 2, 1, 0), tuple(range(len(v) - 4, len(v)))]
    o = mesh("rib", v, f, m, False, parent); b = o.modifiers.new("b", "BEVEL"); b.width = th * .7; b.segments = 2
    return o

# ---------- lights, camera, render ----------
def light(kind, loc, energy, col=(1, 1, 1), size=.2, rot=None, target=None, parent=None, spread=None, sizey=None):
    l = bpy.data.lights.new("l", kind); l.energy = energy; l.color = col
    if kind == "AREA":
        l.size = size
        if sizey: l.shape = "RECTANGLE"; l.size_y = sizey
        if spread: l.spread = spread
    elif kind == "SUN": l.angle = size
    else: l.shadow_soft_size = size
    if kind == "SPOT" and spread: l.spot_size = spread; l.spot_blend = .8
    o = link(bpy.data.objects.new("l", l), parent, loc, rot)
    if target is not None: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
def world(col, strength=1.):
    w = bpy.context.scene.world; w.use_nodes = True; b = w.node_tree.nodes.get("Background"); b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = strength; return w
class Cam:
    def __init__(s, lens=40, fstop=2.8):
        c = bpy.data.cameras.new("cam"); c.lens = lens; c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.dof.use_dof = fstop > 0; c.dof.aperture_fstop = fstop or 8; c.clip_end = 400
        s.o = link(bpy.data.objects.new("cam", c)); s.o.rotation_mode = "QUATERNION"; bpy.context.scene.camera = s.o; s.c = c; anim(s.o); s.pq = None
    def at(s, pos, tgt, focus=None, roll=0, shake=0, t=0, lens=None):
        p = Vector(pos) + Vector((nz(t * .5, 1), nz(t * .5, 2), nz(t * .5, 3))) * .012
        if shake: p += Vector((nz(t * 9, 4), nz(t * 9, 5), nz(t * 9, 6))) * shake; roll += nz(t * 8, 7) * shake * .5
        g = Vector(tgt) + Vector((nz(t * .4, 8), nz(t * .4, 9), nz(t * .4, 10))) * .012
        q = (g - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll)
        if s.pq and s.pq.dot(q) < 0: q.negate()
        s.pq = q.copy(); s.o.location = p; s.o.rotation_quaternion = q; f = focus if focus is not None else tgt
        s.c.dof.focus_distance = f if isinstance(f, (int, float)) else (Vector(f) - p).length
        if lens: s.c.lens = lens
