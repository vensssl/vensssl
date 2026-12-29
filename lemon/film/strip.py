"""strip.py out.jpg "shot[:first:last] ..." step cols [w]: motion strips from the draft (or final) frames, frame number burnt in"""
import sys, os, glob, cv2, numpy as np
out, sh, step, cols = sys.argv[1], sys.argv[2].split(), int(sys.argv[3]), int(sys.argv[4]); w = int(sys.argv[5]) if len(sys.argv) > 5 else 216; D = os.environ.get("DST", "../out/draft"); T = []
for s in sh:
    s, *r = s.split(":"); F = sorted(glob.glob(f"{D}/{s}/[0-9][0-9][0-9][0-9].png")); F = [f for f in F if (not r or int(r[0]) <= int(f[-8:-4]) <= int(r[1])) and int(f[-8:-4]) % step == 0]
    for f in F: a = cv2.imread(f, -1); a = (a / 257).astype("uint8") if a.dtype == np.uint16 else a; a = cv2.resize(a, (w, w * a.shape[0] // a.shape[1]), interpolation=cv2.INTER_AREA); cv2.putText(a, f"{s} {int(f[-8:-4])}", (4, 14), 0, .42, (0, 255, 255), 1); T.append(a)
h = max(t.shape[0] for t in T); T = [cv2.copyMakeBorder(t, 0, h - t.shape[0], 0, 0, 0) for t in T]; T += [np.zeros_like(T[0])] * (-len(T) % cols); cv2.imwrite(out, np.vstack([np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)]), [1, 88])
