"""Section 2, "The Scene of the Crime": shots 201-207, film time 38.91-73.75. Helpers at the top are also used by sec3."""
from shared import *
# ---------- extra cast ----------
HICKS0 = {**HICKS, **dict(tone=(.72, .45, .32), blush=(.70, .24, .15), drunk=.25, lids=.14, bags=0, stub=.35)}   # Hicks before the poison: same skull, healthy
TAU = dict(tone=(.165, .080, .045), blush=(.22, .08, .05), hair=(.012, .010, .009), eye=(.10, .05, .025), style="crop", coat="run", cols=((.66, .60, .46), (.10, .16, .12)), num="35", seed=41, drunk=.1, tall=1.02,
           face=dict(w=.98, l=.08, jaw=.22, chin=.09, ridge=.08, cheek=.09), nshape="broad", nose=.95, stub=.3, hs=.80, leg=1.34, sh=1.12, es=.80, browt=.95)
GREEK = dict(tone=(.58, .33, .20), hair=(.018, .013, .011), eye=(.12, .07, .03), style="side", stache="handlebar", coat="run", cols=((.10, .20, .42), (.70, .68, .62)), num="13", seed=42, drunk=.2, tall=.95,
             face=dict(w=1.02, l=.06, jaw=.24, chin=.10, ridge=.10, cheek=.03), nshape="hook", nose=1.25, stub=.7, hs=.86, leg=1.12, sh=1.20, es=.80, fat=1.08, browt=1.5)
SLIM = dict(tone=(.76, .50, .38), hair=(.46, .30, .13), eye=(.20, .30, .34), style="short", stache="waxed", coat="run", cols=((.62, .55, .20), (.09, .08, .08)), num="12", seed=43, drunk=.35, tall=1.12, specs=True,
            face=dict(w=.80, l=.26, jaw=.0, chin=.10, ridge=.05, cheek=.12), nshape="long", nose=1.15, stub=.1, hs=.76, leg=1.46, sh=.96, es=.86, browt=.7)
OLD = dict(tone=(.70, .41, .31), hair=(.42, .41, .39), eye=(.16, .22, .26), style="bald", beard="chops", stache="walrus", coat="run", cols=((.16, .30, .22), (.60, .56, .48)), num="40", seed=44, drunk=.6, tall=.97, fat=1.30,
           face=dict(w=1.10, l=.03, jaw=.20, chin=.05, ridge=.08, jowl=.14), nshape="bulb", nose=1.15, stub=.2, hs=.86, leg=1.10, sh=1.18, es=.76, browt=1.5)
SELL = dict(tone=(.68, .37, .26), hair=(.30, .12, .05), eye=(.12, .22, .16), style="short", hat="boater", stache="handlebar", coat="suit", cols=((.62, .56, .44), (.20, .10, .07)), tie=(.40, .05, .04), pat="pin", seed=45, fat=1.22, tall=1.0, drunk=.45,
            face=dict(w=1.08, l=.04, jaw=.24, chin=.06, ridge=.08, jowl=.10), nshape="bulb", nose=1.1, stub=.2, hs=.86, leg=1.16, sh=1.18, es=.80, browt=1.2)
GENT = dict(tone=(.74, .48, .37), hair=(.05, .04, .035), eye=(.10, .09, .07), style="slick", hat="bowler", stache="pencil", beard="goatee", coat="suit", cols=((.06, .09, .16), (.13, .12, .12)), tie=(.45, .32, .08), pat="herring", seed=46, tall=1.08, drunk=.12,
            face=dict(w=.88, l=.18, jaw=.08, chin=.12, ridge=.07, cheek=.08), nshape="straight", nose=1.15, stub=.2, hs=.80, leg=1.34, sh=1.10, es=.80, browt=.9)
OFFI = dict(tone=(.72, .42, .32), hair=(.52, .50, .46), eye=(.14, .20, .26), style="short", hat="boater", stache="walrus", coat="suit", cols=((.10, .11, .13), (.09, .09, .10)), tie=(.05, .08, .25), pat="pin", seed=47, sit=True, fat=1.22, drunk=.5,
            face=dict(w=1.10, l=.04, jaw=.26, chin=.05, ridge=.09, jowl=.15), nshape="bulb", nose=1.15, stub=.1, hs=.86, leg=1.18, sh=1.20, es=.78, browt=1.5)
# ---------- helpers ----------
_sweat = sweat
def drops(): return mat("sweat", (.80, .92, .98), .06, coat=1, spec=1, emit=.10, alpha=.75)
def sweat(ch, pts): drops(); _sweat(ch, pts)          # clear drops; the glassy ones turn into black dots at draft quality
def heading(rz): return Vector((math.sin(rz), -math.cos(rz), 0))
def go(c, t, p0, rz=0., arms=None, **g):
    """Walk or run in a straight line from p0 in the direction the figure faces. Returns pose arguments."""
    k, v = gait(c, t, **g); k.update(loc=tuple(Vector(p0) + heading(rz) * v * t), rz=rz)
    if arms: k.update(arms)
    return k
def mix(a, b, q):
    """Blend two sets of pose arguments (numbers and equal tuples)."""
    r = dict(b)
    for n in a:
        if n in b and not isinstance(a[n], str) and b[n] is not None:
            x, y = a[n], b[n]
            if isinstance(x, (tuple, list, Vector)): x, y = list(x), list(y); m_ = max(len(x), len(y)); x += [0] * (m_ - len(x)); y += [0] * (m_ - len(y)); r[n] = tuple(lerp(i, j, q) for i, j in zip(x, y))
            else: r[n] = lerp(x, y, q)
        elif n not in b: r[n] = a[n]
    return r
def idle(t, ph=0., a=1.):
    """Breathing, weight shift, glances, blinks."""
    return dict(hz=-.022 + .010 * math.sin(2.2 * t + ph) * a, lean=(.02 * math.sin(1.1 * t + ph) * a, .035 * math.sin(.9 * t + ph * 2) * a, .03 * math.sin(.7 * t + ph)), head=(.04 * math.sin(1.3 * t + ph), .04 * math.sin(.8 * t + 2 * ph), .16 * nz(t * .55 + ph, 3) * 2 * a), look=(.25 * nz(t * .9 + ph, 5) * 2, .05), lid=max(.12, blink(t, 2.3 + .2 * (ph % 3), ph)))
def smat(col, a=.5):
    """Dust or steam that fades by object alpha."""
    nm = "smoke%s%s" % (col, a)
    if nm in MATS: return MATS[nm]
    m = mat(nm, col, 1, spec=0); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; K = nt.links.new; t = N("ShaderNodeTexCoord"); l = N("ShaderNodeVectorMath"); l.operation = "LENGTH"; K(t.outputs["Object"], l.inputs[0]); oi = N("ShaderNodeObjectInfo"); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 57.; K(oi.outputs["Random"], mu.inputs[0]); ad = N("ShaderNodeVectorMath"); ad.operation = "ADD"; K(t.outputs["Object"], ad.inputs[0]); K(mu.outputs[0], ad.inputs[1])
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.9; n.inputs["Detail"].default_value = 4; K(ad.outputs[0], n.inputs["Vector"]); g = N("ShaderNodeMapRange"); g.interpolation_type = "SMOOTHSTEP"; g.inputs[1].default_value = 1.; g.inputs[2].default_value = .05; K(l.outputs["Value"], g.inputs[0]); h = N("ShaderNodeMapRange"); h.interpolation_type = "SMOOTHSTEP"; h.inputs[1].default_value = .30; h.inputs[2].default_value = .66; h.inputs[4].default_value = a; K(n.outputs[0], h.inputs[0])
    x = N("ShaderNodeMath"); x.operation = "MULTIPLY"; K(g.outputs[0], x.inputs[0]); K(h.outputs[0], x.inputs[1]); y = N("ShaderNodeMath"); y.operation = "MULTIPLY"; K(x.outputs[0], y.inputs[0]); K(oi.outputs["Alpha"], y.inputs[1]); K(y.outputs[0], b.inputs["Alpha"]); b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = .35
    return m
class Smoke:
    """Stream of puffs. src(te, i) = birth place at time te (or None = nothing born then)."""
    def __init__(s, n, col=(.92, .68, .43), a=.5, life=2.4, seed=1):
        m = smat(col, a); s.r = random.Random(seed); s.life = life; s.n = n; s.o = []; s.j = [(s.r.uniform(-1, 1), s.r.uniform(-1, 1), s.r.uniform(0, 1), s.r.uniform(.75, 1.3)) for _ in range(n)]
        for i in range(n): o = mesh("puff", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m, False); o.visible_shadow = False; o.visible_diffuse = False; s.o.append(anim(o))
    def at(s, t, cam, src, vel=(0, 0, .35), r=(.25, 1.), jit=.2, k=1.):
        c = cam.o.location
        for i, o in enumerate(s.o):
            q = (t / s.life + i / s.n) % 1.; te = t - q * s.life; p = src(te, i); x, y, z, w = s.j[i]
            if p is None or k <= 0: o.scale = (0, 0, 0); continue
            p = Vector(p) + Vector(vel) * q * s.life + Vector((x, y, z * .5)) * jit * (1 + 2.5 * q); e = lerp(r[0], r[1], q ** .6) * w; o.location = p; o.scale = (e * 1.3, e, 1); o.rotation_euler = (c - p).to_track_quat("Z", "Y").to_euler(); o.color = (1, 1, 1, k * ss(0, .12, q) * (1 - ss(.55, 1, q)))
def bake(c):
    """Freeze a posed character into one light mesh (for people far away)."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F, S, MI, M_, k = [], [], [], [], [], 0; todo = [c.root]
    while todo:
        o = todo.pop(); todo += list(o.children)
        if o.type != "MESH" or min(abs(x) for x in o.matrix_world.to_scale()) < 1e-4: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); W = np.array(o.matrix_world); V.append(v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]); ms = [q.material for q in o.material_slots]
        for p in me.polygons:
            F.append([i + k for i in p.vertices]); mm = ms[p.material_index] if ms else None
            if mm not in M_: M_.append(mm)
            MI.append(M_.index(mm))
        k += len(me.vertices); e.to_mesh_clear()
    me = bpy.data.meshes.new("bake"); me.from_pydata(np.vstack(V).tolist(), [], F); [me.materials.append(x) for x in M_]; me.polygons.foreach_set("use_smooth", [True] * len(F)); me.polygons.foreach_set("material_index", MI); me.update(); return me
def drop_char(c):
    L = [c.root]; i = 0
    while i < len(L): L += list(L[i].children); i += 1
    [bpy.data.objects.remove(o) for o in L]; CHARS.remove(c)
def flip(spec, n=8, f=1.5, **g):
    """Run cycle as n frozen meshes. Returns (meshes, f, ground speed)."""
    c = Char(**spec); R = []
    for i in range(n): k, v = gait(c, i / n / f, f=f, **g); c.pose(**k); R.append(bake(c))
    drop_char(c); return R, f, v
class Far:
    """A distant runner made from a flip() cycle."""
    def __init__(s, cyc, ph=0.): s.M, s.f, s.v = cyc; s.o = anim(link(bpy.data.objects.new("far", s.M[0]))); s.ph = ph
    def at(s, t, loc, rz=0., pitch=0.): s.o.data = s.M[int(((s.f * t + s.ph) % 1) * len(s.M)) % len(s.M)]; s.o.location = loc; s.o.rotation_euler = (pitch, 0, rz)
class Motor:
    """The approved touring car with its driver; everything rides on one moving origin."""
    def __init__(s, m, basket=False):
        s.c = car(m); s.e = s.c["root"]; own("car", s.e); s.piv = steer(m, s.e, (-.42, -.50, 1.36), -1.0); box(m["woodx"], 1.5, .52, .03, s.e, (0, -.56, .665)); own("steer", s.piv); s.piv.parent = None; s.dr = Char(**DRIV); own("driver", s.dr.root); s.d0 = None
    def at(s, O, nb=0., dist=0., wheel=True, hands=True, tilt=0., **p):
        O = Vector(O); s.O = O; s.e.location = O; s.e.rotation_euler = (0, tilt, 0); s.piv.location = O + Vector((-.42, -.50, 1.36)); s.piv.rotation_euler = (-1.0, 0, 0)
        for k, w in s.c.items():
            if k != "root": w.rotation_euler = (dist / .515, 0, 0)
        k = dict(lean=(.05, 0, 0), head=(-.02, 0, .06), look=(-.05, 0), lid=.15, brow=-.4, brang=.30, mouth="flat"); k.update(p); s.dr.pose(loc=tuple(O + Vector((-.42, -.02, .30 + nb))), rz=0, fL=(.13, -.48, .39), fR=(-.13, -.48, .39), **k)
        if hands:
            P = wmat(s.piv)
            for sd, q in ((1, -.3), (-1, pi + .3)):
                C = P @ Vector((.19 * math.cos(q), .19 * math.sin(q) * -1, 0)); ax = P.to_3x3() @ Vector((math.sin(q), math.cos(q), 0)); N = P.to_3x3() @ Vector((-math.cos(q), math.sin(q), 0)); grasp(s.dr, "L" if sd > 0 else "R", C, ax, N, .023, pole=(sd * .9, .3, -.7))
def lay(o, x=0., y=0., z=0.): o.rotation_euler = (x, y, z)
def balloons(m, n=9, seed=3):
    """Bunch of balloons; origin is the place where the strings are held."""
    e = anim(empty()); rs = random.Random(seed); C = [(.55, .03, .03), (.75, .45, .06), (.05, .16, .42), (.70, .62, .48), (.10, .30, .16)]; L = [tube(m["cream"], [(0, 0, -.16), (0, 0, .16)], .007, n=6)]
    for i in range(n):
        a = i * 2.4; r = .36 * math.sqrt((i + .4) / n); p = Vector((r * math.cos(a), r * math.sin(a), 1.28 - .9 * r + .10 * rs.random())); b = mat("ball%d" % (i % 5), C[i % 5], .18, coat=1, sss=0); L += [ball(b, 1, None, p, None, (.155, .155, .185), n=22), ball(b, .022, None, p - Vector((0, 0, .195)), n=8), tube(m["cream"], [(0, 0, .15), p * .5 + Vector((0, 0, .05)), p - Vector((0, 0, .2))], .004, n=5)]
    join(L).parent = e; return e
def fairlife():
    """Handles on the moving parts of set_fair: fn(u) turns the wheel, rocks the boats, shifts the standing people."""
    cab = [o for o in bpy.data.objects if "cabin" in MESH and o.data == MESH["cabin"].data and o.parent]; e = cab[0].parent; w = [c for c in e.children if c.type == "EMPTY"][0]; R0 = [(c, Vector(c.location)) for c in cab]; hub = Vector(w.location)
    bo = [(o, Vector(o.location), o.rotation_euler.z) for o in bpy.data.objects if o.type == "EMPTY" and abs(o.location.z + .95) < 1e-3]; P = [(anim(o), o.rotation_euler.z, o.location.z, i * 1.7) for i, (o, z, p) in enumerate(people())]; [anim(o) for o, *_ in R0 + bo]
    def f(u, t):
        a = u * .16; w.rotation_euler = (0, a, 0)
        for c, p in R0: q = p - hub - Vector((0, 0, .1)); c.location = hub + Vector((q.x * math.cos(a) + q.z * math.sin(a), q.y, -q.x * math.sin(a) + q.z * math.cos(a) + .1))
        for i, (o, p, rz) in enumerate(bo): o.location = p + Vector((math.cos(rz) * u * .28, math.sin(rz) * u * .28, .03 * math.sin(1.3 * t + i))); o.rotation_euler = (.02 * math.sin(t + i), .03 * math.sin(1.1 * t + 2 * i), rz)
        for o, rz, z, ph in P: o.rotation_euler = (0, .025 * math.sin(1.6 * t + ph), rz + .18 * math.sin(.8 * t + ph))
    return f
class Stroll:
    """Background people walking along a lane (toy waddle)."""
    def __init__(s, m, y, dr, seeds, x0, gap=1.5, v=.75): s.y, s.dr, s.x0, s.gap, s.v = y, dr, x0, gap, v; s.o = [anim(person(m, k, (0, y, 0), dr * pi / 2)) for k in seeds]
    def at(s, u):
        for i, o in enumerate(s.o): w = 2 * pi * 1.05 * u + i * 2.1; o.location = (s.x0 + s.dr * (s.v * u) + i * s.gap, s.y, .022 * abs(math.sin(w))); o.rotation_euler = (0, 0, s.dr * pi / 2 + .05 * math.sin(w)); o.rotation_euler.x = .035 * math.sin(w)
# ---------- 201: the fair, time runs back ----------
def s201():
    m = M(); set_fair(m); light_warm((0, -.6, 1.2)); cam = Cam(36, 5); life = fairlife(); A = Stroll(m, 1.45, 1, (4, 1, 9, 10, 2, 7, 12), -9.5, 1.55); B = Stroll(m, 2.98, -1, (3, 13, 6, 5, 8, 0, 11), -3.6, 1.7, .62)
    s = Char(**SELL); own("seller", s.root); b = balloons(m); own("balloons", b); g = Char(**GENT); own("gent", g.root)
    light("AREA", (-3.5, -5.5, 3.2), 150, (1, .83, .66), 3, target=(1.0, -1.2, 1.4))
    U = lambda t: kf(t, (0, 0.), (2.0, -6.5)) if t < 2.0 else -6.5 + (t - 2.0) ** 2 / (t - 2.0 + .35)          # three and a half hours run backwards, then time goes on
    def f(t):
        u = U(t); w = u + 6.5; life(u, t); A.at(u); B.at(u)
        k = go(s, w, (3.55, -1.15, 0), -pi / 2 + .28, f=.95, st=.17, lift=.06, run=False, lean=.02); no = ss(4.7, 5.0, t) * (1 - ss(6.2, 6.6, t)) * math.sin((t - 4.7) * 8.5)
        k["R"] = (-.49, k["R"][1], k["R"][2]); s.pose(**{**k, "head": (-.04, .03 * math.sin(3 * t), .42 + .30 * no), "look": (.30, .05), "lid": blink(t), "brow": .5, "mouth": "smile" if t < 4.7 else "flat"})
        C = Vector(k["loc"]) + Matrix.Rotation(k["rz"], 3, "Z") @ Vector((.40, -.28, 1.22 + .012 * math.sin(6 * w))); ax = Vector((.04 * math.sin(1.7 * t) + .05, .02, 1)); b.location = C; b.rotation_mode = "QUATERNION"; b.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(ax.normalized()); grasp(s, "L", C, ax, Matrix.Rotation(k["rz"], 3, "Z") @ Vector((-.9, -.35, 0)), .010, pole=(.9, .3, -.6))
        k = go(g, w, (-4.55, -.60, 0), pi / 2 - .10, f=.95, st=.19, lift=.06, run=False, lean=.02); g.pose(**{**k, "head": (-.10, .02, -.30), "look": (-.35, .25), "lid": blink(t, 2.2, .9), "brow": .7, "mouth": "smile" if t < 3 else "o"})
        x = kf(t, (0, -3.4), (2.0, -2.7), (6.7, 1.0)); cam.at((x, -5.6 + .2 * math.sin(t * .4), 1.55), (x * .72 + .35, .4, 1.95 - .10 * ss(2, 6, t)), t=t)
    return f
# ---------- 202: the sign and the arrow ----------
def s202():
    m = M(); set_fair(m); light_warm((-1.4, .4, 1.8), .8); cam = Cam(45, 4); life = fairlife(); A = Stroll(m, 4.0 - 1.05, 1, (4, 1, 9), -6.5, 1.9); e = OWN["sign"][0]; ar = [c for c in e.children if c.type == "EMPTY"][0]; anim(ar)
    r = Char(**OLD); own("runner40", r.root); sweat(r, [(-.10, .24, .013), (.15, .20, .012)]); bulb = m["bulb"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; piv = Vector((-.29, 0, .03)) * 1.35; light("AREA", (-.2, .6, 1.0), 14, (1, .82, .62), .7, target=(-.8, 2.05, 1.4))
    N0 = Vector(ar.location) + Euler((0, .13, 0)).to_matrix() @ piv
    def f(t):
        life(t, t); A.at(t); bulb.default_value = 7 + 4 * math.sin(t * 9) * (1 if t < 2.2 else .4)
        q = t - 2.95; a = .13 if q < 0 else .13 + 1.16 * (1 - math.exp(-2.4 * q) * math.cos(2 * pi * 1.35 * q)); R = Euler((0, a, 0)).to_matrix(); ar.rotation_euler = (0, a, 0); ar.location = N0 - R @ piv; ar.location.y = N0.y - .012
        k, v = gait(r, t, f=1.5, st=.0, lift=.26, lean=.0); st = ss(3.0, 3.2, t); r.pose(loc=(-.80, 2.05, 0), rz=-.16, **{**k, "hz": k["hz"] + .02}, head=(-.02 + .10 * st, .22 * st, -.06), look=(-.15, -.05 - .15 * st), brow=.3 + .5 * st, lid=blink(t), mouth="o" if t > 3.05 else "open", mo=.5)
        p = kf(t, (0, (-1.95, -3.5, 1.95)), (1.75, (-1.62, -2.30, 2.02)), (2.7, (-1.22, -2.45, 1.08)), (4.1, (-1.16, -2.35, .98))); g = kf(t, (0, (-1.42, .5, 2.02)), (1.75, (-1.42, .5, 2.06)), (2.7, (-1.02, .55, 1.17)), (4.1, (-.98, .55, 1.15))); fo = kf(t, (2.6, 2.95), (3.3, 2.9), (3.9, 3.3))
        cam.at(p, g, None if t < 2.6 else fo, t=t)
    return f
# ---------- 203: the victim ----------
def s203():
    m = M(); set_stadium(m, sign="START"); light_warm((0, 0, 1.4), 1.1); cam = Cam(58, 2.8); P = people(); h = Char(**HICKS0); own("hicks", h.root); l = Char(**LORZ); own("lorz", l.root)
    light("AREA", (-1.6, -2.6, 2.3), 16, (1, .86, .72), 1.0, target=(0, 0, 1.6))
    def f(t):
        cheer(t, P, .07); k, v = gait(h, t, f=1.7, st=.0, lift=.24, lean=.02); s = idle(t, .5, .5); s.update(L=(.34, -.06, .03), R=(-.34, -.06, .03), fL=(.12, -.02, 0), fR=(-.12, .03, 0)); q = ss(1.75, 2.15, t); k = mix(k, s, q)
        gl = ss(2.3, 2.6, t) * (1 - ss(3.05, 3.3, t)); srs = ss(3.1, 3.4, t); k.update(head=(.02 + .05 * srs, .02 * math.sin(t), .10 - .42 * gl), look=(.02 - .35 * gl, .02), lid=max(.18 + .12 * srs, blink(t, 2.9, .3)), brow=-.25 - .45 * srs, brang=.18 + .18 * srs, mouth="flat" if t < 3.2 else "frown"); h.pose(loc=(0, 0, 0), rz=.06, **k)
        j = abs(math.sin(2 * pi * 1.1 * t)); l.pose(loc=(-1.75, 2.35, .20 * j), rz=.15, lean=(0, .10 * math.sin(2 * pi * .55 * t), 0), hz=-.03 - .05 * (1 - j), L=(.44, -.12, .74 + .05 * math.sin(9 * t)), R=(-.44, -.12, .74 - .05 * math.sin(9 * t)), pL=(1, .2, -.2), pR=(-1, .2, -.2), fL=(.13, 0, 0, .4 * j), fR=(-.13, 0, 0, .4 * j), mouth="grin", head=(-.10, .06 * math.sin(5 * t), -.2), lid=.05, brow=.6)
        p = kf(t, (0, (.55, -3.0, 1.40)), (3.9, (.28, -2.20, 1.62)), (4.7, (.16, -1.72, 1.30)), (5.65, (.12, -1.55, 1.27))); g = kf(t, (0, (-.12, 0, 1.36)), (3.9, (-.10, 0, 1.62)), (4.7, (-.02, 0, 1.09)), (5.65, (0, 0, 1.07))); cam.at(p, g, (p[1] ** 2 + .02) ** .5 - .24, t=t)
    return f
# ---------- 204: thirty-two men and a thermometer ----------
def thermometer(m):
    """Big wooden thermometer, 50 to 100 degrees. Returns (empty, set(value 0..1.1))."""
    e = anim(empty()); bd = mat("thboard", (.80, .74, .60), .6, vary=.3, vscale=3, bump=(20, .15)); L = [box(bd, .62, .07, 2.55, loc=(0, 0, 1.62), bev=.03), box(m["red"], .70, .05, 2.63, loc=(0, .018, 1.62), bev=.03), box(m["wood"], .10, .10, 1.2, loc=(-.2, .06, .3)), box(m["wood"], .10, .10, 1.2, loc=(.2, .06, .3)), box(m["wood"], .9, .5, .07, loc=(0, .05, .035)), box(m["dark"], .15, .02, 1.90, loc=(0, -.036, 1.80), bev=.01)]
    for i in range(26): L.append(box(m["ink"], .13 if i % 5 == 0 else .07, .006, .012, loc=(.155 if i % 5 == 0 else .125, -.038, .98 + i * 1.6 / 25), bev=0))
    join(L).parent = e; red = mat("merc", (.70, .012, .012), .12, coat=1, emit=.25)
    for i, n in enumerate(("50", "60", "70", "80", "90", "100")): text(n, m["ink"] if i < 4 else mat("thred", (.55, .02, .02), .7), .115 if i < 4 else .15, e, (-.19, -.038, .98 + i * .32), (pi / 2, 0, 0), "rye.ttf", .001)
    bl = anim(ball(red, .115, e, (0, -.085, .78), n=24)); col = anim(cyl(red, .046, 1., e, (0, -.075, .80), n=16)); dr = [anim(ball(red, .022, e, (0, 0, 0), n=10)) for _ in range(9)]
    def put_(v, t=0): col.scale = (1, 1, .18 + v * 1.6); bl.scale = (1 + .10 * max(0, v - .75) * math.sin(t * 40),) * 3
    return e, put_
def s204():
    m = M(); set_stadium(m, sign="START"); light_warm((1.2, 0, 1.2), 1.15); cam = Cam(44, 5); P = people(); R = [("no12", SLIM), ("felix", FELIX), ("no40", OLD), ("hicks", HICKS0), ("no35", TAU), ("lorz", LORZ), ("no7", RUN5), ("no13", GREEK)]; C = []; light("AREA", (4.5, -5.5, 2.6), 90, (1, .86, .72), 3, target=(2, 0, 1.2))
    for i, (n, s) in enumerate(R):
        c = Char(**s); own(n, c.root); C.append(c)
        if n != "lorz": sweat(c, [(-.13, .22, .014), (.13, .21, .012), (.24, .05, .013)])
    e, th = thermometer(m); e.location = (3.35, -.55, 0); e.rotation_euler = (0, 0, -.16); own("thermometer", e); X = [-4.0, -3.12, -2.22, -1.30, -.40, .52, 1.45, 2.32]
    fc = [dict(mouth="wavy", brow=.6, brang=-.3), dict(mouth="smile", brow=.6), dict(mouth="open", mo=.8, brow=.5, brang=-.35), dict(mouth="flat", brow=-.5, brang=.3), dict(mouth="flat", brow=.2, brang=-.1), dict(mouth="grin", brow=.1, brow2=.8), dict(mouth="open", mo=.6, brow=.6, brang=-.4), dict(mouth="wavy", brow=.4, brang=-.3)]
    def f(t):
        cheer(t, P, .06); hot = ss(2.3, 3.2, t)
        for i, c in enumerate(C):
            s = idle(t, i * 1.9); fk = fc[i]; W = .34 + .42 * max(0, c.fat - 1) + .05 * (c.sh - 1.1); s.update(L=(W, -.08, .02), R=(-W, -.08, .02), fL=(.12, -.10 if i % 2 else .02, 0), fR=(-.12, .06, 0)); g = hot * (1 if R[i][0] not in ("lorz", "hicks") else 0); s["head"] = tuple(a + b for a, b in zip(s["head"], (.06 * g, .10 * g * (-1) ** i, (.40 - .06 * i) * hot))); s["look"] = (s["look"][0] * (1 - hot) + .35 * hot, .10 * hot)
            s["hz"] -= .05 * g; s["lean"] = (s["lean"][0] + .07 * g, s["lean"][1], s["lean"][2]); ex = {}
            if R[i][0] == "felix": ex = dict(R=(-.36, -.16, .66 + .02 * math.sin(3 * t)), pR=(-1, .2, -.3), hr=(0, .35 * math.sin(11 * t), 0))      # waves to the crowd
            if R[i][0] == "lorz": ex = dict(L=(.30, -.10 + .02 * math.sin(2 * t), .03), pL=(1, .5, 0), lean=(-.03, .05 * math.sin(1.4 * t), 0))
            c.pose(loc=(X[i], .18 + .10 * math.sin(i * 2.3), 0), rz=.02 + .05 * math.sin(i), **{**s, **fk, **ex})
        v = kf(t, (0, .30), (1.9, .46), (3.0, .84), (3.45, 1.0)); th(v, t); sh = ss(3.2, 3.5, t); e.rotation_euler = (0, .012 * math.sin(t * 55) * sh, -.16)
        x = kf(t, (0, -3.0), (2.1, .55), (3.95, 1.75)); cam.at((x - .5, -3.55 - .35 * ss(1, 3, t), 1.35), (x + .25 + .30 * ss(1.4, 2.8, t), 0, 1.32 + .12 * ss(1.8, 3, t)), t=t)
    return f
# ---------- 205: twenty-five miles of hills and dust ----------
def s205():
    m = M(); S = Vector((-.75, .75, .62)); sky(S, hor=(.95, .74, .48), mid=(.36, .56, .80), top=(.07, .22, .55), cloud=(1, .93, .82), amt=.9, strength=.85); sun(S, 9.5, (1, .78, .48)); cam = Cam(62, 6); light("AREA", (12, -14, 16), 5200, (1, .84, .68), 12, target=(0, 6, 0))
    px = lambda y: 5.2 * math.sin(y * .075 + .4) * ss(-14, 30, y) + 1.8 * math.sin(y * .16 + 1); pz = lambda y: 2.1 * math.sin(y * .115 - 1.2) + 1.0 * math.sin(y * .05) + .035 * max(0, y)
    def H(x, y): d = abs(x - px(y)); s = ss(2.4, 13, d); return pz(y) - .10 * (d < 2.0) + s * (3.4 * noise.noise(Vector((x * .055, y * .055, 7))) + 1.4 * noise.noise(Vector((x * .13, y * .13, 2))) + .010 * d * d * (1 - ss(40, 70, d))) + .10 * ss(2.0, 2.6, d)
    n = 230; v = [(x, y, H(x, y)) for y in np.linspace(-14, 110, n) for x in np.linspace(-60, 60, n)]; mesh("ground", v, grid_faces(n, n, False), mat("grassf", (.17, .20, .045), .95, vary=.9, vscale=.35, col2=(.42, .33, .10)), True)
    patch(m["dirt"], lambda a, b: Vector((px(lerp(-14, 104, b)) + (a - .5) * 4.0, lerp(-14, 104, b), pz(lerp(-14, 104, b)) + .02 * math.sin(a * 9))), 9, 420).name = "groundroad"
    rs = random.Random(6); ts = [tree(m, (0, 900, 0), 5.5 + i, i, n=900) for i in range(3)]
    for i in range(64):
        y = rs.uniform(-6, 95); x = px(y) + rs.choice((-1, 1)) * rs.uniform(4.6, 30)
        if y < 16 and -7 < x - px(y) < 0: continue
        inst(ts[i % 3].children[0], None, (x, y, H(x, y) - .1), (0, 0, i), rs.uniform(.6, 1.15))
    for sd in (-1, 1):
        for i in range(52): y = -10 + i * 1.9; p, q = [Vector((px(b) + sd * 2.9, b, H(px(b) + sd * 2.9, b))) for b in (y, y + 1.9)]; box(m["wood"], .11, .11, 1.0, loc=p + Vector((0, 0, .45))); [rod(m["wood"], p + Vector((0, 0, z)), q + Vector((0, 0, z)), .035, 5) for z in (.45, .8)]
    cy = [flip(s, 8, 1.6, st=.27) for s in (HICKS0, LORZ, TAU, GREEK, SLIM, FELIX)]; F = []
    for i in range(24): q = i // 3; F.append((Far(cy[(i * 5 + q) % 6], rs.random()), q * 1.55 + rs.uniform(-.15, .15), (i % 3 - 1) * 1.22 + rs.uniform(-.06, .06))); own("r%d" % i, F[-1][0].o)
    D = Smoke(46, (.93, .72, .47), .55, 3.4, 4); Y0 = 27.; V = 1.95
    def f(t):
        for r, dy, dx in F: y = Y0 + dy - V * t; s = (px(y + .1) - px(y - .1)) / .2; a = math.atan2(-s, 1); c = math.cos(a); z = (pz(y + .1) - pz(y - .1)) / .2; r.at(t, (px(y) + dx, y, pz(y) + .02), a, math.atan(z * c) * 1.)
        y = Y0 + 6; cam.at((kf(t, (0, 7.5), (3.5, 4.2)), kf(t, (0, -7), (3.5, -3.5)), kf(t, (0, 13.5), (3.5, 10.5))), (px(26) * .6, kf(t, (0, 31), (3.5, 24)), pz(kf(t, (0, 31), (3.5, 24))) + .2), 32, t=t, lens=kf(t, (0, 62), (3.5, 84)))
        D.at(t, cam, lambda te, i: (px(Y0 + (i % 9) * 1.6 - V * te) + math.sin(i * 3.3) * 1.6, Y0 + 1.2 + (i % 9) * 1.6 - V * te, pz(Y0 + (i % 9) * 1.6 - V * te) + .25), (.55, .5, .55), (.5, 2.1), .5)
    return f
# ---------- 206: officials share the road ----------
def cough(t, f=1.25, ph=0.): q = (t * f + ph) % 1; return math.exp(-((q - .25) / .10) ** 2) + .7 * math.exp(-((q - .5) / .09) ** 2)
def s206():
    m = M(); set_road(m); cam = Cam(42, 3.6); mo = Motor(m); o = Char(**OFFI); own("official", o.root); R = [("no7", RUN5, .92, -.55, 0.), ("no12", SLIM, 1.95, .75, .35), ("no13", GREEK, .95, 2.1, .6), ("no35", TAU, 2.05, 3.2, .15)]; C = []
    for n, s, x, y, ph in R: c = Char(**s); own(n, c.root); C.append(c); sweat(c, [(-.13, .22, .014), (.14, .20, .013)])
    key = [light("AREA", (2.6, -6.5, 3.2), 260, (1, .84, .68), 3), light("AREA", (-3.4, -5, 2.2), 70, (.66, .78, 1), 2.6)]; Y0 = 13.; D = Smoke(34, (.93, .70, .44), .62, 2.6, 5); D2 = Smoke(12, (.93, .72, .47), .42, 2.2, 8)
    def f(t):
        _, V = gait(C[0], 0, f=1.6, st=.27); V = 1.75; y = Y0 - V * t; nb = .005 * nz(t * 6, 2) + .002 * math.sin(t * 40); O = Vector((-1.22, y, .012 * nz(t * 5, 4) + .012)); mo.at(O, nb, V * t, head=(-.02, 0, .10 + .25 * ss(2.4, 2.8, t) * (1 - ss(3.8, 4.1, t))), look=(.05, 0), lid=max(.15, blink(t)))
        pu = .5 + .5 * math.sin(2 * pi * 1.3 * t); o.pose(loc=tuple(O + Vector((.12, 1.12, .695 + nb))), rz=.06, lean=(-.06 + .05 * pu, .04 * math.sin(2 * t), 0), head=(.05, .05 * math.sin(3 * t), .55 - .25 * ss(3.4, 3.9, t)), look=(.30, -.10), lid=max(.05, blink(t, 2.4, 1.2)), brow=.8, mouth="open", mo=.5 + .5 * pu, fL=(.13, -.46, .36), fR=(-.13, -.46, .36), R=(-.40, -.02, .10), pR=(-1, .3, .2))
        w = wmat(o.tor) @ Vector((.52, -.16, .66 + .06 * pu)); palm(o, "L", w, (.35, -.25, 1), (.2, -1, .1), pole=(1, .2, -.5))
        for (n, s, x, dy, ph), c in zip(R, C):
            q = cough(t, 1.15, ph) * ss(.5, 1.4, t); f_ = V / (4 * .25 * c.root.scale.x); k = go(c, t, (x, Y0 + dy, .028), 0, f=f_, st=.25, ph=ph, lean=.14 + .20 * q); hd = .05 + .30 * q; X = k["loc"][0]
            c.pose(**{**k, "head": (hd, .05 * math.sin(4 * t + ph), -.16 + .10 * math.sin(t + 5 * ph)), "look": (-.30, .10), "lid": max(.25 + .7 * min(1, q), blink(t)), "brow": .7, "brang": -.45, "mouth": "o" if q > .35 else ("open" if s is not SLIM else "wavy"), "mo": 1.2 if q > .35 else .8})
        cam.at((1.55 - .25 * t / 5, y - 4.7 + .35 * t / 5, 1.55), (-.02, y + .3, 1.38), 4.9, t=t); [setattr(l, "location", Vector((a, y + b, c_))) for l, (a, b, c_) in zip(key, ((2.6, -6.5, 3.2), (-3.4, -5, 2.2)))]
        for l in key: l.rotation_euler = (Vector((0, y, 1.3)) - l.location).to_track_quat("-Z", "Y").to_euler()
        k = ss(.6, 2.6, t); D.at(t, cam, lambda te, i: ((-.2, -2.2)[i % 2], Y0 - V * te + (1.4, -1.4)[i % 4 // 2], .15), (.55, 1.0, .28), (.3, 1.25), .22); D2.at(t, cam, lambda te, i: (-.1, Y0 - V * te - 1.7 - .8 * (i % 3), .25) if te > 1.7 else None, (.95, -.9, .42), (.35, 1.15 + .35 * k), .35)
    return f
# ---------- 207: thirty-two becomes fourteen ----------
def scoreboard(m):
    e = anim(empty()); L = [box(m["white"], .14, .14, 3.0, loc=(x, .08, 1.5)) for x in (-.86, .86)] + [box(mat("sbd", (.055, .10, .075), .7, vary=.3, vscale=3), 1.95, .08, 1.45, loc=(0, 0, 2.15), bev=.02)] + [box(m["wood"], 2.1, .12, .10, loc=(0, -.01, z)) for z in (1.43, 2.88)] + [box(m["wood"], .10, .12, 1.55, loc=(x, -.01, 2.15)) for x in (-1.0, 1.0)] + [box(m["dark"], .72, .03, .92, loc=(x, -.05, 2.02), bev=.01) for x in (-.40, .40)]; join(L).parent = e; text("RUNNERS", mat("chalkt", (.82, .79, .70), .9), .21, e, (0, -.045, 2.655), (pi / 2, 0, 0), "rye.ttf", .002); D = []
    for x in (-.40, .40):
        G = {}
        for n in "0123456789": h = anim(empty(e, (x, -.075, 2.46))); box(mat("flap", (.78, .74, .62), .8, vary=.2, vscale=4), .64, .018, .84, h, (0, 0, -.44), bev=.01); text(n, m["ink"], .74, h, (0, -.0115, -.44), (pi / 2, 0, 0), "rye.ttf", .001); G[n] = h
        D.append(G)
    def put_(seq, t):
        """seq = [(time, 'NN'), ...]; every change is a flap swinging up and out of the way."""
        i = max([j for j, (a, _) in enumerate(seq) if t >= a] or [0]); cur = seq[i][1]; q = clamp((t - seq[i][0]) / .16); old = seq[i - 1][1] if i else cur
        for j, G in enumerate(D):
            for n, h in G.items():
                on = n == cur[j]; o_ = n == old[j] and not on and q < 1; h.scale = (1, 1, 1) if on or o_ else (0, 0, 0); h.rotation_euler = (-1.9 * q if o_ else 0, 0, 0); h.location.y = -.075 - (.022 if o_ else 0)
    return e, put_
def sitdown(c, t, q, p, rz, look=0., ph=0.):
    """Pose arguments: from standing (q=0) to sitting on the ground with legs out (q=1)."""
    z = c.hipz - .185; W = .40 + .45 * max(0, c.fat - 1.05); return dict(loc=p, rz=rz, hz=-z * q - .03, hy=.05 * q, lean=(-.22 * q + .35 * math.sin(pi * q) + .02 * math.sin(3 * t + ph), .03 * math.sin(1.5 * t), 0), fL=(.17, -(.62 * c.leg / 1.2) * q - .05, .0, -.35 * q), fR=(-.17, -(.60 * c.leg / 1.2) * q + .05, .0, -.35 * q), head=(-.25 * q + .10 * math.sin(2.6 * t + ph), .12 * math.sin(1.2 * t), look), L=(W, .16 * q - .05, .02 - .10 * q), R=(-W, .16 * q - .05, .02 - .10 * q), pL=(.8, .6, .2), pR=(-.8, .6, .2))
def s207():
    m = M(); set_road(m); cam = Cam(40, 5); V = 1.7; Y0 = 12.; h = Char(**HICKS0); own("hicks", h.root); a = Char(**OLD); own("no40", a.root); b = Char(**RUN5); own("no7", b.root); g = Char(**SLIM); own("no12", g.root); d = Char(**GREEK); own("no13", d.root)
    for c in (h, a, b, g, d): sweat(c, [(-.13, .22, .014), (.14, .20, .013), (.02, .25, .012)])
    e, sb = scoreboard(m); own("board", e); e.location = (3.35, 12.3, .10); e.rotation_euler = (0, 0, -.22); D = Smoke(26, (.93, .70, .44), .5, 2.4, 5); K = [light("AREA", (0, 0, 3), 260, (1, .84, .68), 3), light("AREA", (0, 0, 2.2), 60, (.66, .78, 1), 2.6)]
    light("AREA", (1.6, 6.5, 3.6), 120, (1, .84, .68), 2, target=(3.35, 12.3, 2.0))
    def run(c, t, x, dy, ph, t1):  # runs until t1, then keeps the place
        f_ = V / (4 * .25 * c.root.scale.x); return go(c, min(t, t1), (x, Y0 + dy, .028), 0, f=f_, st=.25, ph=ph, lean=.16)
    def f(t):
        sb([(0, "32"), (.25, "29"), (.5, "25"), (.75, "21"), (1.0, "18"), (1.25, "15"), (1.5, "14")], t); tired = dict(brow=.7, brang=-.45, mouth="open")
        k = run(h, t, -.10, 0, 0, 99); h.pose(**{**k, "head": (.02, .04 * math.sin(4 * t), .04 - .30 * ss(1.2, 1.6, t) * (1 - ss(2.4, 2.8, t)) + .35 * ss(3.0, 3.3, t) * (1 - ss(4.2, 4.6, t))), "look": (-.3 * ss(1.2, 1.5, t) * (1 - ss(2.4, 2.7, t)) + .3 * ss(3.0, 3.2, t) * (1 - ss(4.2, 4.5, t)), 0), "lid": max(.22, blink(t)), "brow": -.3, "brang": .2, "mouth": "flat"})
        for c, x, dy, ph, t1, rz, lk in ((a, -2.25, .6, .3, .55, .30, .3), (d, 1.75, -1.4, .7, 1.75, -.25, -.2)):
            k = run(c, t, x, dy, ph, t1); q = ss(t1 + .05, t1 + .75, t); u = ss(t1, t1 + .15, t); s = sitdown(c, t, q, k["loc"], rz * q, lk * q, ph); c.pose(**{**mix(k, s, u), **tired, "mo": .5 + .4 * abs(math.sin(5 * t)), "lid": max(.35, blink(t, 2, ph))})
        for c, x, dy, ph, t1, sd in ((b, 1.05, .5, .5, 1.15, -1), (g, -1.25, 1.35, .15, 2.45, 1)):   # these two lie down
            k = run(c, t, x, dy, ph, t1); q = ss(t1 + .05, t1 + .80, t); u = ss(t1, t1 + .15, t); B = .03 * math.sin(4 * t + ph) * q; s = dict(loc=k["loc"], hz=-.03, lean=(0, 0, 0), fL=(.16, .0, 0), fR=(-.16, .0, 0), L=(.44, .02, .26 + .3 * q), R=(-.44, .02, .22 + .2 * q), pL=(.6, .5, -.4), pR=(-.6, .5, -.4), head=(-.05 + B, 0, .35 * sd * q))
            c.pose(**{**mix(k, s, u), **tired, "mo": .7 + .3 * math.sin(5 * t), "lid": max(.3 + .55 * ss(t1 + .8, t1 + 1.2, t), blink(t))}); an = -(pi / 2) * q * q; c.root.rotation_euler = (an, 0, sd * 1.15 * ss(t1, t1 + .55, t)); c.root.location.z += .235 * c.root.scale.x * math.sin(-an); c.root.location.y += 0
        y = Y0 - V * t; cam.at((kf(t, (0, .75), (5.65, .35)), y - 5.0 + .9 * t / 5.65, 1.55 + .25 * ss(1, 5, t)), (kf(t, (0, 1.05), (2.0, .75), (5.65, .25)), y + 1, kf(t, (0, 1.55), (5.65, 1.22))), 5.2, t=t)
        for l, p in zip(K, ((-2.8, -5.5, 3.3), (3.4, -4.5, 2.2))): l.location = Vector((p[0], y + p[1], p[2])); l.rotation_euler = (Vector((0, y + .6, 1.1)) - l.location).to_track_quat("-Z", "Y").to_euler()
        D.at(t, cam, lambda te, i: ((-1.4, -.1, 1.3, .5)[i % 4], Y0 - V * te + .6 + (i % 3) * 1.0, .1), (.25, .5, .25), (.25, .95), .25)
    return f
RD = dict(expo=.25, haze=HAZE["car"]); FA = dict(expo=.10, haze=HAZE["fair"]); ST = dict(expo=.30, haze=HAZE["finish"])
SHOTS = {201: (38.91, 45.6, s201, FA), 202: (45.6, 49.7, s202, FA), 203: (49.7, 55.35, s203, ST), 204: (55.35, 59.3, s204, ST), 205: (59.3, 62.8, s205, dict(expo=.25, haze=((.98, .78, .55), 22, 120, .60))), 206: (62.8, 68.1, s206, RD), 207: (68.1, 73.75, s207, RD)}
