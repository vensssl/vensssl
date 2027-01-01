"""One finish for every picture: bloom from the hot spots, film contrast, warm lights against cool shadows, soft vignette, fine grain."""
import cv2, numpy as np
def grade(im, n=0, warm=1.):
    """im: BGR float 0..1."""
    H, W = im.shape[:2]; k = W / 1080; im = im + np.clip(.40 * (im - cv2.GaussianBlur(im, (0, 0), 1.5 * k)), -.08, .05); lum = im.max(2, keepdims=True); hot = cv2.resize(im * np.clip((lum - .74) / .26, 0, 1), (W // 6, H // 6), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(hot, (0, 0), 3 * k) * .20 + cv2.GaussianBlur(hot, (0, 0), 20 * k) * .40, (W, H), interpolation=cv2.INTER_CUBIC) * np.array([.50, .84, 1.10], np.float32); l = (im @ np.array([.114, .587, .299], np.float32))[..., None]; im = l + (im - l) * 1.14
    big = cv2.resize(cv2.GaussianBlur(cv2.resize(l[..., 0], (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 9 * k), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]; im = im + .22 * (l - big) * (1 - np.abs(2 * np.clip(l, 0, 1) - 1)); im = im + (1 - np.clip(l * 2.4, 0, 1)) * np.array([.014, .003, -.006], np.float32) * warm + np.clip(l - .42, 0, 1) * np.array([-.060, .004, .040], np.float32) * warm; im = np.clip(im * 1.06, 0, 1); im = im * .58 + im * im * (3 - 2 * im) * .42; y, x = np.mgrid[0:H, 0:W].astype(np.float32); v = 1 - .34 * np.clip(np.hypot((x / W - .5) * 1.15, y / H - .52) - .34, 0, 1) ** 1.2 * 1.6; g = cv2.GaussianBlur(np.random.RandomState(n).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7)[..., None] * .011; return np.clip(im * v[..., None] + g * (1.1 - im), 0, 1)
if __name__ == "__main__":
    import sys
    for a in sys.argv[1:]: im = cv2.imread(a).astype(np.float32) / 255; cv2.imwrite(a.replace(".png", "_g.png"), (grade(im) * 255 + .5).astype(np.uint8))
