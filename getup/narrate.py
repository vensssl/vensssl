"""Narrated version of Get Up: deep, slow, gritty male voice over the existing score.
  python3 narrate.py samples          -> vo-samples/<voice>.wav (first 4 lines, each candidate)
  python3 narrate.py build VOICE      -> vo/<id>.wav, ../public/getup/audio-voice.wav, ../out/04-get-up-voice.mp4"""
import os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
sys.path.insert(0, '../scripts')
from voice import kokoro
from audiokit import SR, lp

VOICES = {   # kokoro blends only; no cloning
    "onyx-fenrir":   [("am_onyx", .55), ("am_fenrir", .45)],
    "michael-fenrir": [("am_michael", .5), ("am_fenrir", .3), ("am_onyx", .2)],
    "george":        [("bm_george", .8), ("bm_fable", .2)],
}
LANG = {"george": "en-gb"}
SEMITONES = -2.5

# start times, aligned to the scene beats and card cuts in GetUp.tsx / timing.json
LINES = [
    (0.2, "Four runners. One race."), (2.0, "Talent. Luck. Motivation. And you."), (4.0, "Everyone falls."),
    (5.15, "Talent stays down."), (7.05, "Luck runs out."), (8.6, "Motivation quits."), (10.0, "But you? You keep going."),
    (11.6, "They laugh."), (12.6, "It hurts."), (13.6, "Nobody's watching."), (14.9, "Get up."), (15.7, "Every. Single. Time."),
    (17.15, "It's you versus you."), (18.6, "Try again. And again."), (20.6, "Remember why you started."),
    (22.1, "Trust the process."), (23.6, "Don't stop until you're proud."), (25.25, "That's obsession."), (26.6, "Just keep going."),
]

def chain(tempo=1.0):
    return ",".join(([f"atempo={tempo:.4f}"] if tempo != 1 else []) + [
        f"rubberband=pitch={2 ** (SEMITONES / 12):.4f}:formant=shifted:transients=smooth",   # bigger chest: formants come down too
        "highpass=f=55", "lowpass=f=11000",
        "equalizer=f=110:t=q:w=0.9:g=4", "equalizer=f=350:t=q:w=1.2:g=-3", "equalizer=f=2800:t=q:w=1.0:g=2.5",
        "deesser=i=0.4",
        "acompressor=threshold=-22dB:ratio=3.5:attack=6:release=120:makeup=4",
        "acompressor=threshold=-12dB:ratio=6:attack=2:release=60",
        "aecho=0.8:0.55:28|47|71:0.16|0.11|0.07",       # short, dark room
        "volume=5dB", "alimiter=limit=0.9",
    ])

def say(text, voice, out, speed=0.9, tempo=1.0):
    k = kokoro(); style = sum(k.get_voice_style(v) * w for v, w in VOICES[voice])
    a, sr = k.create(text, voice=style, speed=speed, lang=LANG.get(voice, "en-us"))
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f: raw = f.name
    sf.write(raw, a, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", chain(tempo), "-ar", str(SR), "-ac", "1", out], check=True)
    os.unlink(raw)

def trimmed(p):
    a, s = sf.read(p); i = np.where(np.abs(a) > 0.01)[0]
    return a[max(0, i[0] - int(.02 * s)): i[-1] + int(.25 * s)]   # keep the room tail

if sys.argv[1] == "samples":
    os.makedirs("vo-samples", exist_ok=True)
    for v in VOICES:
        say(" ".join(t for _, t in LINES[:4]), v, f"vo-samples/{v}.wav"); print(v)
    sys.exit()

voice = sys.argv[2]; os.makedirs("vo", exist_ok=True)
music, _ = sf.read("../public/getup/audio.wav"); N = len(music)
vo = np.zeros(N); placed = []; prev_end = 0.0
TAIL = 0.25   # room tail kept after each line; tails may overlap, words may not
for k, (st, text) in enumerate(LINES):
    st = max(st, prev_end + 0.08)
    out = f"vo/{k + 1:02d}.wav"; say(text, voice, out); a = trimmed(out)
    nxt = LINES[k + 1][0] if k + 1 < len(LINES) else N / SR - 0.6
    room = nxt - st - 0.06
    if len(a) / SR - TAIL > room:   # too long for its slot: speed it up a little (max 12%)
        say(text, voice, out, tempo=min(1.12, (len(a) / SR - TAIL) / room)); a = trimmed(out)
    i = int(st * SR); a = a[:N - i]; vo[i:i + len(a)] += a
    prev_end = st + len(a) / SR - TAIL
    placed.append((round(st, 2), round(prev_end, 2), text))
for p in placed: print(*p, sep="\t")
# duck the score under the voice
env = lp(np.abs(vo), 5); env /= env.max() + 1e-9
music = music * (1 - 0.55 * np.clip(env * 3, 0, 1))
mix = vo * 1.0 + music
sf.write("../.tmp-mix.wav", mix.astype(np.float32), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "../.tmp-mix.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", str(SR), "../public/getup/audio-voice.wav"], check=True)
os.unlink("../.tmp-mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "../out/04-get-up.mp4", "-i", "../public/getup/audio-voice.wav", "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "../out/04-get-up-voice.mp4"], check=True)
print("wrote ../out/04-get-up-voice.mp4")
