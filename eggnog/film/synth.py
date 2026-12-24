"""Rebuild every frame (24 fps, 1080x1920) from the rendered frames and their exact motion vectors.
python synth.py <shot>   ../out/frames/<shot>/####.{png,exr} -> ../out/full/<shot>/####.jpg
In-between frame f+1 is warped from f (next-vector) and f+2 (previous-vector); motion blur comes from the same vectors."""
import sys, os, glob, numpy as np, OpenEXR, cv2
from numba import njit, prange
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920

def load(p):
    c = cv2.imread(p + ".png", cv2.IMREAD_UNCHANGED)[..., :3].astype(np.float32) / 65535
    ch = {k: v for q in OpenEXR.File(p + ".exr", separate_channels=True).parts for k, v in q.channels.items()}
    g = lambda n: np.asarray(ch["ViewLayer." + n].pixels, np.float32)
    k = W / c.shape[1]; h, w = c.shape[:2]
    c = cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    # Blender's Vector pass: XY towards the previous frame, ZW towards the next, y up
    up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_NEAREST)
    v = [up(g("Vector." + n)) * k for n in "XYZW"]; z = up(np.minimum(g("Depth.Z"), 1e4))
    return c, z, np.stack([v[0], -v[1]], -1) * SP, np.stack([v[2], -v[3]], -1) * SN

SP, SN = 1.0, -1.0   # signs measured by selftest()

@njit(parallel=False, cache=True)
def splat(z, v, tau):
    """Move the motion field itself to time tau (z-tested). Returns field, depth."""
    H, W = z.shape; oz = np.full((H, W), 1e9, np.float32); ov = np.zeros((H, W, 2), np.float32)
    for y in range(H):
        for x in range(W):
            tx = x + v[y, x, 0] * tau; ty = y + v[y, x, 1] * tau; ix = int(np.floor(tx)); iy = int(np.floor(ty))
            for dy in (0, 1):
                for dx in (0, 1):
                    a, b = ix + dx, iy + dy
                    if 0 <= a < W and 0 <= b < H and z[y, x] < oz[b, a] - 1e-3: oz[b, a] = z[y, x]; ov[b, a] = v[y, x]
    return ov, oz

GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def warp(c, z, v, tau):
    f, d = splat(z, v, tau)
    im = cv2.remap(c, GX - f[..., 0] * tau, GY - f[..., 1] * tau, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    inside = (GX - f[..., 0] * tau > -2) & (GX - f[..., 0] * tau < W + 1) & (GY - f[..., 1] * tau > -2) & (GY - f[..., 1] * tau < H + 1)
    return im, d, (d < 1e8) & inside, f

def between(A, B):
    """Frame halfway between A (time 0) and B (time 2)."""
    ia, da, ka, fa = warp(A[0], A[1], A[3], 1.0); ib, db, kb, fb = warp(B[0], B[1], B[2], 1.0)
    near = lambda a, b: a < b * .985 - .01
    wa, wb = ka.astype(np.float32), kb.astype(np.float32)
    both = ka & kb; wa[both & near(db, da)] = 0; wb[both & near(da, db)] = 0      # something in front wins
    wa = cv2.GaussianBlur(wa, (0, 0), 1.1) * ka; wb = cv2.GaussianBlur(wb, (0, 0), 1.1) * kb; s = wa + wb
    none = s < 1e-3; m = (wa[..., None] * ia + wb[..., None] * ib) / np.maximum(s, 1e-3)[..., None]
    if none.any(): m = np.where(none[..., None], .5 * (A[0] + B[0]), m)
    useA = (wa >= wb)[..., None]; nxt = np.where(useA, fa, -fb); d = np.where(useA[..., 0], da, db)
    d = np.where(d > 1e8, 1e4, d)
    return m.astype(np.float32), d.astype(np.float32), (-nxt).astype(np.float32), nxt.astype(np.float32)

def blur(F, shutter=.45, n=6):
    c, z, vp, vn = F; sp = np.sqrt((vn ** 2).sum(-1))
    if np.percentile(sp, 99.7) * shutter < 1.5: return c
    n = int(np.clip(np.percentile(sp, 99.7) * shutter / 3.5, 6, 18))
    lin = np.clip(c, 0, 1) ** 2.2; acc = np.zeros_like(c); wt = np.zeros(c.shape[:2], np.float32)
    for t in np.linspace(-.5, .5, n) * shutter:
        im, d, k, _ = warp(lin, z, vn, float(t)); acc += im * k[..., None]; wt += k
    miss = wt < .5; r = acc / np.maximum(wt, 1)[..., None]; r[miss] = lin[miss]
    return np.clip(r, 0, None) ** (1 / 2.2)

def selftest(shot):
    """Find vector signs by checking which warp reproduces the neighbour."""
    global SP, SN
    fs = sorted(glob.glob(f"{SRC}/{shot}/*.exr"))[4:7]; SP = SN = 1.0; A, B = load(fs[0][:-4]), load(fs[1][:-4]); r = {}
    for s in (1, -1):
        ia, _, ka, _ = warp(A[0], A[1], A[3] * s, 2.0); r["next", s] = float(np.abs(ia - B[0])[ka].mean())
        ib, _, kb, _ = warp(B[0], B[1], B[2] * s, 2.0); r["prev", s] = float(np.abs(ib - A[0])[kb].mean())
    print(r, "still", float(np.abs(A[0] - B[0]).mean()))

SRC = os.environ.get("SRC", os.path.join(HERE, "../out/frames")); DST = os.environ.get("DST", os.path.join(HERE, "../out/full"))
if __name__ == "__main__":
    if sys.argv[1] == "test": selftest(sys.argv[2]); sys.exit()
    for shot in sys.argv[1:]:
        fs = [int(os.path.basename(p)[:-4]) for p in sorted(glob.glob(f"{SRC}/{shot}/*.exr"))]; o = f"{DST}/{shot}"; os.makedirs(o, exist_ok=True); prev = None
        save = lambda f, im: cv2.imwrite(f"{o}/{f:04d}.jpg", (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97])
        for i, f in enumerate(fs):
            cur = load(f"{SRC}/{shot}/{f:04d}"); save(f, blur(cur))
            if prev is not None and f - fs[i - 1] == 2: save(f - 1, blur(between(prev, cur)))
            prev = cur
        print(shot, len(fs), flush=True)
