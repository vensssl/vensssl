"""python line.py out.png name,name [--rot deg] [--zoom name] : the cast in a studio."""
import sys, os, argparse; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = argparse.ArgumentParser(); A.add_argument("out"); A.add_argument("names"); A.add_argument("--rot", type=float, default=0); A.add_argument("--w", type=int, default=1600); A.add_argument("--h", type=int, default=900); A.add_argument("--spp", type=int, default=16); A.add_argument("--zoom", default=""); A.add_argument("--pose", default=""); A.add_argument("--sil", action="store_true"); a = A.parse_args()
from people import *
try: pass
except ImportError: FOLK = {}
s = reset(); world((.30, .36, .46), .55); ALL = FOLK; N = a.names.split(","); P, X, x = {}, [], 0
from actpose import POSE
for n in N: c = ALL[n](); w = max(float(c.fx(z)) for z in (0, .2, .4)) + c.ar[0] * 2.2; w = max(w, c.W + .05, c.pp[0] * .5 + .25 if hasattr(c, "pp") else 0); x += w; X.append(x); x += w + .06; P[n] = c
for n, q in zip(N, X): P[n].pose(loc=(q - x / 2, 0, 0), rz=math.radians(a.rot), **{**POSE.get(n, {}), **(eval("dict(%s)" % a.pose) if a.pose else {})})
fl = mat("studio", (.62, .47, .31), .7, vary=.35, vscale=2, bump=(8, .1)); mesh("fl", [(-20, -8, 0), (20, -8, 0), (20, 2.4, 0), (-20, 2.4, 0), (20, 3.4, .4), (-20, 3.4, .4), (20, 3.8, 1.4), (-20, 3.8, 1.4), (20, 3.8, 9), (-20, 3.8, 9)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7), (7, 6, 8, 9)], fl)
light("AREA", (-3.2, -4.5, 4.2), 420, (1, .86, .68), 1.6, target=(0, 0, 1)); light("AREA", (4, -4, 2.2), 150, (.66, .80, 1), 3, target=(0, 0, 1)); light("AREA", (2.5, 2.6, 3.6), 420, (.80, .88, 1), 1.6, target=(0, 0, 1.2)); light("AREA", (-3, 2.6, 3.4), 260, (1, .70, .40), 1.4, target=(0, 0, 1.2))
c = bpy.data.cameras.new("c"); o = link(bpy.data.objects.new("c", c)); s.camera = o; c.lens = 70; c.sensor_width = 36; asp = a.w / a.h
if a.zoom: p = P[a.zoom]; h = p.hipz + p.hc; q = p.root.location.x; k = p.H / .32; o.location = (q, -3.4 * k, h + .0); o.rotation_euler = (pi / 2, 0, 0); c.lens = 100
else: top = max(p.hipz + p.hc + p.H for p in P.values()) + .30; dist = max(x / 36 * 70, top * asp / 36 * 70) * 1.03; o.location = (0, -dist, top * .5 + .05); o.rotation_euler = (pi / 2, 0, 0)
if a.sil: bpy.context.view_layer.material_override = mat("silh", (0, 0, 0), 1); fl.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0
s.render.engine = "CYCLES"; y = s.cycles; y.samples = a.spp; y.use_denoising = True; y.max_bounces = 4; y.adaptive_threshold = .04; s.render.resolution_x = a.w; s.render.resolution_y = a.h; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.render.filepath = os.path.abspath(a.out); bpy.ops.render.render(write_still=True); print("OK")
