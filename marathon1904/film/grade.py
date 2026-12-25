"""Film finish for one frame: depth haze, bloom, grade, vignette, fine grain."""
import os; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import numpy as np, cv2, sys
def depth(p):
    import OpenEXR
    for q in OpenEXR.File(p + ".exr", separate_channels=True).parts:
        for n, c in q.channels.items():
            if "Depth" in n: return np.array(c.pixels, np.float32)
def run(p, haze):
    im = cv2.imread(p + "_raw.png", -1)[..., :3].astype(np.float32) / 65535; H, W = im.shape[:2]; k = W / 1920; z = depth(p) if haze else None
    if haze and z is not None:
        col, n, f, a = haze; z = cv2.medianBlur(cv2.medianBlur(np.minimum(z, 1e5), 5), 5); q = np.clip((np.minimum(z, f) - n) / (f - n), 0, 1) ** .6 * a; q = np.where(z > 1e4, a * .35, q); q = cv2.GaussianBlur(q.astype(np.float32), (0, 0), 2.2 * k)[..., None]; im = im * (1 - q) + np.array(col[::-1], np.float32) * .80 * q
    elif haze: print("no depth")
    im += .30 * (im - cv2.GaussianBlur(im, (0, 0), 1.3 * k)); im = np.clip(im, 0, 1); lum = im.max(2, keepdims=True); hot = im * np.clip((lum - .80) / .2, 0, 1); b = cv2.GaussianBlur(hot, (0, 0), 9 * k) * .20 + cv2.GaussianBlur(hot, (0, 0), 45 * k) * .20; im = im + b * np.array([.55, .85, 1.1], np.float32) * (1 - im * .6)
    l = (im @ np.array([.114, .587, .299], np.float32))[..., None]; im = l + (im - l) * 1.16; im += (1 - np.clip(l * 2.4, 0, 1)) * np.array([.014, .003, -.006], np.float32) + np.clip(l - .5, 0, 1) * np.array([-.04, 0, .025], np.float32); im = np.clip(im, 0, 1); im = im * .72 + im * im * (3 - 2 * im) * .28
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / (W * .62)) ** 2 + ((y - H / 2) / (H * .72)) ** 2); im *= (1 - .34 * np.clip(r - .45, 0, 1) ** 1.5)[..., None]; im += (np.random.RandomState(1).normal(0, .010, (H, W)).astype(np.float32))[..., None] * (1.1 - np.clip(im, 0, 1)); cv2.imwrite(p + ".png", (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8))
