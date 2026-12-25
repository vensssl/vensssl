# He Parked a Plane Outside a Bar: handoff

Absurd Archive short, 9:16, 50.0 s, 24 fps, 1200 frames. Everything is Blender (bpy 5.3.1, Cycles, CPU) driven by code. No video generators, no vidIQ. The user writes Russian; answer in Russian, briefly.

## State
- Draft of the whole film approved ("the rest is fine"): `output/plane_bar_draft.mp4`. Quality frames: `output/12_frames.jpg`.
- **New nose for the man in the green coat (`doubter2`): done, already in the code** (`nose=("natural", 1.25)` in `film/people.py`, built in `film/cast.py`). It grows out of the face, with bridge, wings and nostrils; the user found the old hanging one indecent. Approved look: `output/new_nose.png`. The draft video still shows the OLD nose, so do not copy anything from the draft; the final render picks the new one up by itself. Check it in the bet, again and mistake shots.
- Music: ElevenLabs jazz `plane/audio/raw/jazz11.mp3` (450 credits, paid). The user likes it, keep it; `final.sh` mixes it in.
- **Decided: final render in 720p (W=720), enlarged to 1080x1920, every frame truly rendered.** Not started anywhere yet: the user moved to a new chat to start it there. Comparison: `output/compare_720_1080.jpg`.
- Do not spend more ElevenLabs credits without asking.

## Left to do
1. `bash plane/film/setup.sh; export PY=$HOME/bl/bin/python`
2. Collision check on every frame: `PY=$PY plane/film/clipall.sh` (results in `plane/out/clip/full`). Only sampled frames were checked, before the pilot's exit (hook) and court camera were restaged. Known harmless pairs: guest on her stool under the skirt, bartender behind the counter, hands touching what they hold, tyres on the road.
3. `PY=$PY W=720 plane/film/final.sh` in the background. Resumable. Measured at 1080p, 8 samples: about 20 h for all; first single frames at 720p: bet 27 s against 49 s, hook 52 s against 77 s, so roughly 10-13 h. final.sh pushes `output/plane_bar.mp4` to the branch by itself.
4. Check: 1200 frames, first/middle/last frame of each shot, sound level about -14 LUFS. Send `output/plane_bar.mp4`, 12 frames, the cast picture and the list of problems found and fixed.

## Files
`film/cast.py` people, `people.py` clothes and cast, `props.py` surfaces, plane, cars, `sets2.py` places, `shots.py` the shots (`CUT` = timing), `render.py` one shot, `finish.py` grade, haze, titles, captions, encode, `clip.py` collisions, `audio/mix.py` voice, effects, music, `audio/jazz.py` unused code-made jazz.
