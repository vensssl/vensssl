"""python look.py out.png "<code building the scene>" "cam=(..),at=(..),lens=.." : quick look at any piece."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
def go(out, cam, at, lens=35, w=720, h=1280, spp=8, exp=0., f=0):
    s = bpy.context.scene; c = bpy.data.cameras.new("c"); o = link(bpy.data.objects.new("c", c), None, cam); c.lens = lens; c.sensor_fit = "VERTICAL" if h > w else "HORIZONTAL"; c.sensor_height = c.sensor_width = 36; c.clip_end = 600; o.rotation_euler = (Vector(at) - Vector(cam)).to_track_quat("-Z", "Y").to_euler(); s.camera = o; s.render.engine = "CYCLES"; y = s.cycles; y.samples = spp; y.use_denoising = True; y.max_bounces = 4; y.diffuse_bounces = 2; y.glossy_bounces = 2; y.transparent_max_bounces = 12; s.render.resolution_x = w; s.render.resolution_y = h; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = exp; s.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True); print("OK")
if __name__ == "__main__": s = reset(); exec(sys.argv[2]); go(sys.argv[1], **eval("dict(%s)" % sys.argv[3]))
