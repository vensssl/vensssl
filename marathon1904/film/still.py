"""python still.py <shot> [--w 1920 --spp 64 --t 0 --crop x0,x1,y0,y1 --name n --check --norender --threads n]"""
import sys, os, time, argparse; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = argparse.ArgumentParser(); A.add_argument("shot"); A.add_argument("--w", type=int, default=1920); A.add_argument("--spp", type=int, default=64); A.add_argument("--t", type=float, default=0); A.add_argument("--crop"); A.add_argument("--name"); A.add_argument("--check", action="store_true"); A.add_argument("--norender", action="store_true"); A.add_argument("--film", action="store_true"); A.add_argument("--threads", type=int, default=0); a = A.parse_args()
from kit import *; import shots
s = reset(); t0 = time.time(); fn = shots.SHOTS[a.shot][1](); fn(a.t); bpy.context.view_layer.update(); print("SETUP %.1fs, objects %d" % (time.time() - t0, len(bpy.data.objects)), flush=True)
if a.check:
    import clash; clash.report(shots.OWN)
if a.norender: sys.exit()
s.render.engine = "CYCLES"; c = s.cycles; s.render.resolution_x = a.w; s.render.resolution_y = a.w * 9 // 16
c.samples = a.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"
c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 24; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.blur_glossy = 1
if a.film: c.adaptive_threshold = .06; c.adaptive_min_samples = 5; c.max_bounces = 3; c.diffuse_bounces = c.glossy_bounces = c.transmission_bounces = 1; c.transparent_max_bounces = 20; c.use_light_tree = False; c.denoising_prefilter = "FAST"
if a.threads: s.render.threads_mode = "FIXED"; s.render.threads = a.threads
if a.crop: x0, x1, y0, y1 = map(float, a.crop.split(",")); s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0, x1, 1 - y1, 1 - y0
s.view_layers[0].use_pass_z = True; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = shots.EXPO.get(a.shot, 0)
o = os.path.join(HERE, "../out"); os.makedirs(o, exist_ok=True); p = os.path.join(o, a.name or a.shot); t1 = time.time(); bpy.ops.render.render(write_still=False); R_ = bpy.data.images["Render Result"]; I = s.render.image_settings
I.file_format = "PNG"; I.color_depth = "16"; R_.save_render(p + "_raw.png"); I.file_format = "OPEN_EXR_MULTILAYER"; I.color_depth = "32"; R_.save_render(p + ".exr"); print("RENDER %.1fs" % (time.time() - t1), flush=True)
import grade; grade.run(p, shots.HAZE.get(a.shot)); print("DONE", p + ".png")
