"""python render.py <shot> [--still f,f] [--step 2] [--part k/n] [--w 1080 --spp 8] [--out dir].  Every frame is a true render."""
import sys, os, time, argparse; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = argparse.ArgumentParser(); A.add_argument("shot"); A.add_argument("--still"); A.add_argument("--step", type=int, default=1); A.add_argument("--part", default="0/1"); A.add_argument("--range"); A.add_argument("--w", type=int, default=720); A.add_argument("--spp", type=int, default=8); A.add_argument("--thr", type=float, default=.05); A.add_argument("--out"); A.add_argument("--threads", type=int, default=0); a = A.parse_args()
import shots as Q; from shots import *; import rset
EXPO = dict(octo=.35, boss=.15, zero=.32, lady=.05, moan=.05, coins=.25, beer=.25, stamp=.25, glass=.25); t0 = time.time(); reset(); SWAY.clear(); LIFE.clear(); CARDS.clear(); MISS.clear(); s = bpy.context.scene; (T0, T1), build = SHOTS[a.shot]; fn = build(); n = round((T1 - T0) * FPS); out = a.out or os.path.join(HERE, "../out/frames", a.shot); os.makedirs(out, exist_ok=True); print("BUILD", round(time.time() - t0, 1), flush=True)
mb = MB.get(a.shot, 0); rset.setup(a.w, a.w * 16 // 9, a.spp, a.thr, EXPO.get(a.shot, .22), a.threads, mb); s = bpy.context.scene; s.render.fps = FPS; PE = bpy.context.preferences.edit; stills = [int(x) if int(x) >= 0 else n + int(x) for x in a.still.split(",")] if a.still else None; kk, mm = map(int, a.part.split("/")); todo = stills or [x for i, x in enumerate(range(0, n, a.step)) if i % mm == kk]; todo = [x for x in todo if int(a.range.split('-')[0]) <= x < int(a.range.split('-')[1])] if a.range else todo; want = sorted({g for f in todo for g in (f - 1, f, f + 1)}); last, seen, KID, prevq = {}, {}, {}, {}
def key(o, f):
    PE.keyframe_new_interpolation_type = "LINEAR"; [o.keyframe_insert(c, frame=f) for c in ("location", "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler")]
    if o in CARD: o.keyframe_insert("color", frame=f)
    PE.keyframe_new_interpolation_type = "CONSTANT" if o not in CARD else "LINEAR"; o.keyframe_insert("scale", frame=f)
def rot(o): return tuple(o.rotation_quaternion if o.rotation_mode == "QUATERNION" else o.rotation_euler)
def allkids(o): return [o] + [x for q in o.children for x in allkids(q)]
CARD = set(CARDS); TR = [o for o in s.objects if o in ANIM]
for f in want:
    fn(f / FPS)
    for o in TR:
        if o.rotation_mode == "QUATERNION":
            q = o.rotation_quaternion.copy(); p = prevq.get(o)
            if p and p.dot(q) < 0: q.negate(); o.rotation_quaternion = q
            prevq[o] = q
        k = (tuple(o.location), rot(o), tuple(o.scale), tuple(o.color)); p = last.get(o)
        if p and p[1] == k: last[o] = (f, k, False); continue
        if p and not p[2] and p[0] != f:
            now = k; o.location, o.scale, o.color = p[1][0], p[1][2], p[1][3]; setattr(o, "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler", p[1][1]); key(o, p[0]); o.location, o.scale, o.color = now[0], now[2], now[3]; setattr(o, "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler", now[1])
        key(o, f); last[o] = (f, k, True)
    for o, on in VIS.items():
        if seen.get(o) != on:
            seen[o] = on; KID.setdefault(o, allkids(o)); PE.keyframe_new_interpolation_type = "CONSTANT"
            for x in KID[o]: x.hide_render = not on; x.keyframe_insert("hide_render", frame=f)
    PE.keyframe_new_interpolation_type = "LINEAR"; cd = s.camera.data; cd.keyframe_insert("lens", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f); cd.dof.keyframe_insert("aperture_fstop", frame=f); [d.keyframe_insert(p, frame=f) for d, p in Q.PROPS]
print("MISS", a.shot, *("%s.%s:%.3f" % (*k, v) for k, v in MISS.items() if v > .006)); print("SETUP", round(time.time() - t0, 1), "objects", len(s.objects), "frames", len(todo), flush=True); I = s.render.image_settings
for f in todo:
    p = os.path.join(out, f"{f:04d}")
    if not stills and os.path.exists(p + ".png"): continue
    t1 = time.time(); fn(f / FPS); s.frame_set(f); bpy.ops.render.render(write_still=False); I.file_format = "PNG"; I.color_mode = "RGB"; I.color_depth = "8"; bpy.data.images["Render Result"].save_render(p + ".tmp.png"); os.replace(p + ".tmp.png", p + ".png"); print("FRAME", a.shot, f, round(time.time() - t1, 1), flush=True)
