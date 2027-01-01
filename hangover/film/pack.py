"""pack.py pack|unpack <framesdir> <packdir> [shot ...] : numbered pictures <-> one small high-quality movie per shot plus a list of frame numbers"""
import sys, os, subprocess, glob
m, F, P, *S = sys.argv[1:]; os.makedirs(P, exist_ok=True)
for s in S or [os.path.basename(x)[:-4] for x in glob.glob(P + "/*.mkv")]:
    if m == "pack":
        L = sorted(x for x in os.listdir(f"{F}/{s}") if x.endswith(".png") and ".tmp" not in x); open(f"/tmp/{s}.lst", "w").write("".join(f"file '{os.path.abspath(F)}/{s}/{x}'\nduration 0.041666\n" for x in L)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"/tmp/{s}.lst", "-fps_mode", "passthrough", "-c:v", "libx264", "-preset", "slow", "-crf", "9", "-pix_fmt", "yuv444p", f"{P}/{s}.mkv"], check=True); open(f"{P}/{s}.txt", "w").write(" ".join(x[:-4] for x in L)); print("packed", s, len(L))
    else:
        os.makedirs(f"{F}/{s}", exist_ok=True); L = open(f"{P}/{s}.txt").read().split(); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{P}/{s}.mkv", "-fps_mode", "passthrough", "-start_number", "0", f"{F}/{s}/u%04d.png"], check=True); U = sorted(glob.glob(f"{F}/{s}/u*.png")); assert len(U) >= len(L), (s, len(U), len(L)); [os.replace(u, f"{F}/{s}/{n}.png") for u, n in zip(U, L)]; [os.remove(u) for u in U[len(L):]]; print("unpacked", s, len(L))
