# Roman Hangover Cure: notes

Absurd Archive short, 9:16, 24 fps, 40 s. All picture is Blender (bpy 5.3.1, Cycles, CPU) driven by code. The user writes Russian. The look must stay the cartoon style of the earlier films, with worked-out faces (natural noses, folds, hair in fine locks). Realistic humans were tried and rejected.

- `film/romans.py` cast (guy, pliny, Owl, Eel, passers-by), `film/rome.py` sets and props, `film/tex.py` painted textures, `film/shots.py` the seven shots (`CUT` = edit, `STILL` = storyboard moments). The rest is the series kit from the baboon and lemon films.
- `film/flex.py` one-piece bending sleeves, trousers and bare arms (the old two-piece limbs tore the stripes at elbows and knees). `film/check.py <shot> [t,..]` lists limbs passing through things and hands the camera cannot see: run it on every shot and several times before rendering.
- `film/mouth.py` real opening mouth (jaw, lips, teeth, tongue) for the Guy: `pose(gape=(half width, up, down, jaw))`; the painted "o"/"open" mouths were rejected.
- Setup `film/setup.sh`; one still `still.py <shot> out.png w spp [t]`; full-size stills `hero.sh spp shots...`; characters `sheet2.py`.
- Rules: no vidIQ. Paid calls only after the user has seen price and balance and said yes. Narration: ElevenLabs eleven_v4, voice of the eggnog film `BAOICrHKJseZwwbJTrqi`, 637 credits a take. Music and effects are synthesised in code (`audio/`).
- Narration `audio/narration.mp3` (ElevenLabs, paid, 637 credits, approved by the user): never regenerate without asking. `audio/voice.py` -> voice.wav + words.json, `audio/mix.py` -> mix.wav. Edit: `_c` in `film/shots.py`.
- Frames: `film/worker.sh <branch> <packdir> <w> <spp> <step> shots...` on helper sessions, `film/unpack.py <packdir> <dst> <step>`, then `DST=<dst> film/finish.py --out file.mp4 [--h 1280]` (slow: run it in the background, about 6 min).
- State: FINISHED, delivered to the user. `review/final.mp4` (1080x1920, 24 fps, 44.08 s; frames rendered at 900x1600, 8 spp), cover `review/cover_elevenlabs.jpg` (518 ElevenLabs credits; own render in `review/cover.jpg`), post text `POST.md`. Final frames are in `finalpack/`; `film/assemble.sh` joins them.
- Pliny NH XXX 145: sense confirmed (owl eggs in wine for three days put drunkards off wine); the exact Latin wording was not compared with a printed text.
