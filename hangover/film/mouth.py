"""A mouth that really opens: the jaw swings down and takes the chin with it, lips roll over an edge, and there is a throat, gums, teeth and a tongue behind them."""
from flex import *
class Gape:
    NA, TT = 72, np.array([0, .02, .045, .075, .105, .135, .16, .19, .24, .30, .37, .45, .54, .64, .74, .84, .93, 1.])
    def __init__(s, c):
        s.c = c; MZ = s.MZ = c.MZ; f = c.face; s.A = f.data; n = len(s.A.vertices); V = np.empty(n * 3); s.A.vertices.foreach_get("co", V); s.V0 = V.reshape(-1, 3); s.B = s.A.copy(); import bmesh
        bm = bmesh.new(); bm.from_mesh(s.B); bm.verts.ensure_lookup_table(); ins = lambda v: v.co.y < 0 and (v.co.x / .070) ** 2 + ((v.co.z - MZ) / (.022 if v.co.z > MZ else .080)) ** 2 < 1; bmesh.ops.delete(bm, geom=[q for q in bm.faces if all(ins(v) for v in q.verts)], context="FACES_ONLY"); bm.to_mesh(s.B); bm.free(); s.nv = len(s.B.vertices); assert s.nv == n; e_ = np.sqrt((s.V0[:, 0] / .118) ** 2 + ((s.V0[:, 2] - MZ) / np.where(s.V0[:, 2] > MZ, .040, .122)) ** 2); q_ = np.clip((.97 - e_) / .20, 0, 1); s.sink = q_ * q_ * (3 - 2 * q_) * (s.V0[:, 1] < -.02) * .0075
        s.an = np.linspace(0, 2 * pi, s.NA + 1)[:-1]; ca, sa = np.cos(s.an), np.sin(s.an); s.ca, s.sa = ca, sa; sq = lambda v, p: np.sign(v) * np.abs(v) ** p; I = np.stack([.044 * ca, MZ + .0035 * sa], 1); O = np.stack([.118 * sq(ca, .9), MZ + np.where(sa > 0, .040, .122) * sq(sa, .9)], 1); s.I = I; s.Q = I[None] * (1 - s.TT[:, None, None]) + O[None] * s.TT[:, None, None]; s.P = np.array([[tuple(c.on(float(x), float(z), .0)) for x, z in r] for r in s.Q]); s.N = np.zeros_like(s.P)
        for i, r in enumerate(s.Q):
            for j, (x, z) in enumerate(r): h = c.bvh.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0))); m = h[1] if h[0] is not None else Vector((0, -1, 0)); s.N[i, j] = tuple(m if m.y < 0 else -m)
        NR = s.NR = 9; rows = NR + len(s.TT); F = grid_faces(s.NA, rows); F.append(tuple(range(s.NA))); gum = NG("mouthwall", .30, coat=.55); y = gum.r(gum.x(1), -.20, -.09); cw = gum.mix(y, (.42, .060, .055), (.060, .006, .008)); gum.bump(gum.noise(60, 3), .25, .004); gm = gum.done(cw)
        tn = c.tone; lip = NG("lipreal%s" % c.name, .36, coat=.15, sss=.1); lc = lip.mix(lip.r(lip.noise(50, 3), .35, .7), tuple(a * b for a, b in zip(tn, (.90, .50, .47))), tuple(a * b for a, b in zip(tn, (.78, .38, .36)))); lip.bump(lip.noise(1, 2, (420, 60, 60)), .22, .003); lm = lip.done(lc)
        s.o = mesh("gape", [(0, 0, 0)] * (s.NA * rows), F, c.skin, True, c.head); s.o.data.materials.append(lm); s.o.data.materials.append(gm)
        for p in s.o.data.polygons: r = p.index // s.NA if p.index < s.NA * (rows - 1) else 0; p.material_index = 2 if r < NR - 1 or p.index >= s.NA * (rows - 1) else 1 if r < NR + 5 else 0
        en = mat("enamel", (.84, .80, .70), .16, coat=.7, sss=.12); g2 = mat("gumline", (.50, .11, .10), .30, coat=.5)
        def teeth(n, h, w, up):
            L = []
            for i in range(n):
                u = (i + .5) / n * 2 - 1; x = w * math.sin(u * 1.25) / math.sin(1.25); y = .030 * (1 - math.cos(u * 1.25)) / (1 - math.cos(1.25)); hh = h * (1. if abs(u) < .35 else .86); L.append(ball(en, 1, None, (x, y, (-.5 if up else .5) * hh), (0, 0, u * 1.0), (w * 1.18 / n * (1.12 if abs(u) < .28 else .95), .0058, hh * .62), n=18, fn=lambda p: Vector((math.copysign(abs(p.x) ** .55, p.x), math.copysign(abs(p.y) ** .7, p.y), math.copysign(abs(p.z) ** .6, p.z)))))
            A = np.linspace(-1.35, 1.35, 26); L.append(tube(g2, [(w * math.sin(a) / math.sin(1.25), .030 * (1 - math.cos(a)) / (1 - math.cos(1.25)) + .002, .003 if up else -.003) for a in A], .0085, n=10)); j = anim(join(L)); j.parent = c.head; return j
        s.tu, s.tl = teeth(10, .021, .045, True), teeth(10, .013, .037, False); tg = NG("tongue3", .28, coat=.5, sss=.15); cc = tg.mix(tg.r(tg.noise(40, 3), .35, .7), (.66, .17, .16), (.50, .095, .10)); tg.bump(tg.noise(260, 2), .35, .003); s.tong = anim(ball(tg.done(cc), 1, c.head, n=40, fn=lambda p: Vector((p.x * (1 - .25 * max(0, -p.y)), p.y, p.z * (.55 if p.z < 0 else 1.) - .30 * math.exp(-(p.x / .16) ** 2) * max(0, p.z))))); s.uv = anim(ball(mat("uvula", (.48, .07, .07), .3, coat=.5), 1, c.head, None, None, (.0055, .0055, .012), n=16))
        old = c.pose
        def pose(*a, gape=None, **k):
            """gape = (half width, height above the lip line, depth below it, jaw swing) in metres, or None for the painted mouths."""
            if gape: k["mouth"] = "none"
            old(*a, **k); s.set(gape)
        c.pose = pose; c.gape = s; s.set(None)
    def jaw(s, P, d):
        """How the swinging jaw carries a point of the face."""
        z = P[..., 2]; k = np.clip((s.MZ + .004 - z) / .060, 0, 1); k = k * k * (3 - 2 * k); b = np.clip((.11 - P[..., 1]) / .22, 0, 1); b = b * b * (3 - 2 * b); k = k * b; D = np.zeros_like(P); D[..., 2] = -d * k; D[..., 1] = .42 * d * k; D[..., 0] = -P[..., 0] * .9 * d * k * np.clip(np.abs(P[..., 0]) / .15, 0, 1); return D
    def set(s, g):
        on = bool(g); s.c.face.data = s.B if on else s.A
        for o in (s.o, s.tu, s.tl, s.tong, s.uv): o.scale = (1, 1, 1) if on else (0, 0, 0)
        if not on: return
        W, U, D, J = g; V = s.V0 + s.jaw(s.V0, J); V[:, 1] += s.sink; s.B.vertices.foreach_set("co", V.astype(np.float32).ravel()); s.B.update(); T = s.TT; ca, sa = s.ca, s.sa; P = s.P + s.jaw(s.P, J); E = np.stack([W * ca * (1 + .10 * np.maximum(0, -sa)), s.MZ + np.where(sa > 0, U, D) * np.sign(sa) * np.where(sa > 0, np.abs(sa) ** 1.0, np.abs(sa) ** .92)], 1); d = E - (s.I + np.stack([0 * sa, -J * np.clip((.004 - .0035 * sa) / .06, 0, 1) ** 2 * 3], 1)); w = (1 - T) ** 1.22; P[..., 0] += w[:, None] * d[:, 0]; P[..., 2] += w[:, None] * d[:, 1]; P[..., 1] += w[:, None] * np.maximum(0, -sa) * .30 * max(0, D - J)
        roll = np.where(T < .16, np.sin(np.clip(T / .16 * .88 + .12, 0, 1) * pi) ** .75, 0.); lipk = .0115 * (.45 + .55 * np.abs(sa) ** .7) * np.where(sa > 0, .85, 1.1); P += s.N * (roll[:, None] * lipk)[..., None]; P += s.N * (.0009 * np.sin(np.clip(T, 0, 1) * pi) ** .3)[:, None, None]
        b = P[0]; cen = b.mean(0); R = []
        for j in range(s.NR, 0, -1): t = j / s.NR; q = cen + (b - cen) * (1 + .16 * math.sin(t * pi) - .50 * t ** 3); q[:, 1] = b[:, 1] * (1 - t) + (cen[1]) * t + .125 * t ** .9; R.append(q)
        X = np.concatenate([np.array(R), P]); s.o.data.vertices.foreach_set("co", X.astype(np.float32).ravel()); s.o.data.update(); top, bot = b[np.argmax(sa)], b[np.argmin(sa)]; kw = W / .060; op = min(1., D / .085); s.tu.location = (0, top[1] + .014, top[2] + .004 - .006 * (1 - op)); s.tl.location = (0, bot[1] + .016, bot[2] - .003 - .008 * (1 - op)); s.tu.scale = (kw, 1, 1); s.tl.scale = (kw, 1, 1); s.tong.location = (0, bot[1] + .058, bot[2] + .012 + .006 * op); s.tong.rotation_euler = (-.30 * op, 0, 0); s.tong.scale = (.036 * kw, .048, .021); s.uv.scale = (.0055, .0055, .012); s.uv.location = (0, top[1] + .098, top[2] - .014)
