# POV film: "The world through the eyes of [object]"

A 15 second vertical film, photoreal 3D, seen from inside one small object. Eyelids open, the title
names the object, we ride with it, it meets one obstacle, the eyelids close. No voice and no footage;
picture and sound are both made in code. The template ships beside this skill in `templates/pov-film/`
and holds the finished record needle film as the worked example.

**Use it** when a catalog, royalty or music history story has an object at the centre: a needle, a
master tape, a pen signing a sale. **Do not use it** to explain a process or show a product screen.

## Rules

1. **Story before lesson.** The object lives through something. If the idea is a royalty rule with an
   object glued on, pick another idea.
2. **One object, one ride, one obstacle.** The obstacle is physical and fills the frame.
3. **The timeline lives in `perf.py`.** Camera, eyelids, picture and sound all read it. Never time a
   cue anywhere else.
4. **No ride holds one composition for more than 3 seconds.** Dip, rise, bank or duck under something.
5. **The first frame is not black.** It is the feed thumbnail, so start with the eye partly open.
   The needle example opens dark: change `lids()` when you copy it.
6. **Check every figure and date** in the caption against a source.
7. **The owner approves the concept, then the stills, then the film.** Nothing posts before that.
8. **Render on Vercel Sandbox only**, never on the laptop.

## Shape

| Time | Beat |
|---|---|
| 0 to 2.8 s | Eyelids open on the wide view. Title on screen by 0.6 s, gone by 2.7 s |
| 2.8 s | Contact. A blink hides the change of scale |
| 3 to 8 s | First ride, with at least two camera moves. Music comes in on the ride |
| 8.2 s | The obstacle. Hold in front of it for about half a second |
| 8.6 to 10.7 s | Over, under or through it. Music drops out |
| 10.7 to 13.7 s | Second ride, music back, light changes colour |
| 13.7 to 15.5 s | Lift away, eyelids close |

## What makes it look real

- **Dust and lint are thin, off-white or gray, frayed and uneven**, with a few loose hairs. Thick,
  smooth or coloured strands read as cables.
- **Small debris looks like crumbs or pebbles**, never stars or spikes.
- **One colour accent per film.** Everything else keeps the material's real colour.
- Bumps, scratches and haze on every surface. Shallow focus sells the small scale.

## Build

Needs the podcast skill's sandbox setup on this machine (`studio.mjs setup` in
`recoup-internal-podcast`; one time) and an env file with `VERCEL_TOKEN`, `VERCEL_TEAM_ID` and
`VERCEL_PROJECT_ID`. Run every `gen/` command from the film folder.

1. **Concept.** `bash templates/pov-film/new-film.sh <film dir>`, then write `CONCEPT.md` there: the
   object, the obstacle, the beats, the caption idea and its sources. Get it approved.
2. **Timeline.** Edit `perf.py`: the times, `TITLE`, the camera path, `lids(t)`, and `air(t)` for
   floating dust. Keep the `FPS, NF, END` line in its form, because the renderer reads it.
3. **Sets.** Replace the sets in `scene.py`. `kit.py` has the meshes, materials, lights, camera and
   frame loop; leave it alone unless every film needs the change.
4. **Look test.** About $0.06 a session. Repeat until the frames are approved:

   ```bash
   E="--env-file=<env file>"
   node $E gen/sbx.mjs up
   node $E gen/sbx.mjs stills look1 20 95 230 270 380
   ```

5. **Full render.** `node $E gen/render.mjs`. Eight sandboxes, about 28 minutes, about $4. A failed
   segment prints its own `--only` command.
6. **Sound and join.** Edit the cues in `audio.py`, then `node $E gen/sbx.mjs join film`. It fails if
   a frame is missing. Then `node $E gen/sbx.mjs down`. A sandbox stops itself after 45 minutes, so
   run `up` again if the render outlasted it.

## Check before showing the owner

- Look at `sheet.jpg`, then at the frames on both sides of every segment join.
- Loudness is within 1 of -14 LUFS and the peak is at or below -1 dB.
- Watch it once with sound and once muted. The title and the obstacle must work muted.
- Read `ledger.jsonl` for the cost. It is an estimate from list price, not the bill.
