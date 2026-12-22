# Sound mix: voice, ducked music with the silence before the whale rain, effects.   python3 scripts/mix.py <out.wav>
import subprocess, sys, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/audio")); D = 39.0; B = "../../../beavers/assets/"
# file, start in film, volume, skip, length, fade in, fade out
A = [("whale.mp3", 0, 1.0, 0, 38, 0, 0),
 ("sfx-boom.mp3", 0, "'0.72*(0.24+0.76*exp(-max(0,t-0.28)*7))':eval=frame", 0, 5.6, 0, 2.5), (B + "sfx-whoosh.mp3", 5.65, .22, 0, 1.4, 0, 0), ("sfx-gulls.mp3", 5.8, 1.3, 9.0, 5.2, .4, .5),
 (B + "sfx-crate.mp3", 11.3, .55, 0, 1.4, 0, 0), (B + "sfx-ding.mp3", 14.1, .28, 0, 1.4, 0, 0), ("sfx-gulls.mp3", 15.95, 2.6, 1.1, 2.7, .15, .3),
 ("sfx-cheer.mp3", 18.45, .7, .5, 2.9, .3, .15), (B + "sfx-crate.mp3", 21.36, .6, 0, .6, 0, .2), ("sfx-boom.mp3", 21.5, .8, 0, .72, 0, .12),
 ("sfx-panic.mp3", 24.2, "'0.5+0.6*min(1,max(0,(t-1.35)*4))':eval=frame", .4, 2.6, .05, .4)] + [("sfx-splat.mp3", t - .47, v, 0, 1.0, 0, .2) for t, v in ((24.5, .25), (24.85, .25), (25.25, .3), (25.7, .55), (26.1, .6), (26.45, .4))] + [
 (B + "sfx-whoosh.mp3", 27.05, .35, 0, .6, 0, .1), ("sfx-splat.mp3", 27.03, .4, 0, 1.0, 0, .2), ("sfx-crush.mp3", 27.46, "'0.7*(0.5+0.5*exp(-t*9))':eval=frame", 1.0, 3.0, 0, .8), ("sfx-boom.mp3", 27.5, .16, 0, 1.0, 0, .6),
 (B + "sfx-whoosh.mp3", 30.0, .3, 0, 1.4, 0, 0), (B + "sfx-ding.mp3", 31.95, .3, 0, 1.4, 0, 0), ("sfx-gulls.mp3", 33.1, 1.6, 9.0, 5.6, .5, 1.0), (B + "sfx-whoosh.mp3", 35.85, .22, 0, 1.4, 0, 0), (B + "sfx-ding.mp3", 36.28, .32, 0, 1.5, 0, 0)]
cmd = ["ffmpeg", "-v", "error", "-y"]; f = []
def fx(L, fi, fo): return (f",afade=t=in:d={fi}" if fi else "") + (f",afade=t=out:st={L - fo}:d={fo}" if fo else "")
for i, (n, st, v, ss, L, fi, fo) in enumerate(A):
    cmd += ["-ss", str(ss), "-t", str(L), "-i", n]; f.append(f"[{i}]aresample=48000,aformat=channel_layouts=stereo,volume={v}{fx(L, fi, fo)},adelay={round(st * 1000)}:all=1[a{i}]")
n = len(A); cmd += ["-i", "music.mp3"]
f += ["[a0]asplit[v0][k0]", f"[k0]apad=whole_dur={D}[key]", f"[{n}]aresample=48000,asplit[ma][mb]", "[ma]atrim=0:21.55,afade=t=out:st=21.45:d=0.1,volume=.3[m1]", "[mb]atrim=28.6:45,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,volume=.17,adelay=24150:all=1[m2]", "[m1][m2]amix=inputs=2:normalize=0:duration=longest[mm]", "[mm][key]sidechaincompress=threshold=.03:ratio=2.2:attack=30:release=350[md]",
 "[v0]" + "".join(f"[a{i}]" for i in range(1, n)) + f"[md]amix=inputs={n + 1}:duration=longest:normalize=0,atrim=0:{D},apad=whole_dur={D},volume=1.6,alimiter=limit=.84:level=0[o]"]
subprocess.run(cmd + ["-filter_complex", ";".join(f), "-map", "[o]", "-ar", "48000", sys.argv[1]], check=True)
