"""One-piece sleeves, trousers and bare arms: a single tube that bends through the elbow or knee, with folds gathering inside the bend.
The pattern is glued to the tube (attribute 'pa'), so it never tears, slides or bursts at a joint."""
from sets2 import *
def flexmat(m0, n):
    """The same cloth, but its stripes follow the tube instead of object space."""
    key = m0.name + "_fx%d" % n
    if key in MATS: return MATS[key]
    g = NG(key, .88, sheen=.45); a = g.n("Attribute"); a.attribute_name = "pa"; g.co = a.outputs["Vector"]; v = g.n("SeparateXYZ", {0: g.co}).outputs; an = g.ma("ARCTAN2", v[0], v[1]); uv = g.n("CombineXYZ", {0: g.ma("MULTIPLY", v[0], .07), 1: g.ma("MULTIPLY", v[1], .07), 2: v[2]}).outputs[0]; wob = g.ma("MULTIPLY", g.ma("SUBTRACT", g.noise(9, 2, None, 0, uv), .5), .10); s = g.ma("COSINE", g.ma("MULTIPLY", g.ma("ADD", an, wob), n)); A, B, P = (.33, .52, .78), (.035, .085, .27), (.80, .84, .86)
    c = g.mix(g.r(g.noise(4, 4, None, 0, uv), .35, .7), A, tuple(x * .78 for x in A)); c = g.mix(g.r(s, .30, .42), c, B); c = g.mix(g.r(s, -.90, -.95), c, P); w = g.ma("ADD", g.noise(1, 1, (480, 480, 60), 0, uv), g.noise(1, 1, (60, 60, 480), 0, uv)); c = g.mul(g.r(w, .8, 1.2, .55, 0), c, .55); g.bump(g.ma("ADD", g.ma("MULTIPLY", w, .8), g.ma("MULTIPLY", g.noise(13, 3, None, 0, uv), 1.6)), .55, .008); MATS[key] = g.done(c); return MATS[key]
class Flex:
    NU, NV = 40, 64
    def __init__(s, parent, m, prof, amp=.006, seed=0, ref=(0, 1, 0), cap=True):
        """prof: [(0..1 along the limb, radius)]; amp: depth of the folds."""
        s.prof = PchipInterpolator([p[0] for p in prof], [p[1] for p in prof]); s.amp, s.seed, s.ref, s.cap = amp, seed, Vector(ref), cap; n = s.NU * s.NV; F = grid_faces(s.NU, s.NV) + [tuple(range(s.NU))[::-1], tuple(range(n - s.NU, n))]; s.o = mesh("flex", [(0, 0, 0)] * n, F, m, True, parent); A = np.linspace(0, 2 * pi, s.NU + 1)[:-1]; s.A = A; T = np.linspace(0, 1, s.NV); s.T = T; a = s.o.data.attributes.new("pa", "FLOAT_VECTOR", "POINT"); pa = np.zeros((s.NV, s.NU, 3), np.float32); pa[..., 0] = np.sin(A)[None]; pa[..., 1] = -np.cos(A)[None]; pa[..., 2] = T[:, None] * .6 + seed; a.data.foreach_set("vector", pa.ravel())
        s.W = np.array([[noise.noise(Vector((math.cos(q) * 1.3 + seed, math.sin(q) * 1.3, t * 9))) + .6 * noise.noise(Vector((math.cos(q) * 2.4, math.sin(q) * 2.4 + seed, t * 21))) for q in A] for t in T])
    def set(s, S, E, H, c=.11):
        """Shoulder, elbow, wrist in the parent's space."""
        S, E, H = (np.array(tuple(x)) for x in (S, E, H)); L1, L2 = np.linalg.norm(E - S), np.linalg.norm(H - E); d1, d2 = (E - S) / L1, (H - E) / L2; c = min(c, L1 * .8, L2 * .8); bend = math.acos(clamp(float(d1 @ d2), -1, 1)); L = L1 + L2; P = []; r0 = float(s.prof(0)); dome = r0 * .95 if s.cap else 0.
        for t in s.T:
            q = -dome + t * (L + dome)
            if q < L1 - c: P.append(S + d1 * q)
            elif q > L1 + c: P.append(E + d2 * (q - L1))
            else: k = (q - L1 + c) / (2 * c); P.append((1 - k) ** 2 * (E - d1 * c) + 2 * k * (1 - k) * E + k * k * (E + d2 * c))
        P = np.array(P); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; n0 = np.array(tuple(s.ref)); n0 = n0 - D[0] * (n0 @ D[0]); n0 /= np.linalg.norm(n0); N_ = [n0]
        for i in range(1, s.NV): v = N_[-1] - D[i] * (N_[-1] @ D[i]); N_.append(v / np.linalg.norm(v))
        N_ = np.array(N_); B = np.cross(D, N_); q = -dome + s.T * (L + dome); R = s.prof(np.clip(q / L, 0, 1)); R = np.where(q < 0, r0 * np.sqrt(np.clip(1 - (q / max(dome, 1e-6)) ** 2, .0004, 1)), R); inn = d2 - d1; ni = np.linalg.norm(inn); inn = inn / ni if ni > 1e-5 else inn * 0; dirs = N_[:, None] * np.cos(s.A)[None, :, None] + B[:, None] * np.sin(s.A)[None, :, None]; side = dirs @ inn; near = np.exp(-((q - L1) / .085) ** 2)[:, None]; ends = (np.exp(-((q - L) / .07) ** 2) + .6 * np.exp(-((q - .05) / .09) ** 2))[:, None]
        w = s.amp * (s.W * (.45 + .9 * ends + .7 * near) + bend * .55 * near * np.clip(side + .25, 0, 1) * np.sin(q * 2 * pi / .034)[:, None] - bend * .9 * near * np.clip(side, 0, 1)) + .006 * bend * near * np.clip(-side, 0, 1); rr = (R[:, None] + w)[..., None]; V = P[:, None] + dirs * rr; s.o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); s.o.data.update()
def stub(o):
    """Empty the old two-piece segment; its children (hand, cuff) stay where they are."""
    o.data = mesh("stub", [(0, 0, 0), (1e-5, 0, 0), (0, 1e-5, 0)], [(0, 1, 2)]).data
def onepiece(c, arm_m, leg_m=None, amp=.006, legs=True, r=None):
    """Give a Toon one-piece limbs and keep them in step with every pose."""
    a0, a1 = c.ar; k = r or 1.; c.flexA, c.flexL = {}, {}
    for q, sd in (("L", 1), ("R", -1)):
        u, o, h, S = c.arms[q]; c.flexA[q] = Flex(c.tor, arm_m, ((0, a0 * k), (.25, lerp(a0, a1, .22) * k), (.5, (a0 + a1) / 2 * .97 * k), (.8, a1 * 1.0 * k), (1., a1 * (1.05 if amp > .002 else .80) * k)), amp, c.seed + sd); stub(u); stub(o)
        if legs: t_, s_, ft, H = c.legs[q]; t0, t1 = c.thr; c.flexL[q] = Flex(c.root, leg_m or arm_m, ((0, t0), (.5, t1 * 1.02), (.8, t1 * .97), (1., t1 * 1.10)), amp * 1.1, c.seed + 3 * sd); stub(t_); stub(s_)
    old = c.pose
    def pose(*a, **k_):
        old(*a, **k_)
        for q in "LR":
            u, o, h, S = c.arms[q]; c.flexA[q].set(u.location, o.location, o.location + o.rotation_quaternion @ Vector((0, 0, -c.al[1] + .004)))
            if legs: t_, s_, ft, H = c.legs[q]; c.flexL[q].set(t_.location, s_.location, s_.location + s_.rotation_quaternion @ Vector((0, 0, -c.la + .005)), .13)
    c.pose = pose; c.pose(); return c
