"""Graded clip with sound out of partly rendered shots.  DST=<frames dir> python preview.py out.mp4 a-b [a-b ...]   (film frame numbers, b included)"""
import sys, os, subprocess
from finish import frame, W, H, FPS, R
if __name__ == "__main__":
    out = sys.argv[1]
    for i, r in enumerate(sys.argv[2:]):
        a, b = map(int, r.split("-")); p = f"{out}.{i}.mp4"
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(a / FPS), "-t", str((b - a + 1) / FPS), "-i", os.path.join(R, "audio/mix.wav"), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", p], stdin=subprocess.PIPE)
        for n in range(a, b + 1): ff.stdin.write(frame(n).tobytes())
        ff.stdin.close(); ff.wait()
    n = len(sys.argv) - 2; ins = sum((["-i", f"{out}.{i}.mp4"] for i in range(n)), [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", "".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True); [os.remove(f"{out}.{i}.mp4") for i in range(n)]; print("done", out)
