"""Parts of shots <-> small files for git.  A unit is shot@k/n: every n-th frame starting with k.
unit.py pack <unit> <frames dir> <out dir> | unit.py unpack <file> <frames dir> | unit.py count <unit>  (frames the unit must have)"""
import sys, os, re, ast, math, glob, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); C = {n: math.ceil(b * 24 - 1e-6) - math.ceil(a * 24 - 1e-6) for n, a, b in ast.literal_eval(re.search(r"^CUT = (\[.*\])", open(H + "/shots.py").read(), re.M).group(1))}
C["wend"] = 40; C["boom"] = 78   # rendered a little longer than the cut uses
def split(u): s, q = u.split("@"); k, n = map(int, q.split("/")); return s, k, n, [f for f in range(C[s]) if f % n == k]
if __name__ == "__main__":
    m, a = sys.argv[1:3]
    if m == "count": print(len(split(a)[3]))
    if m == "pack":
        s, k, n, F = split(a); t = tempfile.mkdtemp(); [os.symlink(os.path.abspath(f"{sys.argv[3]}/{s}/{f:04d}.png"), f"{t}/{i:04d}.png") for i, f in enumerate(F)]; os.makedirs(sys.argv[4], exist_ok=True); o = f"{sys.argv[4]}/{s}.{k}.{n}.mkv"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{t}/%04d.png", "-c:v", "libx265", "-preset", "medium", "-crf", "5", "-pix_fmt", "gbrp12le", "-x265-params", "log-level=error", o], check=True); print("PACKED", a, len(F), os.path.getsize(o) // 1024, "KB")
    if m == "unpack":
        s, k, n = os.path.basename(a)[:-4].split("."); F = split(f"{s}@{k}/{n}")[3]; t = tempfile.mkdtemp(); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-start_number", "0", "-pix_fmt", "rgb48be", "-compression_level", "1", f"{t}/%04d.png"], check=True); G = sorted(glob.glob(t + "/*.png")); assert len(G) == len(F), (a, len(G), len(F)); os.makedirs(f"{sys.argv[2+1]}/{s}", exist_ok=True); [os.replace(g, f"{sys.argv[3]}/{s}/{f:04d}.png") for g, f in zip(G, F)]; print("UNPACKED", s, k, n, len(F))
