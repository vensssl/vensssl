"""Steam and smoke: real little clouds, ray-marched once with self-shadowing into pictures, then flown as many overlapping soft cards."""
from loco import *
TEXS = os.path.join(HERE, "../tex/smoke")
def bake(n=10, N=128, out=TEXS):
    from scipy.ndimage import gaussian_filter, map_coordinates; from PIL import Image
    os.makedirs(out, exist_ok=True); ax = np.linspace(-1, 1, N); X, Y, Z = np.meshgrid(ax, ax, ax, indexing="ij")  # x right, y away, z up
    for i in range(n):
        if os.path.exists(f"{out}/{i}.png"): continue
        rs = np.random.RandomState(i + 40)
        def fbm(o):
            f = np.zeros((N, N, N), np.float32)
            for k in range(6): c = 3 * 2 ** k + 1; c = min(c, N); g = rs.normal(0, 1, (c, c, c)).astype(np.float32); s = np.linspace(0, c - 1.001, N); f += map_coordinates(g, np.meshgrid(s, s, s, indexing="ij"), order=1 if k > 2 else 2, mode="nearest") * .5 ** (k * o)
            return f
        f = fbm(.92); f /= f.std(); blobs = np.full((N, N, N), -9., np.float32)
        for _ in range(13): c = rs.normal(0, .26, 3); r = rs.uniform(.20, .42); blobs = np.maximum(blobs, 1 - np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2) / r)
        R = np.sqrt(X * X + Y * Y + Z * Z); d = np.clip(blobs * 1.6 + .50 * f - .10, 0, 1) * np.clip((1 - R) * 4, 0, 1); d = gaussian_filter(d, .7); sg = 15. / N
        T1 = np.exp(-np.cumsum(d[:, :, ::-1], 2)[:, :, ::-1] * sg * .9); T2 = np.exp(-np.cumsum(d, 0) * sg * .9); L = .50 * T1 + .62 * T2; V = np.exp(-(np.cumsum(d, 1) - d) * sg * 1.5); a = 1 - np.exp(-d * sg * 1.5); w = V * a; A = w.sum(1); lit = (w * L).sum(1) / np.maximum(A, 1e-4); edge = np.clip(A * 1.02, 0, 1)
        img = np.stack([np.clip(lit, 0, 1), np.clip((w * T1).sum(1) / np.maximum(A, 1e-4), 0, 1), np.zeros_like(A), edge], -1).transpose(1, 0, 2)[::-1]; Image.fromarray((img * 255).astype(np.uint8), "RGBA").resize((256, 256), Image.BICUBIC).save(f"{out}/{i}.png")
        if i < 5: k = np.exp(-(X[:, 0] ** 2 + Z[:, 0] ** 2) * 3.2).T; g = gaussian_filter(edge.T[::-1], 5) * .55 + edge.T[::-1] * .45; m = np.stack([img[..., 0] * .5 + .35, img[..., 1], img[..., 2], np.clip(g * k * .9, 0, 1)], -1); Image.fromarray((m * 255).astype(np.uint8), "RGBA").resize((256, 256), Image.BICUBIC).save(f"{out}/w{i}.png")
def cardm(i, sun, sky, k):
    key = f"card{i}{sun}{sky}{k}"
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; im = bpy.data.images.load(f"{TEXS}/{i}.png", check_existing=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; t = N("ShaderNodeTexImage"); t.image = im; t.extension = "CLIP"; sp = N("ShaderNodeSeparateColor"); L(t.outputs[0], sp.inputs[0]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = (*sky, 1); x.inputs[7].default_value = (*sun, 1); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .10; r.inputs[2].default_value = .95; L(sp.outputs[0], r.inputs[0]); L(r.outputs[0], x.inputs[0]); oi = N("ShaderNodeObjectInfo"); mu = N("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; L(x.outputs[2], mu.inputs[6]); L(oi.outputs["Color"], mu.inputs[7]); e = N("ShaderNodeEmission"); e.inputs[1].default_value = k; L(mu.outputs[2], e.inputs[0]); a = N("ShaderNodeMath"); a.operation = "MULTIPLY"; L(t.outputs[1], a.inputs[0]); L(oi.outputs["Alpha"], a.inputs[1]); tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); L(a.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); o = N("ShaderNodeOutputMaterial"); L(mx.outputs[0], o.inputs[0]); MATS[key] = m; return m
CARDS = []
class Steam:
    """n cards.  src(b) -> (position, velocity) of the nozzle at birth time b; rate per second; every card lives `life`, swells from r0 to r1, drifts with the wind and thins out."""
    def __init__(s, n, src, rate=14., life=1.8, r0=.16, r1=.95, rise=.9, wind_=(.5, .2, 0), drag=2.2, a=.75, tint=(1, 1, 1), sun=(1., .80, .54), sky=(.20, .20, .27), k=1.25, seed=0, wisp=False, on=None, jit=.10, near=1.):
        s.__dict__.update(src=src, rate=rate, life=life, r0=r0, r1=r1, rise=rise, w=Vector(wind_), drag=drag, a=a, tint=tint, on=on, jit=jit, near=near); rs = random.Random(seed); s.o = []; s.n = n; s.seed = seed; bake()
        for i in range(n):
            o = mesh("card", [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)], cardm(i % 10 if not wisp else 'w%d' % (i % 5), sun, sky, k), False); uv = o.data.uv_layers.new(name="u"); [setattr(uv.data[j], "uv", q) for j, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; ghost(o); anim(o); o.rotation_mode = "QUATERNION"; CARDS.append(o); s.o.append(o)
    def __call__(s, t, cam):
        cq = cam.o.rotation_quaternion @ Quaternion((1, 0, 0), -pi / 2)
        k0 = math.floor(t * s.rate)
        for i, o in enumerate(s.o):
            j = k0 - ((k0 - i) % s.n); b = j / s.rate; r = random.Random(j * 131 + s.seed); b += r.uniform(0, .6) / s.rate; u = (t - b) / (s.life * r.uniform(.75, 1.15)); g = s.on(b) if s.on else 1.
            if not 0 < u < 1 or g <= 0: o.scale = (0, 0, 0); o.location = (0, 0, -9); o.color = (1, 1, 1, 0); continue
            p, v = s.src(b); age = t - b; tr = (1 - math.exp(-s.drag * age)) / s.drag; q = Vector(p) + Vector(v) * tr + s.w * (age - tr) + Vector((0, 0, s.rise * (age ** .85) * .8)) + Vector([r.gauss(0, 1) for _ in range(3)]) * s.jit * (1 + 3.2 * u); sz = lerp(s.r0, s.r1, u ** .62) * r.uniform(.78, 1.28); al = s.a * g * ss(0, .06, u) * (1 - ss(.35, 1., u)) ** 1.1; c = r.uniform(.90, 1.06)
            if s.near != 1.: C = cam.o.location; q = C + (q - C) * s.near; sz *= s.near  # same size on screen, but clear of whatever stands behind it
            o.location = q; o.rotation_quaternion = cq @ Quaternion((0, 1, 0), r.uniform(-.55, .55) + r.uniform(-.35, .35) * age); f = -1 if False else 1; o.scale = (sz * f, sz, sz); o.color = (s.tint[0] * c, s.tint[1] * c, s.tint[2] * c, al)
