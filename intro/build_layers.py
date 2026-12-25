"""Splits the avatar into animation layers. Usage: build_layers.py avatar.png masks_dir out_dir
masks_dir holds m_{beaver,pigeon,penguin,folder,paraL,paraR}.png (SAM masks, 1024x1024)."""
import sys, numpy as np, cv2
src, md, out = sys.argv[1:]
I = cv2.imread(src).astype(np.float32); PAD = 160; H = 1024 + PAD
M = lambda n: (cv2.imread(f'{md}/m_{n}.png', 0) > 0).astype(np.uint8)
ell = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
G = I / 255
def guided(m, r=5, eps=2e-4):
    g = G.mean(2); p = m.astype(np.float32); b = lambda x: cv2.boxFilter(x, -1, (2*r+1,)*2)
    mg, mp = b(g), b(p); a = (b(g*p)-mg*mp)/(b(g*g)-mg*mg+eps); c = mp-a*mg
    q = np.clip(b(a)*g+b(c), 0, 1)
    core = cv2.erode(m, ell(9)); halo = cv2.dilate(m, ell(7))
    q = np.where(core > 0, 1, np.where(halo == 0, 0, q))
    return np.clip((q-.25)/.6, 0, 1)
def save(n, rgb, a):
    cv2.imwrite(f'{out}/{n}.png', np.dstack([np.clip(rgb, 0, 255), (a*255)]).astype(np.uint8))
def pad(x): return cv2.copyMakeBorder(x, 0, PAD, 0, 0, cv2.BORDER_CONSTANT, value=0)
beaver = M('beaver')
for n in ('beaver', 'pigeon', 'penguin'):
    m = M(n)
    c = np.pad(m, 40); c = cv2.morphologyEx(c, cv2.MORPH_CLOSE, ell(41 if n == 'pigeon' else 15))[40:-40, 40:-40]
    if n != 'beaver': c[beaver > 0] = 0
    c |= m; a = guided(c); rgb = pad(I.copy()); a = pad(a)
    for x in range(1024):                     # continue the body below the folder edge
        ys = np.where(c[:, x] > 0)[0]
        if len(ys) < 30 or ys[-1] < 520: continue
        y = ys[-1]-5; k = min(130, H-y); idx = np.clip(y-np.abs(np.arange(k)) % min(60, len(ys)-10), 0, y)
        rgb[y:y+k, x] = rgb[idx, x]; a[y:y+k, x] = 1
    save(n, rgb, a)
for n in ('paraL', 'paraR'): save(n, pad(I), pad(guided(M(n), 2)))

# --- folder: rebuild a clean front face, lift the stamp off as its own layer
F = pad(I); face = np.zeros((H, 1024), np.uint8)
BOT = 1075
poly = np.array([[182, 712], [198, 696], [806, 611], [824, 622], [830, 660], [866, BOT-16], [852, BOT], [250, BOT], [236, BOT-14]])
cv2.fillPoly(face, [poly], 1, cv2.LINE_AA)
yy, xx = np.mgrid[0:H, 0:1024].astype(np.float32); X, Y = (xx-512)/512, (np.minimum(yy, 930)-840)/200
B = np.stack([np.ones_like(X), X, Y, X*Y, X*X, Y*Y], -1)
g, r = F[..., 1], F[..., 2]; b = F[..., 0]
ok = (cv2.erode(face, ell(21)) > 0) & (pad(M('folder')) > 0) & (r-g < 62) & (r-b > 70) & (yy < 1000)
fit = np.zeros_like(F)
for c in range(3):
    w = ok.copy()
    for _ in range(3):
        k = np.linalg.lstsq(B[w], F[..., c][w], rcond=None)[0]; f = B @ k; w = ok & (np.abs(F[..., c]-f) < 22)
    fit[..., c] = f
noise = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, (H, 1024)).astype(np.float32), (0, 0), 1.3)*9
clean = fit + noise[..., None]
box = np.array([[255, 712], [742, 616], [800, 868], [306, 972]])
sm = np.zeros((H, 1024), np.uint8); cv2.fillPoly(sm, [box], 1)
red = np.clip((.60 - g/np.maximum(r, 1)) / .3, 0, 1) * sm * pad(M('folder') | cv2.dilate(sm[:1024], ell(3)))
save('stamp', np.full_like(F, 1)*np.array([22, 18, 178], np.float32), cv2.GaussianBlur(red, (0, 0), .6))
rep = cv2.dilate((red > .08).astype(np.uint8), ell(9))
rep |= ((face > 0) & (pad(M('folder')) == 0)).astype(np.uint8)
low = ((face > 0) & (yy > 860)).astype(np.uint8); rep |= low
rs = cv2.GaussianBlur(cv2.dilate(rep, ell(7)).astype(np.float32), (0, 0), 3) * (face > 0)
rgb = F*(1-rs[..., None]) + clean*rs[..., None]
rgb *= (1 - .35*np.clip((yy-960)/120, 0, 1))[..., None]       # contact shade
top = np.zeros((H, 1024), np.uint8)                            # tabs, sheets and back leaves
cv2.fillPoly(top, [np.array([[108, 692], [180, 712], [216, 925], [211, 925]])], 1)
cv2.fillPoly(top, [np.array([[172, 600], [216, 598], [420, 634], [432, 652], [552, 634], [566, 594], [735, 560], [745, 600], [820, 592], [836, 640], [893, 654], [847, 832], [600, 800], [200, 730]])], 1)
for q in ([[50, 617], [120, 608], [178, 708], [130, 690]], [[818, 590], [870, 582], [862, 612], [880, 610], [944, 562], [942, 612], [905, 655], [942, 642], [940, 664], [893, 680], [880, 700], [840, 650]]):
    cv2.fillPoly(top, [np.array(q)], 1)
top |= pad(M('folder')) * (yy < 760)
top[(beaver > 0).nonzero()[0], (beaver > 0).nonzero()[1]] = 0
a = np.maximum(cv2.GaussianBlur(top.astype(np.float32), (0, 0), .9), cv2.GaussianBlur(face.astype(np.float32), (0, 0), .8))
save('folder', rgb, a)
