# Raw narration -> assets/audio/whale.mp3 with the pauses the picture needs, plus word timings in film time.
import json, os, subprocess
os.chdir(os.path.join(os.path.dirname(__file__), "../assets/audio"))
W = """In .0 .16|1970, .24 1.52|Oregon 1.6 2|blew 2.16 2.36|up 2.4 2.56|a 2.6 2.64|whale. 2.72 3.28|It 3.68 3.76|went 3.84 4.08|very 4.32 4.64|wrong. 4.72 5.2
It 5.6 5.68|was 5.76 5.84|dead, 5.92 6.48|it 6.56 6.64|weighed 6.72 6.96|eight 7.04 7.2|tons, 7.28 7.92|and 8 8.08|the 8.16 8.24|whole 8.36 8.48|beach 8.64 8.96|smelled 9.04 9.44|terrible. 9.6 10.16
So 10.64 10.72|they 10.8 10.88|called 11 11.12|the 11.16 11.2|highway 11.32 11.52|department. 11.6 12.24|Their 12.56 12.72|plan? 12.92 13.2|Half 13.6 13.84|a 13.92 13.96|ton 14 14.24|of 14.32 14.4|dynamite. 14.48 15.2
The 15.6 15.68|seagulls 15.76 16.24|would 16.32 16.4|eat 16.48 16.56|the 16.6 16.64|small 16.76 16.88|pieces. 16.96 17.52
People 17.92 18.16|came 18.24 18.32|to 18.4 18.48|watch. 18.56 19|They 19.12 19.28|even 19.4 19.52|cheered. 19.68 20.24
Then 20.8 21.04|it 21.28 21.36|started 21.44 21.84|raining 22 22.4|whale. 22.56 23.2
One 23.44 23.6|piece 23.68 24|crushed 24.04 24.24|a 24.28 24.32|car 24.4 24.72|400 24.88 25.36|metres 25.52 25.84|away. 26 26.24
And 26.64 26.72|most 26.8 26.96|of 27.04 27.08|the 27.12 27.2|whale? 27.28 27.6|Still 28 28.24|there. 28.32 28.8
Today, 29.2 29.76|the 29.8 29.84|town 29.92 30.16|has 30.24 30.32|a 30.36 30.4|park 30.48 30.8|named 30.92 31.04|after 31.12 31.36|it. 31.44 31.84"""
AT = [.4, 6.1, 11.2, 16.3, 18.8, 23.25, 26.9, 30.3, 33.2]   # where each line starts in the film
paras = [[(a, float(b), float(c)) for a, b, c in (w.split() for w in l.split("|"))] for l in W.split("\n")]
f, words = [], []
for i, p in enumerate(paras):
    s = max(0, p[0][1] - .12) if i else 0; e = (p[-1][2] + paras[i + 1][0][1]) / 2 if i < len(paras) - 1 else 40
    d = AT[i] - (p[0][1] - s)
    f.append(f"[0]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,adelay={int(d * 1000)}:all=1[p{i}]")
    words += [dict(text=t, start=round(a - p[0][1] + AT[i], 2), end=round(b - p[0][1] + AT[i], 2), line=i) for t, a, b in p]
json.dump(words, open("words.json", "w"), indent=0)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "whale-raw.mp3", "-filter_complex", ";".join(f) + ";" + "".join(f"[p{i}]" for i in range(len(paras))) + f"amix=inputs={len(paras)}:normalize=0:duration=longest[o]", "-map", "[o]", "-b:a", "192k", "whale.mp3"], check=True)
print(words[-1])
