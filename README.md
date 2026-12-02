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

## Next Door (two looks)

```bash
cd nextdoor && python3 build_audio.py   # voice.mp3 -> soundtrack + word timings
```
```bash
npm run render -- NextDoorFlat out/next-door-flat.mp4   # clean outlined cartoon
```
```bash
npm run render -- NextDoorFilm out/next-door-film.mp4   # same drawings, film lighting + grade
```

Scenes: `src/nextdoor/scenes.tsx`; characters: `chars.tsx`; phone UI: `phone.tsx`; look switch + lights: `kit.tsx`.
Quick check frames: `node scripts/stills.mjs out/stills NextDoorFlat,NextDoorFilm 5,20,40`.

## Next Door Part 2

```bash
cd nextdoor2 && python3 build_audio.py   # public/next-door-2/voice.mp3 + lines.tsv -> soundtrack + word timings
```
```bash
npm run render -- NextDoor2 out/next-door-part2.mp4
```

Phrase times in the voice: `nextdoor2/lines.tsv` (from silence detection). Scenes follow those times: `src/nextdoor2/scenes.tsx`; new props (lock screen, voicemail, headstone, police tape, silhouette, name card): `src/nextdoor2/props.tsx`. Reuses Part 1's characters, phone and lighting from `src/nextdoor/`.
