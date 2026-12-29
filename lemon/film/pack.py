"""Frames of one shot <-> a small file for git.   pack.py pack <frames dir> <shot> <out dir>  |  pack.py unpack <in dir> <shot> <frames dir>
Colour goes as 12-bit RGB HEVC at a visually lossless level, the haze maps lossless."""
import sys, os, glob, subprocess
mode, a, shot, b = sys.argv[1:]; N = "[0-9][0-9][0-9][0-9]"; ff = ["ffmpeg", "-v", "error", "-y"]
if mode == "pack":
    os.makedirs(b, exist_ok=True); n = len(glob.glob(f"{a}/{shot}/{N}.png")); m = len(glob.glob(f"{a}/{shot}/{N}.mist.png"))
    subprocess.run([*ff, "-framerate", "24", "-start_number", "0", "-i", f"{a}/{shot}/%04d.png", "-c:v", "libx265", "-preset", "medium", "-crf", os.environ.get("CRF", "4"), "-pix_fmt", "gbrp12le", "-x265-params", "log-level=error", f"{b}/{shot}.mkv"], check=True)
    if m: assert m == n; subprocess.run([*ff, "-framerate", "24", "-start_number", "0", "-i", f"{a}/{shot}/%04d.mist.png", "-c:v", "ffv1", "-pix_fmt", "gray", f"{b}/{shot}.mist.mkv"], check=True)
    print("PACKED", shot, n, "frames", os.path.getsize(f"{b}/{shot}.mkv") // 1024, "KB")
else:
    d = f"{b}/{shot}"; os.makedirs(d, exist_ok=True)
    subprocess.run([*ff, "-i", f"{a}/{shot}.mkv", "-start_number", "0", "-pix_fmt", "rgb48be", "-compression_level", "1", f"{d}/%04d.png"], check=True)
    if os.path.exists(f"{a}/{shot}.mist.mkv"): subprocess.run([*ff, "-i", f"{a}/{shot}.mist.mkv", "-start_number", "0", "-pix_fmt", "gray", f"{d}/%04d.mist.png"], check=True)
    print("UNPACKED", shot, len(glob.glob(f"{d}/{N}.png")), "frames")
