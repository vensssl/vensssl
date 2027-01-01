"""python still.py shot out.png w spp [t] : one frame of one shot"""
import sys, time, shots as Q; from shots import *; import rset
s, out, w, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); t = float(sys.argv[5]) if len(sys.argv) > 5 else STILL[s]; t0 = time.time(); reset(); SWAY.clear(); LIFE.clear(); MISS.clear(); f = SHOTS[s][1](); f(max(0, t - .04)); f(t); print("BUILD", s, round(time.time() - t0, 1), "MISS", {k: round(v, 3) for k, v in MISS.items() if v > .01}); rset.setup(w, w * 16 // 9, spp, .02, EXPO.get(s, 0)); CR = os.environ.get('CROP')
if CR: R_ = bpy.context.scene.render; R_.use_border = R_.use_crop_to_border = True; R_.border_min_x, R_.border_max_x, R_.border_min_y, R_.border_max_y = map(float, CR.split(','))
rset.shoot(os.path.abspath(out)); print("DONE", round(time.time() - t0, 1))
