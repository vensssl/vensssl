# Roman Hangover Cure: notes

Absurd Archive short, 9:16, 24 fps, 40 s. All picture is Blender (bpy 5.3.1, Cycles, CPU) driven by code. The user writes Russian. The look must stay the cartoon style of the earlier films, with worked-out faces (natural noses, folds, hair in fine locks). Realistic humans were tried and rejected.

- `film/romans.py` cast (guy, pliny, Owl, Eel, passers-by), `film/rome.py` sets and props, `film/tex.py` painted textures, `film/shots.py` the seven shots (`CUT` = edit, `STILL` = storyboard moments). The rest is the series kit from the baboon and lemon films.
- `film/flex.py` one-piece bending sleeves, trousers and bare arms (the old two-piece limbs tore the stripes at elbows and knees). `film/check.py <shot> [t,..]` lists limbs passing through things and hands the camera cannot see: run it on every shot and several times before rendering.
- `film/mouth.py` real opening mouth (jaw, lips, teeth, tongue) for the Guy: `pose(gape=(half width, up, down, jaw))`; the painted "o"/"open" mouths were rejected.
- Setup `film/setup.sh`; one still `still.py <shot> out.png w spp [t]`; full-size stills `hero.sh spp shots...`; characters `sheet2.py`.
- Rules: no vidIQ. Paid calls only after the user has seen price and balance and said yes. Narration: ElevenLabs eleven_v4, voice of the eggnog film `BAOICrHKJseZwwbJTrqi`, 637 credits a take. Music and effects are synthesised in code (`audio/`).
- State: storyboard `review/01..07` (graded with `film/grade.py`) sent for approval. Hands must truly hold or rest on things: the user checks this. Not started: narration, animation, sound, cover, post text. `queue.sh`, `worker.sh`, `audio/` still carry the baboon film paths and cues.
