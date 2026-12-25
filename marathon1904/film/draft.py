"""Draft of a section: python draft.py sec3 [--shots 301,302] [--fps 6] [--w 640] [--spp 6] [--part 0/2] [--sweep] [--still 301:1.5,302:.4]
Each secN.py has SHOTS = {id: (t0, t1, build, dict(expo=0, haze=None))} with film times from audio/timeline.json; build() returns fn(t), t from the start of the shot."""
import sys, os, time, argparse, importlib, traceback; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = argparse.ArgumentParser(); A.add_argument("sec"); A.add_argument("--shots"); A.add_argument("--fps", type=float, default=6); A.add_argument("--w", type=int, default=640); A.add_argument("--spp", type=int, default=6); A.add_argument("--part", default="0/1"); A.add_argument("--sweep", action="store_true"); A.add_argument("--still"); A.add_argument("--threads", type=int, default=0); A.add_argument("--n", type=int, default=10); A.add_argument("--dir", default="draft"); A.add_argument("--frames", default="0/1", help="k/n: render every n-th frame, to share one shot between processes"); a = A.parse_args()
from kit import *; import shots, clash, grade; sec = importlib.import_module(a.sec); OUT = os.path.join(HERE, "../out", a.dir); os.makedirs(OUT, exist_ok=True)
def setup(s, ex):
    s.render.engine = "CYCLES"; c = s.cycles; s.render.resolution_x = a.w; s.render.resolution_y = a.w * 9 // 16; c.samples = a.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .08; c.adaptive_min_samples = 4; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "FAST"
    c.max_bounces = 3; c.diffuse_bounces = c.glossy_bounces = c.transmission_bounces = 1; c.transparent_max_bounces = 20; c.use_light_tree = False; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.blur_glossy = 1; s.render.use_persistent_data = True; s.view_layers[0].use_pass_z = True
    if a.threads: s.render.threads_mode = "FIXED"; s.render.threads = a.threads
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = ex.get("expo", 0)
def shoot(p, ex):
    I = bpy.context.scene.render.image_settings; bpy.ops.render.render(write_still=False); R_ = bpy.data.images["Render Result"]; I.file_format = "PNG"; I.color_depth = "16"; R_.save_render(p + "_raw.png"); hz = ex.get("haze")
    if hz: I.file_format = "OPEN_EXR_MULTILAYER"; I.color_depth = "32"; R_.save_render(p + ".exr")
    grade.run(p, hz); os.remove(p + "_raw.png"); os.path.exists(p + ".exr") and os.remove(p + ".exr")
stills = {}
for x in (a.still or "").split(","):
    if x: k, v = x.split(":"); stills.setdefault(k, []).append(float(v))
ids = [k for k in sec.SHOTS if (not a.shots or str(k) in a.shots.split(",")) and (not stills or str(k) in stills)]; k_, n_ = map(int, a.part.split("/")); bad = 0
for i, k in enumerate(ids):
    if i % n_ != k_: continue
    t0, t1, build, ex = sec.SHOTS[k]; T = t1 - t0; q = time.time()
    try:
        s = reset(); shots.OWN.clear(); fn = build(); fn(0)
        if a.sweep: print("== shot", k); clash.sweep(shots.OWN, fn, T, a.n); continue
        setup(s, ex); n0, n1 = math.ceil(t0 * a.fps - 1e-6), math.ceil(t1 * a.fps - 1e-6)
        W = [(os.path.join(OUT, "still-%s-%.2f" % (k, t)), t) for t in stills[str(k)]] if stills else [(os.path.join(OUT, "f%05d" % n), n / a.fps - t0) for n in range(n0, n1) if n % int(a.frames.split("/")[1]) == int(a.frames.split("/")[0])]
        for p, t in W:
            if not stills and os.path.exists(p + ".png"): continue
            fn(t); shoot(p, ex)
        print("SHOT %s: %d frames, %.1fs" % (k, len(W), time.time() - q), flush=True)
    except Exception: traceback.print_exc(); bad += 1
sys.exit(bad > 0)
