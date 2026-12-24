"""python render.py <shot> [--still f,f,..] [--every n --part k/n] [--w 720 --spp 24]"""
import sys, os, time, argparse; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = argparse.ArgumentParser(); A.add_argument("shot"); A.add_argument("--still"); A.add_argument("--part", default="0/1"); A.add_argument("--w", type=int, default=720); A.add_argument("--spp", type=int, default=16); A.add_argument("--out", default=None); A.add_argument("--thr", type=float, default=.06); A.add_argument("--threads", type=int, default=0); A.add_argument("--frames", help="only these frames, full bake"); A.add_argument("--step", type=int, default=2)
a = A.parse_args()
from kit import *; import shots
s = reset(); FPS = 24
t0 = time.time(); (start, end), pose = shots.SHOTS[a.shot]
fn = pose(); n = round((end - start) * FPS); frames = range(n)
out = a.out or os.path.join(HERE, "../out/frames", a.shot); os.makedirs(out, exist_ok=True)
s.render.engine = "CYCLES"; c = s.cycles; s.render.resolution_x = a.w; s.render.resolution_y = a.w * 16 // 9; s.render.fps = FPS
c.samples = a.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = a.thr; c.adaptive_min_samples = max(4, a.spp // 3); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "FAST"
c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 1; c.transparent_max_bounces = 4; c.use_light_tree = False; c.ao_bounces_render = 0; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.blur_glossy = 1; c.seed = 1
s.render.use_persistent_data = True; s.render.use_motion_blur = False; vl_ = s.view_layers[0]; vl_.use_pass_vector = True; vl_.use_pass_z = True
if a.threads: s.render.threads_mode = "FIXED"; s.render.threads = a.threads
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = getattr(shots, "EXPO", {}).get(a.shot, 0)
s.render.image_settings.file_format = "PNG"; s.render.image_settings.compression = 40
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
for _m in bpy.data.materials:
    for _n in (_m.node_tree.nodes if _m.use_nodes else ()):
        if _n.type == "TEX_NOISE": _n.inputs["Detail"].default_value = min(2, _n.inputs["Detail"].default_value)
stills = [int(x) for x in a.still.split(",")] if a.still else None
want = sorted({g for f in stills for g in (f - 1, f, f + 1)}) if stills else range(-1, n + 1)
last = {}
for f in want:
    fn(f / FPS)
    for o in ANIM:
        q = o.rotation_quaternion if o.rotation_mode == "QUATERNION" else o.rotation_euler; k = (tuple(o.location), tuple(q), tuple(o.scale)); p = last.get(o)
        if p and p[1] == k and f != want[-1]: last[o] = (f, k, False); continue
        if p and not p[2]:  # hold until the previous frame
            pf, pk, _ = p; now = k; o.location, o.scale = pk[0], pk[2]
            if o.rotation_mode == "QUATERNION": o.rotation_quaternion = pk[1]
            else: o.rotation_euler = pk[1]
            for ch in ("location", "scale", "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler"): o.keyframe_insert(ch, frame=pf)
            o.location, o.scale = now[0], now[2]
            if o.rotation_mode == "QUATERNION": o.rotation_quaternion = now[1]
            else: o.rotation_euler = now[1]
        for ch in ("location", "scale", "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler"): o.keyframe_insert(ch, frame=f)
        last[o] = (f, k, True)
    cd = s.camera.data; cd.keyframe_insert("lens", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f)
    for h in shots.KEYS: h(f)
print("SETUP", round(time.time() - t0, 1), flush=True)
k, m = map(int, a.part.split("/")); import shutil
I = s.render.image_settings
only = [int(x) for x in a.frames.split(",")][k::m] if a.frames else None
for f in (stills or only or [x for x in list(range(0, n, a.step)) + ([n - 1] if (n - 1) % a.step else []) if (x // a.step) % m == k]):
    p = os.path.join(out, f"{f:04d}")
    if not stills and os.path.exists(p + ".exr") and os.path.exists(p + ".png"): continue
    t1 = time.time(); s.frame_set(f); bpy.ops.render.render(write_still=False); R_ = bpy.data.images["Render Result"]
    try: I.media_type = "IMAGE"
    except Exception: pass
    I.file_format = "PNG"; I.color_depth = "16"; I.compression = 30; R_.save_render(p + ".tmp.png"); os.replace(p + ".tmp.png", p + ".png")
    try: I.media_type = "MULTI_LAYER_IMAGE"
    except Exception: pass
    I.file_format = "OPEN_EXR_MULTILAYER"; I.color_depth = "16"; R_.save_render(p + ".tmp.exr"); os.replace(p + ".tmp.exr", p + ".exr")
    print("FRAME", a.shot, f, round(time.time() - t1, 1), flush=True)
