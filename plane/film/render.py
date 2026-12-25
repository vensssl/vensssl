"""python render.py <shot> [--still f,f] [--part k/n] [--w 1080 --spp 12] [--out dir].  Every frame is a true render with real motion blur."""
import sys, os, time, argparse; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = argparse.ArgumentParser(); A.add_argument("shot"); A.add_argument("--still"); A.add_argument("--part", default="0/1"); A.add_argument("--w", type=int, default=1080); A.add_argument("--spp", type=int, default=12); A.add_argument("--thr", type=float, default=.05); A.add_argument("--out"); A.add_argument("--threads", type=int, default=0); A.add_argument("--step", type=int, default=1); A.add_argument("--fast", action="store_true"); a = A.parse_args()
from shots import *
FAR = ("hook", "landing", "flight", "second", "theft")
EXPO = dict(hook=.75, landing=.85, top=.9, flight=.35, second=.75, theft=.6, jail=.45, loop=.45, fine=.35, bet=.25, no=.25, again=.25, mistake=.25)
STILL = dict(hook=101, landing=74)  # from here on the plane and the camera rest: no blur to see, and it costs 60% of the time
t0 = time.time(); s = reset(); (start, end), build = SHOTS[a.shot]; fn = build(); n = math.ceil(end * FPS - 1e-6) - math.ceil(start * FPS - 1e-6); out = a.out or os.path.join(HERE, "../out/frames", a.shot); os.makedirs(out, exist_ok=True)
s.render.use_compositing = s.render.use_sequencer = False
for m_ in bpy.data.materials:
    m_.cycles.emission_sampling = "NONE"  # glowing things are seen and reflected; real lamps next to them do the lighting
    for q_ in (m_.node_tree.nodes if m_.use_nodes else ()):
        if q_.type == "TEX_NOISE": q_.inputs["Detail"].default_value = min(4, q_.inputs["Detail"].default_value)
print("BUILD", round(time.time() - t0, 1), flush=True)
s.render.engine = "CYCLES"; c = s.cycles; s.render.resolution_x = a.w; s.render.resolution_y = a.w * 16 // 9; s.render.fps = FPS; c.samples = a.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = a.thr; c.adaptive_min_samples = max(3, a.spp // 3); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE" if not a.fast else "FAST"
c.max_bounces = 4; c.diffuse_bounces = 1 if a.fast else 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 14; c.use_light_tree = a.shot in ("hook", "landing", "top"); c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 14; c.blur_glossy = 1; c.seed = 1; s.render.use_persistent_data = True
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = EXPO.get(a.shot, 0); bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; vl = s.view_layers[0]; vl.use_pass_z = True; vl.use_pass_mist = True
mb = MB.get(a.shot, 0); s.render.use_motion_blur = bool(mb); s.render.motion_blur_shutter = mb or .5
stills = [int(x) if int(x) >= 0 else n + int(x) for x in a.still.split(",")] if a.still else None; want = sorted({g for f in stills for g in (f - 1, f, f + 1)}) if stills else range(-1, n + 1); last = {}
PE = bpy.context.preferences.edit
def key(o, f):
    for ch in ("location", "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler"): o.keyframe_insert(ch, frame=f)
    PE.keyframe_new_interpolation_type = "CONSTANT"; o.keyframe_insert("scale", frame=f); PE.keyframe_new_interpolation_type = "LINEAR"  # swaps never smear
def allkids(o): return [o] + [x for c in o.children for x in allkids(c)]
KID, seen = {}, {}
def rot(o): return tuple(o.rotation_quaternion if o.rotation_mode == "QUATERNION" else o.rotation_euler)
def setk(o, k):
    o.location, o.scale = k[0], k[2]
    if o.rotation_mode == "QUATERNION": o.rotation_quaternion = k[1]
    else: o.rotation_euler = k[1]
TR = [o for o in s.objects if o in ANIM]; prevq = {}
for f in want:
    fn(f / FPS)
    for o in TR:
        if o.rotation_mode == "QUATERNION":
            q = o.rotation_quaternion.copy(); p = prevq.get(o)
            if p and p.dot(q) < 0: q.negate(); o.rotation_quaternion = q
            prevq[o] = q
        k = (tuple(o.location), rot(o), tuple(o.scale)); p = last.get(o)
        if p and p[1] == k and f != want[-1]: last[o] = (f, k, False); continue
        if p and not p[2]: setk(o, p[1]); key(o, p[0]); setk(o, k)
        key(o, f); last[o] = (f, k, True)
    for o, on in VIS.items():
        if seen.get(o) != on:
            seen[o] = on; KID.setdefault(o, allkids(o))
            for x in KID[o]: x.hide_render = not on; x.keyframe_insert("hide_render", frame=f)
    cd = s.camera.data; cd.keyframe_insert("lens", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f)
    for h in KEYS: h(f)
# things that pop in or out must not smear: their scale switches between frames, never inside one
print("SETUP", round(time.time() - t0, 1), "objects", len(s.objects), flush=True); I = s.render.image_settings; k, m = map(int, a.part.split("/"))
def mist(R_, p):
    """Distance map for the blue haze, stored next to the picture as a small grey image."""
    import OpenEXR, cv2
    try: I.media_type = "MULTI_LAYER_IMAGE"
    except Exception: pass
    I.file_format = "OPEN_EXR_MULTILAYER"; I.color_depth = "16"; R_.save_render(p + ".tmp.exr")
    with OpenEXR.File(p + ".tmp.exr", separate_channels=True) as x: q = next(np.array(c_.pixels, np.float32) for P_ in x.parts for n_, c_ in P_.channels.items() if "mist" in (n_ + "|" + str(P_.header.get("name", ""))).lower())
    cv2.imwrite(p + ".mist.png", (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)); os.remove(p + ".tmp.exr")
w = s.world; w.mist_settings.start = 14; w.mist_settings.depth = 120; w.mist_settings.falloff = "LINEAR"
for f in (stills or [x for i, x in enumerate(range(0, n, a.step)) if i % m == k]):
    p = os.path.join(out, f"{f:04d}")
    if not stills and os.path.exists(p + ".png"): continue
    s.render.use_motion_blur = bool(mb) and f < STILL.get(a.shot, 10 ** 6)
    t1 = time.time(); s.frame_set(f); bpy.ops.render.render(write_still=False); R_ = bpy.data.images["Render Result"]
    try: I.media_type = "IMAGE"
    except Exception: pass
    I.file_format = "PNG"; I.color_mode = "RGB"; I.color_depth = "16"; I.compression = 20; R_.save_render(p + ".tmp.png"); (a.shot in FAR) and mist(R_, p); os.replace(p + ".tmp.png", p + ".png"); print("FRAME", a.shot, f, round(time.time() - t1, 1), flush=True)
