# Clip → vertical TikTok with burned-in subtitles

Remotion project (`src/`) plus the HyperFrames agent skills (`.agents/skills`, linked into `.claude/skills`).

```bash
npm install
cp ~/Videos/my-clip.mp4 public/clip.mp4
npm run transcribe -- public/clip.mp4          # -> public/clip.json (word timings)
npm run studio                                 # preview + tweak at localhost:3000
npm run render -- TikTok out/tiktok.mp4        # 1080x1920 MP4 with captions burned in
```

Another file name: `npm run render -- TikTok out/x.mp4 --props='{"video":"x.mp4","captions":"x.json"}'`.
Non-English: `npm run transcribe -- public/clip.mp4 medium de`.

## BLACKOUT Part 2

```bash
cd part2 && python3 build_audio.py   # narration lines -> soundtrack + word timings
```
```bash
npm run render -- BlackoutPart2 out/blackout-part2.mp4
```

Narration lines and voices: `part2/lines.tsv` (regenerate one with `npx hyperframes tts`). Scenes: `src/blackout/`.

## Motivational shorts (Day One, The Wall, The Switch)

Narrated 9:16 shorts in a dark-stage / spotlight / neon-icon style. Each has a script (`lines.tsv`) and a soundtrack builder:

```bash
pip install kokoro-onnx soundfile scipy numpy
export STYLE=epic PAUSE_SCALE=0.85              # driving score that builds (or STYLE=soft / STYLE=ref)
cd dayone && python3 ../scripts/voice.py human-f && python3 build_audio.py   # also wall/, switch/; voice presets in scripts/voice.py
npx remotion render DayOne out/01-day-one.mp4      # TheWall, TheSwitch
```

Scenes: `src/dayone/` (shared drawing kit in `kit.tsx`), `src/shorts/`.

## Get Up (music only)

A 29 s, music-only short. Part 1 is a stick-figure parable: four runners called Talent, Luck, Motivation and You fall again and again, and only You keeps getting back up. Part 2 is a fast montage of quote cards, cut on the beat. There is no narration; all the text is on screen. The score is beat-locked at 120 BPM: an epic bed plus a phonk-style 808 and cowbell layer for the montage.

```bash
cd getup && python3 build_audio.py               # -> public/getup/audio.wav + timing.json (beat-locked events)
npx remotion render GetUp out/04-get-up.mp4
npx remotion still GetUpCover out/getup-cover.png
```

Scenes: `src/getup/` (`Stick.tsx` poses, `Cards.tsx` quote cards, `GetUp.tsx` timeline, `GetUpCover.tsx`).

Narrated version (deep male kokoro blend am_onyx + am_fenrir, pitched down 2.5 semitones, compressed, short dark room): `cd getup && python3 narrate.py samples` writes the voice candidates; `python3 narrate.py build onyx-fenrir` places the lines on the scene beats and card cuts, ducks the score under them, normalises to about −16 LUFS, and muxes `out/04-get-up-voice.mp4`.
