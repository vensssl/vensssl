# Absurd Archive New Year greeting 2027: notes

9:16, 14.25 s, 24 fps, 342 frames. All picture is Blender (bpy 5.3.1, Cycles, CPU) driven by code. The user writes Russian.

- Voice: ElevenLabs eleven_v4, "Nick - Pro British Radio Presenter" (`vItZUgtAwH5NTIeIf5al`), chosen by the user out of `audio/variants`. `audio/voice.py` makes voice.wav and words.json, `audio/mix.py` synthesises music (Jingle Bells, 1857, public domain) and all effects.
- `film/square.py` the one set; `film/guests.py` guests rebuilt in 3D from the older flat videos and the festive things; `film/legacy.py` pieces taken from the plane, Ken and lemon films; `film/shots.py` staging (`CUT` = the edit).
- Render: `film/worker.sh <branch> shot@k/n ...` on helper sessions, `film/collect.sh` gathers, `film/finish.py --out output/newyear.mp4` grades, adds captions and sound. Cover: `film/render.py cover --still 0 --w 1080 --spp 12`.
