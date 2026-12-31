"""Orangutans: head, muzzle and cheek pads are one seamless surface; long fur grows from the skin in clumps."""
from surf import *

def ape_skin(key, base, pale, pad, ring, eyec=(.1, -.27, .07, .065), old=1.):
    """Leathery face: darker cheek pads, paler muzzle and eye rings, fine pores and creases."""
    k = "ape" + key
    if k in MATS: return MATS[k]
    g = NG(k, .55, sheen=0, coat=.0, sss=.14); c = g.mix(g.r(g.noise(6, 4), .3, .7), base, tuple(x * .72 for x in base))
    def spot(p, sc, a, col, c):
        v = g.n("VectorMath", {0: g.co, 1: p}, operation="SUBTRACT").outputs[0]; v = g.n("VectorMath", {0: v, 1: tuple(1 / x for x in sc)}, operation="MULTIPLY").outputs[0]; d = g.n("VectorMath", {0: v}, operation="LENGTH").outputs["Value"]; q = g.n("MapRange", {0: d, 1: 1.0, 2: .35, 3: 0, 4: a}, interpolation_type="SMOOTHSTEP").outputs[0]; return g.mix(q, c, col)
    for args in ring: c = spot(*args, c)
    c = g.mul(g.r(g.noise(60, 3), .5, .75, 0, .35), c, .6); cr = g.noise(1, 5, (11, 11, 46), 1.1); h = g.ma("ADD", g.ma("MULTIPLY", g.noise(170, 3), .45), g.ma("MULTIPLY", cr, 1.3)); v = g.n("TexVoronoi", {"Vector": g.n("VectorMath", {0: g.co, 1: g.n("TexNoise", {"Vector": g.co, "Scale": 9.}).outputs[1]}, operation="ADD").outputs[0], "Scale": 34}, feature="DISTANCE_TO_EDGE").outputs[0]; h = g.ma("ADD", h, g.ma("MULTIPLY", g.r(v, 0, .12), .55))
    for sd in (-1, 1):  # bags and crow's feet: rings that fade away from the eye
        d = g.n("VectorMath", {0: g.co, 1: (sd * eyec[0], eyec[1], eyec[2])}, operation="DISTANCE").outputs["Value"]; w = g.ma("MULTIPLY", g.ma("SINE", g.ma("ADD", g.ma("MULTIPLY", d, 330), g.ma("MULTIPLY", g.noise(12, 2), 5))), g.r(d, eyec[3] * 2.0, eyec[3] * 1.1)); h = g.ma("ADD", h, g.ma("MULTIPLY", w, .42 * old))
    c = g.mul(g.r(v, .05, 0, 0, .45), c, .62); g.bump(h, .42, .009); return g.done(c, g.r(g.noise(20, 3), .3, .7, .50, .72))

def furm(col, tip=1.7):
    """Strand colour: dark at the root, sunlit at the tip, every strand a little different."""
    k = "fur%s" % (col,)
    if k in MATS: return MATS[k]
    m = mat(k, col, .52, spec=.28); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; L = nt.links.new; h = N("ShaderNodeHairInfo")
    a = N("ShaderNodeMix"); a.data_type = "RGBA"; a.inputs[6].default_value = (*[c * .42 for c in col], 1); a.inputs[7].default_value = (*[min(1, c * tip) for c in col], 1); L(h.outputs["Intercept"], a.inputs[0])
    r = N("ShaderNodeMix"); r.data_type = "RGBA"; r.blend_type = "MULTIPLY"; r.inputs[0].default_value = 1; q = N("ShaderNodeMapRange"); q.inputs[3].default_value = .62; q.inputs[4].default_value = 1.2; L(h.outputs["Random"], q.inputs[0]); L(a.outputs[2], r.inputs[6]); cb = N("ShaderNodeCombineColor"); [L(q.outputs[0], cb.inputs[i]) for i in range(3)]; L(cb.outputs[0], r.inputs[7]); L(r.outputs[2], b.inputs["Base Color"]); return m

def fur(P, D, ln, m, parent, seed=0, r=.0030, K=7, clump=.50, ncl=None, sag=.35, curl=.006):
    """P roots, D directions (n,3), ln lengths.  Strands lean into shared clumps, so the coat looks shaggy, not fuzzy."""
    P, D = np.asarray(P, float), np.asarray(D, float); n = len(P); rs = np.random.RandomState(seed); D = D + rs.normal(0, .13, (n, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; ln = np.broadcast_to(ln, n) * rs.uniform(.62, 1.15, n) * np.where(rs.uniform(0, 1, n) < .10, 1.45, 1)
    ci = rs.choice(n, min(n, ncl or max(8, n // 34)), False); from scipy.spatial import cKDTree
    _, j = cKDTree(P[ci]).query(P); j = ci[j]; T = P[j] + D[j] * ln[j][:, None]; T0 = P + D * ln[:, None]; tip = T0 * (1 - clump) + (T + (P - P[j]) * .18) * clump; S = np.zeros((n, K, 3)); side = np.cross(D, (0, 0, 1.)); ph = rs.uniform(0, 6.28, n)
    for k in range(K):
        t = k / (K - 1); S[:, k] = P + (tip - P) * t + D * (ln * .16 * math.sin(t * pi))[:, None]; S[:, k, 2] -= sag * ln * t * t * .5; S[:, k] += side * (curl * t * np.sin(ph[j] + t * 8))[:, None]
    return strands(S, r, m, parent)

class Ape(Toon):
    forek = 1.
    def __init__(s, name, coat, skin, sock_=.09, hunch=(0, 0, 0), mous=0, old=1., pads=0., muzzle=.36, brow_=.06, furlen=1., headfur=1., tuft_=0., hl=.66, ring=(), beardln=.15, dens=1., **k):
        s.pp = (pads, muzzle, brow_); s.sock_ = sock_; s.hunch = hunch; s.mous = mous; s.coat = coat; s.fl = furlen; s.hfur = headfur; s.tuftk = tuft_; s.beardln = beardln; s.hl = hl; s.dens = dens; k.setdefault("style", None); base = mat("under%s" % (coat,), tuple(c * .55 for c in coat), .95, bump=(90, 1.), vary=.6, vscale=14); s._sk = (name, *skin, ring); e_ = k['eyes']; s.mw_ = k['mouth'][1]; s._ey = ((e_[0], -k['head'][1] * .92, e_[1], e_[2]), old)
        super().__init__(name, top=base, trous=base, nose=("ape", k.pop("nosek", 1.)), hair=coat, **k); s._coat()
    def hf(s, u):
        pads, mz, br = s.pp; e = Vector((u.x * s.W, u.y * s.D, u.z * s.H)); f = 0
        az = math.atan2(u.x, -u.y); el = math.asin(clamp(u.z, -1, 1)); a = abs(az)
        dx, dz = az / .78, (el + .50) / .50; d = (abs(dx) ** 2.6 + abs(dz) ** 2.6) ** (1 / 2.6); f += mz * math.exp(-d ** 3.2) * (1 - .10 * math.exp(-(az / .10) ** 2) * (el > -.62))
        f += br * math.exp(-((el - .40) / .15) ** 2) * math.exp(-(az / .80) ** 4)
        if pads:
            q = math.exp(-abs((a - 1.34) / (.24 if a > 1.34 else .36)) ** 2.0) * math.exp(-abs((el + .03) / .80) ** 2.4); f += pads * q * (1 + .07 * noise.noise(Vector((az * 4, el * 5, 3.)))) + .030 * math.exp(-((a - 1.30) / .10) ** 2) * q
        f -= s.sock_ * math.exp(-((el - .17) / .17) ** 2) * math.exp(-((a - .30) / .20) ** 2)
        return e * (1 + f)
    @property
    def skin(s): return s._skin
    @skin.setter
    def skin(s, v): n, a, b, c, ring = s._sk; s._skin = ape_skin(n, a, b, c, ring, *s._ey)
    def _face(s, F, eyes, eye, nose, mouth, ears, brow, lash, lipc):
        super()._face(F, eyes, eye, ("none", 1), mouth, ears, brow, lash, lipc); ns = nose[1]; G = s.head; ex, ez, ER = eyes; z = ez - ER * 1.55; dk = mat("nostril_ape", (.018, .010, .009), .7)
        F.append(ball(s._skin, 1, G, s.on(0, z + .004 * ns, -.010 * ns), (.35, 0, 0), (.026 * ns, .017 * ns, .040 * ns), n=26))
        for q in (-1, 1):
            c_ = s.on(q * .021 * ns, z - .016 * ns, -.004 * ns); F.append(ball(s._skin, 1, G, c_, (.2, q * .5, q * .35), (.0225 * ns, .0165 * ns, .0170 * ns), n=22)); F.append(ball(dk, 1, G, c_ + Vector((-q * .001, -.0115 * ns, -.0045 * ns)), (.45, q * .75, 0), (.0110 * ns, .0070 * ns, .0062 * ns), n=16))
    def _shoe(s, ft, sd, col, k, heel, r):
        """Bare grasping foot: long toes and a thumb."""
        sk = s._skin; L = [ball(sk, 1, ft, (0, -.055 * k, .042 * k), None, (.062 * k, .125 * k, .042 * k), n=24, fn=lambda p: Vector((p.x, p.y, max(p.z, -.93)))), ball(sk, 1, ft, (0, .02 * k, .065 * k), None, (.056 * k, .062 * k, .062 * k), n=18)]
        for i in range(4):
            x = (-.040 + i * .027) * k * sd; L.append(tube(sk, [(x, -.13 * k, .040 * k), (x * 1.15, -.185 * k, .036 * k), (x * 1.22, -.228 * k, .020 * k)], .0165 * k, ft, n=10, taper=lambda t: 1 - .15 * t)); L.append(ball(sk, .0145 * k, ft, (x * 1.22, -.228 * k, .020 * k), n=10))
        L += [tube(sk, [(-sd * .040 * k, -.045 * k, .036 * k), (-sd * .086 * k, -.095 * k, .030 * k), (-sd * .098 * k, -.140 * k, .022 * k)], .0195 * k, ft, n=10), ball(sk, .0185 * k, ft, (-sd * .098 * k, -.140 * k, .022 * k), n=10)]; join(L); rs = np.random.RandomState(s.seed + sd); a = rs.uniform(0, 6.28, 2000); P = np.stack([np.cos(a) * .060 * k, .02 * k + np.sin(a) * .066 * k, rs.uniform(.055, .115, 2000) * k], 1); fur(P, np.stack([np.cos(a) * .7, np.sin(a) * .7 - .1, -.7 + 0 * a], 1), .050 * k * min(1.2, s.fl), furm(s.coat), ft, 3, .0021)
    def _coat(s):
        m = furm(s.coat); q = s.fl; T = s.tor; rs = np.random.RandomState(s.seed); dn = s.dens
        # torso: long skirts of hair from the shoulders, thinner on the chest
        n = int(44000 * dn); a = rs.uniform(0, 2 * pi, n); z = rs.uniform(s.z0 + .01, s.z1 - .01, n); P = np.array([s.surf(x, y, .010) for x, y in zip(a, z)]); R = np.stack([np.cos(a), np.sin(a), 0 * a], 1); D = R * .55 + np.array([0, 0, -1.]); D[:, 2] += .55 * np.clip((s.z0 + .12 - z) / .12, 0, 1); ch = np.exp(-((a - 1.5 * pi) / .55) ** 2) * (z > .1); L = .155 * q * (1 - .30 * ch); fur(P, D, L, m, T, 1, .0021 if dn > 1.2 else .0025, 9, .32 if dn > 1.2 else .5)
        w = s.parts_h if hasattr(s, "parts_h") else None
        if w: n = int(7500 * dn); u = rs.normal(0, 1, (n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; u[:, 2] = -abs(u[:, 2]); sc = np.array(w.scale); P = u * sc + np.array(w.location); D = u * np.array([1, 1, .3]) + np.array([0, 0, -.7]); fur(P, D, .09 * q, m, s.hips, 2, .0029)
        def limbfur(o, r1, r2, L_, n, ln, back=0., hang=.0):
            cp = r1 / L_; t = rs.uniform(-cp * .98, 1.0, n); b = rs.uniform(0, 2 * pi, n); r = np.where(t < 0, r1 * np.sqrt(np.clip(1 - (t / cp) ** 2, 0, 1)), r1 + (r2 - r1) * np.clip(t, 0, 1)); P = np.stack([np.cos(b) * r, np.sin(b) * r, -t * L_], 1); D = np.stack([np.cos(b) * .52, np.sin(b) * .52 + back, -1 + .5 * np.clip(-t / cp, 0, 1)], 1);  fur(P, D, ln * (1 - (.55 if hang == 0 else hang) * np.clip((t - .60) / .40, 0, 1)), m, o, int(L_ * 1000), .0025, 9, .5)
        for k in "LR":
            u, f, _, _ = s.arms[k]; r0, r1 = s.ar; rm = (r0 + r1) / 2; limbfur(u, r0, rm, s.al[0], int(15000 * dn), .150 * q, .12); limbfur(f, rm, r1, s.al[1], int(15000 * dn), .135 * q * s.forek, .18, .80)
            th, sh, _, _ = s.legs[k]; limbfur(th, s.thr[0], s.thr[1], s.la, int(6500 * dn), .095 * q); limbfur(sh, s.thr[1], s.thr[1] * .92, s.la, int(5500 * dn), .075 * q)
            hd = s.arms[k][2]; sd = 1 if k == "L" else -1; n = 700; y = rs.uniform(-.040, .040, n); zz = rs.uniform(-.05, .02, n); P = np.stack([np.full(n, sd * .026), y, zz], 1) * 1.15 * s.hs; fur(P, np.stack([np.full(n, sd * .5), y * 4, np.full(n, -1.)], 1), .035 * s.hs, m, hd, 5, .0020)
        # head: crown swept up and forward, long sides behind the pads, beard; the face stays bare
        pads = s.pp[0]; P, D, L = [], [], []; n = int(20000 * dn * s.hfur)
        while len(P) < n:
            u = Vector(rs.normal(0, 1, 3)).normalized(); az = abs(math.atan2(u.x, -u.y)); el = math.asin(clamp(u.z, -1, 1)); lim = (1.62 if pads else 1.12); top = lerp(s.hl, .42, clamp(az / lim)) + .03 * math.sin(az * 9); bot = lerp(-.66, -.50, clamp(az / lim) ** 2)
            if az < lim and bot < el < top: continue
            p = s.hf(u) * 1.002; nr = u
            if p.z > s.hatz: continue
            if el < bot + .05 and az < 1.5: d = Vector((nr.x * .55, -.42, -1)); l = s.beardln * (1 - .35 * az)
            elif el > .45 or az < 1.0: e_ = ss(top - .02, top + .42, el) if az < 1.3 else 1; d = nr * lerp(.35, .75, e_) + Vector((nr.x * .7, .75, .30)); l = lerp(.052, .100, e_) * q
            else: d = Vector((nr.x * .75, .40, -.75)) + nr * .35; l = .125 * q
            P.append(p); D.append(d.normalized()); L.append(l)
        fur(P, D, np.array(L), m, s.head, 4, .0026, 8, .55)
        # beard from the chin and jaw, a thin ginger moustache at the corners of the mouth
        if s.beardln > .05:
            P, D, L = [], [], []; n = int(5200 * dn); W = s.W
            while len(P) < n:
                x = rs.uniform(-1.05, 1.05) * W; f_ = abs(x) / W; z_ = s.MZ - .050 * (1.0 + .3 * s.mw_) * (1 - f_ * .2) - rs.uniform(0, 1) ** 1.3 * .20 * s.H; p = s.on(x, z_, .001)
                if p.y > -.02: continue
                P.append(p); D.append((x / W * .55, -.38, -1.)); L.append(s.beardln * (1 - .35 * f_))
            fur(P, D, np.array(L), m, s.head, 14, .0025, 9, .5, sag=.1)
        if s.mous:
            n = 700; P, D = [], []
            for i in range(n): q = (-1, 1)[i % 2]; t = rs.uniform(0, 1); x = q * lerp(.35, 1.15, t) * .080 * s.mw_; z_ = s.MZ + .022 + rs.uniform(0, .030); P.append(s.on(x, z_, .001)); D.append((q * .9, -.35, -.75))
            fur(P, D, .055 * s.mous, m, s.head, 15, .0019, 7, .3)
        if s.tuftk:  # a mop that never lies down
            n = 2600; a = rs.uniform(0, 6.28, n); r = rs.uniform(0, 1, n) ** .5 * .40; P = [s.hf(Vector((math.sin(b) * x, -.18 + .5 * math.cos(b) * x, .95)).normalized()) for b, x in zip(a, r)]; D = np.stack([np.sin(a) * r * 3.4, -.25 + np.cos(a) * r * 2.0, 1.0 + 0 * a], 1); fur(P, D, .150 * s.tuftk, m, s.head, 9, .0024, 9, .75, 13, .55, .018)
        v, f = s.hv, s.hfaces; b0 = mat("under%s" % (s.coat,)); keep = []
        def isfur(p):
            u = Vector((p.x / s.W, p.y / s.D, p.z / s.H)).normalized(); az = abs(math.atan2(u.x, -u.y)); el = math.asin(clamp(u.z, -1, 1)); lim = 1.66 if pads else 1.16; return not (az < lim and lerp(-.72, -.54, clamp(az / lim) ** 2) < el < lerp(s.hl + .02, .46, clamp(az / lim)))
        mesh("cap", [p * 1.004 for p in v], [g for g in f if all(isfur(v[i]) for i in g)], b0, True, s.head)
    def _hair(s, *a): return None
    def pose(s, nod=(0, 0, 0), **k):
        for q, sd in (("L", 1), ("R", -1)):
            if k.get(q) is None: k[q] = (sd * (s.wide - .01), -.08, s.shz - sum(s.al) * .80)  # knuckles stay off the ground
        super().pose(nod=tuple(a + b for a, b in zip(nod, s.hunch)), **k)

def ken():
    c = (.47, .135, .026); sk = ((.185, .092, .058), (.3, .2, .15), (.09, .055, .045)); W, D, H = .245, .275, .345
    ring = [((0, -.42, -.17), (.27, .26, .19), .85, (.38, .20, .125)), ((.075, -.27, .065), (.085, .13, .075), .8, (.40, .245, .175)), ((-.075, -.27, .065), (.085, .13, .075), .8, (.40, .245, .175)), ((.40, -.12, -.02), (.19, .30, .40), .8, (.105, .055, .038)), ((-.40, -.12, -.02), (.19, .30, .40), .8, (.105, .055, .038))]
    return Ape("ken", c, sk, tone=(.17, .105, .085), blush=0, sock_=.10, hunch=(0, -.17, -.085), mous=0, pads=.98, muzzle=.60, brow_=.10, furlen=1.42, hl=.70, ring=ring, beardln=.23, head=(W, D, H), eyes=(.078, .062, .052), eye=(.17, .062, .018, .46), lids=.46, mouth=(-.66, 1.75), ears=0, brow=(.62, (.25, .068, .014)), nosek=1.40,
        body=((-.20, .40, .35), (.0, .500, .440), (.20, .510, .430), (.40, .455, .350), (.54, .350, .260), (.64, .220, .190)), belly=.05, leg=.50, hip=(.20, .2), th=(.165, .130), foot=1.55, sh=(.415, .455), arm=(.435, .400), ar=(.135, .105), hand=1.62, neck=.17, seed=11, hc=.64 + .155)
def vicki():
    c = (.165, .040, .017); sk = ((.17, .096, .070), (.30, .18, .13), (.12, .07, .06)); ring = [((0, -.34, -.14), (.17, .22, .13), .85, (.40, .24, .165)), ((.066, -.25, .06), (.075, .12, .07), .8, (.46, .285, .20)), ((-.066, -.25, .06), (.075, .12, .07), .8, (.46, .285, .20))]
    return Ape("vicki", c, sk, tone=(.24, .15, .12), blush=0, sock_=.07, hunch=(0, -.09, -.035), old=.5, pads=0, muzzle=.52, brow_=.07, furlen=1.05, hl=.66, ring=ring, beardln=.095, dens=.75, head=(.190, .235, .285), eyes=(.070, .060, .057), eye=(.40, .165, .030, .60), lids=.10, mouth=(-.64, 1.15), ears=.65, brow=(.55, (.10, .024, .010)), nosek=1.0,
        body=((-.16, .205, .185), (.0, .245, .225), (.16, .235, .205), (.34, .215, .168), (.46, .170, .135), (.53, .105, .105)), belly=.02, leg=.42, hip=(.105, .2), th=(.105, .082), foot=1.10, sh=(.225, .395), arm=(.330, .310), ar=(.082, .064), hand=1.18, neck=.095, seed=23, hc=.53 + .165)
def youngken():
    c = (.56, .185, .038); sk = ((.33, .19, .135), (.62, .42, .32), (.2, .12, .1)); ring = [((0, -.30, -.11), (.15, .20, .12), .9, (.74, .48, .37)), ((.078, -.22, .045), (.095, .14, .095), .9, (.78, .53, .41)), ((-.078, -.22, .045), (.095, .14, .095), .9, (.78, .53, .41))]
    return Ape("youngken", c, sk, tone=(.52, .31, .25), blush=0, sock_=.05, hunch=(0, -.03, -.01), old=.15, pads=0, muzzle=.36, brow_=.02, furlen=.75, hl=.62, ring=ring, tuft_=1.15, beardln=.03, dens=.6, head=(.215, .225, .240), eyes=(.080, .040, .070), eye=(.26, .10, .024, .92), lids=.0, mouth=(-.60, 1.0), ears=1.0, brow=(.5, (.36, .10, .02)), nosek=.82,
        body=((-.11, .145, .130), (.0, .170, .155), (.12, .162, .145), (.24, .135, .112), (.31, .085, .080)), belly=.02, leg=.27, hip=(.068, .1), th=(.064, .050), foot=.66, sh=(.128, .225), arm=(.185, .175), ar=(.048, .038), hand=.74, neck=.055, seed=37, hc=.31 + .150)
