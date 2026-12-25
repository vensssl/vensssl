"""Quick look at any piece:  python look.py out.png "<python building the scene>" cam=(x,y,z) at=(x,y,z) [lens] [w] [h] [spp]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
try: from sets2 import *
except ImportError: pass
def studio():
    light("AREA", (-6, -8, 8), 1500, (1, .80, .58), 3, target=(0, 0, 1)); light("AREA", (7, -5, 4), 350, (.55, .7, 1), 4, target=(0, 0, 1)); light("AREA", (3, 7, 6), 900, (.45, .65, 1), 3, target=(0, 0, 1)); world((.10, .12, .18), .5)
    box(asphalt(.6), 60, 60, .1, loc=(0, 0, -.05), bev=0)
def go(out, cam, at, lens=35, w=900, h=700, spp=10, f=0):
    s = bpy.context.scene; c = bpy.data.cameras.new("c"); o = link(bpy.data.objects.new("c", c), None, cam); c.lens = lens; c.sensor_fit = "VERTICAL" if h > w else "HORIZONTAL"; c.sensor_height = c.sensor_width = 36; o.rotation_euler = (Vector(at) - Vector(cam)).to_track_quat("-Z", "Y").to_euler(); s.camera = o; s.render.engine = "CYCLES"; y = s.cycles; y.samples = spp; y.use_denoising = True; y.max_bounces = 4; y.diffuse_bounces = 2; y.glossy_bounces = 2; y.transparent_max_bounces = 12; s.render.resolution_x = w; s.render.resolution_y = h; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True); print("OK")
if __name__ == "__main__":
    s = reset(); exec(sys.argv[2]); go(sys.argv[1], **eval("dict(%s)" % sys.argv[3]))
