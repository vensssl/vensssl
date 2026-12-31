"""unit.py list | pack <shot@a-b> | unpack : final frames in runs of consecutive pictures, 10-bit, near lossless -> ../finalpack/<shot>.<a>-<b>.mkv"""
import sys, os, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__)); F, P = H + "/../out/final", H + "/../finalpack"; os.makedirs(P, exist_ok=True)
if sys.argv[1] == "pack":
    s, r = sys.argv[2].split("@"); a, b = map(int, r.split("-")); L = [f"{F}/{s}/{i:04d}.png" for i in range(a, b)]; miss = [x for x in L if not os.path.exists(x)]
    if miss: print("INCOMPLETE", sys.argv[2], len(miss)); sys.exit(1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-start_number", str(a), "-i", f"{F}/{s}/%04d.png", "-frames:v", str(b - a), "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv444p10le", f"{P}/{s}.{a}-{b}.mkv"], check=True); print("packed", sys.argv[2], os.path.getsize(f"{P}/{s}.{a}-{b}.mkv") // 1024, "KB")
else:
    for m in sorted(glob.glob(P + "/*.mkv")): s, r = os.path.basename(m)[:-4].split("."); a, b = map(int, r.split("-")); os.makedirs(f"{F}/{s}", exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", m, "-pix_fmt", "rgb48be", "-start_number", str(a), f"{F}/{s}/%04d.png"], check=True)
