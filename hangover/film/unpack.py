"""python unpack.py <pack dir> <dst> [step] : mkv packs (<shot>.mkv or <shot>.<a>-<b>.mkv) back to numbered frames"""
import sys, glob, os, subprocess
P, D, S = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1
for m in sorted(glob.glob(P + "/*.mkv")):
    q = os.path.basename(m)[:-4].split("."); s = q[0]; a = int(q[1].split("-")[0]) if len(q) > 1 else 0; o = f"{D}/{s}"; os.makedirs(o, exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", m, "-pix_fmt", "rgb24", "-start_number", "0", o + "/t%04d.png"], check=True); L = sorted(glob.glob(o + "/t*.png")); [os.replace(x, f"{o}/{a + i * S:04d}.png") for i, x in enumerate(L)]; print(os.path.basename(m), len(L))
