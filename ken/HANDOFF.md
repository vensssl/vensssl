# The Orangutan Who Outsmarted a Zoo: notes

Absurd Archive short, 9:16, 39.5 s, 24 fps, 948 frames. All picture is Blender (bpy 5.3.1, Cycles, CPU) driven by code; narration is ElevenLabs (`audio/ken.mp3`, voice of the plane film); music and effects are synthesised in `audio/mix.py`. The user writes Russian. Do not regenerate the voice without asking.

- `film/apes.py` orangutans, `folk.py` people, `sets.py` + `detail.py` places, `shots.py` staging (`CUT` = the edit), `render.py` one shot, `finish.py` haze, grade, captions, encode.
- `film/dry.py <shot>` reports hands that miss their prop and meshes that cut into each other; run it after any staging change.
- Render: `film/worker.sh <shots>` (720 px wide, enlarged to 1080x1920). Helpers pushed frames to `claude/ken-render-1..3`; `film/collect.sh` gathers them. The final `fooled` and `club` frames were re-rendered on the main machine and are not on any branch.
- Assemble: `DST=<frames> python film/finish.py --out output/ken_allen.mp4 --crf 20`.
