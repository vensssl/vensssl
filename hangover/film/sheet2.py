"""python sheet2.py names out.png w spp : cast on a warm backdrop ('owl', 'eel' allowed)"""
import sys, time; from romans import *; import rset
names, out, w, spp = sys.argv[1].split(","), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); close = sys.argv[5] if len(sys.argv) > 5 else None; t0 = time.time(); reset(); world((.50, .47, .44), .55); m = mat("studio", (.42, .44, .42), .9, vary=.25, vscale=.8); mesh("bg", [(x, y, z) for y, z in [(-6, 0), (1.6, 0)] + [(1.6 + 1.2 * math.sin(a), 1.2 - 1.2 * math.cos(a)) for a in np.linspace(.1, pi / 2, 10)] + [(2.8, 7)] for x in (-14, 14)], [(i, i + 1, i + 3, i + 2) for i in range(0, 24, 2)], m)
light("AREA", (-2.6, -3.4, 3.8), 260, (1, .86, .68), 1.6, target=(0, 0, .9)); light("AREA", (3.2, 1.2, 3.0), 210, (1., .66, .36), 1.0, target=(0, 0, 1.2)); light("AREA", (2.6, -3.5, 1.6), 45, (.62, .76, 1.), 2.5, target=(0, 0, 1.)); X = (np.arange(len(names)) - (len(names) - 1) / 2) * .82
for n, x in zip(names, X):
    if n == "owl": o = Owl(1.); o.pose((x, 0, .95), head=(0, 0, .12)); cyl(stone(), .24, .95, None, (x, 0, 0), n=48); c = None
    elif n == "eel": e = Eel(); e.set([(x, .1, -.2), (x + .05, .05, .15), (x - .08, .02, .4), (x, -.02, .62)], (0, -1, -.1), (0, 0, 1), .7); c = None
    else: c = CAST[n](); c.pose(loc=(x, 0, 0), mouth="press" if n == "pliny" else "frown" if n == "guy" else "flat", brow=.25 if n == "guy" else -.1, lid=.25 if n == "guy" else .05, brang=.16 if n == "pliny" else -.12 if n == "guy" else 0)
print("BUILD", time.time() - t0); cam = Cam(50, 0)
if close: d, h = map(float, close.split(",")); g = Vector((X[0], -.1, h)); cam.at(g + Vector((-.35 * d, -d, .05)), g); rset.setup(w, w, spp, .03, .2)
else: wd = .82 * len(names) + .3; cam.at((0, -7, 1.3), (0, 0, 1.17)); cam.c.sensor_fit = "HORIZONTAL"; cam.c.sensor_width = 36; cam.c.lens = 36 * 7 / wd; rset.setup(w, int(w * 2.62 / wd) // 2 * 2, spp, .03, .2)
rset.shoot(os.path.abspath(out)); print("DONE", time.time() - t0)
