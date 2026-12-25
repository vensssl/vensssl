"""Grade the raw cover like the film and put the title on it.   python cover_title.py <raw.png> <out.jpg>"""
import sys, os, tempfile, numpy as np, cv2
raw, out = sys.argv[1:3]; d = tempfile.mkdtemp(); os.makedirs(d + "/hook"); im = cv2.imread(raw, -1)[..., :3]; cv2.imwrite(d + "/hook/0048.png", im); cv2.imwrite(d + "/hook/0048.mist.png", np.zeros(im.shape[:2], np.uint8)); os.environ["DST"] = d
import finish as Z
Z.TITLES[:] = []; Z.G[:] = []; p = Z.frame(48); clean = os.path.splitext(out)[0] + "_no_text.jpg"; p.save(clean, quality=95)
Z.lay(p, [[("HE PARKED", Z.CREAM, 130)], [("A PLANE", Z.GOLD, 192)], [("AT A BAR", Z.CREAM, 136)]], 385, 1, 1, -2.5); p.save(out, quality=95); print("TITLED", out)
