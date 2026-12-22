# Sound mix for part 1. python3 scripts/mix1.py out.wav
import subprocess, sys, os
os.chdir(os.path.join(os.path.dirname(__file__), "../assets/audio")); D = 62.4
# file, start in film, volume, trim start, length, fade in, fade out
A = [("vo-1", .3, 1.25, 0, 61, 0, 0), ("stagger", 0, 1.6, 0, 4.05, 0, .3), ("sfx-whoosh", 3.85, .22, 0, 1.5, 0, 0), ("car", 4.05, 2.4, 5.0, 3.1, .15, .3), ("car", 6.2, .45, 10.6, 1.0, 0, .2), ("sfx-whoosh", 6.95, .2, 0, 1.5, 0, 0), ("snore", 7.2, 3.6, .3, 3.6, .1, .4),
 ("crowd", 10.85, .17, 0, 5.3, .3, .3), ("sfx-ding", 12.0, .22, 0, 1.5, 0, 0), ("crowd", 16.1, .11, 6, 7.5, .3, .3), ("fall", 17.95, .8, 0, 2.5, 0, .4), ("sfx-whoosh", 21.4, .35, 0, 1.5, 0, 0), ("fall", 22.62, .55, .1, .7, 0, .3), ("car", 20.3, 1.2, 5.5, 3.2, .3, .4), ("sfx-whoosh", 23.4, .2, 0, 1.5, 0, 0),
 ("crowd", 23.6, .13, 10, 12.2, .5, .5), ("sfx-whoosh", 32.75, .4, 0, 1.5, 0, 0), ("sfx-ding", 34.5, .25, 0, 1.5, 0, 0), ("crowd", 35.7, .1, 2, 3.2, .1, .3), ("stagger", 39.0, .8, 0, 3.2, .3, .4), ("fall", 46.75, .8, .1, 1.5, 0, .3), ("sfx-ding", 48.75, .35, 0, 1.5, 0, 0), ("thermo", 54.15, .75, 0, 3.6, 0, .4), ("sfx-whoosh", 57.7, .3, 0, 1.5, 0, 0)]
cmd = ["ffmpeg", "-v", "error", "-y"]; f = []
for i, (n, st, v, ss, L, fi, fo) in enumerate(A):
    cmd += ["-ss", str(ss), "-t", str(L), "-i", n + ".mp3"]
    f.append(f"[{i}]aresample=48000,aformat=channel_layouts=stereo,volume={v}" + (f",afade=t=in:d={fi}" if fi else "") + (f",afade=t=out:st={L-fo}:d={fo}" if fo else "") + f",adelay={int(st*1000)}:all=1[a{i}]")
n = len(A); cmd += ["-i", "music-1.mp3"]
f.append(f"[a0]asplit[v0][k0];[k0]apad=whole_dur={D}[key]"); f.append(f"[{n}]aresample=48000,volume=.23,atrim=0:{D},afade=t=out:st={D-1.6}:d=1.6[m]"); f.append("[m][key]sidechaincompress=threshold=.03:ratio=2.5:attack=30:release=350[md]")
f.append("[v0]" + "".join(f"[a{i}]" for i in range(1, n)) + f"[md]amix=inputs={n+1}:duration=longest:normalize=0,atrim=0:{D},apad=whole_dur={D},loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=48000[o]")
subprocess.run(cmd + ["-filter_complex", ";".join(f), "-map", "[o]", sys.argv[1]], check=True)
