"""python lids.py <shot>: in-between frames where an on-screen eyelid moves fast; these need a true render."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import shots
from bpy_extras.object_utils import world_to_camera_view as proj
s = reset(); shot = sys.argv[1]; (a, b), pose = shots.SHOTS[shot]; fn = pose(); n = round((b - a) * 24); L = [o for o in bpy.data.objects if o.name.startswith("lidu")]; R = []; V = []
for f in range(n):
    fn(f / 24); bpy.context.view_layer.update(); R.append([o.rotation_euler.x for o in L]); V.append([(lambda p: -.05 < p.x < 1.05 and -.05 < p.y < 1.05 and p.z > 0)(proj(s, s.camera, o.matrix_world.translation)) for o in L])
d = os.path.join(HERE, "../out/frames", shot)
print(shot, ",".join(str(f) for f in range(1, n - 1) if not os.path.exists(f"{d}/{f:04d}.exr") and any(V[f][i] and max(abs(R[f][i] - R[f - 1][i]), abs(R[f + 1][i] - R[f][i])) > .10 for i in range(len(L)))), flush=True)
