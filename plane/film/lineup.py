"""python lineup.py out.png name,name,... [--rot deg] [--w W --h H --spp n] [--zoom head]"""
import sys, os, argparse; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = argparse.ArgumentParser(); A.add_argument("out"); A.add_argument("names"); A.add_argument("--rot", type=float, default=0); A.add_argument("--w", type=int, default=1600); A.add_argument("--h", type=int, default=900); A.add_argument("--spp", type=int, default=24); A.add_argument("--zoom", default=""); a = A.parse_args()
from people import *
s = reset(); world((.10, .12, .18), .55); ALL = {**CAST, **CROWD}; N = a.names.split(","); P = {}
POSE = dict(pilot=dict(mouth="smirk", brow=.1, head=(0, .05, 0)), doubter1=dict(mouth="frown", brang=-.0, brow=-.3, brow2=.6), doubter2=dict(mouth="frown", brow=-.2, brang=-.15), bartender=dict(mouth="smile", brow=.3), guest=dict(mouth="smile", brow=.5), judge=dict(mouth="frown", brang=.0, brow=-.8), guard=dict(mouth="flat"), cellmate=dict(mouth="wavy", brow=.6, brang=-.4, look=(.25, -.25)), taxi=dict(mouth="grin"), lady=dict(mouth="smile"), jazzman=dict(mouth="grin", brow=.4), newsboy=dict(mouth="open", brow=.8), granny=dict(mouth="smile"), cook=dict(mouth="o", brow=.7))
x = 0; X = []
for n in N: c = ALL[n](); w = max(float(c.fx(z)) for z in (0, .2, .45)) + c.ar[0] * 1.6; w = max(w, c.W + .05); x += w; X.append(x); x += w + (.10 if not a.zoom else .1); P[n] = c
for n, q in zip(N, X): P[n].pose(loc=(q - x / 2, 0, 0), rz=math.radians(a.rot), **POSE.get(n, {}))
fl = mat("studio", (.24, .15, .10), .6, vary=.5, vscale=2, bump=(8, .1)); mesh("fl", [(-20, -8, 0), (20, -8, 0), (20, 2.4, 0), (-20, 2.4, 0), (20, 3.4, .4), (-20, 3.4, .4), (20, 3.8, 1.4), (-20, 3.8, 1.4), (20, 3.8, 9), (-20, 3.8, 9)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7), (7, 6, 8, 9)], fl)
light("AREA", (-3.2, -4.5, 4.2), 420, (1, .80, .58), 1.8, target=(0, 0, 1)); light("AREA", (4, -4, 2.2), 130, (.60, .74, 1), 3, target=(0, 0, 1)); light("AREA", (2.5, 2.6, 3.6), 420, (.45, .65, 1), 1.6, target=(0, 0, 1.2)); light("AREA", (-3, 2.6, 3.4), 260, (1, .55, .25), 1.4, target=(0, 0, 1.2))
c = bpy.data.cameras.new("c"); o = link(bpy.data.objects.new("c", c)); s.camera = o; c.lens = 70; c.sensor_width = 36; asp = a.w / a.h
if a.zoom: p = P[a.zoom]; h = p.hipz + p.hc; q = p.root.location.x; o.location = (q, -3.2, h + .02); o.rotation_euler = (pi / 2, 0, 0); c.lens = 110
else: top = max(p.hipz + p.hc + p.H for p in P.values()) + .35; dist = max(x / 36 * 70, top * asp / 36 * 70) * 1.03; o.location = (0, -dist, top * .5 + .1); o.rotation_euler = (pi / 2, 0, 0)
s.render.engine = "CYCLES"; y = s.cycles; y.samples = a.spp; y.use_denoising = True; y.max_bounces = 4; y.adaptive_threshold = .04; s.render.resolution_x = a.w; s.render.resolution_y = a.h; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.render.filepath = os.path.abspath(a.out); bpy.ops.render.render(write_still=True); print("OK")
