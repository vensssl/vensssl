"""Cover picture: the parked plane, the bar sign and the pilot in one frame.   python cover.py <out.png> [w] [spp] [t]"""
import sys, os
O, W_, SPP = sys.argv[1], int((sys.argv[2:] + ["1080"])[0]), int((sys.argv[3:] + ["48"])[0]); T_ = 4.62
sys.argv = ["render.py", "hook", "--w", str(W_), "--spp", str(SPP), "--out", os.path.dirname(os.path.abspath(O))]
__file__ = os.path.abspath(__file__); exec(compile("".join(open(os.path.join(os.path.dirname(__file__), "render.py")).readlines()[:18]), "render.py", "exec"), globals())
import bpy, math; from mathutils import Vector
def cell(f, n):
    for k, c in zip(f.__code__.co_freevars, f.__closure__ or ()):
        if k == n: return c.cell_contents
f = cell(fn, "f") if "fn" in globals() else None
fn(T_); c2, pl = cell(f, "c2"), cell(f, "pl"); bpy.context.view_layer.update()
for ob, on in VIS.items():
    for x in [ob] + list(ob.children_recursive): x.hide_render = not on
P_ = eval(os.environ.get("PIL", "(.88,-1.9,0,-.1)")); CP = eval(os.environ.get("CAM", "(.35,-5.2,1.05)")); CA = eval(os.environ.get("AIM", "(.75,2,2.45)")); L_ = float(os.environ.get("LENS", "27"))
c2.root.location = P_[:3]; c2.root.rotation_mode = "XYZ"; c2.root.rotation_euler = (0, 0, P_[3]); bpy.context.view_layer.update()
bb = [o.matrix_world @ Vector(v) for o in c2.root.children_recursive if o.type == "MESH" for v in o.bound_box]; print("pilot z", min(v.z for v in bb), max(v.z for v in bb)); bb = [o.matrix_world @ Vector(v) for o in pl.root.children_recursive if o.type == "MESH" for v in o.bound_box] if hasattr(pl, "root") else [Vector()]; print("plane", [(round(min(v[i] for v in bb), 2), round(max(v[i] for v in bb), 2)) for i in range(3)])
cam = s.camera; cam.parent = None; cam.constraints.clear(); cam.rotation_mode = "QUATERNION"; cam.location = CP; cam.rotation_quaternion = (Vector(CA) - Vector(CP)).to_track_quat("-Z", "Y"); cam.data.lens = L_; cam.data.dof.focus_object = None; cam.data.dof.focus_distance = (Vector(P_[:3]) - Vector(CP)).length; cam.data.dof.aperture_fstop = 11
light("SPOT", (-.9, -4.4, 2.3), 420, (1, .80, .58), .35, target=(P_[0], P_[1], 1.0), spread=.6); light("SPOT", (2.6, .8, 2.6), 160, (.45, .75, 1), .3, target=(P_[0], P_[1], 1.1), spread=.6)
s.render.use_motion_blur = False; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_depth = "16"; s.render.filepath = os.path.abspath(O); bpy.ops.render.render(write_still=True); print("COVER", O)
