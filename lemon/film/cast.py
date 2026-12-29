"""Characters: every person has their own head shape, body profile, limbs, hair, clothes.  Clothes are built on the body surface."""
from kit import *
from scipy.interpolate import PchipInterpolator

# ---------------------------------------------------------------- fabrics
def cloth(name, col, kind="wool", col2=None, stripes=None, check=None):
    """kind: wool | cotton | leather | denim | knit | satin.  stripes=(col, period, duty) along local Z.  check=(col, period)."""
    if name in MATS: return MATS[name]
    P = dict(wool=(.88, .45, 0), cotton=(.80, .25, 0), leather=(.42, .0, .25), denim=(.85, .25, 0), knit=(.9, .5, 0), satin=(.36, .5, .1))[kind]
    m = mat(name, col, P[0], sheen=P[1], coat=P[2]); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; K = nt.links.new
    def nd(t, **k):
        n = N(t)
        for a, v in k.items():
            if a.startswith("_"): setattr(n, a[1:], v)
            else: n.inputs[a.replace("__", " ")].default_value = v
        return n
    co = N("ShaderNodeTexCoord").outputs["Object"]; sx = N("ShaderNodeSeparateXYZ"); K(co, sx.inputs[0])
    def math2(op, a, c=None, d=None):
        n = N("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, c, d)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: K(v, n.inputs[i])
        return n.outputs[0]
    def mix(f, a, c):
        n = N("ShaderNodeMix"); n.data_type = "RGBA"
        for i, v in ((0, f), (6, a), (7, c)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            elif isinstance(v, tuple): n.inputs[i].default_value = (*v, 1)
            else: K(v, n.inputs[i])
        return n.outputs[2]
    def noise_(sc, det=3, st=None):
        n = nd("ShaderNodeTexNoise", Scale=sc, Detail=det)
        if st: mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = st; K(co, mp.inputs[0]); K(mp.outputs[0], n.inputs["Vector"])
        else: K(co, n.inputs["Vector"])
        return n.outputs[0]
    def rng(v, a, c, lo=0., hi=1.): n = nd("ShaderNodeMapRange"); K(v, n.inputs[0]); n.inputs[1].default_value = a; n.inputs[2].default_value = c; n.inputs[3].default_value = lo; n.inputs[4].default_value = hi; return n.outputs[0]
    base = tuple(col); big = noise_(5, 4); mid = noise_(38, 3)
    c = mix(rng(big, .32, .68), base, col2 or tuple(x * .62 for x in col))
    if stripes:
        sc, per, duty = stripes; q = math2("FRACT", math2("ADD", math2("DIVIDE", sx.outputs[2], per), 50.13)); c = mix(math2("LESS_THAN", q, duty), c, mix(rng(big, .3, .7), sc, tuple(x * .7 for x in sc)))
    if check:
        sc, per = check; f1 = math2("LESS_THAN", math2("FRACT", math2("ADD", math2("DIVIDE", sx.outputs[2], per), 50.2)), .22); f2 = math2("LESS_THAN", math2("FRACT", math2("ADD", math2("DIVIDE", sx.outputs[0], per), 50.4)), .22)
        c = mix(math2("MULTIPLY", math2("ADD", f1, f2), .42), c, sc)
    if kind == "leather":
        v = nd("ShaderNodeTexVoronoi", Scale=120); K(co, v.inputs["Vector"]); cr = noise_(16, 5, (1, 1, 2.2)); scuff = rng(noise_(9, 6), .56, .70)
        c = mix(math2("MULTIPLY", scuff, .62), c, tuple(min(1, x * 2.3 + .02) for x in col)); h = math2("ADD", math2("MULTIPLY", v.outputs["Distance"], .35), math2("MULTIPLY", cr, 1.6)); st, ds = .55, .012
        K(rng(cr, .35, .65, .30, .58), b.inputs["Roughness"])
    else:
        # threads: noise stretched along and across, so no rings appear on round bodies
        fuzz = noise_(210 if kind == "wool" else 120, 3); w1, w2 = noise_(1, 1, (520, 520, 45)), noise_(1, 1, (60, 60, 560))
        def mul(f, c, k):
            n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = "MULTIPLY"; K(f, n.inputs[0]); K(c, n.inputs[6]); n.inputs[7].default_value = (k, k, k, 1); return n.outputs[2]
        w = math2("ADD", w1, w2)
        if kind == "knit": an = math2("ARCTAN2", sx.outputs[0], sx.outputs[1]); w = math2("ABSOLUTE", math2("SINE", math2("MULTIPLY", an, 26)))
        c = mul(rng(mid, .35, .7, 0, .8), c, .74); c = mul(rng(w, .8, 1.15, .75, 0) if kind != "knit" else rng(w, 0, .5, .8, 0), c, .55)
        h = math2("ADD", math2("MULTIPLY", w, .8 if kind != "knit" else 1.6), math2("ADD", math2("MULTIPLY", fuzz, .9 if kind == "wool" else .35), math2("MULTIPLY", noise_(11, 3), 1.6))); st, ds = .5 if kind != "satin" else .15, .008
    k = nd("ShaderNodeBump", Strength=st, Distance=ds); K(h, k.inputs["Height"]); K(k.outputs[0], b.inputs["Normal"]); K(c, b.inputs["Base Color"])
    return m

def skin2(tone, W, D, H, blush=.45, stubble=None, freckles=False):
    key = f"sk{tone}{W}{D}{blush}{stubble}{freckles}"
    if key in MATS: return MATS[key]
    m = mat(key, tone, .50, coat=.04, sheen=.12); m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = .028; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; K = nt.links.new; co = N("ShaderNodeTexCoord").outputs["Object"]; cur = None
    def mixc(f, c1, c2):
        x = N("ShaderNodeMix"); x.data_type = "RGBA"; K(f, x.inputs[0])
        if isinstance(c1, tuple): x.inputs[6].default_value = (*c1, 1)
        else: K(c1, x.inputs[6])
        x.inputs[7].default_value = (*c2, 1); return x.outputs[2]
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 7; n.inputs["Detail"].default_value = 4; K(co, n.inputs["Vector"]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .35; r.inputs[2].default_value = .7; r.inputs[4].default_value = .35; K(n.outputs[0], r.inputs[0]); c = mixc(r.outputs[0], tone, (tone[0] * .92, tone[1] * .74, tone[2] * .70))
    def spot(p, rad, amt, col, c):
        d = N("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = p; K(co, d.inputs[0]); g = N("ShaderNodeMapRange"); g.interpolation_type = "SMOOTHSTEP"; g.inputs[1].default_value = rad; g.inputs[2].default_value = rad * .1; g.inputs[4].default_value = amt; K(d.outputs["Value"], g.inputs[0]); return mixc(g.outputs[0], c, col)
    red = (min(1, tone[0] * 1.02), tone[1] * .36, tone[2] * .34)
    for sd in (-1, 1): c = spot((sd * W * .56, -D * .74, -H * .24), W * .40, blush, red, c); c = spot((sd * W * 1.02, .02, 0), .09, blush * .7, red, c)
    c = spot((0, -D * 1.12, -H * .13), .10, blush * .9, red, c)
    if stubble:
        t = N("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 170; K(co, t.inputs["Vector"]); s = N("ShaderNodeSeparateXYZ"); K(co, s.inputs[0]); z = N("ShaderNodeMapRange"); z.interpolation_type = "SMOOTHSTEP"; z.inputs[1].default_value = -H * .22; z.inputs[2].default_value = -H * .55; K(s.outputs[2], z.inputs[0]); u = N("ShaderNodeMath"); u.operation = "MULTIPLY"; K(z.outputs[0], u.inputs[0]); K(t.outputs[0], u.inputs[1]); c = mixc(u.outputs[0], c, stubble)
    if freckles:
        v = N("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 46; K(co, v.inputs["Vector"]); q = N("ShaderNodeMapRange"); q.inputs[1].default_value = .26; q.inputs[2].default_value = .16; K(v.outputs["Distance"], q.inputs[0]); s = N("ShaderNodeSeparateXYZ"); K(co, s.inputs[0]); z = N("ShaderNodeMapRange"); z.inputs[1].default_value = H * .02; z.inputs[2].default_value = -H * .12; K(s.outputs[2], z.inputs[0]); u = N("ShaderNodeMath"); u.operation = "MULTIPLY"; K(q.outputs[0], u.inputs[0]); K(z.outputs[0], u.inputs[1]); c = mixc(u.outputs[0], c, (tone[0] * .55, tone[1] * .35, tone[2] * .25))
    fr = N("ShaderNodeTexNoise"); fr.inputs["Scale"].default_value = 34; fr.inputs["Detail"].default_value = 4; K(co, fr.inputs["Vector"]); fm = N("ShaderNodeMapRange"); fm.inputs[1].default_value = .42; fm.inputs[2].default_value = .72; fm.inputs[4].default_value = .34; K(fr.outputs[0], fm.inputs[0]); c = mixc(fm.outputs[0], c, (tone[0] * .90, tone[1] * .66, tone[2] * .60))
    for q in (-1, 1): c = spot((q * W * .42, -D * .80, H * .02), W * .34, .22, (tone[0] * .74, tone[1] * .56, tone[2] * .60), c)
    p = N("ShaderNodeTexVoronoi"); p.inputs["Scale"].default_value = 125; K(co, p.inputs["Vector"]); p2 = N("ShaderNodeTexNoise"); p2.inputs["Scale"].default_value = 24; p2.inputs["Detail"].default_value = 4; K(co, p2.inputs["Vector"]); ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .7; K(p2.outputs[0], ad.inputs[0]); K(p.outputs["Distance"], ad.inputs[2]); k = N("ShaderNodeBump"); k.inputs["Strength"].default_value = .085; k.inputs["Distance"].default_value = .005; K(ad.outputs[0], k.inputs["Height"]); K(k.outputs[0], b.inputs["Normal"]); K(c, b.inputs["Base Color"]); return m

_TG = {}
def tight(rb, rf=.0140):
    """Finger bends that close exactly around a bar of radius rb (hand units) lying against the palm; returns bends and the bar's height."""
    k = round(rb, 5)
    if k not in _TG:
        from scipy.optimize import minimize
        cx = .027 + rb; R = rb + rf
        def cost(v):
            p = np.array([0., -.070]); q = 0; e = 0
            for aa, ln in zip(v[:3], (.029, .027, .025)):
                q += aa; d = np.array([math.sin(q), -math.cos(q)])
                for t in (.33, .66, 1.): r = np.hypot(*(p + d * ln * t - (cx, v[3]))); e += (r - R) ** 2 * (4 if r < R else 1)
                p = p + d * ln
            return e * 1e4 + .002 * sum((x - 1.) ** 2 for x in v[:3])
        r = minimize(cost, (.5, 1.1, 1.0, -.075), method="Nelder-Mead", options=dict(maxiter=900)); _TG[k] = (tuple(float(x) for x in r.x[:3]), float(r.x[3]))
    return _TG[k]
def wrinkle(p, amp, sc=1.):  # folds pressed into the cloth itself
    return amp * (noise.noise(Vector((p.x * 7, p.y * 7, p.z * 15)) * sc) + .5 * noise.noise(Vector((p.x * 15 + 9, p.y * 15, p.z * 30)) * sc))
def limb(m, r1, r2, L, cuff=None, amp=.0, seed=0, flare=1., nu=28):
    """Sleeve / trouser segment along -Z; elbow end rounded, folds bunch near both ends."""
    zs = np.linspace(0, 1, 16); pr = [(r2 * math.sin(a), -L - r2 * math.cos(a)) for a in np.linspace(.02, pi / 2, 7)][:-1] if not cuff else [(r2 * .62, -L + .02), (r2 * flare * .96, -L), (r2 * flare * 1.10, -L + .004), (r2 * flare * 1.12, -L + .014)]
    pr += [(lerp(r2 * (flare if cuff else 1), r1, 1 - k if False else (1 - k)) if False else lerp(r1, r2 * (flare if cuff else 1), k), -L * k) for k in zs[::-1] if not (cuff and k > .93)]
    pr += [(r1 * math.cos(a), r1 * math.sin(a)) for a in np.linspace(0, pi / 2 - .02, 7)[1:]]
    def fn(p, a):
        k = clamp(-p.z / L); e = max(math.exp(-(k / .3) ** 2), math.exp(-((1 - k) / .3) ** 2)); w = amp * e * (math.sin(p.z * 95 + 1.4 * math.sin(a + seed) + seed) * .6 + 1.2 * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4 + seed, p.z * 22)))); r = math.hypot(p.x, p.y); f = 1 + w / max(r, .02); return Vector((p.x * f, p.y * f, p.z))
    return lathe(pr, m, nu, fn=fn if amp else None)

# ---------------------------------------------------------------- the person
class Toon:
    def __init__(s, name, head=(.32, .32, .36), jaw=.25, crown=.05, cheek=.06, chin=0., box_=1., eyes=(.115, .05, .090), eye=(.10, .28, .42), lids=.12, nose=("ball", 1.), mouth=(-.45, 1.), tone=(.74, .46, .33), blush=.45, stubble=None, freckles=False, ears=1.,
                 hair=(.12, .055, .025), style="messy", hairn=4200, brow=(1., None), body=((-.10, .20, .17), (.10, .19, .16), (.34, .22, .17), (.47, .17, .13), (.55, .09, .085)), belly=0., leg=.62, hip=(.10, .17), th=(.10, .075), foot=1., sh=(.20, .43), arm=(.24, .23), ar=(.075, .055), hand=1.,
                 neck=.075, hc=None, top=None, sleeve=None, trous=None, shoe=(.05, .025, .014), fore=None, extra=(), seed=1, hatz=9, lash=False, skirt=None, lipc=None, shorts=False, sock=None):
        s.combed = name == "lead"; s.name, s.seed, s.hatz = name, seed, hatz; s.W, s.D, s.H = head; s.par = (jaw, crown, cheek, chin, box_); W, D, H = head; s.lidbase = lids; rs = np.random.RandomState(seed)
        s.root = anim(empty()); s.root["who"] = name; s.hipz = leg; s.hips = anim(empty(s.root, (0, 0, leg))); s.tor = T = anim(empty(s.hips)); zt = body[-1][0]; s.hc = hc if hc is not None else zt + H * .86; s.head = G = anim(empty(T, (0, -.01, s.hc)))
        s.bone = getattr(s, 'bone_', .55) if type(s) is Toon else 0.; s.ep = (math.asin(clamp(eyes[0] / W, 0, .9)), math.asin(clamp(eyes[1] / H, -.9, .9)))
        s.skin = skin2(tone, W, D, H, blush, stubble, freckles); s.tone = tone; s.brass = mat("brassb", (.78, .50, .17), .3, 1, bump=(60, .08)); s.hairc = hair
        # ---- torso surface
        z = [b[0] for b in body]; fx, fy = PchipInterpolator(z, [b[1] for b in body]), PchipInterpolator(z, [b[2] for b in body]); s.z0, s.z1 = z[0], z[-1]; s.fx, s.fy = fx, fy; ztop = z[-1]
        def surf(a, zz, off=0.):
            zz = clamp(zz, z[0], z[-1]); q = belly * math.exp(-((zz - .10) / .16) ** 2) * max(0, -math.sin(a)); return Vector(((float(fx(zz)) + off) * math.cos(a), (float(fy(zz)) + off + q) * math.sin(a), zz))
        s.surf = surf; s.topm = top; s.belly = belly; NU, NZ = 72, 56; v = []
        for zz in np.linspace(z[0], z[-1], NZ):
            for i in range(NU):
                a = 2 * pi * i / NU; p = surf(a, zz); k = clamp((zz - z[0]) / .05) * clamp((z[-1] - zz) / .12); w = wrinkle(p + Vector((seed, 0, 0)), .006) * k; v.append(p * (1 + w / .2) if True else p); v[-1].z = p.z
        f = grid_faces(NU, NZ); f += [tuple(range(NU))[::-1], tuple(range((NZ - 1) * NU, NZ * NU))]; s.body = mesh("torso", v, f, top, True, T); s.parts = []
        # ---- legs
        s.legs = {}; s.thr = th; la = (leg - .10) / 2; s.la = la; tm = trous or top; hx, hr_ = hip; s.trous = tm
        if not skirt and z[0] > -.3: s.parts_h = ball(tm, 1, s.hips, (0, 0, -.02), None, (min(float(fx(q)) for q in np.linspace(z[0], .13, 9)) * .88, min(float(fy(q)) for q in np.linspace(z[0], .13, 9)) * .88, .13), n=36)
        for k, sd in (("L", 1), ("R", -1)):
            if skirt: a_, b_ = limb(s.skin, .052, .045, la), limb(s.skin, .045, .036, la)
            elif shorts:  # bare knees, socks
                a_ = join([limb(tm, th[0], th[1] * 1.10, la, cuff=True, amp=.006, seed=seed + sd, flare=1.10), limb(s.skin, th[1] * .8, th[1] * .80, la)]); q_ = [limb(s.skin, th[1] * .80, th[1] * .60, la)]
                if sock: q_ += [lathe([(th[1] * .5, -la * 1.02), (th[1] * .72, -la * .98), (th[1] * .80, -la * .5), (th[1] * .88, -la * .48), (th[1] * .88, -la * .38), (th[1] * .70, -la * .36)], cloth("sock%s" % (sock,), sock, "knit"), 28, cap=False)]
                b_ = join(q_)
            else: a_, b_ = limb(tm, th[0], th[1], la, amp=.007, seed=seed + sd), limb(tm, th[1], th[1] * .92, la, cuff=True, amp=.009, seed=seed + sd * 2, flare=1.12)
            for o in (a_, b_): o.parent = s.root; o.rotation_mode = "QUATERNION"; anim(o)
            ft = anim(empty(s.root)); s._shoe(ft, sd, shoe, foot, skirt, th[1]); s.legs[k] = (a_, b_, ft, Vector((sd * hx, 0, 0)))
        # ---- arms
        s.arms, s.hands = {}, {}; s.trad = th[0]; s.al = arm; sm = sleeve or top; s.shx, s.shz = sh; s.ar = ar; s.wide = max(max(float(fx(clamp(z_, s.z0, s.z1))) for z_ in np.linspace(sh[1] - sum(arm) * .93, sh[1] - .06, 6)) + ar[0] * 1.35 + .015, sh[0] + ar[0] * 1.35 + .02)
        for k, sd in (("L", 1), ("R", -1)):
            u = limb(sm, ar[0], (ar[0] + ar[1]) / 2, arm[0], amp=.007 if sm != s.skin else 0, seed=seed + 5 * sd); rf = (ar[0] + ar[1]) / 2
            if fore == 'bare': u = limb(s.skin, ar[0], rf, arm[0]) if False else u; o = limb(s.skin, rf, ar[1] * .80, arm[1])
            elif fore: # rolled sleeve: a thick roll over a bare forearm
                e = [limb(s.skin, rf * .86, ar[1] * .78, arm[1])] + [lathe([(rf * .8, -.10 + j * .028), (rf * 1.14, -.098 + j * .028), (rf * 1.17, -.085 + j * .028), (rf * 1.12, -.072 + j * .028), (rf * .8, -.07 + j * .028)], sm, 24, cap=False) for j in range(3)] + [ball(sm, rf * 1.02, None, (0, 0, 0), n=18)]; o = join(e)
            else: o = limb(sm, rf, ar[1], arm[1] - .01, cuff=True, amp=.008, seed=seed + 7 * sd, flare=1.06)
            for q in (u, o): q.parent = T; q.rotation_mode = "QUATERNION"; anim(q)
            s.arms[k] = (u, o, anim(empty(o, (0, 0, -arm[1] - .012))), Vector((sd * sh[0], 0, sh[1]))); s._hands(k, sd, hand)
        # ---- neck and head
        s.parts.append(cyl(s.skin, neck, s.hc - H * .45 - (ztop - .06), T, (0, 0, ztop - .06), n=28))
        HV, HF = sph(1, 144, 92, s.hf); s.hv, s.hfaces = HV, HF; s.bvh = BVHTree.FromPolygons(HV, HF); F = [mesh("head", HV, HF, s.skin, True, G)]
        s._face(F, eyes, eye, nose, mouth, ears, brow, lash, lipc)
        if style: F.append(s._hair(style, hairn))
        F = [q for q in F if q is not None]; s.face = join(F)
        for e in extra: e(s)
        if s.parts: s.body = join([s.body] + s.parts)
        s.pose()

    def hf(s, u):
        jaw, crown, cheek, chin, bx = s.par; x, y, z = u.x, u.y, u.z
        if bx != 1: x, y, z = (math.copysign(abs(q) ** (1 / bx), q) for q in (x, y, z)); n = max(1, 0)
        kx = 1 + cheek * math.exp(-((z + .34) / .30) ** 2) - (crown * max(0, z) ** 1.5) - jaw * max(0, -z) ** 2.2; ky = 1 - crown * .6 * max(0, z) ** 1.5 - jaw * .7 * max(0, -z) ** 2.2
        y2 = y * ky - (chin * ss(-.30, -.90, z) if y < .3 else 0) * (1 if y < 0 else 1 - y / .3); p = Vector((x * kx * s.W, y2 * s.D, z * s.H)); k = getattr(s, "bone", 0.)
        if not k: return p
        az, el = abs(math.atan2(u.x, -u.y)), math.asin(clamp(u.z, -1, 1)); ea, ee = s.ep; G = lambda a0, wa, e0, we: math.exp(-((az - a0) / wa) ** 2 - ((el - e0) / we) ** 2)
        f = -.062 * G(ea, .19, ee + .03, .125) + .008 * math.exp(-((el - ee - .25) / .085) ** 2 - (az / .62) ** 4) + .036 * G(.66, .24, ee - .27, .13) - .030 * G(.74, .24, -.52, .18) + .050 * math.exp(-((el + 1.02) / .17) ** 2 - (az / .42) ** 2) + .035 * G(1.20, .28, -.62, .20) + .010 * math.exp(-((el + .50) / .16) ** 2 - (az / .30) ** 2) - .028 * G(1.02, .30, .38, .22) - .016 * math.exp(-((el - ee + .10) / .05) ** 2 - ((az - ea) / .16) ** 2); return p * (1 + k * f)
    def on(s, x, z, off=0., back=False):
        h = s.bvh.ray_cast(Vector((x, 2 if back else -2, z)), Vector((0, -1 if back else 1, 0)))
        if h[0] is None: return Vector((x, 0, z))
        n = h[1] if (h[1].y > 0) == back else -h[1]; return h[0] + n * off
    def out(s, x, z, off=.004, back=False):
        """Point on the outside of the torso at (x,z)."""
        r = float(s.fx(clamp(z, s.z0, s.z1))); a = -math.acos(clamp(x / r, -1, 1)) if not back else math.acos(clamp(x / r, -1, 1)); return s.surf(a, z, off)
    def clear(s, prof, z, off=.014):
        """Widen a hat profile wherever the skull would come through; radii are relative to ring(z)."""
        rx, ry, cy = s.ring(z, .016); out = []; top = max(p.z for p in s.hv) - z
        for r, h in prof:
            q = [max(abs(p.x) / rx, abs(p.y - cy) / ry) if False else math.hypot(p.x / rx, (p.y - cy) / ry) for p in s.hv if abs(p.z - z - h) < .02]
            out.append((max(r, max(q) + off / rx) if q and r > .3 else r, h))
        return out
    def ring(s, z, off=0.):
        """Half axes of the head at height z (head space): used to size hats so that they sit outside the skull."""
        q = [p for p in s.hv if abs(p.z - z) < s.H * .07] or s.hv; return max(abs(p.x) for p in q) + off, (max(p.y for p in q) - min(p.y for p in q)) / 2 + off, (max(p.y for p in q) + min(p.y for p in q)) / 2

    def _shoe(s, ft, sd, col, k, heel, r):
        le = cloth("shoe%s" % (col,), col, "leather"); so = mat("sole", (.02, .014, .010), .7, bump=(50, .2)); L = [ball(le, 1, ft, (0, -.062 * k, .052 * k), None, (.066 * k, .128 * k, .056 * k), n=28, fn=lambda p: Vector((p.x * (1 - .12 * max(0, p.y)), p.y, max(p.z, -.62)))), ball(so, 1, ft, (0, -.062 * k, .017), None, (.073 * k, .137 * k, .017), n=24, fn=lambda p: Vector((p.x, p.y, max(-.95, min(.75, p.z * 1.5)))))]
        L += [cyl(le, .05 * k if not heel else .04, .07, ft, (0, .012, .055 * k), n=20), box(so, .10 * k, .075 * k, .028, ft, (0, .035 * k, .014), bev=.006)]
        if not heel: L += [tube(mat("lace%s" % (col,), tuple(min(1, c * 4 + .05) for c in col), .8), [(x * .030 * k, -.055 * k - i * .022, .1065 * k - .0050 * i * i * .5 - abs(x) * .006) for x in (-1, -.5, 0, .5, 1)], .0042, ft, n=6) for i in range(3)]
        join(L)
    def _hands(s, k, sd, hs):
        """Hand hangs along -Z, palm faces the body.  Each pose is a separate baked mesh; grips leave a round hole of a known radius."""
        hd = s.arms[k][2]; g = {}
        def fingers(c1, c2, c3, spread=1., th=(.0, .0), one=None):
            L = [ball(s.skin, 1, hd, (0, 0, -.040), None, (.028, .046, .050), n=20), ball(s.skin, 1, hd, (0, 0, -.006), None, (.029, .034, .03), n=16)]
            for i in range(4):
                a1, a2, a3 = (c1, c2, c3) if one is None or i not in one else one[i]; y = (-.033 + i * .022); p = Vector((0, y, -.070)); r = (.0135, .0142, .0138, .012)[i]; ln = (.026, .029, .027, .021)[i]; ang = 0; P = [p]; yy = (i - 1.4) * .16 * spread
                for aa in (a1, a2, a3): ang += aa; p = p + Vector((-sd * math.sin(ang), yy * math.cos(ang), -math.cos(ang))) * ln; P.append(p)
                Q = [Vector(q) for q in smoothprof([tuple(q) for q in P], 4)]; L += [tube(s.skin, Q, r, hd, n=10, taper=lambda t: 1 - .14 * t), ball(s.skin, r * .87, hd, Q[-1], n=10), ball(s.skin, r, hd, Q[0], n=10)]
            a, b = th; P = [Vector((-sd * .004, -.026, -.022)), Vector((-sd * (.010 + .022 * a), -.056 + .008 * a, -.040)), Vector((-sd * (.014 + .042 * a), -.074 + .030 * a, -.062 - .004 * b)), Vector((-sd * (.016 + .056 * a), -.080 + .052 * a, -.085 + .012 * a))]; Q = [Vector(q) for q in smoothprof([tuple(q) for q in P], 4)]
            L += [tube(s.skin, Q, .0155, hd, n=10, taper=lambda t: 1 - .12 * t), ball(s.skin, .0137, hd, Q[-1], n=10), ball(s.skin, .0155, hd, Q[0], n=10)]; return anim(join(L))
        g["open"] = fingers(.12, .18, .15); g["flat"] = fingers(-.02, .02, .02, .25); g["fist"] = fingers(1.35, 1.45, 1.1, 0, (1, 0)); g["grip"] = fingers(.62, 1.05, .95, .1, (.1, 0)); g["hold"] = fingers(.35, .75, .75, .1, (-.1, 0)); g["wide"] = fingers(.02, .08, .08, 2.2)
        rb = getattr(s, "barr", .018) / (1.15 * hs); an, s.gz = tight(rb); s.gx = .027 + rb; g["bar"] = fingers(*an, .0, (.75, .3)); g["ledge"] = fingers(.0, 1.38, .16, .15, (-.15, 0)); s.__dict__.setdefault("G", {})["bar"] = (s.gx, s.gz)
        for nm, rr in getattr(s, "grips", {}).items(): r0 = rr / (1.15 * hs); an_, z_ = tight(r0); s.G[nm] = (.027 + r0, z_); g[nm] = fingers(*an_, .5 if rr > .03 else 0., (.55 if rr > .03 else .75, .3))
        s.G["card"] = (.0158, -.092); s.G["pinch"] = (.056, -.088, -.042); g["card"] = fingers(.0, .03, .03, .15, (.27, 0))
        g["point"] = fingers(1.35, 1.45, 1.1, 0, (1, 0), {0: (0, .03, .03)}); g["pinch"] = fingers(.55, .75, .45, .3, (.55, 0)); s.hands[k] = g; s.hs = hs

    def _face(s, F, eyes, eye, nose, mouth, ears, brow, lash, lipc):
        G, W, D, H = s.head, s.W, s.D, s.H; ex, ez, ER = eyes; kind, ns = nose; tone = s.tone; b0 = s.on(0, ez - ER * 1.25)
        def nb(p, sc, rot=None, n=28): F.append(ball(s.skin, 1, G, p, rot, sc, n=n))
        if kind == "ball": nb(b0 + Vector((0, -.012, 0)), (.043 * ns, .050 * ns, .040 * ns))
        if kind == "big":  # long bulb with nostril wings
            F.append(tube(s.skin, [s.on(0, ez + .01, -.012), s.on(0, ez - .04, .016), b0 + Vector((0, -.038 * ns, .006)), b0 + Vector((0, -.052 * ns, -.022))], .036 * ns, G, n=20, taper=lambda t: .45 + .62 * t)); nb(b0 + Vector((0, -.060 * ns, -.026)), (.050 * ns, .052 * ns, .044 * ns)); [nb(b0 + Vector((q * .036 * ns, -.022 * ns, -.036)), (.026 * ns, .032 * ns, .024 * ns)) for q in (-1, 1)]
        if kind == "hook": F.append(tube(s.skin, [s.on(0, ez + .02, -.010), s.on(0, ez - .03, .034), b0 + Vector((0, -.062 * ns, .005)), b0 + Vector((0, -.060 * ns, -.052))], .026 * ns, G, n=18, taper=lambda t: .55 + .55 * math.sin(t * 2.4))); nb(b0 + Vector((0, -.060 * ns, -.050)), (.026 * ns, .026 * ns, .026 * ns))
        if kind == "natural":  # grows out of the face: one skin surface rising from the brow to the tip and closing under the nostrils
            z1, zt, z0 = ez + ER * .55, ez - ER * 1.55, ez - ER * 2.15; hw = .057 * ns; ht = .084 * ns
            def nose_(u, v):
                x = (u - .5) * 2 * hw * 1.25; z = lerp(z0, z1, v); up = clamp((z1 - z) / (z1 - zt)); prof = ht * (.10 * ss(0, .18, up) + .90 * up ** 1.55) * (1 - .10 * math.exp(-((z - zt) / (.020 * ns)) ** 2)) if z >= zt else ht * .90 * math.sqrt(max(0, 1 - ((zt - z) / (zt - z0)) ** 2)); half = hw * (lerp(.34, .80, ss(.15, 1, up)) if z >= zt else .80 * math.sqrt(max(.0, 1 - .55 * ((zt - z) / (zt - z0)) ** 2))); q = abs(x) / half
                bridge = math.exp(-(q * 1.30) ** 2.7); k = clamp((z - (zt - .030)) / .05); wing = .34 * ht * math.exp(-((abs(x) - .60 * hw) / (.24 * hw)) ** 2 - ((z - (zt - .004)) / (.024 * ns)) ** 2); edge = ss(0, .10, min(u, 1 - u)) * ss(0, .06, min(v, 1 - v)); h = max(prof * bridge, wing) + .25 * min(prof * bridge, wing); return s.on(x, z, -.0009) + Vector((0, -h * edge, 0))
            F.append(mesh("nose", *_patch(nose_, 61, 81), s.skin, True, G)); dk_ = mat("nostril", (.055, .018, .014), .95); [F.append(ball(dk_, 1, G, s.on(q * .0185 * ns, zt - .022 * ns, .0) + Vector((0, -.027 * ns, .0035 * ns)), (.75, 0, q * .35), (.0068 * ns, .0110 * ns, .0048 * ns), n=20)) for q in (-1, 1)]
        if kind == "broken": F.append(tube(s.skin, [s.on(-.004, ez + .03, -.006), s.on(.026, ez - .025, .022), b0 + Vector((-.022, -.030, .020)), b0 + Vector((.012, -.044, -.024))], .034 * ns, G, n=20, taper=lambda t: .7 + .4 * t)); nb(b0 + Vector((.014, -.046, -.028)), (.052 * ns, .042 * ns, .034 * ns)); pl = mat("plaster_band", (.72, .50, .34), .8, bump=(180, .3)); F.append(patch(pl, lambda u, v: Vector((lerp(-.052, .062, u) , 0, 0)) + Vector((0, s.on(lerp(-.052, .062, u), ez - .035).y - .058 * math.exp(-((u - .5) / .26) ** 2) - .003, ez - .024 - .026 * v)), 18, 5, G, .004))
        if kind == "button": nb(b0 + Vector((0, -.012, .012)), (.030 * ns, .032 * ns, .027 * ns))
        rx, ry, _ = s.ring(ez - .05)
        for sd in (-1, 1):
            if not ears: break
            F.append(ball(s.skin, 1, G, (sd * (rx + .004), .03, ez - .05), (0, sd * .15, sd * .45), (.026 * ears, .055 * ears, .072 * ears), n=20)); F.append(tube(s.skin, [(sd * (rx + .018 + .010 * math.sin(a)), .035 + .042 * ears * math.sin(a), ez - .047 + .060 * ears * math.cos(a)) for a in np.linspace(-.3, 3.3, 14)], .0105, G, n=8))
        s.eyes, s.lid, s.brow = {}, {}, {}; lm = mat("lash", (.02, .012, .01), .6); s.ER = ER
        for k, sd in (("L", 1), ("R", -1)):
            c = s.on(sd * ex, ez) + Vector((0, ER * .70, 0)); c.x = sd * ex; c.z = ez; s.eyes[k] = anim(ball(eye_mat2(eye), ER, G, c, n=40)); hv, hf = sph(ER * 1.08, 36, 24); up = [f for f in hf if len(f) == 4 and all(hv[i].z > -.004 for i in f)] + [hf[-1]]; lo = [f for f in hf if len(f) == 4 and all(hv[i].z < .004 for i in f)] + [hf[-2]]
            u, l = anim(mesh("lidu", hv, up, s.skin, True, G, c)), anim(mesh("lidl", hv, lo, s.skin, True, G, c))
            for o in (u, l): o.modifiers.new("s", "SOLIDIFY").thickness = .007
            rr = ER * 1.09; tube(lm, [(rr * math.cos(a), -rr * math.sin(a), 0) for a in np.linspace(.22, pi - .22, 20)], .0030 if not lash else .0075, u, n=6, taper=lambda q: .35 + .65 * math.sin(q * pi))
            if lash: [tube(lm, [(rr * math.cos(a), -rr * math.sin(a), 0), (rr * 1.12 * math.cos(a), -rr * 1.16 * math.sin(a), -.004), (rr * 1.22 * math.cos(a), -rr * 1.26 * math.sin(a), .016)], .0042, u, n=5, taper=lambda q: 1 - .7 * q) for a in (np.linspace(.35, 1.1, 4) if sd > 0 else pi - np.linspace(.35, 1.1, 4))]
            s.lid[k] = (u, l); bk, bcol = brow; bw = ex * .62 * (1 + .12 * (bk - 1)); bz = ez + ER * .93 + .017 * bk; bc = s.on(sd * ex, bz, .002); b = anim(empty(G, bc)); hm = hair_mat(bcol or tuple(q * .6 for q in s.hairc)); tk = .0130 * bk
            path = lambda t: s.on(sd * (ex + lerp(-bw, bw, t)), bz + .016 * math.cos((t - .5) * 2.6), tk * .22) - bc; o = tube(hm, [path(t) for t in np.linspace(0, 1, 14)], tk, b, n=12, flat=.75, taper=lambda q: .40 + .68 * math.sin(clamp(q * .86 + .12) * pi) ** .7)
            r = np.random.RandomState(s.seed + 40 + sd); n = int(260 * bk ** 1.2); P = np.zeros((n, 5, 3))
            for i in range(n):
                t = r.uniform(.02, .98); p = path(t) + Vector((0, -tk * .55 * r.uniform(.2, 1), tk * r.uniform(-.7, .7))); d = Vector((sd * 1., -.25 - .15 * bk, .35 + r.normal(0, .3) - (.55 if bk > 1.8 else 0))).normalized() * (.018 + .013 * bk) * r.uniform(.6, 1.2)
                for j in range(5): q = j / 4; P[i, j] = p + d * q + Vector((0, 0, -.010 * bk * q * q))
            if n: strands(P, .0020, hm, b)
            s.brow[k] = (b, bc, sd)
        # mouths
        mzk, mw = mouth; MZ = mzk * H; mc = s.on(0, MZ); s.mouth = {}; lip = mat("lip%s%s" % (tone, lipc), lipc or tuple(q * k for q, k in zip(tone, (.84, .56, .54))), .40, bump=(90, .12)); dark = mat("mouthin", (.05, .008, .008), .5); tooth = mat("tooth", (.82, .78, .68), .25, coat=.4); tong = mat("tongue", (.55, .10, .09), .35); lr = .0075 if not lipc else .011; on = s.on; dkl = mat('lipline', (.16, .045, .035), .6)
        def shape(n, fn): g = anim(empty(G, mc)); fn(g); s.mouth[n] = g
        def arc(w, bend, wav=0, skew=0): w *= mw; c_ = lambda x: MZ + bend * (1 - (x / w) ** 2) + wav * math.sin(x / w * 7) + skew * x; return lambda g: lips(g, w, c_, c_)
        ll = 1.25 if lipc else 1.
        def lips(g, w, top, low, k=1.):
            """Two real lips: a bowed upper one and a fuller lower one, thinning out towards the corners."""
            e = lambda x: max(0., 1 - (x / w) ** 2); X = lambda u: lerp(-w, w, u)
            up = lambda x: .0125 * ll * k * e(x) ** .55 * (1 - .28 * math.exp(-(x / (.13 * w)) ** 2) + .12 * math.exp(-((abs(x) - .22 * w) / (.14 * w)) ** 2)); lo_ = lambda x: .0165 * ll * k * e(x) ** .70
            mesh("ul", *_patch(lambda u, q: on(X(u), top(X(u)) + up(X(u)) * q - .0012, .0012 + .0078 * k * e(X(u)) ** .5 * math.sin(clamp(q * .92 + .08) * pi) ** .8) - mc, 45, 9), lip, True, g); mesh("ll", *_patch(lambda u, q: on(X(u), low(X(u)) - lo_(X(u)) * q + .0012, .0012 + .0100 * k * e(X(u)) ** .5 * math.sin(clamp(q * .88 + .12) * pi) ** .8) - mc, 45, 9), lip, True, g)
            if abs(top(0.) - low(0.)) < 1e-6: tube(dkl, [on(x, top(x), .0028) - mc for x in np.linspace(-w * 1.02, w * 1.02, 31)], .0021, g, n=6, taper=lambda q: .5 + .5 * math.sin(q * pi))
        shape("flat", arc(.058, 0)); shape("press", arc(.052, .006, .0025)); shape("smile", arc(.085, -.032)); shape("smirk", arc(.075, -.018, 0, .20)); shape("frown", arc(.078, .028)); shape("wavy", arc(.075, 0, .010))
        def openm(w, h, top, teeth=True):
            w *= mw; h *= mw
            def f(g):
                o_ = lambda a, k=1: (w * math.cos(a) * k * (1 if math.sin(a) > 0 else .92), (h * top if math.sin(a) > 0 else h) * math.sin(a) * k); A = np.linspace(0, 2 * pi, 41)[:-1]; v = []
                for k in (.001, .35, .7, 1):
                    for a in A: x, z = o_(a, k); v.append(on(x, MZ + z, .0035) - mc)
                mesh("mi", v, grid_faces(40, 4), dark, True, g)
                if teeth: mesh("te", *_patch(lambda u, q: on((u - .5) * 2 * w * .78, MZ + h * top * lerp(.80, .22, q) * (1 - .35 * (2 * u - 1) ** 2), .0075) - mc, 14, 5), tooth, True, g)
                mesh("to", *_patch(lambda u, q: on((u - .5) * 2 * w * .58, MZ - h * lerp(.86, .40, q) * (1 - .3 * (2 * u - 1) ** 2), .006 + .006 * math.sin(u * pi) * math.sin(q * pi)) - mc, 12, 6), tong, True, g); tube(lip, [on(*(lambda p: (p[0], MZ + p[1]))(o_(a, 1.02)), .003) - mc for a in A], lr, g, closed=True, n=8)
            return f
        shape("open", openm(.080, .072, .45)); shape("o", openm(.038, .044, 1, False)); shape("grin", openm(.100, .054, .18)); s.MZ = MZ; gw, gh, gl_ = getattr(s, "smile_", (.095, .050, .040))
        def smile(h, tee):
            """An actual smile: the lips part over the upper teeth, the corners pull out and up, the cheeks lift."""
            top = lambda x: MZ + gl_ * (abs(x) / gw) ** 1.8 - .3 * gl_ + h * .22; low = lambda x: top(x) - h * max(0., 1 - (x / gw) ** 2) ** .75
            def f(g):
                L = lambda u, m=1.: lerp(-gw, gw, u) * m; mesh("mi", *_patch(lambda u, q: on(L(u), lerp(top(L(u)), low(L(u)), q), .0022) - mc, 41, 9), dark, True, g); n_ = 8
                mesh("te", *_patch(lambda u, q: on(L(u, .86), top(L(u, .86)) - q * min(.0215, (top(L(u, .86)) - low(L(u, .86))) * tee) * (1 - .10 * abs(math.cos(u * pi * n_)) ** 8 * q), .0046 + .0016 * abs(math.sin(u * pi * n_)) ** .4) - mc, 121, 7), tooth, True, g)
                mesh("to", *_patch(lambda u, q: on(L(u, .55), lerp(top(L(u, .55)), low(L(u, .55)), lerp(.70, .98, q)), .003 + .004 * math.sin(u * pi) * math.sin(q * pi)) - mc, 14, 6), tong, True, g); lips(g, gw, top, low, .92)
                for sd in (-1, 1):
                    cx, cz, rx, rz = sd * gw * 1.12, MZ + gl_ + .056, gw * .95, .070
                    def chk(u, v, sd=sd): a, b_ = (u - .5) * 2.0, (v - .5) * 2.0; d = math.hypot(a, b_); k = max(0., 1 - d ** 2) ** 2.0; inn = clamp(.62 - a * sd * .9, 0, 1); p = on(cx + a * rx, cz + b_ * rz); nn = Vector((p.x * 1.5, p.y, 0)).normalized(); return p + nn * (.0100 * k * (1 + .7 * inn)) - nn * .0003 * (1 - k)
                    mesh("chk", *_patch(chk, 27, 27), s.skin, True, g, -mc)
            return f
        shape("beam", smile(gh, .80)); shape("laugh", smile(gh * 1.45, .62))

    # ---------------- hair
    def tuft(s, roots, ln, r=.0036, wav=0., seed=5, parent=None, mat_=None):
        rs = np.random.RandomState(s.seed + seed); P = np.zeros((len(roots), 6, 3))
        for i, (p, d) in enumerate(roots):
            d = (Vector(d).normalized() + Vector(rs.normal(0, .10, 3))).normalized(); l = ln * rs.uniform(.7, 1.15); sd = d.cross(Vector((0, 1, 0))).normalized() if abs(d.y) < .99 else Vector((1, 0, 0))
            for j in range(6): k = j / 5; P[i, j] = p + d * l * k + Vector((0, -.012 * math.sin(k * pi), -.012 * k * k)) + sd * wav * math.sin(k * 9 + p.x * 40)
        return strands(P, r, mat_ or hair_mat(s.hairc), parent or s.head)
    def _hair(s, style, n):
        rs = np.random.RandomState(s.seed); hm = hair_mat(s.hairc); s.hair = hm; T_ = {}
        def line(u):
            f = abs(math.atan2(u.x, -u.y)) / pi
            if style == 'bob' and s.hatz < 5 and f < .27: return False
            hi = dict(messy=.62, side=.60, buzz=.62, curly=.50, bun=.60, slick=.60 if not getattr(s, 'combed', False) else .72, bob=.52).get(style, .6)
            if style == "under": h = s.hatz / s.H; return u.z < h + .015 and u.z > (h - .02 if f < .30 else lerp(h, -.45, ss(.30, .46, f)))
            if style == "bald": h = lerp(1.2, .05, ss(.24, .40, f)); return h < u.z < .42 + .1 * f if f < .40 else -.55 * ss(.4, .7, f) < u.z < .42
            lo = -.62 if style in ("curly", "bob") else -.66 if style in ("messy", "buzz", "side") else -.45; return u.z > (lerp(hi, .24 if not getattr(s, 'combed', False) else .34, ss(.12, .30, f)) if f < .30 else lerp(.24 if not getattr(s, 'combed', False) else .34, lo, ss(.30, .52, f)))
        v, f = sph(1, 80, 52); capm = hm if style != "buzz" else mat("buzz%s" % (s.hairc,), s.hairc, .9, bump=(160, .6)); cap = mesh("cap", [s.hf(q * ((1.012 + .012 * max(0, q.z)) if not getattr(s, 'combed', False) else 1.003)) for q in v], [g for g in f if all(line(v[i]) for i in g)], capm, True, s.head); C = [Vector(rs.normal(0, 1, 3)).normalized() for _ in range(130)]; CR = [random.Random(i * 13 + s.seed) for i in range(130)]; CV = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.2, .8), r.uniform(.8, 1.2), r.uniform(0, 6.28)) for r in CR]; CA = np.array([tuple(q) for q in C]); K = 9; P = []; mx = s.hatz + .012 if s.hatz < 5 else 9
        while len(P) < n:
            u = Vector(rs.normal(0, 1, 3)).normalized()
            if not line(u): continue
            p = s.hf(u)
            if s.hatz < 5 and p.z > s.hatz: continue
            if getattr(s, 'combed', False) and abs(math.atan2(u.x, -u.y)) < .74: continue
            ci = int(np.argmax(CA @ np.array(u))); a, b, c, q, ph = CV[ci]; sw = Vector((a, b, c)); nr = u; f_ = abs(math.atan2(u.x, -u.y)) / pi; g = .5; tc = s.hf(C[ci]); tip = tc - p; clump = .45
            if style == "under": d = nr * .16 + Vector((0, .35, -.75)) + sw * .08; ln = .055; clump = .1; g = .2
            elif style == "messy": d = nr * .60 + Vector((.35, -.30 if u.y < -.2 else .3, .35)) + sw * .60; ln = .135 if u.z > .45 else .075; g = .75
            elif style == "side": d = nr * .22 + Vector((-1 if u.x < .3 else .8, .1, .05)) + sw * .10; ln = .13; g = .9
            elif style == "slick": d = Vector((0, 1, -.15 if u.z > .3 else -.9)) + sw * .06; ln = .11; g = .1; clump = .15
            elif style == "bald": d = Vector((0, .55, -.6)) + sw * .12; ln = .065; clump = .15; g = .1
            elif style == "buzz": d = nr + sw * .1; ln = .020; clump = 0; g = 0
            elif style == "bun": d = nr * .1 + Vector((0, .8, .75 if u.z < .8 else -.2)) + sw * .05; ln = .13; g = .1; clump = .2
            elif style == "bob": d = nr * .10 + Vector((-.10 * (1 if u.x > 0 else -1), .05, -.9)) + sw * .05; ln = .125; g = .7; clump = .2
            else: d = nr; ln = .1
            row = np.zeros((K, 3)); ln *= rs.uniform(.8, 1.15) * q
            if style == "curly":
                t1 = nr.orthogonal().normalized(); t2 = nr.cross(t1); q2 = p.lerp(tc, .55); L = .150 * q
                for j in range(K): k = j / (K - 1); w = .034 * min(1, k * 3); row[j] = p.lerp(q2, k) + nr * k * L + (t1 * math.cos(ph + k * 10.5) + t2 * math.sin(ph + k * 10.5)) * w + Vector(rs.normal(0, .0035, 3))
            else:
                if style not in ('messy', 'buzz'): d = d - nr * d.dot(nr) * .93  # lie along the head, never stick out
                d = d.normalized()
                for j in range(K):
                    k = j / (K - 1); x = p + d * ln * k + nr * (.016 if style == 'messy' else .007) * math.sin(k * pi) + tip * clump * k * k + Vector((0, 0, -g * ln * k * k * .6)); e = Vector((x.x / s.W, x.y / s.D, x.z / s.H)); m_ = Vector((p.x / s.W, p.y / s.D, p.z / s.H)).length * 1.02
                    if e.length < m_: x = x * (m_ / e.length)
                    row[j] = x
            if row[:, 2].max() > mx: continue
            P.append(row)
        strands(np.array(P), (.0037 if not getattr(s, 'combed', False) else .0019) if style != "buzz" else .0024, hm, s.head); return cap

    # ---------------- pose
    def pose(s, loc=(0, 0, 0), rz=0., lean=(0, 0, 0), hz=0., hy=0., hx=0., head=(0, 0, 0), nod=(0, 0, 0), look=(0, 0), lid=0., lidl=None, brow=0., brang=0., brow2=None, mouth="flat", mo=1., L=None, R=None, fL=None, fR=None, hl=(0, 0, 0), hr=(0, 0, 0), gl="open", gr="open", squash=1., pL=None, pR=None, twist=0., br=0., kn=None, aL=None, aR=None, obst=()):
        s.root.location = loc; s.root.rotation_euler = (0, 0, rz); s.hips.location = (hx, hy, s.hipz + hz); s.hips.rotation_euler = lean; q = 1 + .008 * math.sin(br); s.tor.scale = (q / math.sqrt(squash), q * (1 + .006 * math.sin(br)) / math.sqrt(squash), squash); s.tor.rotation_euler = (0, 0, twist); s.head.rotation_euler = head; s.head.location = (nod[0], -.01 + nod[1], s.hc + nod[2])
        for k, sd in (("L", 1), ("R", -1)):
            s.eyes[k].rotation_euler = (-look[1], 0, look[0]); ld = clamp(lid if lidl is None or k == "R" else lidl); ld = max(ld, s.lidbase + (1 - s.lidbase) * ld if ld else s.lidbase); u, l = s.lid[k]
            u.rotation_euler = (math.radians(lerp(-48, 24, ld)) - look[1] * .4 * (1 - ld), sd * (.05 - brang * .38 * (1 - ld)), 0); l.rotation_euler = (math.radians(lerp(52, 30, ld)), 0, 0); b, bc, _ = s.brow[k]; bb = brow if brow2 is None or k == "R" else brow2; dz = min(bb * (.030 if bb > 0 else .010), max(0, s.hatz - .035 - bc.z) if s.hatz < 5 else 9); b.location = bc + s.on(bc.x, bc.z + dz) - s.on(bc.x, bc.z); b.rotation_euler = (0, -sd * brang, 0)
            up, fo, hd, S = s.arms[k]; T = L if k == "L" else R; T = Vector(T) if T is not None else Vector((sd * (s.shx + s.ar[0] * 1.35 + .02), -.04, s.shz - sum(s.al) * .96))
            if (L if k == "L" else R) is None: T.x = sd * max(abs(T.x), max(float(s.fx(clamp(z_, s.z0, s.z1))) for z_ in np.linspace(T.z, s.shz - .06, 6)) + s.ar[0] * 1.30 + .012)
            pole = Vector((pL if k == "L" else pR) or (sd * .8, .5, -.5)); g = gl if k == "L" else gr; ah = aL if k == "L" else aR; M_ = s._tm(); M3 = M_.to_3x3().normalized()
            hp_ = s._hpts(k, g); hr_ = Euler(hl if k == "L" else hr).to_matrix()
            for _ in range(4 if obst else 1):
                E, Hn = s._arm(S, T, pole, sd, M_, obst); F_ = aim(Hn - E, sd).to_matrix()
                if ah:  # fingers along ah[0], palm towards ah[1] (world directions)
                    z = -Vector(ah[0]).normalized(); x = Vector(ah[1]) * -sd; x = (x - z * x.dot(z)).normalized(); hr_ = (M3 @ F_).inverted() @ Matrix((x, z.cross(x), z)).transposed()
                if not obst: break
                W_ = M_.to_3x3() @ F_ @ hr_; o_ = M_ @ Hn; low = 0.
                P_ = np.array(W_) @ hp_.T + np.array(o_)[:, None]
                for x0, x1, y0, y1, zt in obst:
                    q = (P_[0] > x0) & (P_[0] < x1) & (P_[1] > y0) & (P_[1] < y1) & (P_[2] > zt - .35)
                    if q.any(): low = max(low, zt + .0015 - P_[2][q].min())
                if low <= .0005: break
                T = Vector(Hn) + M_.to_3x3().inverted() @ Vector((0, 0, low))
            up.location = S; up.rotation_quaternion = aim(E - S, sd); fo.location = E; fo.rotation_quaternion = aim(Hn - E, sd); hd.rotation_euler = hr_.to_euler()
            for n, o in s.hands[k].items(): o.scale = (1.15 * s.hs,) * 3 if n == g else (0, 0, 0)
            th, sh, ft, Hp = s.legs[k]; F = (fL if k == "L" else fR) or (sd * (abs(Hp.x) + .015), 0, 0); hp = Vector(s.hips.location) + Euler(s.hips.rotation_euler).to_matrix() @ Hp; A = Vector((F[0], F[1], F[2] + .10)); E, An = ik(hp, A, s.la, s.la, Vector(kn[0 if k == "L" else 1] if kn else (sd * .15, -1, 0)))
            th.location = hp; th.rotation_quaternion = aim(E - hp, sd); sh.location = E; sh.rotation_quaternion = aim(An - E, sd); ft.location = An - Vector((0, 0, .10)); ft.rotation_euler = (F[3] if len(F) > 3 else 0, 0, sd * .16 + (F[4] if len(F) > 4 else 0))
        for n, g in s.mouth.items(): g.scale = ((1, 1, mo) if n in ("open", "o", "grin", "beam", "laugh") else (1, 1, 1)) if n == mouth else (0, 0, 0)

def _tm(s):
    """Torso space -> world, computed directly so a pose never depends on the previous frame."""
    m = Matrix.Identity(4); q = s.tor
    while q: m = q.matrix_parent_inverse @ Matrix.LocRotScale(q.location, q.rotation_euler, q.scale) @ m; q = q.parent
    return m
def _hpts(s, k, g):
    key = (k, g); c = s.__dict__.setdefault("_hc", {})
    if key not in c: o = s.hands[k][g]; v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); c[key] = v.reshape(-1, 3)[::3] * 1.15 * s.hs
    return c[key]
def _pen(s, p, r):
    """How deep a ball of radius r sits inside the body at p (torso space)."""
    if not s.z0 - r < p.z < s.z1: return 0.
    z = clamp(p.z, s.z0, s.z1); q = s.belly * math.exp(-((z - .10) / .16) ** 2) if p.y < 0 else 0; rx, ry = float(s.fx(z)) + r, float(s.fy(z)) + r + q; k = math.hypot(p.x / rx, p.y / ry); return max(0., 1 - k) * min(rx, ry)
def _arm(s, S, T, pole, sd, M, obst):
    """Two-bone arm that swings its elbow away from the body and from table edges, smoothly."""
    a, b = s.al; r = s.ar[1] * 1.08 + .010; T = Vector(T)
    if s.z0 < T.z < s.z1:
        q = s.belly * math.exp(-((T.z - .10) / .16) ** 2) if T.y < 0 else 0; rx, ry = float(s.fx(T.z)) + r, float(s.fy(T.z)) + r + q; k = math.hypot(T.x / rx, T.y / ry)
        if k < 1: T = Vector((T.x / max(k, .2), T.y / max(k, .2), T.z))
    d = T - S; L = d.length; mx = (a + b) * .999
    if L > mx: T = S + d * (mx / L); d = T - S; L = mx
    L = max(L, abs(a - b) + .02); n = d.normalized(); x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0, a * a - x * x)); p0 = pole - n * pole.dot(n); p0.normalize(); p1 = n.cross(p0); best = []
    for th in np.linspace(-1.75, 1.75, 21):
        E = S + n * x + (p0 * math.cos(th) + p1 * math.sin(th)) * h; c = 0.
        for k in (.55, .8): c += s._pen(S.lerp(E, k), s.ar[0] * .82)
        for k in (0, .2, .4, .6, .8, .97):
            q = E.lerp(T, k); rr = lerp((s.ar[0] + s.ar[1]) / 2, s.ar[1], k) * 1.06; c += s._pen(q, rr + .006)
            if obst:
                w = M @ q
                for x0, x1, y0, y1, zt in obst:
                    if x0 - rr < w.x < x1 + rr and y0 - rr < w.y < y1 + rr and w.z > zt - .35: c += max(0., zt + rr - w.z) * min(1, (min(w.x - x0, x1 - w.x, w.y - y0, y1 - w.y) + rr) / rr)
        best.append((c * 45 + .10 * th * th, th))
    m = min(c for c, _ in best); w = [math.exp(-(c - m) / .05) for c, _ in best]; th = sum(q * a_ for q, (_, a_) in zip(w, best)) / sum(w); return S + n * x + (p0 * math.cos(th) + p1 * math.sin(th)) * h, T
for f_ in (_tm, _hpts, _pen, _arm): setattr(Toon, f_.__name__, f_)
from kit import _patch
def eye_mat2(col):
    key = f"eyeb{col}"; wk = col[3] if len(col) > 3 else 1.; col = tuple(col[:3])
    if key in MATS: return MATS[key]
    m = mat(key, (.86, .84, .8), .06, coat=1); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; K = nt.links.new; t = N("ShaderNodeTexCoord"); n = N("ShaderNodeVectorMath"); n.operation = "NORMALIZE"; v = N("ShaderNodeVectorMath"); v.operation = "DOT_PRODUCT"; v.inputs[1].default_value = (0, -1, 0); K(t.outputs["Object"], n.inputs[0]); K(n.outputs[0], v.inputs[0])
    r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements; w = (.84 * wk, .79 * wk * (.75 + .25 * wk), .74 * wk * (.6 + .4 * wk), 1); d = tuple(c * .22 for c in col); e[0].position = 0; e[0].color = w; e[1].position = 1; e[1].color = (.003, .003, .004, 1)
    for p, c in ((.800, w), (.818, (*d, 1)), (.850, (*col, 1)), (.915, (*[min(1, c * 1.9) for c in col], 1)), (.925, (.003, .003, .004, 1))): q = e.new(p); q.color = c
    K(v.outputs["Value"], r.inputs[0]); s = N("ShaderNodeSeparateXYZ"); K(t.outputs["Object"], s.inputs[0]); a = N("ShaderNodeMath"); a.operation = "ARCTAN2"; K(s.outputs[0], a.inputs[0]); K(s.outputs[2], a.inputs[1]); w1 = N("ShaderNodeMath"); w1.operation = "MULTIPLY"; w1.inputs[1].default_value = 21; K(a.outputs[0], w1.inputs[0]); w2 = N("ShaderNodeMath"); w2.operation = "SINE"; K(w1.outputs[0], w2.inputs[0]); mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[3].default_value = .72; mr.inputs[4].default_value = 1.12; K(w2.outputs[0], mr.inputs[0])
    lt = N("ShaderNodeMath"); lt.operation = "GREATER_THAN"; lt.inputs[1].default_value = .82; K(v.outputs["Value"], lt.inputs[0]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; K(lt.outputs[0], x.inputs[0]); K(r.outputs[0], x.inputs[6]); cb = N("ShaderNodeCombineColor"); [K(mr.outputs[0], cb.inputs[i]) for i in range(3)]; K(cb.outputs[0], x.inputs[7]); K(x.outputs[2], b.inputs["Base Color"]); return m
