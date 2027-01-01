"""Cycles settings shared by stills and shots."""
import bpy
def setup(w=540, h=960, spp=16, thr=.04, expo=0., threads=0, mb=0.):
    s = bpy.context.scene; r = s.render; r.engine = "CYCLES"; c = s.cycles; r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = 100; r.use_compositing = r.use_sequencer = False
    for m in bpy.data.materials:
        m.cycles.emission_sampling = "NONE"
        for q in (m.node_tree.nodes if m.node_tree else ()):
            if q.type == "TEX_NOISE": q.inputs["Detail"].default_value = min(4, q.inputs["Detail"].default_value)
    c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = thr; c.adaptive_min_samples = max(3, spp // 3); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 2; c.transparent_max_bounces = 40; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 14; c.blur_glossy = 1; c.seed = 1; r.use_persistent_data = True
    if threads: r.threads_mode = "FIXED"; r.threads = threads
    v = s.view_settings; v.view_transform = "AgX"; v.look = "AgX - Medium High Contrast"; v.exposure = expo; r.use_motion_blur = mb > 0; r.motion_blur_shutter = mb or .5; return s
def shoot(path):
    s = bpy.context.scene; s.render.image_settings.file_format = "PNG"; s.render.filepath = path; bpy.ops.render.render(write_still=True)
