# The Baboon Who Ran a Railway: notes

Absurd Archive short, 9:16, 24 fps, 988 frames (41.2 s) and a 20.8 s YouTube cut. Picture: Blender (bpy 5.3.1, Cycles, CPU) driven by code. The user writes Russian. Narration `audio/baboon.mp3` (ElevenLabs, voice of the lemon film) is paid: never regenerate without asking. ElevenLabs is also allowed for the cover image.

- `film/loco.py` train and track, `smoke.py` steam cards, `crew.py` characters, `karoo.py` station, `sets2.py` market, compartment, pay window, aquarium, `stage.py` staging tools, `shots.py` the shots (`SRC` = edit), `render.py` one shot, `finish.py` grade, captions, encode, `gate.py` train stills, `cast_sheet.py` characters, `audio/mix.py` all effects and music.
- Draft: `film/draft.sh <shots>`; helper sessions ran `film/worker.sh <branch> draftpack <shots>`, `pack.py unpack` restores frames. Assemble with `DST=<frames> python film/finish.py [--yt] --h 1280 --out ...`.
- State: draft sent for approval (every second frame, 396 px wide). Not started before approval: full render, cover.

For the final: half-full level of the bottle is hidden by the hand; steam of the second whistle hides behind the chimney; the post that wipes the seasons shot stays in frame about half a second; small neck stub when Jack turns in the opera glasses; run a collision check on every shot.
