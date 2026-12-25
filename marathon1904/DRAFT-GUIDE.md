# Draft: guide for the section sessions

You build ONE part of an animated detective film (5:04, 16:9) about the 1904 Olympic marathon and render its draft. The main session assembles everything. Read `SCRIPT-DETECTIVE.md` (story), this file, then `film/shared.py` and `film/shots.py`, then skim `film/sets.py` and the `Char` class, `pose()`, `grasp()`, `palm()` in `film/kit.py`. Look at `out/stills/*.png` for the approved look. The look, the cast and the sets are approved: do not redesign them.

## Setup (about 2 minutes)
    python3.11 -m venv ~/bl && ~/bl/bin/pip install -q "bpy==4.5.*" OpenEXR opencv-python-headless pillow numpy

## What you write
Only `film/secN.py` (one file per section) and, if needed, files under `assets/`. Do not edit kit.py, sets.py, shots.py, shared.py, clash.py, draft.py: other sessions use them. If one has a bug, work around it in your file and tell the main session.

    from shared import *
    def s301():
        m = M(); set_stadium(m); light_warm(); cam = Cam(45, 3)
        c = Char(**LORZ); own("lorz", c.root); P = people()
        def f(t):                       # t = seconds from the start of the shot; must be a pure function of t
            k, v = gait(c, t); c.pose(loc=(0, 1.5 - v * t, 0), mouth="grin", lid=blink(t), **k)
            cheer(t, P); cam.at((-2, -4, 1.2), (0, 0, 1.2), t=t)
        return f
    SHOTS = {301: (73.75, 81.0, s301, dict(expo=.3, haze=HAZE["finish"]))}   # film seconds, no gaps between shots

`film/test_shared.py` is a working example of the stadium, desk and road sets. Characters face -Y; +x is their left. `own(name, obj...)` registers everything the clash test must compare: every character and every prop near one. For objects held in a hand use `grasp()` (real finger wrap) and move the object with the hand; for an open hand use `palm()`. Seated people: `sit=True` for suits, and see `s_car` in shots.py.

## Rules from the owner (they rejected earlier work for these)
1. Nobody and nothing passes through anything: hands, props, people, ground, furniture. The driver holds the wheel with both hands. Every shot must end with 0 problems in `--sweep`. Fix the pose; never raise the tolerance or drop an object from `own()`. A prop meant to touch (a hat on a table) may touch.
2. Things move. No frozen characters: weight shifts, blinks, glances, breathing (`bob`, `blink`), and a slow camera move in every shot. Feet do not slide (use `gait` speed).
3. Faces act the line that is being said. Something new or absurd on screen every few seconds, on the word that names it (times below).
4. Film look: strong composition, foreground and background, faces lit. No empty sets, no text except props.
5. New people: vary the skull, nose, hair and beard as in the cast. Men must look like men. Reuse `folk`/`person` for crowds.
6. No blood, no gore. Nothing paid: do not call any generation service (ElevenLabs, vidIQ, Picsart, Meshy...). Do not start other sessions.

## Commands (run from `film/`)
    ~/bl/bin/python draft.py sec3 --still 301:1.5,302:.4     # quick looks -> out/draft/still-*.png, LOOK at each one
    ~/bl/bin/python draft.py sec3 --sweep --shots 301,302      # clash test along the movement
    ~/bl/bin/python draft.py sec3 --fps 8 --part 0/2 --threads 2   # draft frames; run parts side by side

Check at least a start, middle and end still of every shot at `--w 960` before the draft render. Fix what looks wrong: crossed hands, floating feet, a head out of frame, dark faces, wrong eyelines.

## Delivery
1. Render the draft of your whole part: `--fps 8 --w 640 --spp 6`. Frame names carry the film time, so parts fit together.
2. `mkdir -p ../out/deliver && tar cf ../out/deliver/<A|B|C>.tar -C ../out/draft $(cd ../out/draft && ls f*.png)`; if it is over 90 MB convert the frames to JPG quality 92 first.
3. `git add -f` the tar, add secN.py and assets, commit, push to your own branch only. No pull request.
4. Send the main session a short message (session id is in your task): what is done, clash result per shot, anything you doubt.
Commit and push working code early too, so nothing is lost.

## Storyboard (film seconds). Improve the staging if you see a better idea, keep the beats and times.

### Session A: sections 2 and 3 (`sec2.py`, `sec3.py`), 38.91 to 119.54
- **201** 38.91-45.6 fair: Felix-free wide of the fair (`set_fair`), crowd strolling, wheel turning, boats drifting; camera glides past the giant sign.
- **202** 45.6-49.7 push in on the giant WORLD'S FAIR sign, then tilt down to the tiny "olympics" arrow, which slips and hangs crooked on "the thing behind it".
- **203** 49.7-55.35 Hicks healthy at the start (same skull as HICKS with a normal skin tone and no bags): stern portrait, warming up; on "Number twenty" we see the bib.
- **204** 55.35-59.3 start line: a row of varied runners (Hicks, Lorz, Felix, RUN5 and others) under the sun; a big wooden thermometer beside them climbs past 90 on "ninety degrees".
- **205** 59.3-62.8 high view of the road through hills, pack of runners raising dust.
- **206** 62.8-68.1 a 1904 car (`car`) with two officials drives beside coughing runners; dust rolls over them.
- **207** 68.1-73.75 runners give up one by one: sit, lie down in the grass; a wooden scoreboard flips 32 to 14; Hicks runs on alone.
- **301** 73.75-81.0 desk (`set_desk`, `dossier`): Lorz's file lands on "Suspect number one", camera pushes to the photo; a gold cup stands beside it for "a motive".
- **302** 81.0-86.5 Lorz bursts into the stadium, arms wide, crowd bouncing, confetti.
- **303** 86.5-94.4 Alice Roosevelt (elegant lady, big hat, blue dress) holds out the wreath; Lorz glows, not one drop of sweat; slow push to his too-perfect smile on "A little too wonderful".
- **304** 94.4-97.2 road: Lorz hops with a cramp, holds his leg.
- **305** 97.2-101.9 the car shot (`s_car` in shots.py is the approved frame): moving car, he waves, sips lemonade, exhausted runners behind.
- **306** 101.9-105.8 the car steams and dies; driver shrugs; Lorz climbs out fresh and jogs off.
- **307** 105.8-112.0 stadium: a man in the crowd points; cheering stops, everybody stares; Lorz freezes under the wreath, then an awkward grin on "it was a joke".
- **308** 112.0-115.1 desk: stamp BANNED hits the Lorz file, then a second one, NOT A KILLER.
- **309** 115.1-119.54 far away on the road, tiny car, Lorz still waving; end on his waving hand on "Waving".

### Session B: sections 4 and 5 (`sec4.py`, `sec5.py`), 119.54 to 205.22
- **401** 119.54-124.3 desk: Sullivan's file lands; push to the photo.
- **402** 124.3-128.6 Sullivan (`SULL`) in a dark office, one lamp, blinds of light, writing in a notebook; looks up at us on "strange decision".
- **403** 128.6-134.5 tabletop model of the course: long road with little flags; one tiny blue drop on "one", a little well on "mile twelve"; the rest is desert.
- **404** 134.5-141.3 Sullivan drinks iced lemonade slowly while the window behind him shows a thirsty runner staring in; he ticks the notebook.
- **405** 141.3-144.2 road: a runner stops, sways, falls flat like a plank on "falls down". Dust puff.
- **406** 144.2-152.1 William Garcia (moustached runner) running into a wall of dust, coughing; then lying by the road, two men with a stretcher; on "He survives. Barely" one thumb goes up.
- **407** 152.1-156.6 desk: file, notebook lands next to it, then an empty bottle outline: a "?" card on "no poison".
- **408** 156.6-164.13 Sullivan on a platform with a stopwatch; behind him a row of collapsed runners like lab mice with numbers; he makes a tick and tips his hat on "called sport".
- **501** 164.13-169.4 desk: Felix's file; a Cuban postcard and a letter slide in.
- **502** 169.4-172.2 dice game: Felix at a barrel table with two sharp men, dice roll, coins pulled away, his face drops.
- **503** 172.2-175.8 he rides a hay cart / walks with his suitcase along the road, thumb out.
- **504** 175.8-178.4 start line: big scissors cut his trouser leg (`FELIX` wears the ragged shorts after the cut; long trousers before: build a trouser variant), snip on "cut".
- **505** 178.4-187.3 orchard in gold light, thriller mood: he creeps between trees, a hand reaches for something in the grass. Slow.
- **506** 187.3-190.2 macro: one apple, a worm looks out. Comic stop.
- **507** 190.2-193.8 he eats it, happy; then his face turns green.
- **508** 193.8-200.8 he lies down under the tree, beret under his head, sleeps; runners pass behind; a snail overtakes him.
- **509** 200.8-205.22 desk: stamp VICTIM on his file, an apple core rolls in on "Of fruit".

### Session C: sections 6 and 7 (`sec6.py`, `sec7.py`), 205.22 to 304.53
- **601** 205.22-209.6 desk: three files with stamps CHEATER, NO POISON, ASLEEP; a gloved hand is not needed; files are swept aside one by one.
- **602** 209.6-217.6 the finish shot again (`s_finish` in shots.py is the approved frame; use set_stadium and the same poses). Time is frozen: crowd and dust stopped. The camera leaves Hicks's face on "Not at Hicks", drifts to the trainers on "the men holding him", ends in a macro on the vial in the tall trainer's pocket on "His own team".
- **603** 217.6-221.8 road, afternoon: Hicks begs with both hands for a glass of water; the round trainer pulls it away on "They said no" and pours it out on the ground.
- **604** 221.8-229.2 like a cooking show: table by the car, two trainers side by side; egg cracks, vial tips one drop, brandy pours, spoon stirs; a rat on the table looks at the vial and shakes its head on "Rat poison".
- **605** 229.2-236.8 Hicks drinks it; hair stands up, eyes snap wide, he shoots off like a spring; trainers applaud.
- **606** 236.8-241.8 he slows, sways, goes greener; tall trainer looks at the vial, shrugs, tips a bit more, nobody counts.
- **607** 241.8-251.1 study at night: the tall trainer (Charles Lucas) writes his book by lamp, proud, blows on the ink, twirls his moustache; five gold stars are drawn on the page on "It's a review".
- **608** 251.1-255.5 what Hicks sees: hills stretch and wobble, a FINISH sign with little legs runs away from him ("20 MILES").
- **609** 255.5-259.5 trainers lift him; his feet run in the air; they cross the line.
- **610** 259.5-268.74 three judges in top hats lean in, study him, look at each other, nod; one raises the winner's flag on "That's our winner".
- **701** 268.74-277.8 podium: Hicks held upright by a broomstick or two doctors, cup in his arms, both trainers proudly wave; a policeman walks past and salutes on "Nobody".
- **702** 277.8-283.4 Boston finish: Lorz breaks a tape, points at his own legs.
- **703** 283.4-289.9 orchard: Felix wakes, stretches, looks round, trots off, passes the snail; at the line a judge hands him a card "4th".
- **704** 289.9-297.1 three quick images: Hicks green on the podium; Lorz waving in the car; Felix asleep. One each on its sentence.
- **705** 297.1-304.53 desk: three water bottles labelled LORZ, HICKS'S TRAINERS, FELIX stand in the lamp light; the rat walks in, sniffs, picks the Felix one. File closes, stamp CASE CLOSED about 301.4; hold for the end.

### Main session: section 1 (`sec1.py`), 0 to 38.91, title, sound, assembly.
