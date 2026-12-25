# He Parked a Plane Outside a Bar: handoff

Absurd Archive short, 9:16, 50.0 s, 24 fps, 1200 frames. Everything is Blender (bpy 5.3.1, Cycles, CPU) driven by code. No video generators, no vidIQ. The user writes Russian; answer in Russian, briefly.

## State
- Draft of the whole film approved ("the rest is fine"): `output/plane_bar_draft.mp4`. Quality frames: `output/12_frames.jpg`.
- Asked for after the draft and done: the tall man's (green coat) nose is part of his face (`output/new_nose.png`); jazz from ElevenLabs is `plane/audio/raw/jazz11.mp3` (450 credits, paid; the user likes it, keep it).
- Decided by the user: **final at W=720**, jazz11 stays, new nose. Preview of the restaged bar entrance and the nose sent: `output/preview_door_nose.mp4`; approved by the user ("всё подходит").
- Do not spend more ElevenLabs credits without asking.

## Left to do
1. `bash plane/film/setup.sh; export PY=$HOME/bl/bin/python`
2. Collision check on every frame: done, pilot through door/counter (hook) and passers-by against cars (top) fixed. Re-run after staging changes: `PY=$PY plane/film/clipall.sh`. Single stills of `landing` must include a frame before 68.
3. `PY=$PY W=720 plane/film/final.sh` in the background (started 2026-12-25; frames live only in that container, `plane/out/final720`). Resumable. Measured at 1080p, 8 samples: about 20 h for all; first single frames at 720p: bet 27 s against 49 s, hook 52 s against 77 s, so roughly 10-13 h. final.sh pushes `output/plane_bar.mp4` to the branch by itself.
4. Check: 1200 frames, first/middle/last frame of each shot, sound level about -14 LUFS. Send `output/plane_bar.mp4`, 12 frames, the cast picture and the list of problems found and fixed.

## Files
`film/cast.py` people, `people.py` clothes and cast, `props.py` surfaces, plane, cars, `sets2.py` places, `shots.py` the shots (`CUT` = timing), `render.py` one shot, `finish.py` grade, haze, titles, captions, encode, `clip.py` collisions, `audio/mix.py` voice, effects, music, `audio/jazz.py` unused code-made jazz.
